# Deploy one Catecash mainnet node on Google Compute Engine

This directory is the repeatable deployment for a new x86 Catecash node. Terraform
creates a private VPC, a reserved public IPv4 address, narrowly scoped firewall
rules, a VM, and a separate persistent state disk. A Debian startup script mounts
the disk and installs Docker. The operator builds and transfers a reviewed Zebra
image, then installs a generated node config and starts the container. Mining is
optional and requires a **public address you control**; no spending key is used.

The first deployment, `catecash-mainnet-seed-gcp1` in project
`api-project-681484120513`, was provisioned directly with the Compute API before
this Terraform configuration existed. Its exact events, hashes, checks, and
action-server correction are in the [deployment record](../google-compute-node-plan.md).
**Do not run `terraform apply` against that existing VM as though Terraform had
created it.** Importing it needs a separate reviewed plan: the live VM has no
attached service account, while this template attaches an isolated, role-free VM
identity. Its metadata and tags also differ. The template has not been applied
to the live project.

## 1. Prepare the Google Cloud project

1. Create or select a project and note its **project ID**, not only its display
   name. In the selected project's **Billing** page, confirm that it is linked
   to an active billing account. A paid billing account shown elsewhere does not
   prove that this project is linked. [Google's billing check](https://docs.cloud.google.com/billing/docs/how-to/verify-billing-enabled).
2. In **APIs & Services → Library**, enable **Compute Engine API**
   (`compute.googleapis.com`), **Cloud Resource Manager API**
   (`cloudresourcemanager.googleapis.com`), and **IAM API**
   (`iam.googleapis.com`). The account doing this needs
   `serviceusage.services.enable`, such as Service Usage Admin. The same can be
   done in Cloud Shell:

   ```sh
   gcloud services enable compute.googleapis.com \
     cloudresourcemanager.googleapis.com iam.googleapis.com \
     --project=YOUR_PROJECT_ID
   ```

   [Google's API enablement instructions](https://docs.cloud.google.com/service-usage/docs/enable-disable).
3. Check the region's E2 CPU, instance, disk, and external IPv4 quotas. Estimate
   the VM, persistent disk, public IPv4, and network egress charges; create a
   project billing budget if appropriate. This configuration uses
   `e2-standard-2`, 20 GiB boot storage, and 100 GiB state storage by default.
4. Create a dedicated VM service account such as
   `catecash-node@YOUR_PROJECT_ID.iam.gserviceaccount.com`. Give **this VM
   account no project IAM roles**. The Catecash process needs no Google APIs.
   The Terraform caller must have **Service Account User**
   (`roles/iam.serviceAccountUser`) on that VM account to attach it. A project
   administrator can create it in **IAM & Admin → Service Accounts → Create
   service account**, choose **Done** without project roles, then grant the
   Terraform caller Service Account User on that account.
   [Google's service-account creation instructions](https://docs.cloud.google.com/iam/docs/service-accounts-create).

The Terraform caller also needs Compute Instance Admin (v1)
(`roles/compute.instanceAdmin.v1`), Compute Network Admin
(`roles/compute.networkAdmin`), and Compute Security Admin
(`roles/compute.securityAdmin`) on the target project. Grant these to a
dedicated provisioner identity or an operator account. Do not grant them to
the VM's own role-free service account.

A project IAM administrator can do the role setup in Cloud Shell. Set
`TF_PRINCIPAL` to `user:you@example.com` for user ADC or
`serviceAccount:catecash-terraform@YOUR_PROJECT_ID.iam.gserviceaccount.com`
for a dedicated provisioner. Replace every placeholder before running:

```sh
PROJECT_ID=YOUR_PROJECT_ID
TF_PRINCIPAL='user:you@example.com'
gcloud iam service-accounts create catecash-node --project="$PROJECT_ID" \
  --display-name='Catecash node, no project roles'
VM_SA="catecash-node@${PROJECT_ID}.iam.gserviceaccount.com"
for role in roles/compute.instanceAdmin.v1 roles/compute.networkAdmin roles/compute.securityAdmin; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="$TF_PRINCIPAL" --role="$role"
done
gcloud iam service-accounts add-iam-policy-binding "$VM_SA" \
  --project="$PROJECT_ID" --member="$TF_PRINCIPAL" \
  --role=roles/iam.serviceAccountUser
```

Use an existing VM account if one was already created; do not run the create
line twice. The project administrator needs the IAM permissions to grant these
bindings. Confirm the VM account has no project roles afterward.

## 2. Authenticate Terraform

An ordinary **API key string cannot provision Compute Engine instances**. API
keys identify a project but do not supply the IAM principal needed to authorize
this Terraform work. The `.p12` file used for the first deployment was a legacy
**service-account private key**, not an API key. New deployments should use
Application Default Credentials (ADC) or, when necessary, a JSON service-account
key. [Google's Terraform authentication guide](https://docs.cloud.google.com/docs/terraform/authentication),
[API-key guidance](https://docs.cloud.google.com/docs/authentication/api-keys).

**Preferred local path: user ADC.** Install the Google Cloud CLI, sign in to the
account with the roles above, and run:

```sh
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud auth application-default login
```

Cloud Shell already uses the signed-in account. Service-account impersonation
is another keyless option if the operator has Service Account Token Creator on
the provisioner account; see the authentication guide above.

**If a service-account key is required:** a project administrator creates a
separate `catecash-terraform` provisioner service account, grants it the three
Compute roles and Service Account User on the role-free VM account, then goes to
**IAM & Admin → Service Accounts → catecash-terraform → Keys → Add key → Create
new key → JSON**. Store the downloaded JSON outside this repository with mode
`0600`, for example at `~/.config/catecash/terraform-sa.json`. Then set only
the file *path* for ADC:

```sh
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/.config/catecash/terraform-sa.json"
```

The equivalent Cloud CLI key-creation command, run by an authorized key
administrator, is:

```sh
mkdir -p "$HOME/.config/catecash"
chmod 700 "$HOME/.config/catecash"
gcloud iam service-accounts keys create \
  "$HOME/.config/catecash/terraform-sa.json" \
  --iam-account="catecash-terraform@YOUR_PROJECT_ID.iam.gserviceaccount.com"
chmod 600 "$HOME/.config/catecash/terraform-sa.json"
```

Do not paste the JSON or `.p12` contents into a prompt, commit, Terraform
variable, build context, VM metadata, container, or image. Google may prohibit
key creation through organization policy; use ADC or impersonation in that
case. Delete unused keys after rotation. [Google's JSON-key creation steps](https://docs.cloud.google.com/iam/docs/keys-create-delete).

## 3. Create a plan, then provision

From `deploy/catecash-mainnet-seed/gcp/terraform`:

```sh
cp terraform.tfvars.example terraform.tfvars
# Edit project_id, a unique resource_prefix and instance_name, real operator
# SSH /32 CIDR, public key path, and role-free VM service-account email.
terraform init
terraform fmt -check
terraform validate
terraform plan -out=catecash.tfplan
# Review the plan's project, region, VM, disks, public IP and firewall rules.
terraform apply catecash.tfplan
terraform output -raw external_ip
```

`terraform.tfvars`, state, plans, and `.terraform/` are ignored. Protect any
local state file as an operator artifact; it includes infrastructure metadata
and the SSH **public** key. The tracked `.terraform.lock.hcl` pins the provider
checksums. Use one state per deployment. The state disk has
`prevent_destroy = true`; take an explicit backup and review that protection
before any teardown. Terraform does not contain credentials or payout keys.

The VM service account in this template has no IAM roles. Google supplies a
default Compute service account when a Terraform VM omits its service-account
block, so this template attaches an explicit role-free account instead.
[HashiCorp's provider issue](https://github.com/hashicorp/terraform-provider-google/issues/11417)
tracks the missing no-service-account option.
The startup script runs as host setup only: it formats the new blank state
disk once, mounts it by UUID, and installs Docker/Compose. Zebra runs only in
the container.

## 4. Build and deliver the container image

Use a reviewed Catecash source revision and its `Cargo.lock`. Record the Git
commit, image ID, archive SHA-256, and checkpoint list. The repository's
allowlisted `.dockerignore` keeps keys, wallets, `.env`, and unrelated files
out of the build context; inspect the context and tracked files before building.
On a Linux x86 builder, from the `source/catecash-zebra` repository root:

```sh
git rev-parse HEAD
docker buildx build --platform linux/amd64 --progress=plain --load \
  --target runtime --build-arg FEATURES=internal-miner \
  -f docker/Dockerfile -t catecash-zebra:mainnet-gcp-amd64 .
docker image inspect -f '{{.Id}}' catecash-zebra:mainnet-gcp-amd64
docker save catecash-zebra:mainnet-gcp-amd64 | gzip -1 > /tmp/catecash-image.tar.gz
shasum -a 256 /tmp/catecash-image.tar.gz
```

Cross-building on an ARM laptop can be much slower; use a trusted x86 builder
when possible. The image tag is local to this deployment. If using an already
verified image archive, ensure it loads as `catecash-zebra:mainnet-gcp-amd64`
or change the image reference in `gcp/compose.yaml` and its check in
`gcp/deploy_image.sh` together.

Generate the nonsecret node config using the reserved IP from Terraform. By
default it connects to the three documented public Catecash mainnet seeds;
repeat `--peer IPv4:34333` to supply a reviewed alternative set. The address
validator checks the Catecash mainnet prefix and checksum. It cannot prove
that you own the address, so confirm wallet control separately.

```sh
python3 ../render_config.py \
  --external-ip "$(terraform output -raw external_ip)" \
  --mine --payout-address 'YOUR_CONTROLLED_CATECASH_MAINNET_ADDRESS' \
  --output /tmp/catecash-node.toml
```

Omit both `--mine` and `--payout-address` for a non-mining seed. The generated
RPC listener is authenticated and bound to `127.0.0.1:34332`; only TCP
`34333` is publicly allowed. Do not copy an existing node's state directory.

First establish and verify the VM's SSH host key using your normal operator
process. The SSH private key stays on your machine. Then run, from
`deploy/catecash-mainnet-seed/gcp/terraform`:

```sh
bash ../deploy_image.sh "$(terraform output -raw external_ip)" \
  "$(terraform output -raw ssh_username)" \
  /absolute/path/to/id_ed25519 \
  /tmp/catecash-image.tar.gz /tmp/catecash-node.toml
```

The script waits for Docker's startup, verifies the archive SHA-256 on the
VM, loads the image, installs the config and Compose file, starts the node,
and removes its temporary transfer files. No Google credential or wallet
private key is placed on the VM.

## 5. Verify and operate

The node may take minutes to synchronize. The internal miner waits for a
fresh valid block template; a running container alone is not proof of mining.
From the same directory, using your actual key and VM output:

```sh
ssh -i /absolute/path/to/id_ed25519 \
  "$(terraform output -raw ssh_username)@$(terraform output -raw external_ip)" \
  'sudo python3 -' < ../verify_node.py
```

That check requires the exact `catecash-mainnet` identity and genesis
`050bf7476db81684aeb38337fc931bd8bc4480fde43fb0a14fef172f85c5c323`.
For a miner, it also checks that a next-block template pays the configured
public address. While still syncing, it can fail with a `not synced` response;
retry after peer and height progress. Compare a height/hash with an independent
Catecash mainnet node, inspect container logs for accepted blocks, and confirm
any reward on the independent node before claiming a payout. Probe public
TCP `34333` from a separate network and confirm `34332` remains closed.

Host operations:

```sh
sudo docker-compose -f /opt/catecash/seed/compose.yaml ps
sudo docker logs --tail 100 catecash-mainnet-seed
findmnt /var/lib/catecash-mainnet-seed
df -h /var/lib/catecash-mainnet-seed
```

Back up the state disk with a consistent stopped-state snapshot before image
changes. Keep the reserved IP and state disk when rebuilding the boot VM.
Record the new image hash and recheck genesis, tip, peers, and payout after a
restart. If a separate response service blocks the new VM as happened during
the first deployment, review its audit log, cancel only the matching lease,
and protect the VM IP before reconnecting. The response service is not needed
for an independent Google Cloud deployment.

See [suggested operator prompts](PROMPTS.md) for a staged AI-assisted run.
