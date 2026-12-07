# Developer onboarding: catecash-zebra

## Start here

This repository contains the catecash full node fork. Start with [README](README.md) for the current behavior and operating instructions. Read any local `AGENTS.md`, `CONTRIBUTING.md`, `CODEX.md`, and security guidance before changing code. This workspace contains independent Git repositories; run Git commands inside this repository.

Install the Rust toolchain pinned by [rust-toolchain.toml](rust-toolchain.toml). Read [README](README.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [AGENTS.md](AGENTS.md).

## Shared development workflow

Follow the [Catecash development workflow](https://github.com/catecash/.github/blob/main/docs/DEVELOPMENT_WORKFLOW.md) for project item selection, solution and step planning, parallel work, verification, pushes, and status updates. Apply the repository-specific checks and release instructions below.

## Local verification

`cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, and `cargo nextest run` per `AGENTS.md`.

## Naming conventions

Follow the repository's contribution and agent guidance for formatting, naming, and commits. In Rust, use `snake_case` for functions, modules, and variables; `PascalCase` for types and traits; and `SCREAMING_SNAKE_CASE` for constants. Preserve public names unless a reviewed migration is planned.

## Review and release

Consensus and network changes need test vectors across devnet, testnet, and mainnet profiles. Follow the repository’s contribution gate before a PR.
