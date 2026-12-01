# Mainnet difficulty upgrade release candidate

This branch proposes height **26,500** for the Catecash mainnet DigiShield to
inherited NU7 difficulty change. It is a candidate, not an announced or
deployed activation. The genesis, Equihash parameters, subsidy, and 25-second
target spacing are unchanged.

At preparation time, five hosted mainnet RPC nodes agreed at height 23,730.
The recent 1,000-block average was about 25 seconds per block. This candidate
leaves roughly 2,770 blocks from that observation, but block arrival is
variable; the height must be reviewed again against the live tip and earliest
plausible arrival time before release. If testnet validation or distribution
is delayed, choose a later height and rebuild both architectures.

Do not promote this candidate to any live mainnet node until both testnet
nodes pass the live height-27,000 check, the [cutover runbook](zcash-difficulty-cutover.md)
gates are recorded, both architecture artifacts are verified, and the operator
announcement is published. The operator notice window is under review; a
two-hour window was requested, while three external peer IPs were visible in
the last mainnet snapshot. Peer IPs do not identify their operators or prove
they have received the release.

## Candidate artifact and staging record

Source commit: `ae8883190` on `codex/mainnet-difficulty-cutover`. The focused
mainnet boundary test and all eight Catecash `zebra-state` library tests passed.
The current mainnet tip's latest 20 headers matched DigiShield with the
candidate checker. `cargo fmt --all -- --check` reported only an existing
format difference in `zebra-chain/src/value_balance.rs`; the changed Rust
files passed `rustfmt --check`.

| Architecture | Local Docker image ID | Gzip archive SHA-256 | Binary SHA-256 |
| --- | --- | --- | --- |
| ARM64 | `sha256:beb03fe19e9fe6508a6d4583cb74bd58c007833bae49a380f92843be1ed1980d` | `96bbaeb7cc8b3db9e3c7d679c4724c8598e5a96e16305aa29a6b3e64df75c783` | `c275060a85eb427c2dd49f9a5a50af8ccd83e20ce9a70a15201ac13711c819f8` |
| AMD64 | `sha256:4b0f03341bc2f8efe336c17c076d4d1e4e79ecab2c76a7a6b5f23f7764fc308d` | `d8dc877826977bc83330b831f2ceebf2a45d7e7eba102d31d5d865741a8c116b` | `9f446a511b945d4e24a47257c012cb96854707fb5405d441dad47556c2a1eabc` |

The ARM archive was transferred to miner 1, miner 2, and the wallet gateway;
the AMD archive to miner 3, miner 4, and seed 1. Each destination archive
matched the SHA-256 above. Podman or Docker loaded the matching image on each
host, and a version-only run returned `zebrad 7.1.0+git.ae8883190`. Every
running Zebra container still used its previous checkpoint image. No node was
restarted or switched to the candidate.
