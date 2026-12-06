<img src="docs/catecash/brand/logo.png" alt="Catecash gold cat coin logo" width="220">

# Catecash (CATE)

[Get started with Codex](CODEX.md): installation, credentials, launch, and monitoring.

> **Catecash node fork:** This repository is based on Zebra. Catecash mainnet,
> testnet, and devnet use separate genesis blocks and network identifiers. On
> mainnet, the difficulty rule changed at block 25,250 from one-block
> DigiShield to the inherited NU7 averaging rule. A node built from a commit
> before this change cannot follow the current mainnet. Use the
> [Catecash mainnet profile](configs/catecash-mainnet-candidate.toml) explicitly. See the
> [difficulty cutover runbook](docs/catecash/zcash-difficulty-cutover.md) for
> the activation rule and verification steps.

The [chain and privacy implementation contract](docs/catecash/chain-and-privacy.md)
records Catecash's network-specific consensus and wallet boundaries. Public
mainnet peer access is still managed; a compatible binary alone does not grant
a miner a peer connection.

The [proposed wCATE node consensus plan](docs/catecash/wcate-node-consensus-plan.md)
describes a future, inactive native CATE wrapper design. No WRAP/UNWRAP consensus
rules or activation are implemented. Ordinary CATE-20 token interpretation remains
outside node consensus.

![Zebra logotype](https://zfnd.org/wp-content/uploads/2022/03/zebra-logotype.png)

---

[![Unit Tests](https://github.com/ZcashFoundation/zebra/actions/workflows/tests-unit.yml/badge.svg)](https://github.com/ZcashFoundation/zebra/actions/workflows/tests-unit.yml)
[![Lint](https://github.com/ZcashFoundation/zebra/actions/workflows/lint.yml/badge.svg)](https://github.com/ZcashFoundation/zebra/actions/workflows/lint.yml)
[![Integration Tests (GCP)](https://github.com/ZcashFoundation/zebra/actions/workflows/zfnd-ci-integration-tests-gcp.yml/badge.svg)](https://github.com/ZcashFoundation/zebra/actions/workflows/zfnd-ci-integration-tests-gcp.yml)
[![codecov](https://codecov.io/gh/ZcashFoundation/zebra/branch/main/graph/badge.svg)](https://codecov.io/gh/ZcashFoundation/zebra)
[![Build docs](https://github.com/ZcashFoundation/zebra/actions/workflows/book.yml/badge.svg)](https://github.com/ZcashFoundation/zebra/actions/workflows/book.yml)
[![Deploy Nodes (GCP)](https://github.com/ZcashFoundation/zebra/actions/workflows/zfnd-deploy-nodes-gcp.yml/badge.svg)](https://github.com/ZcashFoundation/zebra/actions/workflows/zfnd-deploy-nodes-gcp.yml)
![License](https://img.shields.io/badge/license-MIT%2FApache--2.0-blue.svg)

- [Getting Started](#getting-started)
  - [Docker](#docker)
  - [Manual Install](#manual-install)
- [CI/CD Architecture](#cicd-architecture)
- [Documentation](#documentation)
- [User support](#user-support)
- [Security](#security)
- [License](#license)

[Zebra](https://zebra.zfnd.org/) is a Zcash full node written in Rust.

## Getting Started

Build this Catecash fork from this repository or install it manually. The
upstream `zfnd/zebra` image and its default configuration connect to Zcash.

### Docker

For a fresh Catecash mainnet node on Linux, clone this repository and build its
runtime image. The `internal-miner` feature is required for CPU mining:

```sh
git clone https://github.com/catecash/zebra.git
cd zebra
docker build --target runtime --build-arg FEATURES=internal-miner \
  -f docker/Dockerfile -t catecash-zebra:local .
```

Create `$HOME/catecash-mainnet.toml` outside the repository with the following
settings. Replace the payout placeholder with a **public Catecash address you
control**. The public bootstrap address and TCP port are documented in the
[mainnet seed guide](deploy/catecash-mainnet-seed/README.md). This custom
mainnet uses [`initial_testnet_peers`](configs/catecash-mainnet-candidate-hosted-1.toml)
for its bootstrap list. Never place a private key in the config or image.

```toml
[network]
network = "CatecashMainnet"
listen_addr = "127.0.0.1:34333"
initial_mainnet_peers = []
initial_testnet_peers = ["2.31.179.185:34333"]
peerset_initial_target_size = 1
cache_dir = false

[state]
cache_dir = "/home/zebra/.cache/zebra"

[rpc]
listen_addr = "127.0.0.1:34332"
enable_cookie_auth = true

[mining]
miner_address = "REPLACE_WITH_YOUR_PUBLIC_CATECASH_ADDRESS"
internal_miner = true
```

Keep the state outside the Docker build context, then start the container
with the config mounted read-only:

```sh
mkdir -p "$HOME/catecash-state"
docker run -d --name catecash-mainnet --network host \
  -v "$HOME/catecash-mainnet.toml:/etc/catecash-mainnet.toml:ro" \
  -v "$HOME/catecash-state:/home/zebra/.cache/zebra" \
  -e CONFIG_FILE_PATH=/etc/catecash-mainnet.toml \
  catecash-zebra:local
docker logs -f catecash-mainnet
```

Allow outbound TCP 34333 and confirm a Catecash mainnet peer connection,
matching genesis and chain tip before treating a mined block as accepted.
Public mainnet peer access is managed; a successful build alone does not
guarantee the node can join. The [mainnet deployment guide](docs/catecash/mainnet-hosted-candidate.md)
describes mining and payout considerations.

### Manual Install

Building Zebra requires [Rust](https://www.rust-lang.org/tools/install),
[libclang](https://clang.llvm.org/doxygen/group__CINDEX.html), and a C++
compiler. Below are quick summaries for installing these dependencies.

[//]: # "The empty lines in the `summary` tag below are required for correct Markdown rendering."

<details><summary>

#### General Instructions for Installing Dependencies

</summary>

1. Install [`cargo` and `rustc`](https://www.rust-lang.org/tools/install).
2. Install Zebra's build dependencies:
   - **libclang**, which is a library that comes under various names, typically
     `libclang`, `libclang-dev`, `llvm`, or `llvm-dev`;
   - **clang** or another C++ compiler (`g++,` which is for all platforms or
     `Xcode`, which is for macOS);
   - **[`protoc`](https://grpc.io/docs/protoc-installation/)** (optional).

</details>

[//]: # "The empty lines in the `summary` tag below are required for correct Markdown rendering."

<details><summary>

#### Dependencies on Arch Linux

</summary>

```sh
sudo pacman -S rust clang protobuf
```

Note that the package `clang` includes `libclang` as well. If you hit a
compiling failure in `rocksdb`, see the [GCC 15 workaround](#gcc-15-workaround)
below.

</details>

<details><summary>

#### GCC 15 workaround

</summary>

GCC 15, which is the default on many recent distros like Arch Linux and Ubuntu
25 onwards, introduces a compiling failure in the version of the `rocksdb`
dependency used by Zebra. A workaround is running the following before
installing Zebra:

```sh
export CXXFLAGS="$CXXFLAGS -include cstdint"
```

</details>

On `x86_64` or `aarch64` Linux (glibc 2.34+), you can skip the build dependencies
and download a signed, pre-built binary with
[`cargo binstall`](https://github.com/cargo-bins/cargo-binstall):

```sh
cargo binstall zebrad
```

The same binaries are attached to each
[GitHub release](https://github.com/ZcashFoundation/zebra/releases), with a
SHA-256 checksum, a Sigstore build-provenance attestation, and a Cosign signature.

Otherwise, once you have the dependencies in place, you can build and install
Zebra from source with:

```sh
cargo install --locked zebrad
```

Alternatively, you can install it from GitHub:

```sh
cargo install --git https://github.com/ZcashFoundation/zebra --tag v6.0.0 zebrad
```

You can start Zebra by running

```sh
zebrad start
```

Refer to the [Building and Installing
Zebra](https://zebra.zfnd.org/user/install.html) and [Running
Zebra](https://zebra.zfnd.org/user/run.html) sections in the book for enabling
optional features, detailed configuration and further details.

## CI/CD Architecture

Zebra uses a comprehensive CI/CD system built on GitHub Actions to ensure code
quality, maintain stability, and automate routine tasks. Our CI/CD
infrastructure:

- Runs automated tests on every PR and commit.
- Manages deployments to various environments.
- Handles cross-platform compatibility checks.
- Automates release processes.

For a detailed understanding of our CI/CD system, including workflow diagrams,
infrastructure details, and best practices, see our [CI/CD Architecture
Documentation](.github/workflows/README.md).

## Documentation

The Zcash Foundation maintains the following resources documenting Zebra:

- The Zebra Book:
  - [General Introduction](https://zebra.zfnd.org/index.html),
  - [User Documentation](https://zebra.zfnd.org/user.html),
  - [Developer Documentation](https://zebra.zfnd.org/dev.html).

  - User guides of note:
    - [Zebra Health Endpoints](https://zebra.zfnd.org/user/health.html) — liveness/readiness checks for Kubernetes and load balancers

- The [documentation of the public
  APIs](https://docs.rs/zebrad/latest/zebrad/#zebra-crates) for the latest
  releases of the individual Zebra crates.

- The [documentation of the internal APIs](https://zebra.zfnd.org/internal)
  for the `main` branch of the whole Zebra monorepo.

## User support

If Zebra doesn't behave the way you expected, [open an
issue](https://github.com/ZcashFoundation/zebra/issues/new/choose). We regularly
triage new issues and we will respond. We maintain a list of known issues in the
[Troubleshooting](https://zebra.zfnd.org/user/troubleshooting.html) section of
the book.

If you want to chat with us, [Join the Zcash Foundation Discord
Server](https://discord.com/invite/aRgNRVwsM8) and find the "zebra-support"
channel.

## Security

Zebra has a [responsible disclosure
policy](https://github.com/ZcashFoundation/zebra/blob/main/SECURITY.md), which
we encourage security researchers to follow.

## License

Zebra is distributed under the terms of both the MIT license and the Apache
License (Version 2.0). Some Zebra crates are distributed under the [MIT license
only](LICENSE-MIT), because some of their code was originally from MIT-licensed
projects. See each crate's directory for details.

See [LICENSE-APACHE](LICENSE-APACHE) and [LICENSE-MIT](LICENSE-MIT).
