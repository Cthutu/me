# Test cadence

Keep writing regression tests. For routine iteration, invoke a small relevant
set as needed; do not run the full suite or repeat a matrix of debug/release/
installed checks after every change. Run `just test` and `just test-terminal`
roughly every 8–10 completed implementation rounds, or sooner when a failure,
cross-cutting change or unresolved risk justifies the broader checks. Use
judgement rather than a mandatory gate on every task. Continue formatting,
appropriate type/build checks, commits, pushes and installation.

Track the count manually here when completing work. A combined implementation
round counts once, regardless of how many related tasks it closes. After a full
validation round, reset the count and record its results.

- Completed implementation rounds since adopting this policy: **4** (T30/T31, T33/T34, T35, T37–T40).
- Latest full native run: T29, 231 tests passed at `b23ec90`.
- Latest full terminal run: T25, all 79 then-existing scenarios passed at
  `868efdb`. Later scenarios have focused coverage, not a full-suite claim.
- This round: eight focused native LSP/F12 tests and six release PTY scenarios
  passed for issues, slow pending work, transport/server failures, real LSP,
  real definition/F12/history and stale diagnostics. No full ME suite or repeated
  build matrix was run. The terminal fixture deliberately holds startup and
  analysis separately beyond the old ten-second failure threshold.
- Nerd's separate compiler integration ec35c669 completed its matrix with 78
  passed gates, two platform skips and one stale expected source location.
  After updating that fixture, all six selected debug/release LSP gates passed.
  Formatting and direct ~/nerd installation passed; installed binary matches
  source release. These compiler checks do not count as a full ME run.
