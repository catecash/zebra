#!/usr/bin/env python3
"""Render a public Catecash mainnet node config without wallet secrets."""

import argparse
import hashlib
import ipaddress
import json
from pathlib import Path

ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
GENESIS = "050bf7476db81684aeb38337fc931bd8bc4480fde43fb0a14fef172f85c5c323"
DEFAULT_PEERS = ("2.31.179.185:34333", "2.31.190.23:34333", "78.18.11.188:34333")


def payout_hash(address: str) -> bytes:
    number = 0
    for character in address:
        digit = ALPHABET.find(character)
        if digit < 0:
            raise ValueError("payout address is not Base58")
        number = number * 58 + digit
    raw = number.to_bytes((number.bit_length() + 7) // 8, "big")
    raw = b"\0" * (len(address) - len(address.lstrip("1"))) + raw
    checksum = hashlib.sha256(hashlib.sha256(raw[:-4]).digest()).digest()[:4]
    if len(raw) != 26 or raw[:2] != bytes.fromhex("0684") or raw[-4:] != checksum:
        raise ValueError("payout address is not a valid Catecash mainnet P2PKH address")
    return raw[2:-4]


def peer_address(value: str) -> str:
    host, separator, port = value.rpartition(":")
    if not separator or not port.isdigit() or not 1 <= int(port) <= 65535:
        raise ValueError(f"invalid peer endpoint: {value}")
    ipaddress.IPv4Address(host)
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external-ip", required=True, help="Reserved Google Compute external IPv4 address")
    parser.add_argument("--peer", action="append", help="Public Catecash mainnet peer as IPv4:port; repeat to override defaults")
    parser.add_argument("--mine", action="store_true", help="Enable the internal miner after sync")
    parser.add_argument("--payout-address", help="Controlled public Catecash mainnet P2PKH address")
    parser.add_argument("--output", required=True, type=Path, help="Path for the nonsecret TOML output")
    args = parser.parse_args()

    external_ip = str(ipaddress.IPv4Address(args.external_ip))
    if not ipaddress.IPv4Address(external_ip).is_global:
        parser.error("--external-ip must be a public IPv4 address")
    peers = [peer_address(value) for value in (args.peer or DEFAULT_PEERS)]
    if len(set(peers)) != len(peers) or f"{external_ip}:34333" in peers:
        parser.error("peers must be distinct and must not include this node")
    if args.mine != bool(args.payout_address):
        parser.error("--mine and --payout-address must be provided together")
    if args.mine:
        try:
            payout_hash(args.payout_address)
        except ValueError as error:
            parser.error(str(error))

    content = (
        "# Public Catecash mainnet node on Google Compute Engine.\n"
        "[network]\n"
        'network = "CatecashMainnet"\n'
        'listen_addr = "0.0.0.0:34333"\n'
        f"external_addr = {json.dumps(external_ip + ':34333')}\n"
        "initial_mainnet_peers = []\n"
        f"initial_testnet_peers = {json.dumps(peers)}\n"
        "peerset_initial_target_size = 4\n"
        "max_connections_per_ip = 2\n"
        'cache_dir = "/home/zebra/.cache/zebra"\n\n'
        "[state]\n"
        'cache_dir = "/home/zebra/.cache/zebra"\n\n'
        "[rpc]\n"
        'listen_addr = "127.0.0.1:34332"\n'
        "enable_cookie_auth = true\n"
    )
    if args.mine:
        content += (
            "\n[mining]\n"
            f"miner_address = {json.dumps(args.payout_address)}\n"
            "internal_miner = true\n"
        )
    args.output.write_text(content)
    print(f"wrote {args.output}; network=catecash-mainnet; genesis={GENESIS}; mining={args.mine}")


if __name__ == "__main__":
    main()
