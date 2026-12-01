# Mainnet NU7 difficulty candidate rollout

These unit and Compose files select the `mainnet-nu7-25250` image.
They were installed on all eight managed mainnet containers before activation.
Height 25,250 has not yet been reached as of the rollout record below. The
[candidate record](../../docs/catecash/mainnet-difficulty-upgrade-candidate.md)
has source, image, archive, checksum, rollout, and verification evidence.

## Gate before changing a running service

1. Verify both testnet nodes passed the live height-27,000 checker with ten or
   more new-rule headers and matching tips. Record the gateway, explorer,
   restart, reorg, maturity, transaction, recovery, and wrong-network results.
2. Verify the selected mainnet height is still sufficiently far ahead for
   public notice, artifact distribution, and a rolling deployment. If not,
   increase the height in source and checker, rebuild both images, and replace
   the staged candidate. The owner requested an accelerated rollout; confirm
   the known operators can upgrade before the activation block.
3. Publish a release with exact source commit and both architecture hashes.
   Verify the announcement from an unauthenticated client and check all
   participating operators have the matching release.
4. Verify each host's staged archive checksum, image architecture, binary
   version, current chain identity, genesis, height, peers, and active image.
   Preserve its live TOML, unit or Compose file, and stopped-state backup on
   that host. Keep the backup and secrets outside the image and build context.

## Rolling order

Switch one instance at a time while the old difficulty rule is still active:
ARM miner 1, ARM miner 2, x86 miner 3, x86 miner 4, ARM wallet gateway, then
the three x86 public seed containers. Miners 3 and 4 each host a seed
container, so change their miner first and their seed later. Verify chain
identity, genesis, tip agreement, new blocks, peer connectivity, and the
wallet gateway after each step. Keep the existing state mounts and nonsecret
configuration unchanged. Stop if nodes disagree or the remaining height is
insufficient to finish before activation.

At height 25,250, independently recalculate the first ten new-rule headers on
all RPC nodes and confirm the same hashes and continuing block production.
Check the gateway and explorer still index the common chain. After activation,
do not return a single node to the old-rule image.
