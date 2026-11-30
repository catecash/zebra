# Catecash difficulty cutover: DigiShield to inherited NU7

This is a consensus change. Preserve the existing DigiShield rule for every
historical block. From height 26,000 on devnet and 27,000 on testnet, use
Zebra's inherited NU7 threshold calculation (102-block averaging window,
25-second target spacing). Mainnet remains on DigiShield until a separate,
reviewed activation height is set after the live devnet and testnet cutovers.

The selected heights were ahead of the observed 2026-11-30 tips: devnet
24,589 (three nodes agreeing) and testnet 23,974. Recheck those tips and the
time remaining before distributing an image. Do not deploy a node that could
cross its activation height before every node and miner on that network is
ready to follow the same rule.

## Promotion gates

1. Build an architecture-matched container from a reviewed source revision and
   record its image digest. Use only the allowlisted Docker build context. Keep
   RPC cookies, wallet keys, state, and live TOML outside the image.
2. On a stopped-state copy, replay the existing chain across the last
   checkpoint and verify the same tip hash. Mine across the activation height
   with two nodes, compare each expected `nBits` and block hash, and verify the
   old binary rejects the new-rule block. Include a restart and a small reorg
   across the boundary.
3. Promote to devnet verifier, peer, then miner, one node at a time. Preserve
   each host's config and state as mounted data. Verify chain identity, genesis,
   peers, tip agreement, block-template target, and an accepted and propagated
   post-activation block. Keep the previous image and stopped-state backup.
4. Run the same full boundary test on testnet, then promote its two nodes one
   at a time. Verify the Zaino gateway and explorer agree with both nodes,
   plus mining, 240-block maturity, transaction submission, wallet recovery,
   restart, reorg, and wrong-network rejection.
5. Only after devnet and testnet evidence is recorded, select a future mainnet
   activation height, build separate ARM and x86 images, and stage all miners,
   gateway nodes, and public seeds ahead of that height. Verify their image
   digests, peers, genesis, and common tip. Cut over one at a time while the old
   rule is still active. At the activation block, verify every node accepts the
   same block and the wallet gateway continues indexing.

The read-only independent checker at
[`scripts/catecash-difficulty-cutover-check.py`](../../scripts/catecash-difficulty-cutover-check.py)
recalculates recent header targets from RPC data. It exits with status 2 until
at least ten post-activation headers pass. Run it against each node and compare
their `bestblockhash` values. Before activation, use
`--minimum-post-blocks 0` only to check the old-rule headers; that is not a
cutover pass.

If any node diverges or the full test fails, stop promotion. Before the
activation height, restore the previous image and state backup. After
activation, reverting consensus requires another coordinated upgrade; do not
roll back a single node to the old binary.
