# DRAFT — Catecash mainnet difficulty upgrade

**Do not publish yet.** Fill in the exact activation height, UTC estimate,
release link, source commit, and ARM64/AMD64 image and binary checksums only
after the devnet and testnet live cutovers pass. Allow at least 72 hours between
publication and the earliest plausible activation time.

## Operator announcement

Catecash mainnet will change its proof-of-work difficulty adjustment at block
height **[HEIGHT]** (estimated **[UTC DATE/TIME]**). From that block onward,
nodes will use the Zcash NU7 difficulty calculation: a 102-block averaging
window with the existing 25-second target spacing. Blocks before this height
retain Catecash's current one-block DigiShield rule. The genesis block,
addresses, subsidy, Equihash parameters, and block target spacing do not
change.

This is a consensus upgrade. Nodes that do not upgrade before height [HEIGHT]
will reject blocks produced under the new rule and diverge from the upgraded
chain. Operators of miners, validators, public seeds, wallets with embedded
nodes, explorers, and gateways should deploy **[RELEASE LINK]** and verify the
published hashes before the activation height. Keep existing chain state and
private keys; do not start a fresh chain.

Release source: **[COMMIT]**. ARM64 image: **[DIGEST]**. AMD64 image:
**[DIGEST]**. Binary and archive SHA-256 values: **[CHECKSUMS]**.

Before activation, verify your node reports `catecash-mainnet`, genesis
`050bf7476db81684aeb38337fc931bd8bc4480fde43fb0a14fef172f85c5c323`,
has connected peers, and matches the published chain tip. After activation,
verify the first ten block headers against the published NU7 calculation and
confirm the same tip as independent upgraded peers. The read-only checker is
[`scripts/catecash-difficulty-cutover-check.py`](../../scripts/catecash-difficulty-cutover-check.py).

For help or to report a fork, use the
[Catecash Zebra GitHub issues](https://github.com/catecash/zebra/issues) and include
your node version, height, tip hash, and peer count. Do not post RPC cookies,
wallet keys, or other credentials.

## Publication gate

Publish through the Catecash repository release channel and public website
only after recording: passing devnet and testnet activation headers, two-node
tip agreement, live block production, wallet gateway and explorer agreement,
release artifact hashes, and an activation height with at least 72 hours of
lead time. Check the public announcement URL from an unauthenticated client.
