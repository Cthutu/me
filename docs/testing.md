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

Work is on `windows-support`. At Matt's request compiler prerequisites were
integrated in place into Nerd's existing `fix-impl-target-signatures` branch,
preserving unrelated work, rather than changing its main branch. `ffc76657`
contains the initial integration; `28bd1b51` adds assertion lowering and formatter
fidelity fixes. The final compiler is installed directly from `~/nerd`. Both compiler branches are pushed to `hub`.

- Initial native IO/process checks: 38 tests passed, including Unicode atomic
  saves, stale overwrite rejection, quoting and child-process lifetime.
- Windows debug and release editor builds succeeded.
- Complete final native suite: **221 tests passed**, including new F12 handling
  and LSP status at 24, 40 and 80 columns, using matching compiler/modules.
- Final release ConPTY integration passed: Unicode filenames and typing,
  CRLF-preserving saves, unsaved continuation, discovery, formatting, real LSP
  readiness/status and an F12 jump verified by editing the target declaration.
- Earlier isolated validation reported 235 native tests and a 71-group compiler
  gate. Those used a different compiler checkout/module set; they are historical
  results, not counts for the final in-place integration.
- Final Nerd `just test` passed: **386 fixture groups, zero failures, 15 platform
  skips**, plus all supplementary checks; C generation passed **87 files / 320
  programs** at two optimisation levels. `just format` made no additional
  changes; `just install` succeeded.
- Linux runtime regressions have not been run on this Windows machine.

The ConPTY harness waits for file contents rather than assuming saves finish
within a fixed delay. Compiler and editor suites need separate module-output
locations when running concurrently on Windows. Nerd follows its own full
regression, formatting and direct-install workflow before the final Me install.
