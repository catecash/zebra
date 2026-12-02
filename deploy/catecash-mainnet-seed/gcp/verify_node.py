#!/usr/bin/env python3
"""Run as root on the VM to verify mainnet identity, peers, and mining payout."""

import base64
import hashlib
import json
from pathlib import Path
import tomllib
from urllib.request import Request, urlopen

config_path = Path("/etc/catecash/mainnet-seed.toml")
cookie_path = Path("/var/lib/catecash-mainnet-seed/zebra/.cookie")
expected_genesis = "050bf7476db81684aeb38337fc931bd8bc4480fde43fb0a14fef172f85c5c323"
alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def payout_script(address):
    number = 0
    for character in address:
        digit = alphabet.find(character)
        if digit < 0:
            raise RuntimeError("payout address is not Base58")
        number = number * 58 + digit
    raw = number.to_bytes((number.bit_length() + 7) // 8, "big")
    raw = b"\0" * (len(address) - len(address.lstrip("1"))) + raw
    checksum = hashlib.sha256(hashlib.sha256(raw[:-4]).digest()).digest()[:4]
    if len(raw) != 26 or raw[:2] != bytes.fromhex("0684") or raw[-4:] != checksum:
        raise RuntimeError("payout address is not Catecash mainnet P2PKH")
    return "76a914" + raw[2:-4].hex() + "88ac"


def rpc(method, params=None):
    cookie = cookie_path.read_bytes().strip()
    auth = "Basic " + base64.b64encode(cookie).decode()
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []}).encode()
    request = Request("http://127.0.0.1:34332/", body,
                      {"Content-Type": "application/json", "Authorization": auth})
    with urlopen(request, timeout=15) as response:
        value = json.load(response)
    if value.get("error"):
        raise RuntimeError(value["error"])
    return value["result"]


def main():
    config = tomllib.loads(config_path.read_text())
    chain = rpc("getblockchaininfo")
    genesis = rpc("getblockhash", [0])
    peers = rpc("getpeerinfo")
    if chain["chain"] != "catecash-mainnet" or genesis != expected_genesis:
        raise RuntimeError("wrong chain or genesis")
    result = {"chain": chain["chain"], "height": chain["blocks"],
              "bestblockhash": chain["bestblockhash"], "genesis": genesis,
              "peer_count": len(peers)}
    mining = config.get("mining", {})
    if mining.get("internal_miner"):
        address = mining["miner_address"]
        if not rpc("validateaddress", [address]).get("isvalid"):
            raise RuntimeError("configured payout address is invalid")
        template = rpc("getblocktemplate", [{"mode": "template", "capabilities": ["coinbasetxn"]}])
        expected_script = payout_script(address)
        pays_address = expected_script in template["coinbasetxn"]["data"].lower()
        result["template_height"] = template["height"]
        result["template_next_block"] = template["height"] == chain["blocks"] + 1
        result["coinbase_pays_address"] = pays_address
        if not result["template_next_block"] or not pays_address:
            raise RuntimeError("mining template is stale or pays another address")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
