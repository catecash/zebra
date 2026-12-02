# Operator prompts for a Google Cloud Catecash node

These are copyable prompts for an AI coding agent working in this repository.
Replace the bracketed values. Share only project IDs, public IPs, SSH **public**
keys, public payout addresses, and nonsecret logs. Never paste a service-account
JSON/`.p12`, OAuth token, SSH private key, RPC cookie, wallet key, or seed words
into a prompt. Keep the agent in the intended Google browser profile.

## 1. Project and credential preflight

> I want one Catecash mainnet node in Google Cloud project `[PROJECT_ID]`.
> Read `deploy/catecash-mainnet-seed/gcp/README.md` and the workspace
> `AGENTS.md`. Check that this exact project has active billing, Compute
> Engine/Cloud Resource Manager/IAM APIs enabled, sufficient quota in
> `[REGION]`, and a Terraform caller with the required Compute roles and
> Service Account User on a dedicated role-free VM service account. Verify
> whether my local credential is ADC or a service-account key without printing
> or copying its contents. Report concrete missing prerequisites.

If creating a new JSON key is unavoidable, use a separate prompt:

> Guide me through creating a **JSON service-account key for the Terraform
> provisioner** in the `[PROJECT_ID]` Google Cloud console, using the correct
> signed-in browser profile. Explain the minimum IAM roles and how to keep the
> downloaded key outside the repository. Do not create a generic API key; it
> cannot authorize Compute Engine provisioning. Do not display the private key.

## 2. Review Terraform and costs

> For a new deployment named `[INSTANCE_NAME]` in `[PROJECT_ID]`, use
> `deploy/catecash-mainnet-seed/gcp/terraform`. Fill a local ignored
> `terraform.tfvars` with my zone `[ZONE]`, a unique resource prefix, my
> operator SSH source CIDR `[PUBLIC_IP/32]`, the path to my SSH **public** key,
> and the email of my dedicated VM service account with no project roles.
> Run `terraform fmt`, `validate`, and `plan`. Show the exact resources,
> firewall exposure, expected cost categories, and plan changes. Do not
> import or change the existing `catecash-mainnet-seed-gcp1` VM.

## 3. Provision the new VM

> Apply the reviewed Terraform plan for the new Catecash node. Confirm the
> project, instance name, zone, disk sizes, reserved public IP, firewall
> rules, and the VM's role-free service account after creation. Verify SSH
> access using my local private key path without copying that key to the VM.
> Report the Terraform state location and the VM IP. Do not publish the IP
> as a Catecash seed until chain checks pass.

## 4. Build and start the node

> Build `catecash-zebra:mainnet-gcp-amd64` from the reviewed source commit
> with `FEATURES=internal-miner`, using the repository's allowlisted Docker
> build context. Record the commit, image ID and archive SHA-256. Generate a
> GCP config for the Terraform reserved IP and my controlled **public**
> Catecash mainnet payout address `[ADDRESS]`, then use `gcp/deploy_image.sh`
> to deliver the image and config. Keep Google credentials, wallet keys and
> RPC cookies off the VM and out of the image. Start only the containerized
> node. Show container status and the exact config checksum.

For a seed that must not mine, replace the mining sentence with:

> Generate the config without `--mine` or `--payout-address` and verify that
> the running config has no `[mining]` section.

## 5. Verify mainnet and payout

> Run `gcp/verify_node.py` on the VM using its loopback-only RPC cookie. Wait
> for mainnet sync. Verify chain name, the documented genesis, multiple
> peers, next-block template, and coinbase destination. Compare the tip and
> any mined block with an independent Catecash mainnet node. Probe public P2P
> TCP 34333 and confirm RPC TCP 34332 is closed externally. State clearly
> whether an accepted block and reward were actually observed.

## 6. Recovery or retirement

> Before changing or retiring `[INSTANCE_NAME]`, read the Terraform state and
> current cloud resources. Back up the persistent disk with the container
> stopped. Show the exact plan and identify any operation that would remove
> the reserved IP, VM, or state disk. Preserve the state disk unless I
> explicitly direct its deletion. After any restart, recheck chain identity,
> peers, tip and payout.

The first live VM was created through the Compute API, not Terraform. If you
intend to bring that VM under Terraform management, ask for an **import and
drift review** first; the role-free service account in this generic template
differs from the live VM's no-service-account configuration.
