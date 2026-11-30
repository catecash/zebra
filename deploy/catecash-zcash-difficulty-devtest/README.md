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
