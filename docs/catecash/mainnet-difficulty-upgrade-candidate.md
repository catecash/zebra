# Mainnet difficulty upgrade release candidate

This branch proposes height **25,250** for the Catecash mainnet DigiShield to
inherited NU7 difficulty change. It is a candidate, not an announced or
deployed activation. The genesis, Equihash parameters, subsidy, and 25-second
target spacing are unchanged.

At selection, mainnet was at height 25,009 and both testnet nodes had passed
their height-27,000 check at height 27,035. This candidate left 241 mainnet
blocks at selection. Block arrival is variable, so the live margin must be
rechecked before changing any running service. If distribution or verification
is delayed, choose a later height and rebuild both architectures.

Both testnet nodes passed the live height-27,000 checker with 20 old-rule and
20 new-rule headers and a matching tip. Before promoting mainnet, record the
remaining [cutover runbook](zcash-difficulty-cutover.md) checks, verify both
architecture artifacts, and publish the operator announcement. Three external
peer IPs were visible in the last mainnet snapshot; peer IPs do not identify
their operators or prove they received the release.

## Candidate artifact and staging record

Source commit: `35ef1b966` on `codex/mainnet-difficulty-cutover`. The focused
mainnet boundary test and all eight Catecash `zebra-state` library tests passed.
The current mainnet tip's latest 20 headers matched DigiShield with the
candidate checker. `cargo fmt --all -- --check` reported only an existing
format difference in `zebra-chain/src/value_balance.rs`; the changed Rust
files passed `rustfmt --check`.

| Architecture | Local Docker image ID | Gzip archive SHA-256 | Binary SHA-256 |
| --- | --- | --- | --- |
| ARM64 | `sha256:baac34fe9209fa3d611b3f405a97289480abddb35ac7f9ffb64c0e1e069f1cc9` | `abae6fe43c1949ed54f153b5b48099478ef7a3df8b6da390f85a68ca1ffe8ec9` | `977d461705173ef93b26a2aa69993dc41d71f4bbbfc092e8a7985bcb1e01f806` |
| AMD64 | `sha256:f5ebc8065ea69c81bed85ed0698456d488987dc745511982f4eef1c685ffc698` | `a4d9f72aac8d67609b4296719ebc702e222de7c8fa4a9cf30e9ef9131bff6c30` | `b1803cd5df19fb7fec6ae24dfee5474f70dc87e601bdfcc9b45d6485ec78c760` |

Both archives were built and checked locally. Host transfer and image loading
for this accelerated candidate are in progress. The previously staged
height-26,500 image is superseded and must not be activated.
