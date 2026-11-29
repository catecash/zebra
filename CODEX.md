# Codex quick start: Catecash validating node

## Start with Codex

Open this repository as the Codex workspace and ask Codex to read `AGENTS.md` (if present), `README.md`, and this guide. Tell it your operating system, target network, and whether you want a local preview or a hosted instance. Let it inspect the current branch, available tools, and configuration before it changes anything. Ask it to report the commands it ran and the observed result.

## Credentials

Give Codex **paths and variable names**, never secret values in a prompt. Put API keys, RPC cookies, OAuth credentials, wallet material, and SSH keys in ignored local files or restricted host secret storage. If a service needs a secret, mount a read-only file from outside the Docker build context. Keep server-side secrets out of Git, image layers, build arguments, and container environment variables. Client API keys embedded in browser or mobile builds can be extracted by users; use only keys intended for public clients. Public payout and receiving addresses are configuration, not private keys. Have Codex check tracked and staged files for secrets before any commit or push.

## Install and verify

Install the Rust toolchain and native dependencies described in `README.md`; build with `cargo build --release --bin zebrad`. For container deployment inspect `docker/Dockerfile`, the specific network config under `configs/`, and the relevant `docs/catecash/` runbook.

## Configuration for this repository

A non-mining seed needs no API key. A mining node needs a public `mining.miner_address`; keep its private key elsewhere. Keep RPC cookies on the host or in read-only mounts. A cloud-provider API key belongs only in local operator storage, never the node image.

## Launch and monitor

Select devnet, testnet, or mainnet explicitly and validate its chain identity. The mainnet seed container procedure is in `deploy/catecash-mainnet-seed/README.md`; it keeps RPC disabled and exposes only P2P. For mining, read the network-specific deployment and payout procedures before touching a hosted node. Inspect container logs, peer count, sync height, chain/genesis, and RPC availability on loopback only.

## Prompt to give Codex

> Read the Catecash network runbook, build a devnet node container with an isolated state directory, start it, and report its genesis, sync height, peer count, and logs. Use no mainnet host or payout changes.

Ask Codex to state the target repository, branch, network, and proposed changes before any push or hosted deployment. For production, have it follow the repository’s release runbook and verify the running instance after the change.
