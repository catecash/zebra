# Devnet and testnet difficulty cutover image

The ARM64 image `catecash-zebra:zcash-difficulty-devtest-arm64` was built from
the local `codex/zcash-difficulty-cutover` worktree with `internal-miner`.
Image ID: `sha256:00b83aad21bef1bca18c309b9f82ac38a7c42afdd0ea5677dc5ba939bb7abc1b`.
The gzip-compressed `docker save` archive has SHA-256
`51a93377fa69422bb66eacacfe68b9f5f21857c0b4815ec69d61fe163a90becb`.

The four units here change only the image name from the 2026-11-30 checkpoint
rollout. On the devnet host, promote verifier, peer, then miner. On testnet,
promote node 1, then node 2. Keep each host's current unit, config, and state
backup for rollback before activation. Follow
[`zcash-difficulty-cutover.md`](../../docs/catecash/zcash-difficulty-cutover.md)
for identity, tip, peer, and post-activation checks.

## Staging record (2026-11-30 UTC)

- Devnet: the verifier, peer, and miner were moved to the checksum-matched
  image in that order, with separate stopped-state backups under
  `/var/backups/catecash/zcash-difficulty-20261130/`. All three agreed at
  height 24,622 on
  `058771a3eb77d1acaf0317fd631db1cc745d21031c702124d3faf650d33362cd`
  after the rolling restarts. The miner briefly had no peers during reconnect,
  then reported a peer and resumed block production.
- Testnet: node 1 and node 2 were moved to the same ARM image, with stopped
  backups under `/var/backups/catecash/zcash-difficulty-20261130/` on each
  host. Both agreed at height 24,031 on
  `011f38fff8109b6a4418b52ed02d70ca831774cf1eb49784d968546224c29376`.
  Zaino on node 2 restarted after Zebra and logged `chain_state: Ready` and
  `grpc: Ready`. Both nodes and the public explorer subsequently reached
  height 24,034.

## Live devnet cutover check (2026-12-01 UTC)

At height 26,092, the independent difficulty checker passed on all three
hosted devnet nodes. Each node verified 20 DigiShield headers before height
26,000 and 20 inherited NU7 headers starting at height 26,000. All three
agreed on activation block
`02f8e21280293cf979ffc6583055dacd2522ba6d9b5514922dab53acd7087a78`,
height 26,009 block
`00c0a5738a525b5a6b7b72e945b0963ae2f8f0dae40335efbd017672aaa33a04`,
and tip `038961fadea18564b45f4a3bb08bcb4dbd241272977b3dcaa64da21befd5108a`.
The miner, peer, and verifier each had connected peers. This confirms the live
devnet difficulty boundary and chain agreement; restart, reorg, and the other
promotion checks in the cutover runbook still need separate evidence.

Testnet had not reached its height 27,000 activation at the last check. Its
live boundary test and mainnet activation remain pending.

## Local test evidence

- `cargo test -p zebra-state --lib --offline`: 254 passed, 3 ignored.
- `cargo test -p zebra-chain catecash --lib --offline`: 19 passed.
- `cargo test -p zebra-rpc catecash --lib --offline`: 6 passed.
- The independent header checker reproduced 20 recent pre-activation targets
  on each devnet, testnet, and local mainnet node tested, and reproduced the
  synthetic NU7 boundary target `207ffffe`.
- The full `zebra-rpc` library suite passed 172 tests and failed two unrelated
  Zcash Regtest/Testnet tests. Both failures were reproduced on an untouched
  pre-change worktree at `8d30e2e77`: `rpc_z_converttex_regtest` and
  `test_rpc_response_data` (a stale NU6 Testnet snapshot). The initial
  sandboxed run also had local-socket permission failures; those disappeared
  when the suite was rerun with socket access.
