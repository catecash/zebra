# Google Compute Engine Catecash mainnet node

**Scope:** one public P2P node with internal mining on Google Cloud. The
operator approved mining after provisioning. It uses a previously rewarded,
controlled mainnet address; a separate rotation schedule is not installed.
Existing miner services and payout schedules were not changed.

## Deployment record — 2026-11-30

| Resource | Value |
| --- | --- |
| Project | `api-project-681484120513` |
| Billing | The operator's console showed `My Maps Billing Account`; Compute Engine accepted and ran the VM in this project. |
| VM | `catecash-mainnet-seed-gcp1`, `us-west1-b`, `e2-standard-2` (2 vCPU, 8 GiB) |
| External address | `136.87.24.251` (reserved as `catecash-seed-ip`) |
| VPC/subnet | `catecash-seed-vpc` / `catecash-seed-usw1` (`10.60.0.0/24`) |
| Firewall | `catecash-seed-p2p`: inbound TCP 34333; `catecash-seed-ssh`: inbound TCP 22 from the operator's observed source `/32` |
| Storage | 20 GiB Debian 12 `pd-balanced` boot disk and 100 GiB `pd-balanced` persistent state disk, mounted by UUID at `/var/lib/catecash-mainnet-seed` |
| VM identity | No attached service account; metadata has only the operator SSH **public** key |
| Image | `catecash-zebra:checkpoints-20261130-amd64`, transferred from the verified existing seed via `docker save`/`docker load`; transfer archive SHA-256 `33eb8fedd0f6d0f4956984b507364496101e9ef9d7399b98c4904f4e73e94981` |
| Container | `catecash-mainnet-seed`, Docker restart policy `unless-stopped`, public P2P and loopback-only authenticated RPC |
| Payout | `CaQsR9AQzYnr3Yi1sN6bmVennN3VthZcLcs` (existing controlled schedule address, previously rewarded) |

The image was transferred through the operator machine; no Google credential or
wallet spending key was copied to the VM. The source host reports its OCI
index digest `a372910e19d4e9aa4f4e8feb3ee447d086478f0017dde7de302c4f73755ac587`;
the Debian Docker engine reports loaded image config digest
`b9c1a8bfd76ce76f77af605edd1dcd49eef5de547fc34f50519dc1b0f72f55bf`.
Both digests appear in the saved image archive.

The node started on `catecash-mainnet`, reported genesis
`050bf7476db81684aeb38337fc931bd8bc4480fde43fb0a14fef172f85c5c323`,
and connected to four public peers. An outside TCP probe reached `34333` and
timed out on `34332`. The internal miner is enabled in
[`mainnet-gcp1.toml`](mainnet-gcp1.toml); Zebra's miner waits for a valid block
template until the new node catches up. Verify a current tip, valid template,
and an accepted payout before claiming that it has mined a block.

**Action-server correction:** the operator identified an accidental temporary
block of `136.87.24.251` at 2026-11-30 18:59:58 UTC, which had paused sync at
height 2,800. The action server's tagged-rule cleanup removed that lease's
rules on all six hosts, the lease was cancelled, and the IP was protected via
`/v1/protect`. All three configured seed ports were reachable afterward; the
container restarted and reported seven peers. Check the current tip, a valid
template, and an accepted payout before claiming it has mined a block. The
block, cancellation, and protection are audited in
`network-stats/action-data/actions.jsonl`. After the catch-up, the node reached
the current mainnet height with 13 peers. Loopback RPC returned a valid next
block template, and its coinbase script matched the configured payout address.
The internal solver was active at about one vCPU.

**Confirmed mined block:** on 2026-11-30 at 20:00:10 UTC, the GCP miner logged
an accepted block at height 21,879, hash
`003a4112ec28935843230a56b0b0da6f674610dc5177776342fc65f4e98f7b90`.
Existing miner 3 independently returned that hash for height 21,879 with 11
confirmations. Its decoded coinbase paid **5,000 CATE** (`500000000000` base
units) to `CaQsR9AQzYnr3Yi1sN6bmVennN3VthZcLcs`. The reward is subject to
the network's coinbase maturity rule before it can be spent. The reusable
[`gcp/verify_node.py`](gcp/verify_node.py) also passed on the live VM at height
21,886 with 13 peers and a payout-correct next-block template.

The generic [Terraform and deployment guide](gcp/README.md) was written after
this direct-API deployment. It has **not** been applied to or imported into the
live VM; its role-free VM service account differs from this VM's no-service-
account setting. [Operator prompts](gcp/PROMPTS.md) cover new deployments.

## Operator credential

The local file
`/Users/armenmerikyan/Desktop/wd/openzcash/google-api-project-681484120513-0c04b8e4deec.p12`
is the Google Cloud credential file identified by the operator. It is a
`.p12` private-key file, rather than an API key string. Its filename does
not establish the Google Cloud project ID, service account, or permissions;
confirm those in the Cloud console before provisioning. Keep the file on the
operator machine with owner-only permissions (`0600`). Do not commit it,
copy it to the VM, mount it into the node container, or include it in a
Docker build context or image. Use an authorized operator login or a
supported service-account authentication method for provisioning. The
running seed needs no Google Cloud credential.

**Credential check, 2026-11-30:** the local `.p12` opens with its legacy
password, its private key matches its certificate, and Google OAuth accepted
a signed assertion using certificate ID `100142657540713947088`. The Google
Cloud console matches that ID and the key ID to
`catecash@api-project-681484120513.iam.gserviceaccount.com`. No access token
was saved. The confirmed project ID is `api-project-681484120513`.

**API and access check, 2026-11-30:** Cloud Resource Manager was enabled in
the CATECASH Chrome profile under `am@catecash.com`; Compute Engine was
already enabled. With the operator's approval, the project IAM policy added
Compute Instance Admin (v1), Compute Network Admin, and Compute Security
Admin to the `catecash` service account. A subsequent read-only check using
the `.p12` returned `compute.projects.get`, `compute.instances.create`,
`compute.disks.create`, `compute.addresses.create`, `compute.firewalls.create`,
and the tested subnet/external-IP permissions. Compute Engine's project read
returned `200`. `iam.serviceAccounts.actAs` is not granted, so launch the VM
without an attached service account unless that permission is separately
approved and granted. Regional quotas and billing allowed the deployment above.

The first deployment used a direct Compute REST client signed by this legacy
`.p12` credential because the workstation had no `gcloud` CLI. The client
created the named resources in the order VPC → subnet → reserved IP → P2P and
SSH firewall rules → 100 GiB disk → VM, waiting for each operation. The VM used
Debian 12, a 20 GiB balanced boot disk, a separate balanced state disk, and
the operator's SSH **public** key in instance metadata. The VM had no attached
service account. A new deployment should use the generic
[Terraform guide](gcp/README.md), with user ADC or a JSON service-account key;
the `.p12` is not a reusable API-key setup for other operators.

## Provisioning and deployment

1. Confirm the intended Google Cloud project, billing account, region and
   zone, operator identity, and quotas. Inspect current seed CPU, memory,
   state-disk use, and growth; use those measurements to select the VM and
   persistent disk size. Record the project and sizing in the execution log
   before creating resources. Reserve one static external IPv4 address.
2. Create a dedicated VM with a persistent state disk and no attached VM
   service account; the seed makes no Google Cloud API calls. Use an OS image
   that supports Docker; run Zebra only in the container. Restrict SSH to
   approved operator access. Allow inbound
   TCP `34333` to this VM and necessary outbound peer traffic. Do not open
   Zebra RPC (`34332`) or attach wallet or payout secrets.
3. Build or transfer the verified x86 image from the
   [2026-11-30 checkpoint rollout](../../docs/catecash/checkpoint-promotion.md),
   matching its recorded image/archive hash. Install Docker and Compose on
   the VM, and place only the image, a GCP-specific nonsecret TOML, and the
   [rollout Compose file](../catecash-checkpoints-20261130/mainnet-seed-compose.yaml)
   on the host. Keep application runtime inside the container. Mount the
   TOML read-only at `/etc/catecash/mainnet-seed.toml`; give the persistent
   `/var/lib/catecash-mainnet-seed` directory to UID/GID `10001`.
4. Derive the GCP TOML from `mainnet-seed.toml`: select
   `CatecashMainnet`, listen on `0.0.0.0:34333`, set `external_addr` to the
   reserved GCP address. Bind authenticated RPC to loopback only. Start mining
   only to a verified controlled payout address, and verify that the miner
   waits for sync before producing blocks. Replace the
   `10.58.1.x` initial peers, which are reachable only within the Hetzner
   private network, with independently verified public mainnet peers. Do
   not reuse another seed's `external_addr` or state directory.
5. Start with `docker-compose -f /opt/catecash/seed/compose.yaml up -d`
   on this Debian 12 VM.
   Check container health and logs, outbound peer connections, sync
   progress, and free disk space. Verify `catecash-mainnet`, genesis
   `050bf7476db81684aeb38337fc931bd8bc4480fde43fb0a14fef172f85c5c323`,
   and the current checkpoint and tip against two existing nodes. Use the
   loopback RPC cookie for local status checks and keep the RPC port closed
   externally.
6. Probe TCP `34333` and the Catecash P2P handshake from a separate
   external host. Confirm the cloud and host firewalls still block RPC.
   Let the node catch up, restart its container, and confirm state and
   peer recovery. Add the GCP address to any public seed list only after
   those checks pass. Record the image hash, config checksum, project,
   instance, zone, address, chain tip, and check time.

## Recovery

Keep the VM's state on a persistent disk with a documented snapshot and
restore procedure. Before replacing an image, take a stopped-state backup
of the TOML and disk. On a failed rollout, stop the container, restore the
previous verified image and state, then recheck genesis and tip. If the VM
is lost, recreate it with the same reserved address and restored disk or
resync from genesis; never reuse state from another network.
