# Mainnet difficulty upgrade release candidate

This branch proposes height **26,500** for the Catecash mainnet DigiShield to
inherited NU7 difficulty change. It is a candidate, not an announced or
deployed activation. The genesis, Equihash parameters, subsidy, and 25-second
target spacing are unchanged.

At preparation time, five hosted mainnet RPC nodes agreed at height 23,730.
The recent 1,000-block average was about 25 seconds per block. This candidate
leaves roughly 2,770 blocks from that observation, but block arrival is
variable; the height must be reviewed again against the live tip and earliest
plausible arrival time before release. If testnet validation or distribution
is delayed, choose a later height and rebuild both architectures.

Do not promote this candidate to any live mainnet node until both testnet
nodes pass the live height-27,000 check, the [cutover runbook](zcash-difficulty-cutover.md)
gates are recorded, both architecture artifacts are verified, and the operator
announcement is published. The operator notice window is under review; a
two-hour window was requested, while three external peer IPs were visible in
the last mainnet snapshot. Peer IPs do not identify their operators or prove
they have received the release.
