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

## Windows port validation — 30 November 2026

Work remains on `windows-support`; compiler integration and installation are
pending coordination with the agent owning `~/nerd`. The isolated compiler fixes
loop parsing, re-exported defaults/methods, scoped imports, guarded error injection,
type-size lowering and platform-block formatting. Further Windows runtime fixes
preserve UTF-8 arguments and Unicode console input without duplicate key releases.

- Windows native IO/process checks: 38 tests passed, including Unicode atomic
  saves, stale overwrite rejection, quoting and child-process lifetime.
- Debug and release editor builds succeeded.
- ConPTY integration passed for both binaries: Unicode filenames and typing
  (including emoji), CRLF-preserving saves, unsaved continuation after restart,
  discovery, formatting through the installed Nerd, and real LSP readiness.
- A pre-existing pane test still expected the last pane to retain its displayed
  buffer; updated to match the empty-buffer behaviour introduced by `973a92c`.
- Complete native Me suite: **235 tests passed**, using an isolated copy of
  matching compiler/modules. An earlier concurrent run collided with Nerd's
  generated standard-library test executable; only the isolated run is counted.
- Nerd's complete debug/release gate passed: **71 groups passed, zero failures,
  eight platform skips**, report `_test-results/20261130T122255Z-75aa77df`.
  Final formatting made no changes. Compiler branch `fix/for-body-declaration`
  is committed through `e8ddedcf`; integration, pushes and installation remain
  pending checkout coordination and destination approval.
- Linux runtime regressions have not been run on this Windows machine.

The ConPTY harness waits for file contents rather than assuming saves finish
within a fixed delay. Compiler and editor suites need separate module-output
locations when running concurrently on Windows.
