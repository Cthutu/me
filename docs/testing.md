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

- Completed implementation rounds since adopting this policy: **3** (T30/T31, T33/T34, T35).
- Latest full native run: T29, 231 tests passed at `b23ec90`.
- Latest full terminal run: T25, all 79 then-existing scenarios passed at
  `868efdb`. Later scenarios have focused coverage, not a full-suite claim.
- This round: four focused native C-highlighting tests and one release terminal
  scenario passed, covering tokenisation, continuation groups, incremental edits/
  history, mode lifecycle, presentation, panes, save-as and brace matching.
  The metadata test was rerun after adding explicit split-token edit coverage.
  No full suite or duplicate build matrix was run.
- Nerd's separate required compiler gate passed for ce8cf2af (79 passed, zero
  failures, two platform skips); this does not count as a full ME test run.

## Windows port checkpoint — 30 November 2026

Work in progress on `windows-support`, committed at Matt's request before the
final validation gate. The isolated Nerd compiler has fixes for loop-body parsing,
re-exported defaults/methods, scoped imports, guarded error injection and type-size
member lowering. Focused compiler regressions pass; its full gate is pending.

The Windows native IO/quoting test probe passed 37 imported tests, including
Unicode and byte-preserving atomic saves and stale overwrite rejection. A child
process lifecycle regression and the Python ConPTY harness have since been added;
they are not yet validated. Python syntax checking passed for the harness.

Me type checking passed earlier. The latest executable build reaches LLVM but
fails on optional `nil` default arguments (`null must be a pointer type`). A
minimal compiler regression/fix is the next action. No successful Me executable,
ConPTY run, release build or installation is claimed at this checkpoint. Linux
runtime regressions have not been run on this Windows machine.
