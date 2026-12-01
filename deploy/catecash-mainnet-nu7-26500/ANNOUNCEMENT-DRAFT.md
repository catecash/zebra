# DRAFT — Mainnet difficulty upgrade at height 26,500

**Do not publish.** The testnet cutover, final activation-time estimate,
operator coordination, release URL, and rollout decision are pending.

Catecash mainnet is preparing to change its difficulty adjustment from
DigiShield to the inherited NU7 rule at block **26,500**. The new rule averages
102 blocks with the existing 25-second target spacing. Equihash, addresses,
genesis, subsidy, and all blocks before 26,500 remain unchanged.

Every validating node, miner, wallet gateway, explorer, and public seed must
run the matching release before block 26,500. Nodes on the old rule will
reject new-rule blocks and diverge after activation. Preserve existing chain
state and keys; do not start a new chain.

- Release source: `ae8883190` on `codex/mainnet-difficulty-cutover`
- Release URL: **TBD**
- Earliest plausible activation time: **TBD from live height and block pace**
- ARM64 image ID: `sha256:beb03fe19e9fe6508a6d4583cb74bd58c007833bae49a380f92843be1ed1980d`
- AMD64 image ID: `sha256:4b0f03341bc2f8efe336c17c076d4d1e4e79ecab2c76a7a6b5f23f7764fc308d`
- ARM64 archive SHA-256: `96bbaeb7cc8b3db9e3c7d679c4724c8598e5a96e16305aa29a6b3e64df75c783`
- AMD64 archive SHA-256: `d8dc877826977bc83330b831f2ceebf2a45d7e7eba102d31d5d865741a8c116b`
- ARM64 binary SHA-256: `c275060a85eb427c2dd49f9a5a50af8ccd83e20ce9a70a15201ac13711c819f8`
- AMD64 binary SHA-256: `9f446a511b945d4e24a47257c012cb96854707fb5405d441dad47556c2a1eabc`

Before activation, verify `catecash-mainnet`, genesis
`050bf7476db81684aeb38337fc931bd8bc4480fde43fb0a14fef172f85c5c323`,
the release version, connected peers, and a common chain tip. After height
26,500, independently check ten new-rule headers and confirm the same hashes
across nodes, continuing mining, and wallet gateway indexing.

A two-hour notice window was requested. The existing release plan calls for
72 hours, and three external peer IPs were observed. A final announcement
requires an explicit decision on how those operators can upgrade in time.
