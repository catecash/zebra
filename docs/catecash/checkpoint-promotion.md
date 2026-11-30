# Catecash static checkpoint promotion

Each Catecash network has its own genesis and block history. A checkpoint is a
height and hash on one network only; never reuse a hash on another network.
Checkpoint lists live under `zebra-chain/src/parameters/network/` and use
400-block intervals, matching Zebra's maximum checkpoint height gap.

## Verified candidates (2026-11-27 UTC)

| Network | Last checkpoint | Hash | Independent agreement |
| --- | ---: | --- | --- |
| Devnet | 12,400 | `062a494402a94a9ff3654b5599149230df2bbc929f29213402e8a1505b3b83b2` | Miner, peer, and third hosted verifier |
| Testnet | 11,600 | `01742b902bdfe63d4dd5cf79611d1895315287c493abffc3446120d7bc103ff6` | Both hosted testnet nodes |
| Mainnet candidate | 10,000 | `0036fdb6089d913ec44451ee9316bd5e12e6f20ebad29e6a8c300ee0d30732fd` | All five hosted RPC nodes |

At selection, devnet was at height 13,577, testnet at 12,925, and mainnet at
11,358. Every added 400-block hash and each network genesis agreed across the
nodes listed above. The new endpoints are more than 1,000 blocks behind the
observed tips. The earlier mainnet height-8,000 deployment is described in the
workspace incident record.

## Promotion gates

1. Build one ARM container from the source containing these lists. Keep keys,
   RPC cookies, and node configuration out of the image and build context.
   Run the focused `zebra-chain` checkpoint tests and record the image digest.
2. Back up the live devnet configuration, service units, and state. Move the
   devnet verifier first, then peer, then miner to the container, one at a
   time. Preserve their separate state and RPC cookie directories as mounts.
   Confirm each reports `catecash-devnet`, the expected genesis and selected
   checkpoint hash, logs checkpoint validation, and resumes sync. Confirm a new
   block and agreement between the miner and verifier before continuing.
3. Back up both testnet configurations, service units, and state. Move the
   first testnet node, then the second, one at a time. Confirm each reports
   `catecash-testnet`, the expected genesis and selected checkpoint hash, logs
   checkpoint validation, and resumes sync. Confirm both agree on a new block
   and the node 2 Zaino gateway remains ready before continuing.
4. Confirm the five hosted mainnet RPC nodes still agree on the selected
   mainnet checkpoint and report checkpoint validation. If promoting a new image
   on mainnet, back up each host and roll it out one at a time. Check chain
   identity, tip agreement, wallet gateway, and public seed links after each host.

Do not advance to the next network if a hash differs, a node fails to resume,
or the independently observed tips disagree. Restore the prior image and unit
with the preserved state; do not replace the state with an unrelated snapshot.

## Rollout record (2026-11-27 UTC)

The ARM image `catecash-zebra:dev-test-checkpoints-20261126-arm64` was built
from this source with `internal-miner`. Its image ID is
`34ea5ea5fe570cfd7de2258ca185fa0ef04106872479f88cce9fb09fce6821ef`;
the transferred gzip archive SHA-256 is
`53bd61f6b79f1f2affd69937381486b8041ff531ebdb5b1d36389259f07b4543`.
The archive checksum and image ID were checked on all three destination hosts.

- Devnet: the third verifier, peer, and miner were moved one at a time to
  Podman units in `deploy/catecash-static-checkpoints/`. Each preserved its
  config and state mount. A short initial peer handshake delay and later sync
  lag resolved. All three agreed at height 11,818 on
  `012878b8b172248f25fde548c55c51514942d8ff6ea2e6d0f25feeadb1828109`.
- Testnet: Podman was installed on both hosts. Node 1 moved first and agreed
  with node 2 on block 11,098. Node 2 moved next; its dependent Zaino service
  needed a restart after systemd waited for shutdown. Both nodes then agreed
  at height 11,107 on
  `01d331f23b82cbe6d26526bb1475ff8b91cccbcc4bc46c6ca69f40ffc7d37f20`.
  The public wallet `GetLightdInfo` gRPC call succeeded after the restart.
- Mainnet: no new checkpoint or image was needed. All five hosted RPC nodes
  independently returned the existing height-8,000 hash above and the expected
  mainnet genesis. The deployed checkpoint image was unchanged.

The original units, TOML files, and stopped-state archives are restricted to
`/var/backups/catecash/checkpoint-2026-11-26/` on each devnet and testnet host.
The state archives include RPC cookie material and must stay on those hosts.

## Rollout record (2026-11-27 UTC)

The `checkpoints-20261127` images were built from the updated checkpoint lists
with Rust 1.91.0 and `internal-miner`. The ARM image ID is
`sha256:43b6be2da11d124dc539a612f79c970ae33504c1e67a731bf40a578f69ad1fc5`;
its transferred gzip archive SHA-256 is
`219304d5ba11daa5fb28e366d861fc51c1de70e9fe1e2bd5a551a4f18f76c138`.
The x86 image ID is
`sha256:a71b0b84f8f184239bc8d28f3840b8cbb6ae6cef828597ad2e6a35017bc52b96`;
its archive SHA-256 is
`4f0c1226a3496482d256d53129ded5bd29eb0f7c8e44a7a648ba220eb302ebf7`.
Archive checksums and image architectures were verified on each destination.
The two focused `zebra-chain` checkpoint tests passed before deployment.

- Devnet: verifier, peer, then miner were moved to the new ARM image with
  separate stopped-state backups. All three logged checkpoint validation at
  12,400 and agreed at height 13,601 on
  `053ca5fb4f5f780c8dd4a2a627188727457101dc8c2300025d9d1b18787bc08a`.
- Testnet: node 1, then node 2 were moved to the ARM image. Both logged
  checkpoint validation at 11,600 and agreed at height 12,954 on
  `00d6f19f076ba1399760af8cb20695ad73dd422aca4f09eaa4b903e929126873`.
  Node 2's dependent Zaino service was restarted and reported
  `chain_state: Ready, grpc: Ready`. Public `GetLightdInfo` returned the
  `catecash-testnet` identity.
- Mainnet: miners 1 and 2, miners 3 and 4, then the wallet gateway were
  moved one at a time. The three public seeds followed one at a time. All
  eight containers logged checkpoint validation at 10,000. The five RPC
  nodes agreed at height 11,376 on
  `000ddf972bd403e0ed3c46d7c6b7718b37e4b85ba70c9180481760e3527e9f16`;
  each reached all three public seeds over TCP. The gateway's dependent Zaino
  service returned to `chain_state: Ready, grpc: Ready`, and public
  `GetLightdInfo` returned the `catecash-mainnet` identity.

Each host retains its previous unit or Compose file, live TOML, and stopped
state in the restricted `/var/backups/catecash/checkpoints-2026-11-27/`
directory. These archives include RPC cookie material and must remain on
their hosts. The prior container images remain available for rollback.

## Selected checkpoints (2026-11-28 UTC)

| Network | New last checkpoint | Hash | Observed tip | Agreement |
| --- | ---: | --- | ---: | --- |
| Devnet | 15,600 | `00a7584697d13c05856073560fb63a6f8747ab7b4c3ee45f79bee7b8808efce3` | 16,984 | Miner, peer, and third verifier |
| Testnet | 14,800 | `0020d7f5c01ec38801750081f553012354f5396b1a3970649e711be51377bce2` | 16,337 | Both hosted nodes |
| Mainnet | 13,200 | `0009310c3bd18a77ed5fa345978d3572f8f02e192367b52a266143a218810d76` | 14,620 | All five hosted RPC nodes |

Each intervening 400-block hash was checked against the same independent
nodes. The genesis hashes and chain names matched each network's fixed
identity. The new endpoints are 1,384, 1,537, and 1,420 blocks behind the
observed tips, respectively. The focused `zebra-chain` tests passed locally.

The dated ARM image `catecash-zebra:checkpoints-20261128-arm64` has image ID
`sha256:0abab3f59b08b1f973f867bdbb8828f40f807e6ac7b1f8d008a7e68fa4b77ac4`
and archive SHA-256
`0905fc26fcfd4d29f9f11d636a8c3fcdc7068af338e7e20f20fd88b55a6126d8`.
The x86 image `catecash-zebra:checkpoints-20261128-amd64` has image ID
`sha256:a247b3f36150217264a93d8e79febd61567ef051964338a25eb7e454ef387b8d`
and archive SHA-256
`4bbadd10b9c0b97cab06938d4e5ffa0ef2742780a5a3092df90154272641bbf2`.
Both images were built with `internal-miner`; each container's
`zebrad --version` returned 7.1.0.

Use the dated units and seed Compose file in
`deploy/catecash-checkpoints-20261128/`. Follow the promotion gates above with
the new checkpoint heights. Per-host backups, live validation, and dependent
service checks are recorded below.

## Rollout record (2026-11-28 UTC)

- Devnet: the third verifier, peer, then miner moved to the new ARM image, each
  with a stopped-state backup. All three logged checkpoint limit 15,600,
  produced and accepted new blocks, and agreed at height 17,035 on
  `04bea31ea01b713ebeba66176cb4a3919805a6638ee39d2202f40d49d60c3039`.
- Testnet: node 1, then node 2 moved to the ARM image with separate backups.
  Both logged checkpoint limit 14,800. A brief competing tip at height 16,370
  converged without intervention; both later agreed at height 16,389 on
  `00977f72796c97d2022b062cab4fab34181f9b6f31a01c96460aaacff72efada`.
  Node 2's dependent Zaino service was restarted and reported ready.
- Mainnet: miners 1 and 2, miners 3 and 4, then the wallet gateway moved one
  at a time to the architecture-matched image with separate backups. The
  gateway's dependent Zaino service was restarted and reported
  `chain_state: Ready, grpc: Ready`. All five RPC nodes logged checkpoint limit
  13,200 and agreed at height 14,673 on
  `002481d189bb868167538bf37e714502f8917d75cbf8f4cdc86922a1eff94c4c`.
  The three public seed containers then moved one at a time to the x86 image,
  each with a separate stopped-state backup and checkpoint validation log.
  All five RPC hosts reached all three public seeds over TCP.

Public `GetLightdInfo` gRPC checks succeeded for the devnet, testnet, and
mainnet wallet gateways after rollout. Every updated node and seed remained
active; each host retained its prior unit or Compose file, live TOML copy,
and nonempty stopped-state archive under the restricted
`/var/backups/catecash/checkpoints-2026-11-28/` directory. Those archives
include RPC cookie material and must remain on their hosts. Previous images
remain available for rollback.

## Selected checkpoints (2026-11-30 UTC)

| Network | New last checkpoint | Hash | Observed tip | Agreement |
| --- | ---: | --- | ---: | --- |
| Devnet | 22,400 | `018c569239374ab31d813ea661464265488a72c9d80b72689d0f858c2a373128` | 23,852 | Miner, peer, and third verifier |
| Testnet | 22,000 | `01788e21154dc22ea5b0af183332b03f7804d4684a799beda4827bd36c2e67ec` | 23,236 | Both hosted nodes |
| Mainnet | 20,000 | `001506288c871c1b980d867052de8253caac04a57ffb8b2b549a61912f472fcb` | 21,260 | All five hosted RPC nodes |

Every intervening 400-block hash matched on all listed nodes. Each node
reported its expected chain name and genesis. The selected endpoints were
1,452, 1,236, and 1,260 blocks behind the observed tips, respectively.
The dated rollout units and seed Compose file are in
`deploy/catecash-checkpoints-20261130/`. Follow the promotion gates above
before advancing to the next network or instance.

The ARM image `catecash-zebra:checkpoints-20261130-arm64` has image ID
`sha256:1958245ecab2a26385244c8f085c3ee8488cb8581633f55863975a8820cd6abe`
and archive SHA-256
`a06ad182e2e32e982b7d9828edfe6144a52d625f3fc75d2ac80cbd969d60daac`.
The x86 image `catecash-zebra:checkpoints-20261130-amd64` has image ID
`sha256:a372910e19d4e9aa4f4e8feb3ee447d086478f0017dde7de302c4f73755ac587`
and archive SHA-256
`5e2282963fc5b7a58a48ccb3a2791277eac36fb2ad1cc285d45474dc6c47da71`.
Both were built with `internal-miner`. The 17 focused checkpoint tests and
the devnet/testnet and mainnet identity tests passed locally.

## Rollout record (2026-11-30 UTC)

- Devnet: the third verifier, peer, and miner moved one at a time to the ARM
  image. Each initialized a checkpoint limit of 22,400. After the miner's
  restart sync settled, all three accepted new blocks and agreed at height
  23,899 on
  `048c83a69963631cd40e2c00e9462585a914e068eebb224e71f47b67436dec85`.
- Testnet: node 1 and then node 2 moved to the ARM image. Both initialized a
  checkpoint limit of 22,000 and accepted new shared blocks. Both later
  agreed at height 23,282 on
  `00638d0c52bde75c48d107c59b71e823a820807c7053800096e1d2a1e849b070`.
  Node 2's dependent Zaino service restarted and reported
  `chain_state: Ready, grpc: Ready`.
- Mainnet: miners 1 and 2, miners 3 and 4, and the wallet gateway moved one
  at a time to the matching ARM or x86 image. The gateway's dependent Zaino
  service restarted and reported `chain_state: Ready, grpc: Ready`. The three
  public seed containers then moved one at a time to the x86 image. All eight
  mainnet containers logged checkpoint limit 20,000. All five RPC nodes
  agreed at height 21,305 on
  `00178b679dfd773224de5fdbe87e18f9ac8d5fe592ba6731e39a788a8c7bd7a9`.
  Each RPC host reached all three public seeds over TCP 34333.

Public `GetLightdInfo` gRPC calls returned the expected chain identity for
all three wallet gateways. Each updated service and seed was running after
rollout. Every host retained its prior unit or Compose file, live TOML copy,
and a nonempty stopped-state archive in the restricted
`/var/backups/catecash/checkpoints-2026-11-30/` directory. Those archives
include RPC cookie material and must remain on their hosts. Previous images
remain available for rollback.
