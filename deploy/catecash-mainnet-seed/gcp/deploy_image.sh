#!/usr/bin/env bash
# Transfer an already-reviewed image archive and nonsecret config to a provisioned VM.
set -euo pipefail

if [ "$#" -ne 5 ]; then
  echo "usage: $0 VM_IP SSH_USER SSH_PRIVATE_KEY IMAGE_ARCHIVE NODE_TOML" >&2
  exit 2
fi
vm_ip=$1
ssh_user=$2
ssh_key=$3
archive=$4
config=$5
script_dir=$(cd "$(dirname "$0")" && pwd)
compose="$script_dir/compose.yaml"

[[ "$vm_ip" =~ ^[0-9.]+$ ]] || { echo "VM_IP must be IPv4" >&2; exit 2; }
[[ "$ssh_user" =~ ^[a-z_][a-z0-9_-]*$ ]] || { echo "invalid SSH_USER" >&2; exit 2; }
[ -f "$ssh_key" ] && [ -f "$archive" ] && [ -f "$config" ] && [ -f "$compose" ]
archive_sha=$(shasum -a 256 "$archive" | awk '{print $1}')
remote="${ssh_user}@${vm_ip}"
ssh_args=(-i "$ssh_key" -o BatchMode=yes -o StrictHostKeyChecking=yes)

# The private key stays on the operator machine. Only the image, config, and
# Compose file are copied. The archive is removed after a verified load.
scp "${ssh_args[@]}" "$archive" "$remote:/tmp/catecash-image.tar.gz"
scp "${ssh_args[@]}" "$config" "$remote:/tmp/catecash-node.toml"
scp "${ssh_args[@]}" "$compose" "$remote:/tmp/catecash-compose.yaml"
ssh "${ssh_args[@]}" "$remote" "sudo bash -s -- '$archive_sha'" <<'REMOTE'
set -euo pipefail
expected=$1
for _ in $(seq 1 60); do
  systemctl is-active --quiet docker && break
  sleep 5
done
systemctl is-active --quiet docker
echo "$expected  /tmp/catecash-image.tar.gz" | sha256sum -c -
gzip -t /tmp/catecash-image.tar.gz
sudo install -m 0644 /tmp/catecash-node.toml /etc/catecash/mainnet-seed.toml
sudo install -m 0644 /tmp/catecash-compose.yaml /opt/catecash/seed/compose.yaml
gzip -dc /tmp/catecash-image.tar.gz | sudo docker load
sudo docker image inspect catecash-zebra:mainnet-gcp-amd64 >/dev/null
sudo docker-compose -f /opt/catecash/seed/compose.yaml up -d
sudo rm -f /tmp/catecash-image.tar.gz /tmp/catecash-node.toml /tmp/catecash-compose.yaml
sudo docker ps --filter name=catecash-mainnet-seed --format '{{.Names}} {{.Status}}'
REMOTE
