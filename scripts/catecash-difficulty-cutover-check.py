#!/usr/bin/env python3
"""Independently check Catecash difficulty bits around a live cutover.

Uses read-only Zebra RPC. The cookie stays on the host and is never printed.
"""

import argparse
import base64
import json
from pathlib import Path
from urllib.request import Request, urlopen


ACTIVATIONS = {
    "catecash-devnet": 26_000,
    "catecash-testnet": 27_000,
    "catecash-mainnet": 26_500,
}
POW_LIMITS = {
    "catecash-devnet": int("7fffff" + "00" * 29, 16),
    "catecash-testnet": int("7fffff" + "00" * 29, 16),
    "catecash-mainnet": int("0fffff" + "00" * 29, 16),
}


def rpc(url, auth, calls):
    data = [
        {"jsonrpc": "2.0", "id": i, "method": method, "params": params}
        for i, (method, params) in enumerate(calls)
    ]
    headers = {"Content-Type": "application/json"}
    if auth:
        headers["Authorization"] = auth
    request = Request(url, data=json.dumps(data).encode(), headers=headers)
    with urlopen(request, timeout=20) as response:
        result = json.load(response)
    ordered = sorted(result, key=lambda item: item["id"])
    if any(item.get("error") for item in ordered):
        raise RuntimeError(next(item["error"] for item in ordered if item.get("error")))
    return [item["result"] for item in ordered]


def target(bits):
    compact = int(bits, 16)
    size, mantissa = compact >> 24, compact & 0x7FFFFF
    if compact & 0x800000 or mantissa == 0:
        raise ValueError(f"invalid compact difficulty: {bits}")
    return mantissa << (8 * (size - 3)) if size >= 3 else mantissa >> (8 * (3 - size))


def compact(value):
    size = (value.bit_length() + 7) // 8
    mantissa = value >> (8 * (size - 3)) if size >= 3 else value << (8 * (3 - size))
    if mantissa & 0x800000:
        mantissa >>= 8
        size += 1
    return f"{(size << 24) | mantissa:08x}"


def trunc_div(value, divisor):
    return value // divisor if value >= 0 else -((-value) // divisor)


def expected_digishield(previous, parent, limit):
    gap = previous["time"] - parent["time"]
    filtered = max(19, min(38, 25 + trunc_div(gap - 25, 8)))
    return compact(min(target(previous["bits"]) * filtered // 25, limit))


def median(values):
    return sorted(values)[len(values) // 2]


def expected_nu7(headers, height, limit):
    recent = [headers[h] for h in range(height - 1, height - 114, -1)]
    newer = median([block["time"] for block in recent[:11]])
    older = median([block["time"] for block in recent[102:113]])
    damped = 2550 + trunc_div(newer - older - 2550, 4)
    bounded = max(2142, min(3366, damped))
    mean_target = sum(target(block["bits"]) for block in recent[:102]) // 102
    return compact(min((mean_target // 2550) * bounded, limit))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rpc-url", required=True)
    parser.add_argument("--network", choices=POW_LIMITS, required=True)
    parser.add_argument("--cookie-file", type=Path)
    parser.add_argument("--activation-height", type=int)
    parser.add_argument("--minimum-post-blocks", type=int, default=10)
    args = parser.parse_args()
    activation = args.activation_height or ACTIVATIONS.get(args.network)
    if activation is None or activation < 114:
        parser.error("an activation height of at least 114 is required")
    auth = None
    if args.cookie_file:
        auth = "Basic " + base64.b64encode(args.cookie_file.read_bytes().strip()).decode()
    info = rpc(args.rpc_url, auth, [("getblockchaininfo", [])])[0]
    if info["chain"] != args.network:
        raise RuntimeError(f"wrong chain: {info['chain']}")
    tip = info["blocks"]
    check_start = max(2, min(tip - 19, activation - 20))
    start = max(0, check_start - 113)
    end = min(tip, activation + 19)
    if end < start:
        raise RuntimeError("node is too far behind the activation height")
    heights = list(range(start, end + 1))
    hashes = rpc(args.rpc_url, auth, [("getblockhash", [h]) for h in heights])
    values = rpc(args.rpc_url, auth, [("getblockheader", [h, True]) for h in hashes])
    headers = dict(zip(heights, values))
    checked_old = checked_new = 0
    for h in range(check_start, end + 1):
        if h < activation:
            expected = expected_digishield(headers[h - 1], headers[h - 2], POW_LIMITS[args.network])
            checked_old += 1
        else:
            expected = expected_nu7(headers, h, POW_LIMITS[args.network])
            checked_new += 1
        actual = headers[h]["bits"].lower()
        if actual != expected:
            raise RuntimeError(f"height {h}: expected {expected}, got {actual}")
    result = {
        "chain": args.network,
        "tip": tip,
        "bestblockhash": info["bestblockhash"],
        "activation": activation,
        "old_rule_headers_checked": checked_old,
        "nu7_headers_checked": checked_new,
        "complete": checked_new >= args.minimum_post_blocks,
    }
    print(json.dumps(result, sort_keys=True))
    if not result["complete"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
