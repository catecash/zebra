# DRAFT — Mainnet difficulty upgrade at height 25,250

**Do not publish.** The final activation-time estimate, operator coordination,
release URL, and rollout decision are pending. Both testnet nodes passed the
height-27,000 difficulty check.

Catecash mainnet is preparing to change its difficulty adjustment from
DigiShield to the inherited NU7 rule at block **25,250**. The new rule averages
102 blocks with the existing 25-second target spacing. Equihash, addresses,
genesis, subsidy, and all blocks before 25,250 remain unchanged.

Every validating node, miner, wallet gateway, explorer, and public seed must
run the matching release before block 25,250. Nodes on the old rule will
reject new-rule blocks and diverge after activation. Preserve existing chain
state and keys; do not start a new chain.

- Release source: `35ef1b966` on `codex/mainnet-difficulty-cutover`
- Release URL: **TBD**
- Earliest plausible activation time: **TBD from live height and block pace**
- ARM64 image ID: `sha256:baac34fe9209fa3d611b3f405a97289480abddb35ac7f9ffb64c0e1e069f1cc9`
- AMD64 image ID: `sha256:f5ebc8065ea69c81bed85ed0698456d488987dc745511982f4eef1c685ffc698`
- ARM64 archive SHA-256: `abae6fe43c1949ed54f153b5b48099478ef7a3df8b6da390f85a68ca1ffe8ec9`
- AMD64 archive SHA-256: `a4d9f72aac8d67609b4296719ebc702e222de7c8fa4a9cf30e9ef9131bff6c30`
- ARM64 binary SHA-256: `977d461705173ef93b26a2aa69993dc41d71f4bbbfc092e8a7985bcb1e01f806`
- AMD64 binary SHA-256: `b1803cd5df19fb7fec6ae24dfee5474f70dc87e601bdfcc9b45d6485ec78c760`

Before activation, verify `catecash-mainnet`, genesis
`050bf7476db81684aeb38337fc931bd8bc4480fde43fb0a14fef172f85c5c323`,
the release version, connected peers, and a common chain tip. After height
25,250, independently check ten new-rule headers and confirm the same hashes
across nodes, continuing mining, and wallet gateway indexing.

The owner requested an accelerated rollout after the testnet cutover. The
existing release plan calls for 72 hours, and three external peer IPs were
observed. Confirm the known operators have the matching release before the
activation block.
