# Mainnet difficulty upgrade preflight — 2026-12-01 UTC

This records preparation for a future DigiShield to inherited NU7 difficulty
cutover. No mainnet activation height has been selected, announced, or deployed.

## Observed network state

- Devnet: the independent checker passed on all three hosted nodes at height
  26,092. It verified 20 old-rule and 20 new-rule headers on each node; all
  three agreed on the activation block and tip. See the [deployment record](../../deploy/catecash-zcash-difficulty-devtest/README.md).
- Testnet: at the last read-only check, height 25,723 was below the planned
  27,000 activation. The checker verified 20 old-rule headers and no new-rule
  headers. The live testnet boundary remains unverified.
- Mainnet: the local node was at height 23,715. Its latest 20 headers matched
  DigiShield. This was a pre-activation check only; the checker was given a
  temporary future height to select the old-rule path, not an activation
  proposal.
- Five hosted mainnet RPC nodes agreed on block 23,721,
  `00234391811775ccb4a053c5e5b56abbcbf4b91697eb80dc4d8de6ddf772003c`,
  in a read-only check at 2026-12-01 08:49 UTC. Their reported tip heights
  were 23,724–23,726.
- A network snapshot at 2026-12-01 08:52 UTC found all five RPC nodes healthy,
  four configured miners active, all three managed public seeds running, and
  matching RPC tips at height 23,730. It observed three external peer IPs.
  Peer IPs do not identify miners or prove that every external operator has
  received an upgrade notice.

## Release gates still open

1. Record the live testnet boundary result on both nodes, including at least
   ten new-rule headers, matching hashes, mining, gateway, and explorer checks.
2. Complete the restart, reorg, wallet, maturity, and wrong-network checks in
   the [cutover runbook](zcash-difficulty-cutover.md).
3. Select a mainnet activation height with enough lead time for public notice
   and distribution. Mainnet currently remains on DigiShield in source.
4. Build and verify separate ARM64 and AMD64 artifacts from a reviewed source
   revision, then stage all miners, gateway nodes, and public seeds before the
   activation height.
5. Publish the release and operator announcement with artifact hashes before
   the earliest plausible activation time. The current announcement plan calls
   for at least 72 hours; any shorter window needs an explicit rollout decision
   that accounts for external operators. Verify the public announcement before
   rollout.

Do not activate a mainnet consensus change on one node ahead of the others.
