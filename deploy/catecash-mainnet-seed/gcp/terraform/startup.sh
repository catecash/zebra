#!/bin/bash
# Guest startup script: persistent disk and container runtime only.
set -euo pipefail

device=/dev/disk/by-id/google-catecash-seed-state
state_dir=/var/lib/catecash-mainnet-seed

for _ in $(seq 1 30); do
  [ -e "$device" ] && break
  sleep 2
done
[ -e "$device" ] || { echo "state disk missing: $device" >&2; exit 1; }

if ! blkid "$device" >/dev/null 2>&1; then
  mkfs.ext4 -F -L catecash-state "$device"
fi
uuid=$(blkid -s UUID -o value "$device")
install -d -m 0755 "$state_dir" /etc/catecash /opt/catecash/seed
if ! grep -q "^UUID=$uuid " /etc/fstab; then
  printf 'UUID=%s %s ext4 defaults,nofail 0 2\n' "$uuid" "$state_dir" >> /etc/fstab
fi
mountpoint -q "$state_dir" || mount "$state_dir"
chown 10001:10001 "$state_dir"
chmod 0750 "$state_dir"

export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq docker.io docker-compose
systemctl enable --now docker
