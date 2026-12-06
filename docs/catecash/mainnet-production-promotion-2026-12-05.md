# Mainnet image promotion: audited checkpoint 29,006

The live mainnet crossed the NU7 difficulty activation at height 25,250. The
production candidate combines that existing rule with the node code tested on
devnet and testnet. It adds checkpoints only through the last full historical
replay in the [expanded integrity audit](https://github.com/catecash/catecash-integrity-auditor/blob/main/reports/29006-002019dc3d0b7734-expanded/index.html).
The report's historical-rule replay passed through height 29,006; its older
`main` source failed at the activation height. Five live RPC nodes independently
returned the report's block hash at 29,006. Checkpoints between 20,000 and
29,006 are spaced at most 400 blocks apart and are within the audited range.

## Artifact gate

Build ARM64 and AMD64 images from the same reviewed source commit with
`internal-miner`. The pinned base-image digests in `docker/Dockerfile` must be
present. Exclude local credentials, wallet material, live configs and state
from the build context. For each architecture, record the source commit,
architecture, binary SHA-256, OCI archive SHA-256 and imported immutable image
ID. Verify **every** `blobs/sha256/*` member in the OCI archive by hashing its
uncompressed contents and comparing it with its filename. Verify the archive
hash after each transfer and the binary hash after import. Stop on any
mismatch. Never select a running image by a mutable tag.
Use `scripts/verify-catecash-image-archive.py` with the approved archive
SHA-256 and host architecture before importing; it verifies every OCI blob or
Docker layer against its content digest.

The image source commit is `826453bc7`. Only the following artifacts are
approved for this rollout; recheck every hash on the destination host:

| Architecture | Archive SHA-256 | Binary SHA-256 | Builder image ID |
| --- | --- | --- | --- |
| ARM64 | `94d16aa741ad4574908c21f49db3a2b5554379ca73c74744daefd7d0f9d392c7` | `de9e1f99b66c0017d838b59de142b543216dfca065e8e7768fc55921247bf899` | `c894da25a2e03d8ffe91fd924b4a9f81f45708ff4fb12d10a62cfc88da186983` |
| AMD64 | `5c4af4998cbf791dfe69026687c3f504166220e6d49cb1282d3b60659f40d210` | `9cb85b18f079dc08c5efcd6bd073698d32b9ffd929140c3f81d2a4c9314477ed` | `b59899ca6b1fd55685769ec2ae59d2ebe0c1b5f637087828fe58c5934bd1cff9` |

Podman or Docker may assign a different imported image ID from the builder's
ID after archive conversion. Record the destination's actual immutable ID
only after the archive, blobs, architecture, binary hash and version all pass.

## Rolling order

Record chain name, genesis, height, hash and peers on all five RPC nodes before
and after each restart. Preserve each host's previous image, service unit or
Compose file, live config and stopped chain state outside the image build
context. Keep the same read-only config and secret mounts. Promote one instance
at a time: ARM miner 1, ARM miner 2, AMD64 miner 3, AMD64 miner 4, ARM wallet
gateway Zebra, then the three AMD64 seed containers. Miners 3 and 4 each host
a seed; do not change both containers at once. Confirm the service uses the
verified immutable image ID, correct architecture, mainnet genesis, peers and
common tip before continuing. Require a newly mined block from the promoted
miner accepted by another RPC node. Stop if any node diverges.

The wallet gateway's Zaino service depends on its Zebra service. Stop Zaino
before replacing Zebra. After Zebra reaches the common tip, start Zaino and
verify its chain state and gRPC are ready, then verify the HTTPS edge and the
public explorer report the mainnet chain and advancing height. Check browser
gateway health separately. Keep RPC bound to loopback with cookie auth.

After all eight managed containers are on approved image IDs, independently
check the mainnet difficulty boundary and the 29,006 checkpoint on every RPC
node. Verify all nodes continue accepting new blocks and the wallet gateway
and explorer continue indexing. Because the consensus activation is past,
never roll a single node back to a pre-activation image. The previous live
NU7 image and stopped-state backup remain available for a coordinated
recovery if the new image fails.

## Relationship to staging

The source, archive, layer, binary, backup, staged restart and chain checks
follow the same procedure used on devnet and testnet. Production additionally
requires the already-live mainnet NU7 rule, its audited 29,006 checkpoint,
both host architectures, the public seed containers and the wallet gateway.

## Rollout record

The ARM and AMD64 archives above passed whole-file SHA-256, all OCI blob
digests, architecture, binary hash and version checks before import on every
destination. ARM images imported with immutable ID
`9c6a47094ce6b06d482ec359e184f1c80e0e647645966f3641705195e02a84b8`;
AMD64 images use immutable ID
`b59899ca6b1fd55685769ec2ae59d2ebe0c1b5f637087828fe58c5934bd1cff9`.
The four miners, wallet gateway Zebra and three public seeds now run those IDs.
Each host retained its previous service or Compose file, config and stopped
state under `/var/backups/catecash/mainnet-29006-20261205/`.

Each restarted RPC node logged `max_checkpoint_height=Height(29006)` and
returned the expected genesis and audited checkpoint hash. The independent
difficulty checker passed 20 DigiShield headers before height 25,250 and 20
NU7 headers from that height on all five RPC nodes. After all eight container
changes, the five RPC nodes agreed at height 39,607 on block
`00a44d30454636eb5de4babbc1a60b6c9167a3a33de7c4526548435519db4c0d`.
All had peers. Miner logs showed accepted new blocks, including new blocks
mined locally by miners 2, 3 and 4. One miner was briefly one block behind
during propagation and then reached the common tip.

The gateway's Zaino service restarted after Zebra and reported chain and gRPC
ready. A public `GetLightdInfo` call returned gRPC status 0, the browser
gateway `/status` returned `catecash-mainnet` and the expected genesis, and
the public explorer advanced on the same chain. All three seed containers
initialized checkpoint 29,006 and their public P2P ports accepted TCP
connections. The mining hosts' payout settings and existing secret mounts were
not changed.
