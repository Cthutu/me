# Test cadence

## T117 — Normal shell Ctrl+C — 30 December 2026 (Linux)

Formatting, Python syntax checks, `just check`, debug and release builds pass.
The focussed `Normal terminal Ctrl` native test passes for both ETX and EOT.
It uses a non-blocking pipe to verify one byte for an enhanced press with paired
text, ignored release and a separate legacy event. Both controls preserve
Normal caret/selection, respect prompts/pickers/panels/pending yanks, and retain
Insert forwarding and closed-shell rejection.

Both `normal_shell_interrupt` and `normal_shell_eof` PTY scenarios pass. Legacy
Ctrl+C and enhanced CSI-u Ctrl+C interrupt an actual `sleep 30` from Normal;
bash reports status 130 within eight seconds, remains usable, and subsequently
exits through Normal Ctrl+D. The view stays Normal until the test deliberately
enters Insert to inspect the command's status. Ordinary text Ctrl+C leaves the
file unchanged. Existing Ctrl+D prompt ownership, foreground-read/EOF handling
and text-buffer duplication are also rechecked.

This small extension shares T115's existing ownership/transport path. T116/T115's
436-test native and four-scenario PTY baseline remains recorded below; broad
suites were not repeated. Today's Nerd daily gate remains T112's result, with
no Nerd changes. Windows execution was not tested. PanelCraft's local server
still refuses connections, so its existing task panel refresh remains pending.

## T116/T115 — Whole-line yanks and Normal shell EOF — 30 December 2026 (Linux)

Formatting, Python syntax checks, `just check`, debug and release builds pass.
`just test` passes **436 native tests**, including the new EOF pipe regression
and saved macro codec checks. Native coverage was broadened for the new parsing
state and persisted action; the two focussed yy tests also passed independently.
The two focussed yy native tests pass. Coverage includes counted parsing,
selected y, Insert literals, modifier/release events, invalid continuations and
Escape cancellation; editor checks preserve CRLF, clamp counts at an
unterminated final line, retain typed clipboard metadata and leave history
unchanged. Saved macro codec coverage now includes the new counted-yank action.

Four focussed PTY scenarios pass: `whole_line_yank`, `normal_shell_eof`,
`system_clipboard_yank` and the existing `terminal_panes`. Whole-line checks
verify yy, 2yy, a count beyond EOF, vy, system export, linewise paste and undo.
Shell checks send legacy and enhanced Ctrl+D to a waiting read, retain Normal,
respect an open prompt, then exit bash; text-buffer Ctrl+D still duplicates.
The native EOF regression uses a non-blocking pipe to count emitted bytes and
checks paired-character/release suppression, caret/selection preservation,
modal/pending-command ownership and unchanged Insert forwarding.

The long clipboard PTY assertions now wait for the completed yank/save rather
than assuming a short fixed drain has finished under concurrent build load.
Pending y without a selection is explicitly cancelled before Undo, reflecting
the newly agreed yy prefix. The full terminal suite is not repeated at this
cadence. Today's Nerd daily gate remains T112's recorded result; Nerd is unchanged.
PanelCraft's local server still refuses connections; its refresh remains pending.

## T114 — Linux clipboard export — 30 December 2026 (Linux)

Formatting, Python syntax checks, `just check`, debug and release builds pass.
All three native tests selected by `clipboard` pass: byte/padding vectors,
character/CRLF cuts with EOF preservation, and selection lifecycle/clipboard
precision. The encoder was also checked separately before editor integration.

The `system_clipboard_yank` PTY scenario passes. It decodes the actual OSC 52
commands with Python's independent strict Base64 decoder and compares exact
bytes for Unicode/emoji, CRLF, embedded ESC/BEL and a multi-chunk selection.
Input lengths 3071, 3072 and 3073 verify exact chunk and padding boundaries.
Linewise and characterwise cuts/pastes preserve internal metadata, undo/save
restore bytes, paste does not export again, and empty/no-selection operations
do not clear the exported clipboard. No desktop clipboard is touched by these
PTYs: they verify ME's protocol output, not a real WezTerm permission/session.
Windows native clipboard paths are unchanged and were not executed here.

T113's broad native baseline is 432 passing tests; T111's broad terminal baseline
is 118 passing scenarios with one optional-tooling skip. This is the first small
round after T113, so verification stays focussed. Today's Nerd daily gate is
already recorded under T112 and was not repeated. PanelCraft was offline during
T113; its refresh remains pending until its local server is available.

## T113 — sjasmplus Z80/Z80N — 30 December 2026 (Linux)

Formatting, Python syntax checks, `just check`, debug and release builds pass.
`just test` passes **432 native tests**. Native coverage adds mode recognition and continuation-code checks, lexical
vocabulary/number/string/comment/Lua checks, incremental comment-state
convergence with suffix allocation reuse, mode switching, Tab columns, label
newline indentation and undo/redo.

The `z80_mode` PTY scenario passes: all four automatic suffixes and uppercase
`.INC`, CRLF-preserving saves without a formatter, columns 17/25, newline
indentation, manual text/Z80 selection, continuation restoration and `:m auto`,
plus F5/F7 through a temporary Justfile. A separate isolated session opens the
actual Odin `src/main.s` in Z80 mode and verifies unchanged bytes; no project
build or run is invoked. No Windows runtime check was performed.

The first full native run stopped at an existing project-root assertion because
the test environment supplies an ancestor `/tmp/.git` marker. The native fixture
now respects a legitimate ancestor root, matching T112's PTY fixture adjustment;
production discovery behaviour is unchanged. PanelCraft's local server refuses
connections, so its existing task panel could not be refreshed.

Today's Nerd daily gate is recorded under T112 and was not repeated. This is
the second implementation round since T111's broad terminal baseline; terminal
checks stay focussed, while native checks are broadened for the new mode/cache
integration.

## T112 — Project picker with lock-state reports — 30 December 2026 (Linux)

An isolated session of the installed editor in the actual
`/home/matt/next/projs/odin` folder correctly discovers over 120 files, including
52 under src; Git-root detection and ignore handling are working. CSI-u Space
reports with modifiers 65 (Caps Lock), 129 (Num Lock), or both reproduce the
failure: the second key cancels the leader and suppresses its paired character.
Matt confirmed Num Lock is the trigger. Command matching now ignores only
lock-state bits, preserving the original event for diagnostics and terminals.

Formatting, `just check`, Python syntax checks and the debug build pass. All
five native tests selected by `leader` pass, including the new key/character
and label-only press cases, ignored repeats/releases, Ctrl+Space, Shift
selection, Alt message scrolling and original diagnostic modifier values.
Four focussed PTY scenarios pass: `project_picker_lock_modifiers` (eight
lock/associated-text combinations, discovery/filter/open), `project_folder`,
`leader_overlay` and `file_picker` (including ignore toggling). The project-root
fallback assertion now respects any ancestor Git marker supplied by the test
environment. A separate isolated session in the actual Odin folder uses both
lock bits to open src/main.s, closes the picker and verifies the file's bytes
are unchanged. The live editor and its continuation are not operated on.

This is the first implementation round since T111's broad ME baseline of 424
native tests and 118 terminal scenarios. Full ME suites were not repeated.

### Daily Nerd gate — 30 December 2026

Before ME implementation, the required daily full gate ran once against
committed Nerd **8539e59a**, from main, in a detached temporary validation
worktree. The active ~/nerd checkout's uncommitted compiler work was excluded
and left untouched. Result: **83 passed, 4 failed, 2 skipped**. The failures are
`errors-debug`, `errors-release`, `llvm-debug` and `llvm-release`: existing
expected diagnostic JSON/source-line and arrays.ll IR snapshots differ from
the committed compiler's output. Runtime, standard-library, LSP and C-generation
gates pass; these mismatches do not indicate a compiler cause for the ME issue.

Evidence is retained in `/tmp/me-nerd-daily-20261230/summary.json`, its gate logs,
and `retained-artifacts.tar.gz` (168 generated failure artefacts). The temporary
worktree was verified clean and idle after archiving those files, its commit
remains retained, and it was removed. No Nerd source, branch or installation
changes were made. Do not repeat today's full gate for later tasks.

## T111 — Preserve enclosing delimiter ownership — 26 December 2026 (Linux)

Formatting, Python syntax checks, `just check` and the debug build pass.
`just test` passes **424 tests**. The new editor regression exercises all three
pair kinds at one to three nesting levels, body edits, movement away/back,
inner closer insertion, eventual original-closer reuse, undo/retyping and redo.
It also checks fresh Enter supplies a distinct inner partner while retaining
the original outer closer, and typing that generated inner closer reuses it.
The motion regression checks containing pairs, completed neighbours, lexical
exclusion spans, Unicode byte positions and a 16,384-byte generated line. The
backward search scans source bytes and jumps whole ordered string/comment spans.

The focussed `nested_delimiters` PTY scenario passes nine cases: minimal and
body-text nested typing for each pair kind, then Enter inside a multi-line
outer pair for each kind. It verifies saved bytes and subsequent reuse of the
original outer closer. Native checks are broadened because ownership positions
follow the shared edit-notification path and undo/redo.

The broad Linux terminal run passes **118 scenarios, with one skip** for absent
optional JSON/YAML/C# tools. It includes the actual Vulkan transport acceptance,
completion Escape, mouse-after-Run and all existing navigation, formatting,
selection, macro, recovery, file and pane checks. This refreshes the broad
terminal baseline at the agreed cadence. That run used the initial ownership
debug build. The final source-byte lookup optimisation was then validated by
all 424 native tests and `nested_delimiters` plus `intelligent_indentation` on
a separate final debug build, without replacing the broad run's executable.
The final debug build is promoted to `_bin/me` after both runs finish.
No Nerd source/install changes or compiler full-suite run were needed. Windows
execution is not claimed by this Linux validation.

## T110 — Escape after empty completion — 26 December 2026 (Linux)

Formatting, Python syntax checks, `just check` and the debug build pass. The
broad `just test` run passes **422 tests**. It refreshes the native baseline
sooner than the usual cadence because bare-character Escape now reaches the
ordinary keyboard command. Paired key/character suppression and replacement
cancellation remain covered. An initial focussed regression caught the missing
bare-character mapping after the UI state cleared; this was fixed in ME.

New editor tests cover empty arrays, null, empty CompletionList and lists
filtered to zero supported candidates. Each verifies full UI/provider reset
and immediate Normal mode for key-plus-character and character-only Escape.
Pending checks cover unsent, sent and received-before-UI-poll requests,
ignored key releases, late replies after cancellation, old replies while a
newer request is pending, and first/second Escape with a visible list. They
verify source text remains unchanged.

Both final-debug-build PTY scenarios pass: `completion_escape` with a controlled
server and real installed-Nerd `language_assistance`. The controlled check
verifies empty results, visible first-Escape dismissal, pending cancellation,
and a gated late reply that cannot reopen the popup. The real check verifies
completion, styled hover and signature help. These socket/process checks run
outside the restricted network sandbox. No Nerd changes or compiler full-suite
run were needed; Matt's installed 06b459c8 fixes the exposing server issue.
The full terminal suite was not repeated for T110.

## T109 — Fresh opening delimiters only — 26 December 2026 (Linux)

`just check`, formatting and the debug build pass. All three native tests selected
by `newlines` pass, alongside eight selected by `indent`. They exercise typed
opening braces, brackets and parentheses, CRLF/tab preservation, lexical
exclusions, matching-closer reuse, one-operation generated newline undo/redo, and loaded unmatched openers.
The new regression also verifies movement away/back, Escape/re-entering Insert,
undo/redo, inserted whitespace/backspace and paste/backspace cannot rearm an
old opener. The fixture explicitly re-enters Insert after undo/redo, which
returns ME to Normal. Native runs are sequential because concurrent source-test
runs share generated filenames; an initial concurrent attempt collided during
linking. No compiler change is indicated.

The `intelligent_indentation` PTY scenario passes with the fake Nerd provider,
including fresh `{`/`[`/`(` completion, reusing typed matching closers, revisiting
a populated brace scope and opening a file containing an unmatched opener.
It checks saved bytes, retained indentation, undo/redo, Markdown/plain text and
multi-line-call behaviour. The fake provider leaves fixture text unformatted.

This is the first implementation round since T108's 418-test broad native
baseline. Full ME native/terminal suites and today's Nerd daily gate were not
repeated for this focussed correction.

## T108 — Large LSP documents — 26 December 2026 (Linux)

`just check`, formatting, Python syntax checks and the debug build pass.
`nerd test main.n --filter nerd_lsp` passes all 20 transport tests, and the
focussed JSON run passes three tests. New regressions cover multi-megabyte
encoded didOpen/didChange bodies and escaping, a small EOF barrier, unchanged
versions under queue backpressure, separate message/queue errors, output
compaction, document exclusion/shrink recovery, the 32-document boundary,
large incoming replies, incremental oversized-frame discard followed by a
valid reply, JSON node exhaustion and diagnostic-count truncation.

The broad `just test` run passes **418 tests**. This is the seventh implementation
round since T99 and refreshes the broad native baseline because transport and
JSON affect every provider. The full terminal suite was not repeated. Focussed
PTY checks pass: `nerd_diagnostics`, `lsp_slow_pending`, `nerd_lsp_failures`,
`nerd_definition_transport`, `language_assistance` and `large_lsp_documents`.
These process/socket checks run outside the restricted network sandbox.
Fixtures now send malformed framing after didOpen, distinguish EOF probes from
user definition requests, and wait for initialisation before typing assistance
triggers. The acceptance helper checks destination cursor lines rather than
merely noticing nearby visible declarations, selects buffers explicitly and
respects individually undoable typed characters.

The real-provider acceptance run uses installed Nerd a8c0f5a0, actual
`/home/matt/life/weeks/01/main.n` and installed `std/vulkan/api.n` (3,096,572
bytes). It verifies VkInstance → API alias → opaque VkInstance_T, restarts with
both files open, and verifies hover, completion, definition after a full-content
unsaved edit, and hover after undo. An unsaved unknown type in the large buffer
produces a real diagnostic; undo clears it to E:0 W:0. Neither source file changes
on disk. The helper defaults to a temporary Vulkan main and accepts
`ME_LARGE_LSP_MAIN` for this exact project; it skips only if Nerd/bindings are
unavailable. Its run with that variable passes all acceptance steps.

No Nerd source or installation changes were made. Today's Nerd full compiler
suite was not repeated, as explicitly requested. Windows transport bounds use
the existing non-blocking Child read/write facilities; Windows execution is
not claimed by this Linux validation.

## T107 — Mouse input after Run output — 26 December 2026 (Linux)

The new `mouse_after_run` PTY check reproduces the reported failure on the
previous debug build: F5 followed by Escape hides Output, but wheel input leaves
the first line at the top. Its hidden `output_visible` flag still blocks both
clicks and wheel input.

After the fix, `just check`, formatting and the debug build pass. The focussed
native `Run output` regression passes for key and character Escape, verifying
both flags clear and clicks/wheel input reach the underlying view. Both PTY
checks selected by `mouse_` pass: `mouse_short_file` and `mouse_after_run`.
The latter runs the real Justfile recipe and closes Output through Escape, F4
and Tab+Enter before checking the final-line-at-top limit, unchanged caret and
an edit at the clicked position. This is the sixth implementation round since
T99; full native/terminal suites and today's Nerd daily gate were not repeated.

## T106 — Hover footer — 26 December 2026 (Linux)

`just check`, formatting and the debug build pass. All eight native tests selected
by `nerd test main.n --filter popup` pass, including completion, signature and
hover presentation. The hover assertions check the title below the information
and its fixed position after the final content row while scrolling narrow panes.
The real installed-Nerd `language_assistance` PTY check passes outside the
restricted network sandbox. This is the fifth implementation round since T99;
the full native/terminal suites and today's Nerd daily gate were not repeated.

## T105 — Linux mouse verification — 26 December 2026

The real PTY `viewport_controls` and new `mouse_short_file` checks pass. The
latter verifies tracking/SGR enable sequences, down/up wheel input for a
four-line file in a 24-row terminal, the final-line-at-top limit, an unchanged
caret, and press/release clicks returning from Insert to Normal at the clicked
character. Editing there confirms the actual byte position.

The same temporary click/short-file scenario passes against the executable
from Matt's older running ME process. His Linux WezTerm configuration contains
no mouse overrides; Matt confirmed mouse input works. No production-code or
configuration fix was required. This is a verification-only round; reuse T104's
build and native checks and today's Nerd daily gate. Full suites were not run.

## T104 — Markdown symbol information — 26 December 2026 (Linux)

`just check`, formatting and the debug build pass. All five `src/markdown.n`
tests pass, including the new display-projection regressions. The focussed
main-module `hover` run passes six tests, covering Markdown, plaintext/legacy
LSP contents, styles, Unicode, literal code, narrow panes and scrolling; the
existing signature-popup regression also passes. The two focussed signature
protocol tests pass.

The real installed-Nerd `language_assistance` PTY scenario passes, including
completion, Z hover with no visible code fences, and signature help. It runs
outside the restricted network sandbox: the sandboxed attempt cannot send to
the LSP Unix socket and fails before completion appears. No compiler or
transport change was needed. This is the fourth implementation round since
the last broad native run (T99); full native/terminal suites were not repeated.
Today's Nerd daily-gate result remains the one recorded under T102.

## T103 — Method signature help — 26 December 2026 (Linux)

Nerd `8252ca88` is published on `agent/main` and installed from `~/nerd`.
Both compiler profiles pass all 24 Linux LSP fixtures; two Windows-only fixtures
are skipped. `method-signature-recovery.lsp` checks partially typed first/later
arguments, local/imported methods and type-qualified calls. The installed
compiler also returns `poll(frame: ^Frame) -> i32` for an unfinished
`system.poll(^fra` call, with active parameter zero and a range over `frame`.
No ME rendering change is needed. Reuse today's daily Nerd gate below rather
than repeating it; this documentation-only ME round adds no native/PTY run.

## T102 — Nerd delimiter completion — 26 December 2026 (Linux)

The native `Nerd Enter supplies missing delimiter partners and reuses existing
ones` regression covers braces, brackets and parentheses, existing partners on
the same/later lines, lexical exclusions, tabs, CRLF and undo/redo. The closer
regression checks advancing without an edit and undoable reuse of a later
closing line. Existing indentation tests pass (7 selected checks); focussed
Nerd checks pass (8 selected tests), including receiver fill-in with an existing
closing parenthesis. The `intelligent_indentation` PTY scenario passes, covering
typed input, generated pairs, closer reuse and undo/redo. `just check`, formatting
and the debug build pass.
The full native and terminal suites were not repeated for this round.

Nerd's daily gate at `8071e3e3` completed: 85 stages passed, two failed and two
were skipped. Both failures are `tests/llvm/arrays.ll` snapshot expectations
after the upstream slice-temporary change; the runtime regression passes.
Evidence: `/home/matt/nerd/_test-results/20261226T125309Z-a118e6ed/summary.json`.
The multiline source-test discovery blocker was fixed in Nerd `5b769914`,
published on `agent/main` and installed directly from `~/nerd`. Its new
regression and 16 existing source-test command fixtures pass in debug/release;
the packed-literal fixture also passes.

## T101 — Start shells in the project folder — 22 December 2026 (Windows)

Both native tests selected by `nerd test main.n --filter backtick` passed.
They cover a nested startup folder, the fallback without a project root
and hiding and showing a running shell.

## T100 — Run or build the active file — 22 December 2026 (Linux)

`just check` passes. Focussed native checks cover the function-key modifiers
and the Run and Build shortcuts in Diagnostics. Seven focussed PTY checks
pass, including `justfile_commands`, `mode_commands` and `python_mode`. The
full native run reached the existing project-discovery test, whose assumption
that `/tmp` has no `.git` marker does not hold in this environment.

The daily Nerd gate on `21645f74` passed 85 stages, failed two and skipped two.
In debug and release,
`tests/lsp/completion.lsp` expects a module list without the new `pulse` and
`wasapi` entries. The daily summary is at
`/tmp/me-nerd-gate.zgyHrI/_test-results/20261222T001626Z-af424eda/summary.json`.

## T99 — Opening files from ME's shell — 20 December 2026 (Linux, native + focussed PTY)

All 402 native tests pass, including the four T99 tests. Focussed PTY checks
`shell_open_files`, `terminal_panes`, `pane_ctrl_w`, `startup_modes`, `cli_files`
and `second_instance` pass on the debug binary; the full
terminal suite was not run. The Windows named-pipe path is neither compiled nor
tested (no Windows build here).

## T97 — Ctrl+W in the final pane — 20 December 2026 (Linux, native + focussed PTY)

Native `--filter "Ctrl W"`: 5 pass. PTY on the debug build: `pane_ctrl_w`,
`buffer_commands`, `buffer_picker*`, `buffer_kill` and `pane_controls` pass;
`language_tools_and_doctor` was skipped because optional tools are missing. The
full suites were not run.

## T95 — Yank clears the selection — 20 December 2026 (Linux, native + focussed PTY)

`just check` passes and all 394 native tests pass, including the new
`y clears the selection and reports how many characters it yanked` and the
updated selection-lifecycle test. Focussed PTY checks `selection_units` and
`normal_delete` pass on the debug binary.

## T93 — Selections include the caret's grapheme — 20 December 2026 (Linux, broad PTY run)

`just check` passes and all 389 native tests pass (after rebasing onto T89–T92), including the new `src.view`
test `Normal selections include the grapheme under the caret`. A full PTY pass
on the debug binary, check by check, found only `enhanced_key_actions` and
`duplicate_selection` depending on the old exclusive caret; both were updated
(Ctrl+D now takes its line and column from the grapheme under the caret) and
pass, as do `selection_units` and `normal_delete` after their scenario updates.
`language_tools_and_doctor` was skipped (JSON/YAML/C# tools absent).

## T91 — Ctrl+. code actions — 20 December 2026 (Linux, native + focussed PTY)

`just check` passes and all 383 native tests pass, including the new `src.editor`
test `Ctrl+. asks for code actions in Insert and applies them without leaving
Insert` and the `src.keyboard` mapping test. The PTY check
`code_actions_transport` passes on the debug binary; the full terminal suite
was not run.

## T86 — Click to move the caret — 15 December 2026 (Linux, native)

`just check` passes and all 371 native tests pass, including the new
`src.view` test `a clicked cell maps to the character drawn there, allowing for
scroll, gutter and wide characters` and the `src.terminal` test `a left click
focuses the pane under the pointer, enters Normal and moves the caret`. The
terminal suite was not run.

## T85 — PTY continuation parsers — 15 December 2026 (Linux, full PTY run)

Only `tests/` changed, so the native suite was not repeated (369 passed under
T84 on the same editor source). The full `just test-terminal` run on the debug
binary now completes: 112 passed, 1 skipped (real JSON/YAML/C# tools absent).
This includes `selection_units`, `undo_caret` and `nerd_format_history`, which
had failed since T74. The release build succeeds.

## T84 — Whole-pane horizontal scrolling — 15 December 2026 (Linux, broad run)

`just check` passes and all 369 native tests pass, including the new
`src.view` follow-the-caret and wheel-limit tests, `the whole pane scrolls
sideways to follow the caret` and `a horizontal wheel scrolls the pane under the
pointer sideways without moving the caret`. Full PTY run on the debug binary,
check by check: every check passed except `language_tools_and_doctor`, which was
skipped (JSON/YAML/C# tools absent). The known pre-existing failures
`selection_units`, `undo_caret` and `nerd_format_history` were left out of this
run. They fail on `main` too, as recorded under T74 (fixed in T85). The release build succeeds.

## T83a — Markdown table alignment — 15 December 2026 (Linux, native)

`just check` passes and all 365 native tests pass, including the new
`src.reflow` table test. The terminal suite was not run. Nerd's daily full gate
(on 7f812859 plus the formatter fix) passed 83 stages with two skipped; its only
failures were a stale `tests/lsp/definition.lsp` fixture (std.term lines had
moved), updated in Nerd 64156306. The `nerd format` fallback found while
formatting `src/reflow.n` (`T { field ... }`) is fixed in Nerd 4e9e02e6 and
installed.

## T74/T76 — Git mode merged into `main` — 15 December 2026 (Windows, native)

`just check` passes and all 338 native tests pass on Windows (main's 328 plus
Git mode's), including the real-git test with T76's `s` toggle and automatic
refresh. The Linux PTY suite (`git_mode`, `terminal_panes`) was not run here.
Two earlier focussed runs stalled inside `nerd test` (once idle, once at full
CPU) and could not be reproduced in seven later runs.

## T74 — Git mode — 15 December 2026 (branch `git-mode`, broad run)

`just check` passes and all 334 native tests pass, including nine new Git mode
tests (one drives real git through stage, diff, unstage, discard, commit, log
and show). Full PTY run on the debug binary: 106 passed, 1 skipped (real
JSON/YAML/C# tools missing), 3 failed: `selection_units`, `undo_caret` and
`nerd_format_history`. All three also fail on `main` at 6d5472d: the first two
parse the continuation snapshot without the ME/MS1/7 mode field. (Fixed in T85.) New PTY check
`git_mode` and the updated `leader_overlay` pass. Release build succeeds.

## T63 — Backtick bash terminal pane (branch `shell-mode`) — 15 December 2026

`just check` passes and all 340 native tests pass. New tests: VT emulation in
`src/vt.n` (text, wrapping, UTF-8, wide and combining characters, cursor and
erase sequences, SGR colours, scrollback, scroll regions, alternate screen, OSC
and status replies, transcript rendering, resize); key and paste encoding, Git
Bash location, Linux shell choice and a real pseudo-terminal round trip in
`src/shell.n`; continuation exclusion in `src/workspace.n`; opening, typing,
read-only Normal mode, refocusing, exit and buffer kill in `src/editor.n`. New
PTY scenario `terminal_panes` passes. This is a broad run: the full Linux PTY
suite gives 106 passed and the JSON/YAML/C# tooling scenario skipped (tools
absent). `selection_units`, `undo_caret` and `nerd_format_history` fail exactly
as on main's installed build (outdated continuation layouts in those scripts),
so `just test-terminal` stops at `selection_units`; the checks after it were run
one by one. Windows code is not compiled or tested yet (no Windows build here).
Output of `seq 200000` reaches the transcript in about 2.6 seconds. The cadence
counter restarts.

## T69c — Enter after a multi-line call — 14 December 2026

All 321 native tests pass, including the new Enter test. PTY check
`intelligent_indentation` (new multi-line call case) passes. Nerd's full gate
on the local-type-scope fix: 81 passed, 2 skipped, 2 failed (both the
pre-existing `lsp/definition.lsp`). Five rounds since the last broad run.

## T69b — Backspace after a multi-line call — 14 December 2026

`just check` passes and all 320 native tests pass, including two new
logical-indent cases. PTY checks `backspace_modes`, `backspace_insert` (new
multi-line call case), `intelligent_indentation` and `word_delete` pass.
`nerd format src/editor.n` takes about 100 seconds on this 9,000-line file (it
is quick on small files). Four rounds since the last broad run.

## T69a — Ctrl+Backspace joins lines at the last text — 13 December 2026

`just check` passes and all 320 native tests pass, with updated and new
word-deletion cases. PTY checks `word_delete` (new line-join case),
`backspace_modes`, `backspace_insert` and `enhanced_key_actions` pass. Three
rounds since the last broad run.

## T69 — Backspace returns to the logical indent — 13 December 2026

`just check` passes and all 320 native tests pass, including new Backspace
caret cases and the logical-indent language test in editor.n. PTY:
`backspace_insert` gains a logical-indent case; `backspace_modes`,
`intelligent_indentation` and `markdown_indentation` pass. A full PTY run
stopped at the known pre-existing `selection_units` failure after the first
ten checks passed. Nerd fix 1ad38b95 (value-table comparison lookahead): the
regression case fails before and passes after in debug and release; the full
Nerd gate gave 81 passed, 2 skipped and 2 failed, both `lsp/definition.lsp`,
which also fails on Nerd `main` without the fix. Two rounds since the last
broad run.

## T68 — Alt+Up/Down moves the current line — 13 December 2026

`just check` passes and all 319 native tests pass, including the extended Alt
line movement test in editor.n. The focused PTY check `home_line_movement`
passes with its new caret-line, CRLF and Insert-mode cases. One round since the
last broad run.

## T67 — LSP code actions — 13 December 2026

`just check` passes and all 319 native tests pass, including the new
code-action tests in json.n, code_actions.n and editor.n (the leader overlay
test now expects the extra Space a row). New PTY scenarios pass:
`code_actions_transport` (fake server: context, preferred ordering, filtering,
resolve, executeCommand with a workspace/applyEdit callback, undo) and
`code_actions_real` (Nerd's own `:`→`::` fix and Ruff's unused-import fix).
The full Linux PTY suite ran: 105 scenarios pass (including the two new ones
and `leader_overlay`, updated for the extra menu row) and the JSON/YAML/C#
tooling scenario is skipped (tools absent). `selection_units`, `undo_caret` and
`nerd_format_history` still fail as recorded under T65, unrelated to this
change. This is the broad run for the cadence; the counter restarts.

## T66 — Vim-style `r` replace — 13 December 2026

`just check` passes and all 316 native tests pass, including the new `r`
tests in character_replace.n, keyboard.n, editor.n and repeat.n. Focused PTY
checks pass: the new `replace_character`, `normal_bindings`,
`repeat_recording` and `repeat_failure`. One round since the last broad run.

## T65 — Bracketed paste — 13 December 2026

Built against the `std.term` paste change, now merged and installed as Nerd
079022ec (compiler fix 762d922b). `just check` passes and all 306 native
tests pass (`just test`), including the new paste tests in editor.n,
terminal.n and repeat.n. The Linux PTY suite ran in full: 103 scenarios pass,
including the new `bracketed_paste`. Three fail identically on the unchanged
previous commit (dc7d0b0), so they are pre-existing and unrelated:
`selection_units` and `undo_caret` (their continuation-snapshot parsers no
longer match snapshot ME/MS1/7) and `nerd_format_history` (formatting undo
restores different bytes). Nerd's stdlib, term and docs suites pass on the
branch. Windows console marker decoding is unit-tested on Linux but not yet run
on Windows. This is the broad run for the cadence; the counter restarts.

## T62 — `:m` buffer mode selection — 9 December 2026

Follow-up: Tab after `:m ` lists mode names case-insensitively and cycles them
like command names; "No mode match" reports failures. Both `:m` tests and all 7
completion tests pass (_tmp/mode-completion-tests.log,
_tmp/completion-tests.log); type checking passes.

`:m <mode>` selects a text-buffer mode case-insensitively (with aliases), `:m`
reports the mode and its source, and `:m auto` returns to filename detection.
Doctor reports refuse. Selections persist in continuation snapshot ME/MS1/7;
v6 snapshots still load. Prettier receives an explicit `--parser` so selected
JSON/YAML modes format any filename.

All 292 native tests pass (`just test`, _tmp/native-test.log) after reformatting.
The Windows ConPTY scenario tests/windows_modes.py passes
(_tmp/modes-terminal.log); the shared Linux scenario `explicit_mode_selection`
in tests/terminal.py is unverified here. Cadence round two since T58–T60's full
gate; the full Windows terminal suite was not repeated.

Three Nerd compiler fixes preceded this: dynamic-array `append` sources in both
backends, comments in `on` arms keeping the structured layout, and idempotent
alignment of wrapped `on` arms. They are merged to Nerd main b28fe8e5, pushed
and installed from ~/nerd with focussed fixture checks. Nerd's 9 December
daily gate passed on b40fde6d (75 passed, 8 skipped). From 9 December, Nerd's
full suite runs on Matt's home PC, not this Windows machine. The fixed formatter
relaid src/editor.n, which the earlier fallback had flattened.

## Linux repository update — 8 December 2026

Updated ME main from fe7326f to ce8161f and Nerd main from e74c0be4 to
f254b7f4 before integration fixes. ME type checking, the debug build and all
296 native tests pass on Linux. All 102 available terminal scenarios pass, with
one external-tool scenario skipped. Successful scenarios were retained across
resumed runs after test-harness corrections. Reviewed source formatting; excluded whitespace
changes inside a Doctor multiline string and unrelated blank-line changes.

The Linux terminal runner now reconstructs retained screen fragments for shared
prompt assertions, expects the generic rename validation message, and cancels the
new discard confirmation before continuing buffer-close and picker scenarios.
It explicitly reports a skipped real-tool scenario when prerequisites are absent,
rather than reporting a successful check. The JSON/YAML/C# scenario is skipped
here because prettier, vscode-json-language-server, yaml-language-server,
csharp-ls and csharpier are unavailable. These are test-harness corrections;
production ME sources are unchanged. Windows checks were not rerun here.

Nerd's new progress renderer initially failed strict C23 compilation on Linux
because POSIX signal/clock declarations were hidden. Fix b40fde6d exposes the
POSIX APIs before headers and adds a compile-only regression without _GNU_SOURCE.
The full daily gate, retaining successful checks and resuming failed/blocked
checks after the fix, totals 83 passed and 2 skipped. Evidence:
`~/nerd/_test-results/20261208T174643Z-8ba6b1c5/summary.json` and
`~/nerd/_test-results/20261208T174853Z-98971fef/summary.json`.
Nerd main is pushed and installed directly from ~/nerd; installed compiler and
modules match the checkout. The completed worktree and temporary branch were
removed.

ME evidence: `/tmp/me-update-20261208-{check,native,build,format}.log`,
`/tmp/me-update-20261208-terminal-{retry,remaining,final,picker}.log`, and
`/tmp/me-update-20261208-language-skip.log`. Logs are temporary local evidence.
The retry log's language-tools PASS predates corrected skip accounting and must
be excluded from the coverage count.

## T61 — Concise signature popup — 8 December 2026

Show the signature alone in a popup sized to its content, with the current
parameter highlighted across wrapped rows. Honour signature-level activeParameter
and selected overloads; support textual labels and UTF-16 offset pairs, including
non-BMP characters. Missing/invalid metadata leaves the signature unhighlighted.

All three focussed signature tests pass, including completion/hover parsing.
Regressions cover terminal cell colours, wrapped arguments,
absence of a heading, overload precedence, duplicate textual labels, invalid
UTF-16 boundaries and out-of-range parameters. Real Windows ConPTY verifies the
concise Nerd signature appears and updates after a comma. Linux's shared real
assistance fixture now expects signature text instead of the removed labels;
Linux execution remains unverified. Evidence: _tmp/signature-final-tests.log and
_tmp/signature-terminal.log. This is cadence round one since T58–T60's full gate.

Nerd formatter blocker f254b7f4 escapes braces in generated +"..." continuations.
The previous compiler fails the new regression. All 38 formatter fixtures pass
on debug and release; runtime byte preservation and idempotence pass. Today's
daily full gate was reused. The fix is pushed to Nerd main and installed directly
from ~/nerd/main; installed/release hashes match. Its worktree and merged branch
are removed. Source formatting uses the fixed installed compiler.

ME f0aa96a is pushed to origin/main. Reviewed formatting, type checking, Python
syntax and diff checks pass. After the user closed the running editor,
`just install` completed on Windows. Installed/release SHA-256 hashes match:
E958D5378D190F95C27EFD0C4DBBA7BF108171D1A61717119AAA04448A1F2C71.

## T58–T60 — Buffer commands, special names and PATH — 8 December 2026

All 287 native tests and the Windows terminal suites pass. The broader gate
was justified by shared modal input and diagnostics changes; Windows cadence
resets to zero. Native regressions cover menu dispatch, guarded discard confirmation, stale
confirmation refusal, special names, report reuse and file-filtered diagnostics.
Older close/picker tests now cancel the new confirmation before continuing
navigation; the failure-overlay fixture now names its Nerd source buffer.
ConPTY regressions pass buffer information/diagnostics, save, cancel/confirm close,
repeated Doctor generation, recovered *doctor* naming and immediate report close.

PATH regressions pass native executable shims, npm global prefixes and local
node_modules/.bin layouts, quoted directories containing spaces, first-match
precedence and packages whose command is not exposed on PATH. Global/local npm
fixtures also execute their Node entry points to format a file. Real mise shims
were added only to the test process PATH: JSON/YAML/C# formatting and diagnostics,
C# hover/rename, Doctor success and missing-PATH reports all pass. ME performs no
independent mise lookup and does not modify PATH.

Reviewed formatting, type checking, Python syntax and diff checks pass. No Nerd
compiler fix was needed; today's recorded daily gate was reused. Linux shares
buffer scenarios and implementation but was not executed on this Windows host.
Evidence: _tmp/buffers-native.log, _tmp/buffers-terminal.log,
_tmp/buffers-mise-languages.log and _tmp/buffers-check.log.

Implementation a8b6f0a is pushed to origin/main. `just install` completed on
Windows; installed/release SHA-256 hashes match:
1DACAFDFA6CB4636C647FF4A7F174A75752FB537670BA147F135E5C6C735D991.

## T57 — Doctor report restrictions — 8 December 2026

All 284 native tests and the full Windows terminal runner pass. Three focussed
Doctor tests cover blocked editing commands, direct document mutation, plain and
forced saves, selection/copy and closing without force. Real ConPTY checks prove
the restrictions survive restart, rejected saves create no file, Ctrl+W removes
the report immediately, and the original source remains unchanged. Shared legacy
fixtures exercise migration from snapshot versions 1–5 to version 6, including
retained word selection in v5. The new report flag is validated on decoding.

Source formatting was reviewed; the debug build, Python syntax and diff checks
pass. Broader checks were run because the snapshot format changed. Evidence:
`_tmp/doctor-readonly-terminal.log`. Windows cadence resets to zero. Linux tests
share the updated scenarios but were not executed here. Today's daily Nerd gate
was reused; no compiler fix was needed.
Commit 7ead758 is pushed to origin/main. `just install` completed the release build
and Windows installation; installed/release SHA-256 hashes match.

## T55/T56 — Language tools and doctor — 8 December 2026

The full Windows native suite passes 282 tests. Subsequent focused checks pass
all nine rename tests and the asynchronous-diagnostics regression. Coverage
includes new lexical state, cache invalidation/undo, mode changes, indentation,
report colours and source-buffer preservation. A real failing command verifies
Windows exit codes and combined output; the previous runner could lose an exit
code after draining output. The command-completion count includes :doctor.

Real Windows checks pass JSON/YAML/C# formatting and diagnostics, C# hover and
rename, Nerd's doctor probe, report saving, original-buffer preservation and a
missing-PATH report. The Windows/npm prefix was absent from PATH; it is now in
the user PATH. Tested tools: vscode-langservers-extracted 4.10.0,
yaml-language-server 2.0.0, CSharpier 1.4.2 and csharp-ls 0.28.0. Latest csharp-ls
0.29.0 had invalid NuGet tool metadata. No Nerd compiler fix was required.

Formatting was reviewed; type checking, release build, Python syntax and diff
checks pass. Linux shares the implementation and real-tool scenarios, but was
not executed on this Windows host. Today's recorded daily Nerd gate was reused.

The full Windows terminal runner also passes: editing/continuation, discovery,
Nerd formatter/LSP/navigation, mousewheel, selections, Home/line movement,
bindings and the new real language/doctor scenarios. Evidence:
`_tmp/languages-terminal.log`. Windows cadence resets to zero; Linux cadence is
unchanged. Review additionally caught CSharpier's successful empty output for
ignored paths; saves now reject empty output for non-empty source.
The new native guard regression and a real ignored-file save both pass against
the final release build, with original source bytes preserved. No broad suite
was repeated for this isolated save guard.
Commit 517dd0a is pushed to origin/main. `just install` completed on Windows;
installed/release SHA-256 hashes match. Publication and installation evidence is
recorded separately so the installed source commit remains identifiable.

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

- Completed rounds since the latest broad Linux validation: **8**
  (pulled viewport controls, LSP assistance, T49–T54 on Windows).
- Latest full native run: 2026-12-02 T48, **261 tests passed**.
- Latest full Linux terminal coverage: 2026-12-02 T48, **92 scenarios passed**
  across the initial two passed scenarios and all 90 resumed scenarios after the
  legacy Output Ctrl+G fix. See the T48 entry below.
- Latest Windows full native run: 2026-12-08 T53, **272 tests passed**. Windows
  cadence is at round one (T54); Linux coverage remains separate.
- Latest Windows terminal run: 2026-12-08 T53, ConPTY passed Unicode/CRLF saves,
  continuation, discovery, formatting, real LSP/F12 navigation and the LSP panel.
  The panel scenario verifies file integrity after process exit.
  Wheel, selection-unit/migration/macro and real LSP assistance checks also pass.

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


## LSP slow-work handling, stage 1 — 30 November 2026

Five focused native tests passed: three deterministic aged-timestamp regressions
for soft startup/analysis status, bounded queued-response ordering and individual
request expiry/late replies; plus existing diagnostic snapshot/staleness and
definition response/cancelled-ID coverage. No sleeps are used by the new native
tests. Release build, reviewed source formatting and diff checks passed.

Windows delayed fake-server integration passed:
`python tests/windows_lsp_timeout.py --binary _bin/me-release.exe`.
It keeps startup and analysis pending for more than eleven seconds each, verifies
elapsed panel status, edits while waiting, discards an outdated batch and reaches
current diagnostics, saves the intended edit, and checks real server-exit failure.
The same test failed against the previous installed editor at its startup deadline,
establishing the regression baseline. Python syntax and diff checks passed.

No full native suite or duplicate build matrix was run for this focused follow-up;
the recent T38 run remains the latest full suite (223 tests). This is the first
implementation round since that run.

## Windows follow-up — 1 December 2026

Merged main cecee53 into windows-support; resolved overlapping LSP changes
without removing Windows URI/process code. All 226 native tests passed after
clipboard/LF integration; the subsequent one-line file-watcher correction was
validated by release ConPTY regression (new file, LF save, external deletion).
The release Windows terminal suite also passed existing Unicode/CRLF IO,
continuation, discovery, formatting, LSP/F12 and diagnostic-panel scenarios.
Old installed binary reproduced ?missing and NONE for absent main.n.

`tests/windows_clipboard.py` adds Unicode system copy/paste checks and preserves
text-only clipboard contents. It deliberately skips non-text formats; that was
the result in this session. Attempted private window-station validation was
denied by Windows and was removed from the harness. System clipboard behaviour
therefore still needs an interactive check. Native tests retain internal
clipboard isolation and do not change the desktop clipboard.

Python syntax, release build, reviewed Nerd formatting and diff checks passed.
Linux terminal expectations now use LF for empty buffers; Linux suite not run
on this PC.


## Rich diagnostics — 1 December 2026

Five focused `diagnostic` native tests passed with the corrected Nerd compiler,
covering colour cells, full multiline/related text, inline summaries, unchanged
source and stale-data hiding. Two ANSI parser tests passed for palette/RGB/indexed
colours, resets, dim/inverse, malformed input and discarded terminal commands.
Release build and Windows ConPTY passed. The initial full native attempt stopped
on an unused binder in the new terminal test; that was corrected before the
focused run. This is not a claim of another full native pass.

The compiler regression is fixed in Nerd main `ef8736e4` (also pushed on
`fix/dynamic-array-on-value`). Its complete debug gate passed; release validation
was stopped on Matt's new instruction to run the full suite only once daily.
Me uses the original value-producing `on` arguments; no compiler workaround was
introduced into its source. Final install still depends on closing the running
installed editor.


## Refined diagnostics — 1 December 2026

Six focused diagnostic tests pass, including exact rendered-payload retention,
right-edge alignment, narrow-pane clipping, Alt press/release hiding, permanent
error triangles and hiding on terminals without key-release support. Release
build passed. `tests/windows_rich_diagnostics.py` passed against Matt's actual
Day 01 source without modifying it, exercising the installed Nerd LSP and the
real issues panel. The harness accounts for ConPTY's cursor-forward compression.

Nerd's new payload matches `check` and `build` stderr for two fixtures and the
Day 01 file after normalising the LSP URI to the CLI path. All 24 structured LSP
fixtures and six Unicode-sync cases pass. Nerd's full suite was not repeated;
today's earlier gate remains the daily validation record. Linux terminal
behaviour has native snapshot coverage but was not run interactively on this PC.


## Linux office integration — 1 December 2026

Integrated `origin/windows-support` at `d79bbd7` into `main` by fast-forward.
Restored the private `os.linux` import in `native` to avoid duplicate syscall
bindings in callers. The shared LSP parent process ID now uses `i64`, matching
Linux syscall results and an explicit Windows process-ID conversion.

With Nerd `38bc6b34`, the Linux type check, all 254 native tests, reviewed
formatting and editor build passed. The Linux PTY suite initially passed 47
scenarios, then exposed an old expectation that closing the last pane preserves
its mounted document. T34 intentionally opens an empty buffer instead. The test
now closes only two of the three restored panes before checking the remaining
shared document, and includes the reconstructed screen in its failure output.
All 41 scenarios from that corrected test to the suite's end passed: 88 total.
Passed scenarios were not repeated. Logs: `/tmp/me-update-check.log`,
`/tmp/me-update-tests.log`, `/tmp/me-update-terminal.log` and
`/tmp/me-update-terminal-remaining.log`.

Nerd's complete gate passed with 81 checks passed, zero failures and two platform
skips; the compiler, matching installed modules and editor integrations were
installed directly from `~/nerd`. Evidence:
`/home/matt/nerd/_test-results/20261201T173152Z-25ef4d0b/summary.json`.
This Linux validation does not constitute a new Windows test run.


## T43 — Diagnostic locations and navigation

Nine focused native diagnostic tests passed with installed Nerd 81da4101. Three
release Linux PTY scenarios passed: diagnostic_navigation, lsp_issues and
nerd_lsp_real. The new scenario covers percent-encoded/Unicode names, local
location labels, d/dd submenu behaviour, unordered locations, UTF-16 cursor
positions, cross-file next/previous, wrapping, Alt+Left history and byte fidelity.
Existing panel input/scrolling and real diagnostics remain covered. Python
syntax checks include the updated Windows rich-diagnostics shortcut; Windows
execution was not repeated. No full ME suite or duplicate build matrix this round.

Nerd's nested-branch regression passed with debug/release compilers; generated C
passed with both compilers and both target modes. Existing loop and generic
fixture groups also passed. Reviewed full formatting and direct ~/nerd main
installation passed. Today's prior complete gate (81 passed, two skips) was
checked and retained under the once-daily policy. The dedicated clean merged
worktree/local branch was removed after retention/process checks.


## T44 — Diagnostics title bar — done

The sliding panel has a full-width, distinct-background Diagnostics title bar.
The redundant Nerd diagnostics/UTF-16 report heading is removed. Existing native
overlay coverage now checks title text, edge backgrounds and contrasting body;
the focused test and release lsp_issues/nerd_diagnostics PTYs passed. Type check,
reviewed formatting, Python syntax and diff checks passed. Windows expectations
updated but not executed. Commit/push and installation recorded on the panel.


## T45 — Ctrl+W closes empty unnamed buffers — done

Ctrl+W now removes the active buffer instead of closing its pane. Empty unnamed
buffers close even when other buffers survive; only removing the final buffer
creates a fresh unnamed buffer. Keep MRU fallback, unsaved-work refusal, Normal
state and suppression of paired enhanced keyboard text. Space w c remains pane
closing; picker Ctrl+W remains selected-buffer removal without dismissal.

The updated release PTY regression fails against the previous installed editor
at the first empty unnamed close. Four focused native Ctrl W tests and three
release Linux PTYs passed: pane_ctrl_w, buffer_picker_close_selected and
pane_controls. Coverage includes shared views, repeated final closes, empty
survivors, enhanced press/release/text, dirty refusal, picker and pane behaviour.
Type checking, reviewed formatting, Python syntax and diff checks passed. No
full suite was repeated; cadence round three. No Nerd changes. Commit/push and
installation evidence are recorded on the agreed panel.


## T46 — F8 next diagnostic

One focused native function-key test and the release diagnostic_navigation PTY
passed on 2 December 2026. No full suite repeated; cadence round four.


## T47 — Diagnostic navigation popup

Ten focused native diagnostic tests and release diagnostic_navigation/lsp_issues
PTYs passed on 2 December 2026. Covers placement, colours, notes/help, input and
stale dismissal, tiny terminals, source fidelity and existing panel behaviour.
No full suite repeated; cadence round five.


## T48 — Full Linux validation and Python mode — 2 December 2026

At Matt's explicit request, ran full suites instead of the usual focused cadence.
All **261 native tests** and **92 Linux terminal scenarios** passed. Native
completion tests needed a new command count and the unambiguous `buf` prefix now
that `build` exists. The Output panel swallowed legacy Ctrl+G through paired-text
suppression; it now recognises both the control character and physical key event.
The initial Python-mode/real-command scenarios passed, followed by all 90
remaining scenarios from cancellation onwards. Earlier passed scenarios were
not repeated. The revised completion scenario additionally passes on release.

New tests cover optional Python syntax state/cache convergence, mode actions,
function-key safeguards, Ruff pull diagnostic batch revisions, actual Ruff
configuration/format undo/live linting, Python indentation, uv execution, actual
Nerd run/build, filenames with spaces, dirty refusal and process cancellation.
Type checking, release build, reviewed formatting, Python syntax and diff checks
pass. Windows code was kept compatible but not executed on this Linux machine.

Logs: `_tmp/t48-native-final.log`, `_tmp/t48-terminal.log` (initial attempt),
`_tmp/t48-terminal-remaining.log`, `_tmp/t48-completion-final.log`,
`_tmp/t48-check-final.log` and `_tmp/t48-release-final.log`.

Nerd's daily complete gate passes **81 checks, zero failures, two platform
skips**. Fixed-debug fallback-format fixtures (36 groups), fixed-release
regression and five release Nexus gates also pass. The daily gate began before
compiler changes, as Nerd's workflow requires; its release build includes the
fix and focused debug checks validate the final change. See the T48 compiler
record in `ms1-progress.md` for retained gate paths and commits. Nerd main
`82f8fc8e` is pushed and installed directly from ~/nerd; the formatter fix is
`ee20010f`. Completed merged branches/worktrees were removed. No second full
compiler gate was run, following Nerd's once-daily rule.

## Windows build repair — 2 December 2026

Handled absent Nerd formatter metadata as an explicit error rather than
propagating absence through the result return type. Renamed the Windows-used
output drain flag so it is not marked deliberately unused, with an explicit
discard on Linux. Updated the ConPTY diagnostics shortcut to Space d d.
Type checking, release build and the Windows ConPTY suite pass, including
format/save, Unicode, CRLF, discovery, LSP, F12 and modal diagnostics input.
The first terminal run exposed the obsolete test shortcut; the corrected suite
passes on the release binary. Installed the release on Windows. No full Nerd
suite repeated; Linux execution was not performed for these changes.

## Viewport controls — 2 December 2026

Mousewheel scrolls the active document viewport by three lines per notch without
moving the selection, in either editing mode. Modal panels retain input ownership.
Normal zz centres the cursor line, zt places it one row below the top, and zb one
row above the bottom. Go-to-definition places its target one-quarter down the
viewport, clamped at the start of the file. Two focused viewport tests pass,
covering selection preservation, boundaries, tiny views and chord cancellation.

## Language assistance — 2 December 2026

Windows native suite: **259 passed**. Standalone assistance/parser dependency
suite: **49 passed**. Real Nerd LSP ConPTY checks pass for dot-triggered member
completion, Tab acceptance/save, Shift+K hover and function signature help.
Existing Windows ConPTY checks also pass: Unicode/CRLF persistence, discovery,
formatting, LSP status, F12 and diagnostics modal input. Release build passes.
Tests cover stale buffer/cursor rejection, completion undo, viewport preservation,
bounded popup rendering and completion/hover/signature response forms. The first
native compile caught a missing test import, corrected before the passing run.

Final viewport-prefix guards pass three focused regression tests; release
rebuild passes. Linux execution is not available on this PC. No Nerd full gate repeated.
Installation remains pending while the installed editor is open.

## Windows mouse reporting — 2 December 2026

Nerd std.term now disables Quick Edit and VT input translation while reading
native console records. The previous release failed mouse-mode negotiation
under ConPTY. `tests/windows_wheel.py` checks the real handshake, scrolling both
ways and typing at the unchanged caret; rebuilt release passes. Included in
`just test-terminal` on Windows. Full Nerd daily gate was not repeated.


## T49 — Linux assistance and persistent command macros — 5 December 2026

Focused checks only; the 2 December full Linux run remains the broad result.
Three assistance native tests pass. Real Linux PTYs pass completion acceptance,
hover, signature/retrigger, viewport-only wheel scrolling and zz/zt/zb, using the
pulled installed editor. These two scenarios are now in the Linux harness.

Seven recording native tests pass, including bounded codec corruption checks,
all-command/byte-filename round trips, deliberate buffer switches and correction
scope isolation. Twelve repeat-focused native tests pass (overlap with recording
coverage); the Ctrl+G native regression separately passes. Two concurrent native
invocations initially collided on the generated test object's fixed filename;
the affected Ctrl+G check was rerun sequentially and passed. No compiler change
was needed for that collision.

All four new macro scenarios pass on release: restart/clear/draft preservation
and corrupt-file retention, completed unnamed save filenames, delayed/failed
formatting and Ctrl+G, and overwrite refusal/approval. The existing repeat_recording,
repeat_failure and recording_cancel PTYs also pass on the debug build; the
final release recording_cancel scenario passes too. Type
check, release build, reviewed formatting, Python syntax and diff checks pass.
Existing repeat_recording now expects restart persistence instead of session-only
loss. No full ME suite or Windows execution was repeated this round.

Logs: `_tmp/linux-assistance-native.log`, `_tmp/linux-assistance.log`,
`_tmp/linux-viewport.log`, `_tmp/macro-native-final.log`,
`_tmp/macro-repeat-native.log`, `_tmp/macro-cancel-native-final.log`,
`_tmp/macro-existing-terminal.log`, `_tmp/macro-cancel-terminal.log`,
`_tmp/macro-release-terminal-final.log`, `_tmp/macro-release-cancel-final.log`,
`_tmp/macro-check-final.log` and
`_tmp/macro-release-final.log`.

A byte-filename regression exposed Nerd format emitting raw invalid UTF-8 from
hex-escaped byte strings. Fix `e74c0be4` preserves escaped invalid bytes and
readable valid Unicode in ordinary/C/triple/interpolated and fallback strings.
Regression reproduced on the previous installed compiler; all 37 format fixture
groups and formatter-workflow checks pass in debug/release. Both compiler profiles
pass format idempotence and actual byte assertions with LLVM/C output. The source
and modules are installed directly from ~/nerd main; no ME workaround was added.

The once-daily full Nerd gate found only an obsolete LLVM snapshot left by the
pulled array-view change: **79 passed, two failed stages, two platform skips**.
Snapshot refresh `04cb0e83` resolves both failed language stages; focused debug
and release library-API checks pass. The full gate was not repeated, following
the daily rule. Retained evidence:
`/home/matt/nerd/_test-results/20261205T003820Z-284371b1/summary.json` (daily),
`/home/matt/nerd/_test-results/20261205T004542Z-cc88912b/summary.json` (format),
`/home/matt/nerd/_test-results/20261205T004544Z-73f0c5c3/summary.json` (snapshot).
Both commits are pushed on agent/main; completed clean worktree and temporary
local/remote branch removed after retention/process checks.

## T50 — Absolute command-entry line numbers — 8 December 2026

Windows focused rendering regression passes for both scrolled split panes,
multi-digit absolute line labels, Escape restoration and unchanged search-prompt
numbering. Type checking, reviewed Nerd formatting, release build and diff checks
pass. The test initially used an invalid assertion branch and then an enum as
its assertion message; both test-code errors were corrected. No compiler bug or
ME workaround was involved. Full ME suites were not repeated; cadence round four.

The daily full Nerd gate passed: **73 stages passed, zero failed, eight platform
skips**, on Windows at e74c0be4. It ran once from a detached temporary worktree,
leaving the shared ~/nerd main checkout untouched. Report and logs are retained
at `_tmp/nerd-daily-20261208/summary.json`. The clean temporary worktree was
removed after verifying commit retention, evidence copying and no active users.
No Nerd changes or compiler installation were needed.

ME commit 1417f70 is pushed to origin/main and installed on Windows; release and
installed SHA-256 hashes match. The configured HTTPS credential initially used
rocket-matt and failed; the documented SSH alias was absent and the available
agent key was rejected. A per-command saved Cthutu credential completed the push
without changing the active GitHub account or repository remote.

## T51 — Selection units — 8 December 2026

Implemented character/word/line extension, lowercase w, Shift fine-tuning,
range-preserving unit switches, active-end Escape and Z hover. Continuation v5
persists the unit; versions 1–4 retain their ranges with inferred units. Existing
tests that deliberately navigate after selection now explicitly Escape first;
repeated q/W extension examples use unit movement instead.

Windows full native suite passes 268 tests. A subsequent focused lifecycle test
passes shared-view position/unit adjustment, exact clipboard content after line
fine-tuning and macro replay of Escape from an empty word selection. Reviewed
Nerd formatting, just check, release build and Python syntax checks pass. Broad
ConPTY checks pass, including mouse scrolling; new real-input scenarios cover
w l, Shift arrows/HJKL, Unicode graphemes, word vertical movement, line trimming
and restoration, unit changes, Escape, restart and macro undo. All four legacy
snapshot versions migrate; a checksummed invalid unit is rejected. Real LSP
completion, Z hover and signature retrigger pass. Linux PTY fixtures are updated
but were not executed on Windows. Evidence: `_tmp/selection-*.log`.

This exposed a confirmed Nerd semantic-analysis bug: a return inside nested
value-producing on branches inherited the surrounding enum assignment's type
instead of the enclosing function's result type. Fixed in dedicated worktree
commit 77a8c2d4, pushed immediately on fix-nested-result-return. Focused return,
branching, generic and error-handling gates pass in debug/release; the new fixture
also passes differential C O0/O2 versus LLVM. The daily full gate above was not
repeated. No ME workaround was added. After Matt confirmed the other task had
finished, main integrated compile-progress and the fix as 2902dd85; both main and
compile-progress were pushed to hub. Installation completed directly in ~/nerd
from compile-progress at that same revision, as requested. The installed compiler
accepts the original reproducer. Compiler gate logs are retained at
`_tmp/nerd-selection-fix-results`; the clean merged fix worktree and local/remote
temporary branch were removed after retention and process checks.

ME 9728299 is pushed to origin/main. `just install` completed using the installed
merged Nerd compiler; installed/release ME SHA-256 hashes match. Installed Nerd
and its source release executable also match. Both repositories are clean after
the final evidence commit; Nerd remains on compile-progress as requested.

## T52 — Repeated selection starters — 8 December 2026

Repeating the current word/line starter now extends forwards by that unit;
changing units still preserves the exact range. Reuse unit movement so counts,
empty ranges and fine-tuned boundary restoration remain consistent. No compiler
bug or workaround was involved; today's Nerd full gate was not repeated.

All 43 view/module tests and the focused editor line-selection regression pass.
Real Windows ConPTY release checks pass www, w2w, mixed w/W aliases, qqq, q2q,
fine-tuned repeated w and macro replay/undo, alongside the existing selection and
snapshot migration scenarios. Reviewed Nerd formatting, just check, release and
Python syntax checks pass. Logs: `_tmp/repeat-starters-*.log`. Full ME suites were
not repeated; Windows cadence round one. Linux PTY execution remains unverified.

Fix db22b5c is pushed to origin/main. `just install` completed on Windows and
installed/release ME SHA-256 hashes match.

## T53 — Staged Home and moving line selections — 8 December 2026

Normal 0 and Home share first-non-whitespace, column-one and file-start stages.
Changed Home destinations enter cursor history with Alt+Left/H and Alt+Right/L;
unnamed buffers use stable runtime identities. Complete line selections move
with Alt+Up/Down, counts, retained direction/unit, one edit, unchanged clipboard
and persistent macro playback. Partial ranges are rejected explicitly.

Full native suite: 272 passed, including Home stages, mixed key input, counts,
Insert literals, Shift extension, unnamed jump-back/forward, line selection
retention, release-event suppression, undo/redo and recording codec round trips.
Focused view checks additionally cover Unicode/BOM, mixed CRLF/LF, reversed
selections, missing/final newlines and edge no-ops. Reviewed Nerd formatting,
type checking, release build and Python syntax checks pass. No compiler bug or
workaround; the daily full Nerd gate was not repeated.

Real ConPTY scenarios verify each 0/Home stage by saved bytes, mixed 0/Home,
Alt+arrow and Alt+H/L history, 10j, line up/down/counts, CRLF and final-newline
fidelity, undo/redo, selected-block replacement and macro playback after restart.
Linux shares these scenarios, but its PTY runner was not executed on Windows.
Evidence: `_tmp/home-lines-*.log`.

The broader Windows terminal runner also passes existing open/save, continuation,
discovery, formatter, LSP/F12, issues-panel, wheel and selection suites. A further
focused history regression confirms closed unnamed targets cannot alias another
buffer after document indices shift. It passes without repeating the full gate.

Commit 2f14bbc is pushed to origin/main. `just install` completed on Windows;
installed/release ME SHA-256 hashes match. Final evidence is committed separately.

## T54 — Normal binding revision — 8 December 2026

Normal q uses safe snapshot quit; physical/enhanced and legacy Ctrl+Q are ignored.
v selects lines, y/x/p copy/cut/paste, and n/N navigates next/previous search
matches. Semantic commands and persisted macro tags are unchanged. Updated
existing native and terminal fixtures to use v without changing literal text,
prompt commands or Space w v pane splitting.

Keyboard/imported tests: 140 pass. Focused quit tests: two pass, including ignored
Ctrl+Q during recording and retained unsafe-session protection. Focused line
tests: 24 pass. Reviewed formatting, just check, release build and Python syntax
checks pass. New real Windows input tests verify v repetition/counts, y/x/p,
n/N, literal Insert/prompt text and unbound Ctrl+Q. Normal q is verified by actual
successful process exit, an unchanged backing file and recovered unsaved text.
The Windows session helper now exposes the same wait-for-exit assertion as the
Linux helper; tests no longer infer successful quit merely from a snapshot.
Separate keypresses are used for Escape and clipboard actions in these scenarios.
Logs: `_tmp/bindings-*.log`. No Nerd fix or workaround was needed; today's daily
Nerd gate and the recently passed full ME suites were not repeated.

The updated selection and Home/line-movement ConPTY suites also pass with v,
including repeated/count-prefixed selection, fine-tuning, snapshot versions 1–5,
Alt line movement and persisted macro replay. Linux fixtures share these changes
but were not executed on Windows. Windows cadence round one.

Commit d4ae88e is pushed to origin/main; `just install` completed on Windows and
installed/release ME SHA-256 hashes match.
