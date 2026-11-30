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

- Completed implementation rounds since adopting this policy: **2** (T30/T31, T33/T34).
- Latest full native run: T29, 231 tests passed at `b23ec90`.
- Latest full terminal run: T25, all 79 then-existing scenarios passed at
  `868efdb`. Later scenarios have focused coverage, not a full-suite claim.
- This round: focused file-ranking native regressions and release terminal checks
  for ranking and final-pane closure; results are recorded in ms1-progress.
- Nerd's separate required compiler gate passed for ce8cf2af (79 passed, zero
  failures, two platform skips); this does not count as a full ME test run.
