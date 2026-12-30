# MS1 progress

## T117 — Normal shell interrupt — 30 December 2026

Normal-mode Ctrl+C now sends ETX alongside Ctrl+D's EOT through the shell
transport. Both retain transcript navigation and share modal/pending-command
ownership and key/character suppression. Insert input and ordinary text buffers
keep their previous behaviour. Native pipe and real-shell PTY evidence is
recorded in testing.md.

## T116/T115 — Whole-line yanks and Normal shell EOF — 30 December 2026

`yy` and counted forms copy complete lines using the existing typed clipboard
and system export path; selected y and vy retain their behaviour. Pending yanks
cancel cleanly, and the positive line count survives saved macro round trips.
Ctrl+D in a Normal shell view sends one EOT without changing its caret or mode;
modal interactions retain input, and ordinary text duplication stays unchanged.
Native and real-shell PTY coverage is recorded in testing.md.

## T114 — Linux system clipboard export — 30 December 2026

Interactive Linux yanks/cuts now send OSC 52 clipboard writes through std.term.
The existing internal clipboard and linewise paste metadata remain intact;
Windows continues its native API integration. A fixed-size Base64 buffer streams
one terminal command, preserving Unicode and control bytes without a full
encoded allocation. External Linux paste continues through the terminal's paste
shortcut. See design.md for terminal limitations and testing.md for evidence.

## T113 — sjasmplus Z80/Z80N mode — 30 December 2026

The combined mode recognises `.s`, `.asm`, `.z80` and `.inc` automatically and
supports persistent `:m z80` overrides. Incremental highlighting covers assembly
vocabulary, labels, operands, strings, nested comments and opaque Lua blocks.
Tab uses columns 17/25 followed by eight-column stops; Enter after a column-one
label starts the mnemonic field. Existing Justfile commands remain available.
There is no formatter or language server for this mode. See languages.md for
usage and testing.md for verification scope.

## T112 — Space leader with Num Lock — 30 December 2026

Space Space now works with enhanced keyboard reports carrying Caps Lock or
Num Lock. Command matching removes only those lock-state bits; real modifiers
and supplied text are preserved. Keyboard diagnostics and embedded terminals
receive the original event. Odin project discovery itself was correct; the
confirmed input failure cancelled the leader before opening its picker.
Focussed native/PTY and actual-project verification is recorded in testing.md.

## T111 — Preserve original enclosing closers — 26 December 2026

Typing an inner pair no longer reuses its enclosing pair's original closer.
The original endpoints follow source edits, allowing inner typing and undo/redo
while retaining ordinary reuse once the original pair is reached. Fresh Enter
also supplies a distinct inner partner when an outer closer already exists.
Parentheses, brackets and braces share the rule and lexical exclusions; see
design.md for runtime tracking and testing.md for verification.

## T110 — Escape after empty completion — 26 December 2026

Zero-candidate completion results now clear assistance and provider request
state. Escape cancels pending work without consuming the mode change when no
popup has content; a visible completion list still takes the first Escape and
leaves Insert active. Key/character routes share the policy, and cancelled or
superseded request IDs cannot reopen assistance. Native and controlled/real
provider PTY evidence is in testing.md. Nerd's installed 06b459c8 fix was used
unchanged.

## T109 — Complete only freshly typed openers — 26 December 2026

Nerd's missing-partner generation now requires Enter immediately after typing
an opening delimiter in the same view/revision/caret. Every intervening command
clears that state. Returning to the top of an existing scope keeps indentation
without inserting another closer; existing-pair splitting and closer reuse are
preserved. Native opener and terminal indentation regressions pass; see testing.md.

## T108 — Large LSP documents — 26 December 2026

LSP messages now allow 16 MiB of encoded JSON with a separate 32 MiB queue.
Snapshot preflight/direct append and output cursors avoid intermediate source
copies and repeated large shifts; backpressure defers snapshots. Oversized
documents, replies and diagnostic payloads report local limits while the
provider continues serving supported documents. A small EOF definition probe
replaces Nerd's documentSymbol synchronisation barrier. Parser, transport and
retained diagnostic storage remain explicitly bounded; see design.md.

All 418 native tests and six focussed PTY scenarios pass, including the real
3,096,572-byte Vulkan bindings, both definition jumps, restart with both files,
completion, hover, diagnostics and unsaved edits/undo. See testing.md for the
acceptance procedure and Linux scope. Nerd a8c0f5a0 was used unchanged; its
full suite was not repeated.

## T107 — Mouse input after closing Output — 26 December 2026

Escape previously hid the shared Output/Diagnostics panel without clearing the
Output flag, leaving clicks and wheel input blocked. All panel dismissal paths
now clear both flags, including following a file location. The native and real
F5/Justfile PTY regressions pass; see testing.md.

## T106 — Hover footer — 26 December 2026

The Z popup places its title and control hint on a fixed bottom row, with
styled and scrollable information above it. Focussed native popup and real
Nerd PTY checks pass; see testing.md.

## T104 — Formatted symbol information — 26 December 2026

The Z popup now renders Markdown headings, emphasis, code, lists, quotes and
links using ME's terminal colours, hiding formatting delimiters and retaining
readable link destinations. Plaintext and legacy language-tagged code are
preserved. The display projection reuses the existing Markdown lexer without
altering buffer text. Native and real-provider PTY evidence is in testing.md.

## T103 — Source method signatures — 26 December 2026

Nerd `8252ca88` fixes signature recovery for unfinished method arguments. ME's
existing popup receives source method names and explicit-argument ranges,
without an internal implementation name or implicit receiver highlight for
instance calls. The fix is published on Nerd main and installed from `~/nerd`;
debug/release LSP and installed-provider evidence is in testing.md.

## T102 — Nerd delimiter completion — 26 December 2026

Nerd Enter supplies a missing closing brace, bracket or parenthesis, retaining
the existing indentation. Matching closers are reused when typed, including
after an empty body line. Generated edits and whitespace removal retain the
shared history/caret behaviour. The source-test fixtures require Nerd
`5b769914` (multiline test discovery), published on main and installed from
`~/nerd`. Focussed native and PTY evidence is in testing.md.

## T58–T60 — Buffers and PATH discovery — 8 December 2026

Buffer commands, checked Y/N discard confirmation, per-buffer information and
diagnostics, and reusable *doctor* reports are implemented. Tool discovery
respects inherited PATH order, including Windows native version-manager shims
and npm global/local .bin layouts. No independent mise lookup is used.
Validation and installation evidence are recorded in testing.md.

Implementation a8b6f0a is pushed to origin/main. `just install` completed on
Windows; installed/release SHA-256 hashes match:
1DACAFDFA6CB4636C647FF4A7F174A75752FB537670BA147F135E5C6C735D991.

## T57 — Doctor reports — 8 December 2026

Doctor buffers are read-only and non-savable, do not count as modified work, and
close immediately with Ctrl+W. Snapshot v6 retains their restrictions and mode;
versions 1–5 remain readable. Native and Windows terminal validation passes;
see testing.md for coverage and platform scope.
Commit 7ead758 is pushed to origin/main and installed on Windows, with matching
installed/release executable hashes.

## T55/T56 — Language tools and doctor — 8 December 2026

JSON, YAML and C# recognition, incremental highlighting, indentation, brace
matching, external language servers and formatting are implemented. C# uses
the existing checked rename flow. :doctor checks tool discovery and runs
nerd doctor asynchronously, opening a coloured report buffer. Windows process
capture preserves failing exit codes and both output streams. See languages.md
for setup and limits, and testing.md for validation and platform scope.
Commit 517dd0a is pushed to origin/main and installed on Windows. Installed and
release executable SHA-256 hashes match.

**MS1 complete: implemented, runnable, and debug/release regression-tested.**
This tracker and PanelCraft are manually maintained, not automatic local-file
refreshes. See the [README](../README.md) for usage and explicit limitations.

## Delivered slices

- Trait-backed UTF-8 gap buffer with position-explicit replacement, chunk reads,
  revisions, validated byte boundaries and stabilised borrowed input.
- Unicode 16 extended grapheme traversal: **1,093 official conformance vectors**,
  reverse traversal, display widths, tabs, emoji/flags/keycaps, word/whitespace
  classification. Source inputs are SHA-256-pinned; generation is build-time.
- Operation-sized, buffer-owned history, branching undo/redo, cached document
  projection/line index, mixed endings and protected leading BOM.
- Independent view selections, preferred display columns, grapheme/word/line/
  page/paragraph navigation, counts, scroll-away and semantic edit adjustment
  across shared-buffer views. Command-emitting keyboard state machine.
- Normal/Insert editing, selection replacement, indentation heuristic, internal
  characterwise/linewise clipboard, cut/change/paste and one-operation duplicate
  of selected lines or the caret line, clearing character-based selections.
  Ctrl+Backspace deletes selections or the previous Ctrl+Left word range.
  Undo/redo restores optional before/after caret hints without undoing navigation
  or restoring selections. Snapshot v3 preserves v2 hints, imports v1/v2 history and persists buffer MRU;
  codec checks reject out-of-bounds or split-UTF-8 history carets.
- Plain CLI filenames start fresh with only those files, first successful path
  displayed. They and `-r` erase the old snapshot before opens, including failures.
  Bare `me` restores; `+filename` opts into restoration before adding files.
  Mixed modes fail without touching recovery; second instances stay isolated.
- The popup's right-hand preview shows highlighted buffers' live unsaved text,
  safely clipped with Unicode/tab widths. It never switches/edits buffers or
  changes caret/history/MRU; narrow/short screens fall back to a full-width list.
- Normal comma opens the first reusable large fuzzy popup: Unicode full-case-folded
  subsequence matching, MRU buffer order, second-row initial selection and immediate
  Enter acceptance. Escape cancels; query/selection remain separate from text views.
  Ctrl+W safely removes the highlighted picker buffer; outside the popup it
  closes only the current pane and retains the buffer (T5b). Picker deletion
  preserves focus when closing another buffer, focuses MRU surviving work when needed and
  refuses unsaved work. Input-stream suppression survives switching/closing views.
- Enhanced cursor/Home/End/tilde-key releases no longer execute commands. Nerd
  preserves CSI action subparameters; ME ignores decoded releases in ordinary
  handlers, including message scrolling. Repeats still navigate and diagnostics
  retain releases for inspection.
- Leading `~`/`~/` paths expand HOME consistently for opening, saving and filename
  completion. The prompt retains `~/`; bare `~` Tab adds `/` first. Preserve literal
  bytes, symlink/`..` semantics and explicit `./~` access. Invalid HOME errors safely.
- `:keys` keyboard diagnostics show actual Kitty flags/query completion, reliable
  capabilities and a bounded six-event decoded trace. Keys do not edit/save;
  Escape closes and Alt+Page Up/Down scroll. Private CSI replies are consumed by
  Nerd; partial flags do not overclaim held keys. Legacy 0x08 ambiguity is explicit.
- Normal HJKL movement aliases the arrows, including counts, graphemes, preferred
  columns and selection clearing. `q` selects lines, with counts/repeated extension;
  arrows remain available and these letters stay literal in Insert/prompts.
- Search preview, forward/backward origin prefixes, cancellation/arrow restoration, wrap,
  remembered terms, next/previous match selections and passive highlighting.
  `/old/new` replaces all by default; `/old/new/c` confirms using Y/N/A/Escape.
  Completed or stopped approved edits form one undo unit, already valid in
  partial checkpoints. `:replace` and `g` are removed; `//` and `??` origins
  remain, parsed before replacement fields. Escaped slashes remain searchable.
  A batches the remaining original matches.
- Green Normal/red Insert caret and status presentation with contrasting UTF-8
  mode badges, separators and modified marker. Narrow mode badges preserve room
  for warnings. Composite overlays now use the same RGB ordering as native cells.
- Single-pane `std.term` surface with absolute/relative gutter, current-line
  horizontal scroll, status, wrapped/growing/scrollable messages and resize.
  Local full-grapheme bridge and retained idle framebuffer output.
- `:e <path>` opening/creation and inode-alias reuse without discarding unsaved
  work; filename Tab completion for `:e` / `:w` / `:w!` / `:ww`, with common-prefix
  expansion, directory slashes and a selectable message-area ambiguity list.
  Raw filename bytes survive completion and safe prompt display.
- Command-name Tab completion, with filename handoff after the separating space.
  The prompt stays on the bottom row, candidate lists above it. Typing/deletion
  filter an open list even with one/zero matches; same-folder filtering uses a
  cached directory snapshot. Acceptance never executes a command.
- CLI opening/reset, new named/unnamed documents, `:buffers` / `:buffer N`, all
  agreed save/quit commands, save-all filename sequencing and partial success.
- Same-directory exclusive temporary/atomic replacement; symlink preservation,
  owner/mode/ACL/xattr copying, near-commit checks, file/directory durability.
  Unchanged ordinary save does not touch inode/mtime; force/conflict distinction.
- Live two-sample external polling: undoable unedited reload, edited conflict,
  deletion without recreation, and reappearance handling.
- Per-startup-folder continuation with flock ownership, content/history codec,
  checksum/version/path validation, debounced checkpoints and synchronous quit.
  `:q!` removes all unsaved buffers, including recovered work. `:kill[!]` removes
  the active buffer and all its views; disk writes never roll back. Second-instance and persistent-failure safeguards.
- SIGTERM/SIGHUP/SIGINT safe-exit requests through Linux signal descriptors;
  tested raw-terminal/alternate-screen restoration and SIGKILL checkpoint recovery.
- Standard `just` recipes, compiler/module overrides, debug/release executables
  and a reproducible PTY latency probe.

## Highlighted-buffer close adjustment (T3d)

Ctrl+W in the buffer picker closes its highlighted saved buffer. Legacy and
enhanced input share the selected-target path; no matches do nothing. A close
attempt keeps the picker open, refuses unsaved work, and preserves active work
when closing another buffer. Query/caret and the selected row are retained,
clamping to remaining matches. Candidate IDs and preview targets are rebuilt
after removal; no-match results stay open. Existing active-close MRU/last-buffer and paired
text/release suppression rules remain in effect.

Verification: formatting/type checking, **156 native tests** (44 ME + 112 imported),
all **34 debug PTY groups**, all five release buffer-picker groups, Python
compilation and diff checks passed. The additional native and PTY regressions
cover target identity, dirty work, filtering/no matches and input suppression.
Changes were pushed and installed at `b5be63e`; installed selected-close PTYs passed.

## File discovery and Space leader (T4)

Normal Space starts a leader sequence. Its known-key menu appears after one
second; Space Space opens the file picker immediately. Escape or an unknown
key cancels the sequence. Spaces remain literal in Insert and prompts; enhanced
key releases/repeats cannot accidentally advance the leader.

The picker scans the startup folder in a cancellable child process and applies
bounded incremental Unicode subsequence filtering. Hidden and ignored files are
included. File and directory symlinks are followed, including outside the startup
folder; opened-directory device/inode ancestry detects cycles. Broken links and
special files are omitted. Existing buffers are reused through normal path/inode
identity. Enter revalidates stale candidates; errors retain the popup. Escape
preserves the originating editing state. The file list has no content preview
and Ctrl+W has no action there.

Native regressions cover incremental filtering, bounded work, partial transport
frames/EOF and leader input precedence. PTY groups cover delayed/immediate leader
invocation, cancellation, enhanced releases, hidden/ignored names, Unicode,
external directory aliases/cycles, inode reuse, stale/special files, byte-safe
names, resize, unreadable directories, stopped-worker input/cancellation, reaping
and descriptor ownership. Exact limits and contracts are in design §26.

Installed Nerd `c80d7775` on `remove-linux-libc` passes `just format`, `just check`,
all **159 native tests** (47 ME across 17 modules + 112 imported), `just build`
and `just release`. Both ME profiles have no ELF `NEEDED` dependencies or
`INTERP` segment. Installed compiler bytes and modules match `~/nerd` exactly.
All **36 debug and 36 release PTY groups** passed on these builds, along with
Python compilation and diff checks. The release is installed with `just install`;
the focused installed picker checks exercise both new PTY groups.

## Ctrl+HJKL navigation (T4a)

Enhanced Ctrl+H/L mirror word movement and Ctrl+J/K mirror scroll-only movement,
including Normal counts, Shift semantics, repeats and Normal/Insert preservation.
A shared scan-code mapping also gives picker popups their existing arrow actions:
J/K select rows and H/L move the query caret. Associated text is suppressed and
release events do not execute. Legacy Backspace/Enter bytes retain their previous
meaning; these aliases require distinguishable enhanced keyboard reports.

Native coverage exercises all four aliases with counts, Shift, associated text,
release and repeat events. The new PTY group checks actual word movement,
Insert preservation, selection replacement, counted scrolling with an unmoved
caret and popup row selection. Installed Nerd remains `c80d7775` from
`remove-linux-libc`; no compiler change is required for this adjustment.

Verification: `just format`, `just check`, all **160 native tests** (48 ME + 112
imported), all **37 debug PTY groups**, `just release`, the focused release
Ctrl+HJKL PTY group, Python compilation and diff checks passed. Installation uses
`just install` after commit/push, followed by the installed Ctrl+HJKL smoke.

## Sliding Space menu (T4b)

The leader's delayed hint now uses a full-width bottom overlay with a border,
coloured key labels, action names and cancellation hint. It slides upwards over
180 ms after the one-second delay. Rendering leaves document view
geometry and the message area intact, masks composite graphemes underneath and
restores the underlying editor on cancellation. Resizes and very small surfaces
remain clipped.

`src/leader_menu.n` supplies one declarative sequence table to both the dispatcher
and renderer. Group prefixes, path headings and parent navigation prepare future
submenus. Space Space was the initial action; T5 adds the agreed Windows
submenu and directional focus. Space b d was explicitly only an example. Modal input consumes Enter and other non-menu keys, ignores releases
and repeats, and supports enhanced labels with or without paired text.

Native regressions cover nested fixture lookup, animation bounds, opacity,
unchanged geometry/messages, tiny sizes and modal Enter/Backspace handling.
The new PTY group checks delayed display, overlay opacity, unchanged upper text,
repeat/release handling, resize, complete restoration and immediate file opening.
A rendered PTY preview was inspected for layout and colours. Nerd remains the
installed `c80d7775` compiler from `remove-linux-libc`; no compiler change is needed.

Verification: formatting/type checking, **162 native tests** (50 ME across 18
modules + 112 imported), all **38 debug and 38 release PTY groups**, Python
compilation and diff checks passed. Release installation uses `just install`
after commit/push, followed by the focused installed overlay smoke.
The follow-up delay adjustment uses one second, with native assertions at
999 ms and 1,000 ms. All 162 native tests and focused debug overlay/file-picker
and release overlay checks validate the adjustment; the 180 ms slide is retained.

## Split panes (T5)

The Windows submenu implements Space w h/v/s/c/w, with root Space hjkl or cursor
keys for directional focus. A bounded binary tree owns rectangles and split axes;
each leaf mounts a distinct text view. Views keep independent caret, selection,
scroll and keyboard state while buffers own shared content and undo history.
Closing a pane preserves its buffer and keeps the final pane open. Buffer
replacement affects the current pane; killing a buffer rebinds affected leaves
without dropping the layout. Hidden view/tree slots are reused.

Space w w captures its originating pane, opens the picker, preflights available
space before opening a selection and creates a pane only on success. Cancellation,
stale candidates and failed opens leave the tree intact. The original file opener
keeps its existing destination. The renderer offsets Unicode composite glyphs,
clips panes, dims inactive status backgrounds and draws only the active caret.
Status paths below the startup folder are relative, preserving filename visibility.
Messages and overlays remain global.

Initial policy: equal splits with one-cell dividers; 12 columns by 4 rows minimum;
at most 16 panes; automatic orientation compares width with twice the height,
falling back to the other axis when necessary. Focus requires perpendicular
overlap, then prefers the nearest facing edge, physical centre and stable slot.
Tiny terminals show only the focused pane, retaining minimum virtual geometry;
enlarging restores the tree. See design §28 for the complete policy.

Continuation v4 stores the bounded preorder tree and restores focus via the active
view. It rejects malformed kinds, duplicate/out-of-range leaf views and excessive
depth/node counts. Versions 1–3 recover as a single pane, then upgrade on checkpoint.
Native tests exercise geometry, axis fallback, bounds/reuse, independent views,
buffer deletion/rebinding, continuation corruption and Unicode/caret rendering.
The two new PTY groups exercise shared edits/undo, focus, closing, restored layouts,
resizes and transactional picker cancellation/failure/success. Existing migration
coverage now also includes v3.

Verification: **166 native tests** (54 ME across 19 modules + 112 imported),
formatting/type checking, Python compilation, diff checks, and **40 debug and
40 release PTY groups**. A rendered three-pane preview was inspected. The final
relative-status-path refinement also passes native and focused debug/release pane
checks. Nerd fix `8f62716b` repairs nested untyped numeric operand inference, exposed
by the native pane status assertion; its full gate passed 75 stages with two
platform skips. It is backed up on the fix branch and `remove-linux-libc`, and
installed directly from `~/nerd` on that libc branch. No external runtime
dependencies were introduced. ME installation follows commit/push using `just install`, with both pane groups rerun on the
installed executable.

## Verification

This section records the original MS1 baseline; the latest T3d/T4/T5 evidence is
above.

### Headless

`just check`, `just format`, Python tooling compilation and `just test` have
passed. All **43 project-authored named tests are colocated across 16 source
modules**, with many assertions and all 1,093 official Unicode vectors in the
marked test section of `src/characters.n`. All 24 test helper functions and
additional test-only imports live in bare `test { ... }` sections. The 17 former
standalone Nerd test files have been removed.

`just test` uses the single `main.n` root: **155 tests passed**, comprising 43 ME
tests and 112 imported library tests, discovered once rather than repeated per
test program. Inventory comparison verified that all 29 original named tests
remain discoverable exactly once, and all 53 moved test/helper bodies were
preserved before formatting. Unicode regeneration and a second formatting pass
are byte-idempotent. The release executable is byte-identical to the pre-migration
build, confirming no production-code or test-only-code leakage.

### Real terminal integration

`python3 tests/terminal.py --binary _bin/me` and the equivalent release command
passed all **33 scenario groups**, including buffer lifecycle, gutter styling,
selected-line duplication, word deletion, file opening and filename completion,
on both debug and release builds:

1. Unsaved named continuation, individual undo, redo across saving/restart.
2. Removal of recovered and newly created unsaved buffers on `:q!`.
3. BOM/tabs/mixed endings/no final newline, unchanged/forced save, invalid input.
4. Live external reload/undo, conflict, missing/reappearing files.
5. Symlink target and symlink/`..` semantics, recovered inode-alias reuse,
   owner/mode/ACL/xattr preservation, save-as and long filenames.
6. Search cancellation, literal replace-all/undo, retained-buffer access,
   save-all unnamed prompting and preservation of partial successes.
7. Non-UTF-8 byte filenames, checkpoint failure/unsafe-quit refusal, recovery,
   and retention of corrupted snapshot evidence.
8. Second-instance isolation, no snapshot writes and safe quit policy.
9. SIGKILL recovery, persisted history, safe signal shutdown and terminal cleanup.
10. Combining/ZWJ presentation, grapheme deletion, resize and retained idle output.
11. Refused/forced kill, all shared views, fallback focus/order, disk preservation,
    no text-undo resurrection and removal from continuation.
12. Current-line gutter emphasis, highlight movement, muted former-line numbers
    and preservation of emphasis in Insert.
13. Repeated selected-line block duplication, one-operation undo, current-line
    fallback with character-selection clearing and mixed-ending fidelity.
14. Ctrl+Backspace CSI-u (`127;5u`, `8;5u`) and legacy WezTerm `0x08`
    events delete previous words or active selections;
    deletion is one undo operation, including when invoked from Insert.
15. Backspace Undo and insertion Redo restore the initiating caret, including
    after restart; legacy v1/v2 snapshots retain history and upgrade to v3.
16. Green Normal/red Insert cursors and status, UTF-8 mode/modified markers,
    correct composite-grapheme RGB, contrast, narrow layouts and resize.
17. Real Tab completion, common-prefix and selectable ambiguity, directory suffixes,
    list-only cancellation, create/open/reuse without discarding unsaved buffers,
    and non-regular/invalid-content refusal.
18. Completion and saving of control/non-UTF-8/whitespace filenames, safe prompt
    presentation across resize, literal trailing spaces, and symlink/`..` resolution.
19. Command-name completion, empty-prefix discovery, safe acceptance, filtering,
    cancellation and handoff to filename completion.
20. Persistent live filtering, zero-match navigation/acceptance, Backspace
    widening, bottom-anchored input across resize, and directory transitions.
21. Second-slash replacement, Y/N/A/Escape confirmation, blocked unrelated input,
    single undo/redo for partial edits, literal slash searches, obsolete-flag
    refusal, Unicode, protected BOM and CRLF fidelity.
22. SIGTERM during confirmation preserves partial unsaved edits and a valid single
    undo/redo unit on continuation recovery, without writing the backing file.
23. Forward search from caret versus `//` document-start origin, prefixed
    replacement/confirmation, undo and escaped literal-slash searches.
24. Real-key counted HJKL movement across graphemes/short lines, `q` line
    selection with counts/repetition, linewise cutting and undo, and literal
    HJKL/q input in Insert and search prompts.
25. Actual keyboard status/DA replies, pending/negative/zero/partial/full states,
    distinct enhanced Ctrl+H and Ctrl+Backspace, release events, legacy ambiguity,
    diagnostic input capture without edits/saves, scrolling/resize, clean Escape
    exit and keyboard-mode restoration.
26. Home-relative dotfile opening/Tab completion and retained buffer history;
    ambiguous live filtering, bare-home/nested directory completion and all save
    forms including completion; spaces/quotes/variables kept literal, explicit
    cwd tilde paths, named-user-like literal filenames and symlink/`..` resolution.
    Native tests cover missing/relative HOME, root/trailing separators and raw
    non-UTF-8 home/suffix bytes, plus safe completion of literal tilde entries.
27. Enhanced cursor press/release pairs move once in every direction; repeat
    events still move. Home/End, Shift selections, delete releases and prompt
    editing use real CSI reports. Diagnostic traces retain cursor repeat/release;
    native editor checks cover counts and release-free message scrolling.
28. Large buffer popup, MRU/current-first order, previous-buffer default, direct
    Enter acceptance, Escape caret preservation, ordered-letter/case-insensitive
    filtering, zero-result Enter/deletion, cursor actions, resize/page scrolling,
    dirty-close refusal and enhanced Ctrl+W associated-text handoff.
29. Buffer access order survives continuation and selects the previous buffer
    after restart. Native checks reject duplicate access IDs and remap close IDs.
30. Full Unicode case folding (ß and sigma), raw/control-byte filename identity
    and safe popup rendering. Native UI checks cover opaque composite clipping,
    Unicode query glyphs and tiny/zero terminal geometry.
31. Multiple CLI files load into buffers while displaying the first successful
    argument. Existing aliases reuse buffers; missing paths remain unwritten.
    Explicit +paths retain recovered work; plain paths reset. Continue after open
    failures; cover spaces, home expansion, raw bytes and unknown flags.
32. Plain CLI files replace an old unnamed snapshot with exactly the requested
    buffers; bare startup restores; +files append/reuse and focus the first path.
    Validate mixed modes, literal leading plus, all-failure erasure, owned-snapshot
    removal failure and terminal restoration. Recovered all-failed +opens stay open.
33. Right-hand preview follows highlighted buffers, not active/disk content.
    Include unsaved text, cancellation/no switching, resize hiding/restoring,
    no-match clearing and unchanged disk bytes. Native tests cover Unicode/tab
    clipping and invariant view selections/MRU across preview paints.

Normal/signal exits compare the actual PTY attributes against startup and check
alternate-screen restoration. Tests use isolated temporary HOME/folders and do
not touch the user's continuation state.

`ldd` verifies no accidental GL/X11/XCB linkage. The executable retains only
existing Nerd runtime/native toolchain dependencies under the explicit temporary
exception; ME has **no direct libc FFI or added runtime library**.

### Latency measurement

The initial MS1 release PTY probe (seven runs each, 80×24, this machine) measured
median startup-to-first-frame **17.1 ms empty / 22.7 ms with 1 MiB**, and
input-to-present **16.2 ms** for both. Reproduce with:

```sh
python3 build/benchmark.py --binary _bin/me-release
```

This measures bytes delivered to the PTY, not emulator paint completion or a
hard real-time guarantee. Complex-grapheme overlays add one simulation step.
Document projection/index rebuilding remains correctness-first, not a claim
about very large-file scalability.

## Nerd fixes — seventeen completed

All compiler changes used dedicated worktrees. Each fix passed the unified full
gate (**72 passed, 0 failed, 2 platform skips**), formatting and isolated installed
compiler smoke checks before integration. A combined-main gate also passed;
the latest record-field context/layout gate includes all earlier fixes.

| Commit | Fix |
| --- | --- |
| `5e1396dd` | Do not materialise void success binders in LLVM or C |
| `e98fc396` | Nested value-`on` leaves its enclosing fallback branch intact |
| `0f6748c2` | Resolve loop headers after enclosing pattern bindings exist |
| `b5894f92` | Unwrap optional/result expected context for enum payloads |
| `a0ab3d25` | Normalise implicit dynamic-array pointer receivers in HIR |
| `ae9e8acc` | Preserve extraction binders in formatted return guards |
| `37a024a3` | Omit unused FFI libraries from executable links |
| `2776f687` | Preserve unterminated string bytes and formatter idempotence |
| `93c8a38a` | Wrap optional/result record fields and preserve enum payload storage layout |
| `98883071` | Reacquire local bindings after generic inference grows semantic tables |
| `5535aaf9` | Preserve empty-string quotes at the formatter wrap boundary |
| `46c711eb` | Accept slice-assignment CST targets and retain structured formatting |
| `30b09d20` | Preserve long source test labels in the fallback formatter |
| `7dc86d12` | Keep recursive/default-call parameter bindings out of caller locals |

Fixes are committed and pushed on their own `agent` branches. With Matt's explicit
approval, local Nerd `main` was merged with the active Linux libc-removal work in
a dedicated worktree. The combined gate passed **75 tests, 0 failures, 2 platform
skips**. Integration `c80d7775` preserves both lines of work and updates the new
Linux native-link call to pass the existing referenced-library policy argument.

The shared `~/nerd` checkout remains on **`remove-linux-libc` at `c80d7775`**;
`just install` runs directly there to install the compiler and matching modules.
The integration is pushed to `agent/integrate/me-file-picker` and
`agent/remove-linux-libc`. Local Nerd `main` includes it; **remote main has not
been advanced**. ME's private `.env` compiler/module override is removed: ordinary
`just` commands now use installed `nerd`. Completed clean worktrees and merged
local temporary branches are removed after retention and process checks.

The subsections below retain the installation evidence at the time of each fix.
Where they mention an earlier private compiler or pending integration, the current
installed status above supersedes that historical split.

### Picker-triggered formatter fixes

Nerd `5535aaf9` preserves an empty string even when its quotes do not fit the
remaining wrap column. The old segment loop emitted nothing for zero-length text,
including function-signature probes, deleting an empty default argument in the
new picker. `empty-string-boundary.f` reproduces the invalid output and checks
retained quotes. Full gate **72 passed, 2 platform skips**, then format/direct
install passed; the commit was immediately pushed to its fix branch and retained
on local `main`.

Nerd `46c711eb` allows `CK_Slice` assignment targets in the CST parser, matching
existing executable slice-copy syntax. Otherwise the entire module silently used
basic token formatting. The existing slice fixture's input is preserved with its
new structured-format expectation, plus an additional bounded/open-ended case.
The full gate passed (**72 passed, 2 platform skips**), as did the final focused
suite and complete frontend rerun (**386 passed, 9 skips**). Formatting and direct
install passed, the commit was pushed immediately and retained on local `main`.

Both direct installs used unchanged active libc-removal `174a4576`, not a silent
branch switch/merge. ME's private compiler contains both fixes. Both clean,
completed worktrees/local temporary branches were removed after commit retention
and process checks. Canonical formatting now reaches slice-copy code in ME's
existing buffer/document/codec/replacement/terminal modules too; native and PTY
regressions cover the formatted sources. No local syntax workaround was added.

### CSI key-action library fix

Nerd `40a30f21` fixes traditional CSI cursor/Home/End/tilde reports losing their
press/repeat/release action subparameter. The parser now shares CSI-u action
extraction; missing action remains a legacy press. Its new native regression
fails on the old parser and passes with the fix (109 terminal/imported tests).
ME's actual-key reproducer inserted at column two instead of one before the fix;
all four directions, repeats, selection, deletion and prompt movement are covered.
ME also guards ordinary UI handlers against decoded releases, while `:keys`
continues to show them. No ME escape-parsing workaround was introduced.

Full Nerd gate: **72 passed, 0 failed, 2 platform skips**; formatting/native rerun
and required direct `~/nerd just install` passed. The user-installed checkout is
still unchanged libc-removal `174a4576`; the fix is pushed on its agent branch,
retained on local `main` and included in ME's private compiler/modules. Integration
into the other agent's branch remains coordinated work. The clean completed
worktree is removed after retaining the commit and checking active processes.

### Keyboard protocol library completion

Nerd `7cd7e0ec` adds public `kitty_flags: ?u32` and `query_complete` capability
fields, queries primary DA after Kitty status, consumes private CSI through its
final byte, and requires appropriate all-key flags before claiming reliable
physical-key/release/associated-text reporting. Native console input is complete
immediately. Zero replies, pending/negative probes, malformed/overflow status and
partial/full flags have native regression coverage; ME PTYs exercise real bytes.
Updated CLI/LSP location fixtures retain exact definition/diagnostic coverage.

The initial full gate exposed stale location expectations after adding public
fields; those were corrected, then the complete gate passed: **72 passed, 0
failed, 2 platform skips**. Formatting and the required direct `~/nerd just
install` passed; that installation remains the unchanged libc-removal checkout
`174a4576`, not this library revision. The feature commit is pushed on its agent
branch and retained on local `main`; its clean completed worktree was removed.
ME's private validated compiler/modules include it. The existing Escape-timeout
and bracketed-paste gaps are not claimed fixed by this scoped protocol audit.

The investigation initially described as “pointer slice assignment” was the
implicit receiver normalisation bug above. Typed expression-function return
annotations were unsupported syntax, not another compiler bug; no workaround or
spurious compiler patch remains.

## Explicit remaining limits / later milestones

- No mouse, desktop clipboard integration, repeat
  recording, configuration or Nerd language intelligence.
- Legacy `std.term` Escape ambiguity currently has 100 ms Linux resolution;
  bracketed-paste boundaries are not exposed. Paste from a terminal in Insert.
- Unicode widths vary by terminal/font; the local full-grapheme bridge is a
  candidate for a proper standard-library cell API, not an extra framework.
- Cached full document projection/indexes rebuild on edits. Incremental indexing,
  asynchronous services and wider large-file benchmarks remain future work.
- Ordinary rename-based saving cannot remove the final race with an uncooperative
  external writer; this is documented rather than claimed as transactional.
- Provisional implementation answers are in design §24, not presented as newly
  agreed user requirements. Further UX changes remain open to feedback.

### T4 compiler regressions

`30b09d20` fixes fallback formatting of long test labels; structured formatting
already preserved them. `7dc86d12` fixes LLVM lowering that rebound recursive
callee parameters into the caller, causing incorrect values and release-mode
SSA dominance failures. Omitted defaults now use temporary binding tables;
explicit calls do not seed default bindings. Dense regressions cover recursion,
conditional string slices and dependent defaults.

Both fixes passed the full Nerd gate (72 passed, 0 failed, 2 platform skips),
formatting and the required `just install` directly in `~/nerd`. They are backed
up on `agent/fix/format-fallback-test-label` and
`agent/fix/me-file-picker-toolchain`; local Nerd main was then `7dc86d12`. Remote main
has not been advanced. At those direct installations the shared checkout was on
`remove-linux-libc` at `174a4576`. Matt then authorised integration with that
branch. The combined integration
`c80d7775` passed 75 tests with 2 platform skips and is installed directly from
`~/nerd` on `remove-linux-libc`, with matching modules.


### T5 compiler regression: nested numeric operand widths

The final pane-status native assertion uses `22 * 80 + x`, with `x: usize`.
Nerd accepted it but emitted an i32 product as an operand of an i64 addition.
Fix `8f62716b` re-infers whole untyped operands from their concrete sibling's
numeric type, retaining nested operation widths and literal validation. Its
regression covers indexing, both operand orders, wide products, comparisons,
signed/narrow integers and floats, including LLVM and C output.

The full Nerd gate passed **75 stages, zero failures and two platform skips**;
formatting and the focused regression passed. The fix was committed/pushed on
`agent/fix/literal-expression-width`, fast-forwarded into local `main` and the
existing `remove-linux-libc` checkout, and pushed to remote `remove-linux-libc`.
Remote Nerd `main` retains its separate history; no force push or unrelated merge
was performed. Required installation runs directly in `~/nerd` on that libc
branch at `8f62716b`, with matching installed modules. The completed fix worktree and local temporary
branch were removed after verifying clean state, retained commits and no users. ME retains the original assertion without a
compiler workaround.


## Pane feedback and exit cleanup (T5a)

Matt corrected the split naming after using T5. Space w h now arranges panes side
by side, while Space w v stacks panes above/below. Automatic splitting and stored
v4 geometry are retained. Internal requests use Rows/Columns rather than divider
directions; menu/help labels describe the arrangement explicitly.

The focused pane's full background is slightly brighter (`#1d2532`) than inactive
panes (`#171d27`). Text, blank space and deferred graphemes follow that palette;
caret/selection/search accents and global overlay surfaces retain theirs. Native
rendering checks switch focus and inspect blank cells and composite glyph colours.
The corrected pane controls pass their focused debug PTYs and a rendered preview
has been visually inspected.

The shell-input leak was reproduced with queued Enter-release and mouse reports
after :q. Nerd std.term previously restored canonical/echo mode without discarding
the bytes still queued for the application. Fix `68c2f47d` disables reporting,
drains until 25 ms quiet (100 ms input-drain bound), then uses TCSETSF to restore
mode and atomically discard unread input. Public explicit raw-mode restoration
keeps its previous immediate behaviour. Linux PTYs cover queued and delayed
reports, continuous-input bounds, original attributes and fresh next-shell input
on LLVM/C debug/release. ME's new exit group covers :q, :q! and SIGTERM.

Nerd's full gate passed **77 stages, zero failures and two platform skips**;
formatting, focused checks and Python compilation passed. The commit is pushed
on `agent/fix/terminal-input-cleanup` and `remove-linux-libc`, integrated into local
main and installed directly in ~/nerd on that libc branch with matching modules.
Its clean completed worktree/local branch were removed after confirming commit
retention and no process users. ME's exit group passes with the installed fix.

The new pane-colour assertion exposed a second Nerd bug: a loop's discarded-value
context suppressed nested on-expression values in assertion operands. Fix
`2b3f6987` uses required-value evaluation for both condition and explicit message.
Its regression covers conditional operands/messages inside loops and checks that
they are evaluated once. The full gate passed **77 stages, zero failures and two
platform skips**, including all C generation checks. Formatting passed. The fix
was pushed on `agent/fix/loop-on-values`, fast-forwarded into local main and the
existing `remove-linux-libc` checkout, pushed on that branch, and installed there
directly with matching modules. Remote Nerd main retains its separate history.
The clean completed worktree/local branch were removed after verifying retained
commits and no process users. ME retains the original colour assertion; no
compiler workaround was introduced.


T5a final ME validation with the installed Nerd compiler/modules at `2b3f6987`:
**166 native tests** (54 ME across 19 modules + 112 imported), all **41 debug and
41 release terminal groups**, formatting/type checking, a byte-idempotent second
formatting pass, Python compilation and diff checks passed. The original colour
assertion compiles and verifies both backgrounds, focus changes and deferred
Unicode glyph colours. The exit group verifies clean following-shell input for
normal quit, forced quit and SIGTERM; existing recovery/mode/resize tests remain
green. A rendered pane preview was inspected. Required release installation
follows ME commit/push, with installed exit/pane/leader smoke checks. No direct
libc usage, new external dependencies, private compiler override or ME escape
handling workaround was introduced.


## Ctrl+W pane-close correction (T5b)

Ordinary Ctrl+W now closes the focused pane using Space w c's operation, retaining
its buffer and unsaved work. It keeps the last pane open and preserves other
panes' buffers and navigation. Picker Ctrl+W still removes the highlighted saved
buffer without leaving the popup; :kill[!] remains explicit buffer deletion.
The command is named ClosePane throughout keyboard dispatch.

Verification: 167 native tests (55 ME + 112 imported), all 42 debug terminal
groups and eight focused release pane/buffer-picker groups passed. The new PTY
regression first reproduced a three-pane layout retaining the closed pane and
duplicating a surviving buffer. It now verifies legacy/enhanced close events,
shared unsaved work, the final pane and reopening a retained buffer. Formatting
is idempotent; type checking, Python compilation and diff checks passed. A final
prompt-cancellation preservation passed native and focused release checks.
Commit/push and required release installation follow, with installed pane-close
and picker-deletion regression checks.


## New unnamed buffer shortcut (T5c)

Ctrl+N creates/focuses a fresh unnamed buffer in the current pane and enters
Insert from either editing mode. Existing buffers and unsaved work remain intact;
other panes keep their buffers/views. Active command/search prompts cancel first;
popup/leader/confirmation input keeps its scope. Both legacy 0x0e and enhanced
reports work, with paired text suppressed and releases ignored. Counts error
without creating a buffer. New buffers use normal continuation and independent
history.

Native coverage exercises Normal/Insert creation, preserved unsaved/shared work,
paired reports, releases, unsupported counts and prompt cancellation. The PTY
scenario verifies a split pane, multiple new buffers, filename save, unchanged
original disk content and restoration of all unsaved buffers after restart.

Verification: 168 native tests (56 ME + 112 imported), all 43 debug terminal
groups and the focused release new-buffer scenario passed, alongside type
checking, idempotent formatting, Python compilation and diff checks. Required
commit/push and release installation follow, with the installed Ctrl+N scenario
checked afterwards.


## Explicit repeat recording and playback (T6)

Normal [ begins a draft, ] finishes and . replays the completed sequence. The
active pane shows REC; Insert brackets/dots remain literal. One session-owned
semantic recipe supports editing/navigation in the current buffer, with mode and
selection transitions, Unicode text and internal clipboard commands. The completed
recipe can be replayed in another buffer but is not stored in continuation.
File/pane/buffer/search/Space operations are refused during recording. See design
§32 for delivery policies, correction semantics, external-change cancellation and
memory/action bounds.

Recording retains per-operation undo; corrections disable/restore captured edits
and their positioning, with pre-recording undo refused. Playback reports every
mutation to shared views, then groups appended history into a single replacement
record with UTF-8 scalar boundaries and invoking caret hints. The normal codec
already stores this history. Partial failures retain one undoable result and
identify the failing step. Navigation-only playback preserves a redo branch;
zero-net playback still marks undo/redo history-position changes for checkpointing.

Native regressions cover corrected recipes, undo/redo positioning and branches,
owned Unicode payloads, literal delimiters, shared-view adjustment, recovery,
BOM/CRLF grouping, partial failures, zero-net history, scope/count refusal,
external cancellation and escaping the action limit. Two new PTY groups exercise
actual legacy/enhanced input, the REC marker, multiple buffers/panes, grouped
undo/redo through restart, session-only recipe storage and partial failures.

Verification: 176 native tests (64 ME + 112 imported), all 45 debug and 45 release
PTY groups, idempotent formatting, type checking, Python compilation and diff
checks passed. Final guards (including single-count refusal and zero-net history)
have native coverage, and the final repeat/count scenarios passed on both debug
and release executables. Commit/push and required installation follow, with both
repeat PTY scenarios checked against the installed binary.


## Normal d deletion (T7)

At T7 delivery, Normal d aliased the existing Delete command for a selection or
one forward grapheme. T8 below supersedes unselected d with a pending command;
selected d stays immediate, retains Normal and leaves the clipboard intact. Insert/prompts/picker queries
retain literal d. Existing EOF/line-ending handling, undo/redo, shared-view edits
and semantic repeat apply without a separate mutation path.

Verified 177 native tests (65 ME + 112 imported), the focused Normal d PTY group
on debug/release, formatting/idempotence, type checking, Python compilation and
diff checks. Native coverage includes reversed selections, Unicode graphemes,
clipboard preservation, history, EOF, repeat and literal Insert/prompt text. PTY
coverage adds actual key input, word selection, save, undo/redo, grouped repeat,
Insert d, EOF and unsupported counts. Required commit/push and installation follow,
with an installed-binary deletion smoke check.


## Pending d and counted dd (T8)

Matt clarified that d deletes an existing selection immediately, otherwise it
waits for a second d. dd deletes the caret's line; 3dd deletes three, with counts
clamped at EOF. An explicit count starts line deletion even with an existing
selection. The status shows pending d/count; Escape cancels without mutation.
Invalid continuations cancel with an error and consume their associated text,
so rejected enhanced Ctrl keys cannot leak a second action. Insert/prompts/picker
queries retain literal d.

DeleteLines(count) executes one edit with normal undo/redo, shared-view adjustment,
clipboard preservation and repeat capture/playback. Whole line endings and the
preceding separator of a final unterminated/trailing empty line are handled as
logical line deletion. The BOM remains. Native and PTY coverage exercises counts,
selections, prefixes/releases/cancellation, enhanced paired events, CRLF, Unicode,
BOM/EOF/empty buffers, history, shared panes and semantic replay.

Verification: 180 native tests (68 ME + 112 imported), all 47 debug and 47 release
terminal groups, and final focused deletion checks on both builds passed. The
explicit-count/selection refinement is covered natively and in those final PTYs.
Formatting is idempotent; type checking, Python compilation and diff checks passed.
Required commit/push and release installation follow, with installed deletion,
selection and word-deletion regressions checked afterwards.

## Future modes milestone recorded (T9)

Queued **Modes M1: foundation and Markdown**, with file-type modes controlling
LSP, formatting, syntax highlighting, indentation and related provider choices.
Add status LF/CRLF and recognised file type in that milestone. Customisation,
recognition, provider/lifecycle and Markdown feature details remain open before
implementation; no mode or status services are added by T8. See design §35 and
questions. Later modes milestones remain unscoped.


## Recording cancellation and clearing (T10)

Ctrl+G cancels the unfinished draft in Normal or Insert, keeping edits, the current
interaction state and the previous completed macro. It clears pending counts and
delete prefixes, ignores key releases and consumes paired text once. Both legacy
control-byte and enhanced physical-key input work. `[]` clears the completed macro.

The command prompt is available during recording for :q/:q!/:wq. These cancel the
draft and keep ordinary continuation/save/discard semantics; terminal signals use
the same cancellation path. An unsuccessful quit/save attempt also cancels only
the draft. Other : commands are still guarded pending command-playback support.
Completed-macro persistence, general : playback, save-as confirmation and Insert
Backspace remain separately tracked agreed follow-ups.

Verification: 181 native tests (69 ME + 112 imported), all 48 debug terminal
scenarios, release cancellation and both existing repeat PTYs passed. Formatting
is idempotent; type checking, Python compilation and diff checks passed. Required
commit/push and release installation follow, with installed cancellation checked
afterwards.


## Backspace preserves Insert (T11)

The legacy 0x08 Backspace report uses DeleteWordBack, which previously forced
Normal before deleting. Remove that state transition so ordinary and word
Backspace preserve the current interaction state, including no-ops. Existing
word/grapheme boundaries, selection deletion, prompt handling and history remain.
The revised policy supersedes word deletion's earlier Ctrl-command mode rule.

The new PTY regression fails on the previous installed release at legacy 0x08.
It passes with the fix across ordinary, legacy and enhanced reports, paired text
and releases, empty buffers, immediate continued typing, recorded playback and
one-step replay undo. Existing native Unicode/selection/history cases now assert
state preservation and explicitly check Normal too.

Verification: all 181 native tests, four focused debug and four release terminal
groups (Backspace, word deletion, repeat recording and repeat failure), type
checking, idempotent formatting, Python compilation and diff checks passed.
Required commit/push and installation follow, with installed Backspace checked
once more afterwards.


## Backspace selection rules and legacy reports (T12)

T11 fixed the mode transition but retained two incorrect deletion behaviours.
Backspace now does nothing in Normal without a selection, preserving text, caret
and history. With a selection it deletes that selection in either state. Legacy
0x08 now means ordinary Backspace, matching 0x7f: Insert deletes backwards rather
than deleting a word. Explicit enhanced Ctrl+Backspace retains word deletion in
Insert and selection-only deletion in Normal. Interaction state is preserved.
Existing Insert Tab-space grouping and line-join behaviour remain agreed policies.

The new terminal regression fails against T11's installed release on Normal
Backspace without a selection. Extended tests cover both legacy encodings,
enhanced reports with associated text/releases, Normal and Insert selections,
empty-buffer no-ops, continued typing, recording/playback and grouped undo.
Native cases also assert no history for Normal no-ops and exercise Unicode words,
graphemes, selections, BOM/line endings and prompt editing.

Verification: all 181 native tests and six focused debug plus six release terminal
groups passed. Formatting is idempotent; type checking, Python compilation and
diff checks passed. Required commit/push and release installation follow, with
both installed Backspace groups checked afterwards.


## Existing save-as confirmation (T13)

:w/:ww to a different existing target now ask File <file> exists - save? (Y/N).
Relative, home-relative and absolute paths share Workspace.save_target resolution
and same-inode detection. Y approves a write and reassociation; N/Escape preserve
the buffer path and target. :w! still explicitly forces overwriting. :wq resumes
only after successful approval, remaining open after cancellation or errors.

Confirmation owns path, target baseline/metadata and source revision across
frames. Unknown/modified keys and releases cannot approve or edit. Revalidate the
source and target at approval, then carry expected metadata and bytes through the
atomic writer's existing write-time checks. Changed/replaced/removed/retargeted
files require review/retry. Background messages cannot hide the pending question.
Existing save conflict, atomic replacement, ACL/attributes and symlink rules remain.

Verification: 181 native tests and six debug plus six release terminal groups
passed. Native atomic-writer tests exercise approved overwrite, stale identity and
incorrect baseline refusal. PTYs cover path variants, spaces, completion, unnamed
buffers, N/Escape/Y, input isolation/releases, reassociation, aliases/symlinks,
changed source/target, :ww/:w! and :wq. Type checking, idempotent formatting,
Python compilation and diff checks passed. Required commit/push and installation
follow, with installed confirmation checked afterwards. T14's :q refusal follows
as separately requested work.


## Restore snapshot-based :q (T15; T14 withdrawn)

Matt withdrew the unsaved-buffer quit refusal delivered in 14e9410 after recalling
snapshot recovery. Restore the previous :q checkpoint-and-exit behaviour, including
unsaved named/unnamed/hidden buffers. Checkpoint failures and unsafe non-persisting
sessions still refuse exit. Macro draft cancellation and :wq/:q! semantics remain.
T13's save-as overwrite confirmation is retained.

Restore the original interactive-q recovery tests and normal PTY teardown instead
of T14's signal-based fixture teardown. Source, terminal tests, README and design
match the pre-T14 save-as delivery (176716e); task records retain the withdrawal.

Verification: 181 native tests and nine focused debug plus nine release terminal
groups passed, covering snapshot recovery, unnamed work, macro cancellation,
checkpoint failures, non-persisting sessions, overwrite confirmation and :wq.
Type checking, idempotent formatting, Python compilation and diff checks passed.
Required commit/push and installation follow, with installed recovery and
confirmation checked afterwards.


## T9 activated: file-type modes foundation and Markdown

Matt moved T9 to the current priority after the snapshot-based :q restoration.
The remaining macro-persistence and command-playback fixes stay queued. No mode
implementation is claimed yet: design §35 requires agreement on the interfaces
and provider/Markdown checklist first.

Inspected current status rendering, document/revision ownership, indentation,
line-ending selection, process/discovery facilities and standard-library inventory.
Prepared an explicitly proposed design covering buffer-owned analysis shared by
panes, registry/configuration, recognition/save-as updates, Markdown support,
status labels, provider lifecycle and verification. Configuration storage, initial
provider execution and status choices have been put to Matt. All unresolved
choices remain labelled as proposals. Existing source and installed behaviour are
unchanged; this is an activation/design update.


Activation verification: documentation changes only. Checked the updated README
section link and diff formatting; application sources and tests are unchanged.
No runtime tests were needed for this design update. Required commit/push and
release installation follow. T9 remains active with design choices pending.


## T9 first delivery: built-in Markdown support

Matt requested Markdown implementation. Added `src/modes.n` for file-type labels,
case-insensitive final-extension recognition (.md/.markdown) and indentation
fallbacks. Other/unnamed files remain Plain Text. Recognition derives from the
buffer path, including restored and successfully renamed buffers; failed or
cancelled save-as retains the association and mode.

`src/markdown.n` analyses source into sorted byte ranges for headings, quote/list
markers, rules, code, emphasis and links/images. Fence state crosses lines,
retaining delimiter size/type and quote depth. Inline lookahead is bounded.
This is a lightweight source highlighter, with simplified nested containers and
nested inline constructs, rather than full CommonMark parsing. It never rewrites
or hides text and does not parse embedded languages. Each document entry owns one
revision-keyed analysis shared by its panes. Edits currently rebuild the whole
source; unchanged paints reuse it. Selection/search/caret colours keep priority.

Document refresh counts LF and CRLF alongside its existing line index. Per-pane
status adds the recognised type and LF/CRLF/MIXED/NONE at width >=72; narrower
panes prioritise existing information/warnings. Derived data is not serialised,
so no snapshot-format migration is needed. Existing Enter ending selection is
retained and can now use the counts without rescanning. Lone CR remains a byte,
not a line separator. Markdown's indentation fallback is two spaces, Plain Text's
four, with the existing detection heuristic retaining precedence. Enter keeps its
current behaviour without automatic indentation or list continuation.

T9 remains active: custom configuration/schema, recognition overrides and
LSP/formatter providers are still open. No external provider was installed.
The sole agreed-task PanelCraft panel tracks this partial milestone delivery.

Native coverage includes recognition with raw path bytes, Unicode/CRLF range
boundaries, block/inline syntax, malformed/adversarial delimiters, fence/quote
state, edits/undo, line-ending labels, shared panes, selection/search/caret
priority, horizontal scrolling and narrow layouts. Three new PTY scenarios cover
real rendering, unchanged file bytes, shared editing/undo, snapshot restoration,
save-as success/failure/cancellation and indentation detection/fallbacks.

Verification: all 187 native tests (75 ME + 112 imported), all 57 debug terminal
groups and nine focused release groups passed. Final Markdown debug/release
checks passed after adding tab-indented code recognition; the final CRLF lexer
fixture also passed all three lexer tests. Type checking, idempotent formatting,
Python compilation, UTF-8 source validation and diff checks passed. Required
commit/push and release installation follow, with installed Markdown checks
and release-binary identity checked afterwards.


## T9 follow-up: optional line metadata and incremental Markdown

Matt confirmed that line metadata must be entirely optional, selected incremental
highlighting next, and queued Nerd mode/LSP support afterwards (T16).

`src/line_metadata.n` records unchanged prefix/suffix line counts from document
TextChange notifications. Observation is optional, retains no text and allocates
no heap storage. Ordinary edits, forward-history extensions, undo and redo supply
their changes before projection/index rebuilding. Whole loads/restoration and
revision discontinuities invalidate conservatively. Batched hidden-buffer edits
accumulate against the last analysed revision without rescanning source for
prefix/suffix matches.

Document entries now hold optional typed Markdown analysis. Plain Text has no
line rows or observer; analysis is attached lazily and released when leaving
Markdown, including successful save-as. Snapshot data remains unchanged, and
restoration reconstructs analysis on demand. `src/syntax.n` separates shared
output categories/spans from the Markdown analyser. Views retain presentation
geometry, selections and caret state; split panes share one analysis.

Each Markdown line stores entering/leaving fence/quote/paragraph state,
line-relative spans and a setext dependency flag. Analysis restarts one line
before an edit and propagates until an unchanged suffix has matching state.
Line-relative spans survive line insertions/deletions. Ordinary edits retain the
row allocation; line-count changes transfer retained rows into a resized table.
Setext presentation consults the following line rather than destructively
replacing base spans, so removing an underline restores the prior highlighting.

This is incremental lexing, not a syntax tree or complete CommonMark parser.
Document projection/index rebuilding and row-table movement on line-count changes
remain linear. The existing simplified Markdown language coverage is retained.

Native verification compares incremental rows/states/spans and presentation with
fresh full analysis through 240 deterministic edits, batching, line splits/joins,
fences, Unicode/BOM, CRLF, undo/redo, loads and mode detachment/reattachment.
A character edit in a 201-line document analyses two lines; an unclosed fence
correctly propagates through the suffix. Repainting is cached and preserves gap
position/revision. Real terminal coverage adds shared-pane fence/setext changes,
undo, correct source bytes and restored colours.

Verification: all 189 native tests (77 ME + 112 imported), all 58 debug terminal
groups and 13 focused release groups passed. Release coverage includes all four
Markdown groups, recording/playback, panes, line deletion and recovery. Type
checking, idempotent formatting, Python compilation, UTF-8 source validation and
diff checks passed. Required commit/push and release installation follow, with
all four installed Markdown scenarios and release-binary identity checked afterwards.

## T16 first delivery: Nerd highlighting and live diagnostics

Matt requested starting Nerd support after incremental Markdown. `.n` now selects
Nerd with a four-space indentation fallback. `src/nerd_syntax.n` is a stateful
source lexer with line checkpoints for strings, triple strings, packed integers
and nested interpolation. It reuses optional edit observation and unchanged
prefix/suffix convergence; panes share the buffer cache. Plain Text keeps no
cache. This is lexical highlighting rather than semantic tokens or syntax trees.

`src/nerd_lsp.n` starts the installed `nerd lsp` from PATH for named Nerd buffers,
using a non-blocking syscall-only bidirectional child transport. It synchronises
open/close/full-content changes, independently of syntax metadata. Protocol input,
queues, JSON and diagnostics are bounded. `src/json.n` is a local strict UTF-8 JSON
reader with checked escapes/surrogates and duplicate-key rejection; library
candidates are documented separately.

Installed Nerd publishes versionless diagnostics synchronously from a sequential
message loop. A following documentSymbol request acknowledges each change batch;
results are shown only if all open named Nerd path/identity/revision snapshots still match.
Editing any dependency invalidates the displayed batch immediately. This barrier
is deliberately Nerd-specific. Gutter markers and wide status E/W counts show
current results; `:diagnostics` shows details with explicitly labelled UTF-16
columns. `:lsp-restart` retries after crashes, malformed input or timeouts. Editing
stays available. Ordinary teardown attempts shutdown/exit with bounded waiting,
then kills/reaps unresponsive providers; parent death also terminates the child.

Compiler priority interrupted implementation three times, each independently
reproduced and fixed without ME workarounds:

- `14495576`: permit mutable indexed targets in compound assignment. Regression
  covers arrays, slices, pointers, dynamic arrays and arithmetic/bitwise/logical
  updates, including C at -O0/-O2. Full Nerd gate: 77 passed, 0 failed, 2 skips.
- `cdfd9182`: restrict box type-argument recognition to symbol references. A field
  AST base index had been incorrectly read as an interned symbol handle, making
  unrelated code changes turn array indexing into an unknown-type error. The
  collision fixture fails on the old compiler and passes both backends. Full
  Nerd gate: 77 passed, 0 failed, 2 skips.
- `4b373877`: packed literals could confuse source-test discovery, body boundaries
  and main replacement, silently omitting the JSON and lexer tests. Added command
  regressions for quote/brace/comment/escaped literals, helper blocks and main
  replacement. Full Nerd gate: 77 passed, 0 failed, 2 skips. The installed
  one-test quote reproducer now passes, and ME inventory includes all 195 tests.

The validated fixes are backed up on their feature branches and
`agent/remove-linux-libc`, integrated into local Nerd `main`, and installed
**directly from `~/nerd` on `remove-linux-libc` at `4b373877`**. The feature
backups are `agent/agent/fix/indexed-compound`, `agent/agent/fix/address-inference`
and `agent/agent/fix/test-packed-literals`. Remote Nerd `main` remains
unchanged. Completed dedicated worktrees and local temporary branches are removed.

Completion, hover, navigation, formatting and configurable provider/recognition
policies remain subsequent T16/T9 work. No Markdown provider or configuration
schema has been selected.

Verification: all 195 native tests (83 ME + 112 imported), all 62 debug terminal
scenario groups and eight focused release groups (Nerd and Markdown) passed.
Native coverage includes full/incremental comparison through 200 deterministic
Nerd edits with undo/redo, mode-cache switching, bounded JSON/framing, stale
acknowledgements, reused revisions after reopening, and diagnostics without syntax
metadata. Terminal checks cover the real installed server, fragmented/delayed
responses, Unicode/escaped file URIs, crashes, malformed headers, restart, stopped
provider teardown, shared panes, source fidelity, save-as and recovery. Type
checking, idempotent formatting, Python compilation, UTF-8 and diff checks passed.
The completed change is committed/pushed and installed at task completion;
installed ME Nerd scenarios and release-binary identity are checked afterwards.

## T17 — Normal initial state, intelligent indentation and character cuts

Matt requested always-Normal startup, intelligent indentation and `x` cutting a
character when no selection exists. `Workspace.add_empty`, opening and snapshot
restoration now normalise interaction state consistently, including empty/BOM-only
files, Ctrl+N and replacement buffers after killing the last buffer. Existing
views keep their state when merely focused. Snapshot compatibility is unchanged.

`src/indentation.n` provides whitespace and Markdown prefix policies. Enter and
`o`/`O` copy leading whitespace, retaining tabs and local LF/CRLF inference. Nerd
uses cached lexer styles/state for delimiters, matching-pair line splits and
outdenting closing delimiters typed after leading whitespace; literal strings
and comments do not act as code. Markdown continues lists/quotes/tasks, increments
new ordered items, clears new task checkboxes, and ends empty items. Code blocks
receive whitespace continuation only. Initial defaults are documented in design
§36; general mode configuration, comprehensive Markdown nesting and AST formatting
remain outside this slice. Terminal paste still lacks boundary events; its Enter
events trigger indentation, while internal clipboard paste preserves literal bytes.

Generated indentation is part of one edit/history record, with before/after caret
hints and normal notifications to other views. Tests cover splitting inside
leading whitespace, CRLF, tabs, matching pairs, strings/comments, empty items,
undo/redo and shared-view positions. `x` constructs a single-grapheme selection
when needed, preserving existing selection/clipboard semantics. Unicode emoji
clusters and CRLF remain indivisible; EOF preserves clipboard and history.

Existing native/terminal fixtures now enter Insert explicitly where required.
Fatal-startup terminal checks wait for process termination instead of assuming
it has completed within the initial 250 ms drain, avoiding a load-sensitive race.

Verification: all 199 native tests (87 ME + 112 imported), all 64 debug terminal
scenario groups, and five focused release groups passed. Release checks cover
Normal startup/character cuts, intelligent indentation, Ctrl+N, startup policies
and Insert Backspace. The original release startup timing assertion failed under
load; waiting for process termination fixed the test and the rerun passed. Type
checking, idempotent formatting, Python compilation, source UTF-8 and diff checks
passed. Required commit/push and release installation follow, with the two new
installed scenarios and binary identity checked afterwards.


## T18 — Nerd formatting on save

Nerd-mode saves use the installed `nerd format` on a private temporary copy,
independently of LSP availability. All save commands, clean Nerd buffers and
save-as into `.n` share the same path. Conflict/overwrite checks precede execution;
source revision and target metadata/content checks precede atomic commit. Only a
successful durable save updates buffer text, path and baseline. Formatting adds
one undo unit and maps shared-view selections to safe grapheme boundaries near
their original non-whitespace source characters.

Formatting ME's large editor module takes about 15 seconds, so the implementation
uses an asynchronously polled child, not a short blocking wait. The child has
isolated standard descriptors, parent-death handling and a 30-second deadline;
cancellation/timeout kills and reaps it and removes private temporary files.
Editing the source cancels a pending save; save-and-quit tracks every buffer's
revision and the document set, serialises saves, and waits to exit. Quitting or
killing buffers cancels outstanding work. Missing, failing, invalid-output and
stale saves leave edits and the destination intact. Plain Text/Markdown saves
continue preserving bytes; Nerd owns its resulting layout and endings.

A confirmed Nerd bug took priority: a raw string returned from `?string\string`
passed semantic checking but LLVM generation skipped the inner optional wrapper,
producing invalid IR. `nil` also failed to construct a result's optional payload.
Nerd fix `e8f194a5` recursively lowers each selected wrapper payload. The reduced
regression covers presence, absence, errors, forwarding, scalar/string returns
and local initialisers on LLVM and C. Full Nerd gate: 77 passed, zero failures,
two platform skips. Formatting passed. The fix is backed up on Nerd's
`agent/fix/optional-result-return` and `remove-linux-libc` remote branches,
integrated into local Nerd main (remote main unchanged), and installed directly
with `just install` in `~/nerd` on `remove-linux-libc` at `e8f194a5`. The installed
compiler matches that release binary and runs the reduced reproduction. Its clean,
merged temporary worktree/local branch were removed after process/ancestry checks.

ME verification: all 201 native tests (89 ME + 112 imported), all 68 debug
terminal scenario groups, and eight focused release groups passed with the
installed compiler. The debug run and its corrected picker/tail rerun cover all
68 groups; older Nerd picker expectations were updated for the formatter's
trailing newline. Release checks cover all four new formatter groups, file and
buffer pickers, intelligent indentation and standard-harness save-as confirmation.
A custom confirmation runner's longer temporary prefix wrapped the expected
question; the standard harness passed. Formatting is idempotent; type checking,
Python compilation, UTF-8 and diff checks passed. Tests exercise actual installed
formatting, clean saves, save-as mode changes, undo, shared positions, isolated
failure/timeout, missing Nerd, overwrite cancellation/approval, target changes,
stale-save cancellation, responsive typing and save-and-quit continuation.
Required commit/push and release installation follow. Installed formatter smoke,
large-module responsiveness and binary identity are recorded on the sole panel.


## T19 — Formatting undo and recovered history verification

The existing format record already owns complete before/after document bytes.
Keep it within ordinary document history, including continuation persistence;
no separate snapshot files, exit-time deletion or diff-storage redesign are
introduced. README and design §38 explain undoing formatting, saving again and
retaining both undo and redo through ordinary quitting.

The new native workspace regression mixes four ordinary edits with two actual
installed-Nerd formats. It checks exact states across changing byte offsets,
UTF-8 comments, CRLF conversion and final-newline insertion. Checkpoint/restore
at all seven applied positions, including a wholly undone stack, then traverse
both undo and redo chains for each recovered document. Disk bytes and saved
baseline remain unchanged. An unchanged save preserves redo; reformatting after
undo creates a new format record, replaces the redo suffix and keeps earlier
edits undoable.

The terminal regression edits numeric text before/after real asynchronous
formatting, undoes/redoes the complete live sequence, and restarts at each of
its five history positions. Checkpoint text, applied/count fields, baseline and
disk bytes are asserted exactly. The fixture explicitly moves from the formatter's
new trailing blank line before making its later code-line edit; the initial
fixture's append targeted that blank line rather than its intended code line.

No runtime history-alignment bug surfaced. All 202 native tests (90 ME + 112
imported) and four focused terminal groups on both debug and release passed:
formatting history, formatting save, continuation recovery and undo carets.
Type checking, idempotent formatting, Python compilation, UTF-8 and diff checks
passed. The rebuilt release is byte-identical to the prior installed executable,
confirming this change adds regression coverage/documentation. Required commit,
push and installation follow; installed history/restart checks and final revision
are recorded on the sole task panel.

## T20 — Go-to-definition and cursor navigation history

Normal `g` is a pending go-to prefix and `gd` requests a definition from the
installed Nerd LSP. Escape cancels; unsupported suffixes/counts are rejected.
Alt+Left/Right traverse session-owned jump locations. Requests and history
commands are semantic commands, so existing macro recording guards apply.

The first delivery changes the current pane, reuses unsaved/open documents and
retains views in other panes. Preflight paths, file kind, UTF-8 and UTF-16 target
positions before mounting a destination. Whole graphemes and the hidden BOM
preamble remain protected. Accept Location, Location arrays and LocationLink
arrays, taking the first location. A request has a ten-second deadline; starting
or unsynchronised providers report that `gd` can be retried. Source/view identity,
revision, caret/selection, interaction state and every open Nerd dependency guard
responses. Escape cancels an outstanding request. Failed/cancelled/stale/no-op
jumps retain history; ordinary movement adds no entry.

History owns at most 256 absolute-path/line/UTF-16 locations for this session.
Back/forward restores the position actually left, including local movement.
Successful new jumps prune the forward branch. Locations are saved coordinates,
clamped to valid lines and graphemes after edits, rather than edit-tracking marks.
They can reopen a closed named file; they are not persisted in continuation.

Native coverage checks UTF-16/BOM/CRLF/graphemes, history branching/bounds,
protocol result shapes/errors/cancelled IDs, pending-prefix handling and unsaved
buffer reuse without changing another pane. Terminal coverage checks the real
Nerd server, cross-file/reused targets, exact back/forward positions, history
branching, encoded file URIs, delayed replies across movement/editing/Escape,
missing/no-result targets and unchanged disk bytes. All 208 native tests and all
71 debug terminal groups passed before the compiler update; final real-Unicode,
release and installed checks are recorded below when complete.

The Unicode audit exposed a confirmed Nerd LSP bug: default UTF-16 positions
were treated as byte columns. A dedicated `~/nerd-lsp-utf16` worktree fixes the
protocol conversion while retaining compiler byte spans. Protocol fixtures also
exposed escaped surrogate pairs being decoded separately as invalid UTF-8; the
same fix combines pairs, emits four-byte UTF-8 and rejects unpaired surrogates.
Regression coverage includes definition/hover, rename/references, document
symbols, semantic tokens, incremental edits and diagnostic ranges. Full compiler
validation, direct installation from the existing `remove-linux-libc` checkout
and final revisions follow; no ME workaround or private compiler is used.

T21 records the explicitly agreed later rename, word/brace navigation and labelled
find. The find is a presentation overlay with monochrome surrounding buffer text,
one-character labels or two-character labels when needed; it never rewrites the
buffer. Remaining interaction choices stay open in design §40/questions.

Nerd `428d6826` passed the complete gate: 77 passed, zero failures, two skips,
including both compiler profiles and LLVM/C optimisation levels. `just format`
passed without changing the validated diff. Pushed to
`agent/fix/lsp-utf16-positions`, fast-forwarded local Nerd `main` and the clean
`remove-linux-libc` checkout from `e8f194a5`, and pushed `agent/remove-linux-libc`.
Remote Nerd `main` remains unchanged. `just install` ran directly in `~/nerd` on
`remove-linux-libc`; its binary matches `~/.local/bin/nerd` and the installed
Unicode protocol fixture passed. After checking cleanliness, ancestry and process
use, removed the completed worktree and merged local temporary branch. Only
`~/nerd` remains. The gate summary is retained locally under `_tmp`.

Final ME checks with the updated installed compiler passed: 208 native tests
(96 ME + 112 imported), type checking, idempotent formatting, Python compilation,
UTF-8 and diff checks. Six focused terminal groups passed on both debug and
release: real definitions (including a Unicode call site and same-file jump),
delayed definition transport (including recording/Escape cancellation), real LSP
diagnostics, pane controls, repeat recording and formatting saves. The earlier
complete debug run passed all 71 terminal groups; final focused coverage follows
the BOM/preflight/UI guard refinements and compiler installation. Required ME
commit/push and release installation follow; the sole task panel records final
revision, installed navigation checks and binary identity.

## T22 — Word movement and Shift selection

Normal `w/e/b` now emit movement commands, with `W/E/B` extending selection.
Counts apply to all six. Forward/backward starts share the existing word-run
logic; the new word-end direction skips whitespace and stops after a complete
word/punctuation run. That exclusive caret boundary lets `E` include the final
character. Shift retains the original anchor, including reversal; lowercase
moves from the active caret and clears selection. Linewise metadata is cleared.
These commands remain literal in Insert/prompts and use ordinary semantic macro
movement without adding undo records.

Native tests cover counts, punctuation, CRLF/Unicode whitespace, multibyte words,
combining/ZWJ graphemes, EOF/BOM clamping, fixed/reversed anchors and conversion
from linewise selection. Keyboard tests cover all six bindings and literal Insert
input. The new real-terminal scenario verifies exact positions and bytes after
Shift selection/deletion, counted motions, partial words, Insert literals,
recording/playback and grouped undo, and enhanced Shift+W with ignored release.
Its first enhanced-key fixture omitted Kitty's associated text field; supplying
that field fixes the fixture without changing input handling. Existing deletion
and macro-failure fixtures now explicitly select with `E` rather than relying on
the superseded `w`; the whole-word deletion case explicitly starts at Home.

All 211 native tests (99 ME + 112 imported) and seven focused debug plus seven
release terminal groups passed: word_motions, normal_delete, delete_lines,
repeat_failure, repeat_recording, control_hjkl and hjkl_and_line_selection.
Type checking, idempotent formatting, Python compilation, UTF-8 and diff checks
passed. Required commit/push and release installation follow; installed
motion/deletion verification and the final revision are recorded on
the sole agreed-task panel. T21's rename/word-instance/brace/labelled-find work
remains queued after this adjustment; see design §41 and tasks.


## T23 — Whole-word W selection and Ctrl+Q

Normal `W` now selects the entire containing word, including the beginning when
starting inside it. On whitespace it selects the next run. Repeats/counts extend
through later runs and intervening separators, retaining the full original span
of reversed selections. No later word means no added trailing whitespace.
Selection stays characterwise and respects complete graphemes and the BOM.
Lowercase `w/e/b` movement remains; `E/B` are unbound in Normal and literal in
Insert/prompts. Semantic selection remains recordable without extra undo entries.

Ctrl+Q invokes the existing `:q` safe-quit path globally, including Insert,
prompts, popups and draft recordings. Cancel unfinished prompt input and go-to
prefixes; checkpoint unsaved work without saving backing files. Retain checkpoint
failure and non-persisting-session safeguards. Cancel the macro draft while
preserving the previous completed recording; quit is never a recorded action.
Legacy control bytes and enhanced physical reports are supported, with releases
and associated text suppressed appropriately.

Native coverage verifies keyboard mappings/counts, whole/partial words,
punctuation, trailing whitespace, reversed spans, BOM/Unicode and cancellation
with unsafe-session refusal. Real PTYs verify exact movement/deletion bytes,
counts, removed bindings, Insert literals, recording/playback and grouped undo,
enhanced Shift+W, Ctrl+Q releases, snapshots across restart, unfinished prompt
cancellation, popup quit and terminal restoration.

Final UTF-8 validation exposed a Nerd formatter defect: byte-width string
wrapping inserted quotes inside an emoji's UTF-8 sequence. Native compilation
had accepted the resulting byte fragments, so UTF-8 source validation was
essential. A dedicated compiler worktree adds UTF-8 boundary-aware splits and
regressions for two-, three- and four-byte characters; the old installed compiler
fails those cases. This is fixed in Nerd rather than hidden by changing the ME
assertion. Nerd `b7a92b00` passed the full gate (77 passed, zero failures, two skips),
including LLVM/C and both compiler profiles. `just format` left the validated
diff unchanged. The fix is backed up on `agent/fix/format-utf8-boundaries` and
fast-forwarded into local Nerd `main` and the existing `remove-linux-libc`
checkout; remote Nerd `main` remains unchanged. `just install` ran directly in `~/nerd` on `remove-linux-libc`; its binary matches
the installed executable and the installed formatter regression passed. That
branch is pushed to `agent/remove-linux-libc`. The completed worktree and merged
local temporary branch have been removed; only `~/nerd` remains. Gate evidence
is retained locally under `_tmp`.

Final ME checks passed with the updated installed compiler: 214 native tests
(102 ME + 112 imported), type checking, stable formatting, Python compilation,
UTF-8 and diff checks. Formatting settled after the second pass; a third pass
left the final source unchanged. Nine focused debug and nine release terminal
groups passed: word motions, Ctrl+Q, normal and counted line deletion, macro
failure/playback, recovery, confirmation recovery and buffer-picker recovery.
The source-only UTF-8 defect was repaired without changing the assertion's
meaning. Required ME commit/push and release installation follow; the sole
agreed-task panel records the final revision, installed motion/quit checks and
binary identity. T21 remains the next agreed navigation work.


## T21 — Rename, word/brace navigation and labelled find

The user settled the pending interaction choices: F2/:rename with an affected-file
preview and Apply/Cancel; case-sensitive whole-word search with wrapping; nested
braces at the caret with Nerd/Markdown lexical exclusions; focused-pane home-row
find labels in screen order, Escape cancellation and group-then-target selection.
See design §43 for agreed behaviour and initial finite bounds.

`motions.n` supplies pure word-range/instance and nested-brace algorithms. Word
matching uses complete Unicode letter/digit/underscore runs, skipping differently
cased/partial occurrences. Brace exclusions come from existing optional cached
lexer spans, including multiline Nerd strings/comments and Markdown code/fences.
No regex-based highlighter or new per-buffer metadata store is introduced. Named
successful discrete jumps reuse Alt+Left/Right history. Word/brace motions are
recordable; interactive find and rename remain unavailable while recording.

`labelled_find.n` records only visible complete grapheme starts and transient view
identity/revision/viewport state. One-cell home-row labels are binary-searched by
logical position during rendering. More than 26 matches use a group letter then
a target letter in the same cells, avoiding adjacent/right-edge label collisions.
A 676-match capacity refuses overflow without silently omitting matches. The
focused pane becomes monochrome while selecting; complete wide/combining/ZWJ
glyphs are masked and restored without rewriting text. Help-stage changes retain
the candidate viewport; actual resize, source or pane changes cancel the overlay.

The installed Nerd LSP receives asynchronous UTF-16 rename requests. Responses
are copied out of the reusable JSON reader and checked against source view,
selection and every synchronised Nerd dependency. `rename.n` stages WorkspaceEdit
changes or versioned documentChanges, preserves unsaved open text, and snapshots
closed regular UTF-8 targets when preparing a preview. Resource operations,
annotations, aliases, overlapping or malformed ranges, invalid versions and
BOM/grapheme splits are refused. All target identity/metadata/content and buffer
revisions are checked before application, including closed-file races. Limits
are documented in design §43; no backing files are written by rename itself.

Applying mounts closed targets without changing pane focus, reports each edit to
all affected views and groups descending edits into one undo unit per buffer.
Ordinary saves retain formatting/conflict checks. Continuation retains these
ordinary undo records. F2 and :rename prompt for a new identifier; direct
:rename name is also supported. The preview lists old/new text and locations;
Y applies, N/Escape/Ctrl+G cancels, and Alt+PageUp/Down scrolls.

Native coverage includes word counts/wrapping/case/Unicode, nested/malformed and
excluded braces, exact one-/two-key labels, clipped graphemes, rendered monochrome
and wide-glyph masking, resize cancellation, versioned/malformed/stale rename
plans, all-buffer preflight and grouped undo/redo without saving. Initial terminal
fixtures needed the caret inside a word (not at W's exclusive whitespace boundary)
and the final lowercase label alphabet. Both corrections preserve the agreed
runtime semantics. The existing command-completion inventory now includes rename.
Final verification passed with installed Nerd `1f3e4478` from published main:
224 native tests (112 ME + 112 imported), all 78 debug terminal groups and 15
focused release groups. The focused release groups cover the five new scenarios,
word motions, Ctrl+Q, pane controls, macro recording/failure, both definition
scenarios and three recovery scenarios. Real rename checks cover a Unicode
call site and an imported closed-file definition, with pane retention, explicit
saving and undo/redo. Transport checks cover multi-file preview/cancel, enhanced
Y/release, delayed stale replies, document versions and unopened-target races.
Type checking, whole-source idempotent formatting, Python compilation, UTF-8 and
diff checks passed. No Nerd changes were required. Required ME commit/push and
release installation follow; the sole agreed-task panel records the final
revision, installed feature checks and binary identity.


## T24 — F2 terminal compatibility

The reported silent F2 failure reproduces with CSI `ESC [ Q`, parameterised CSI
`ESC [ 1 ; 1 Q` and tilde `ESC [ 12 ~`; the former SS3-only integration fixture
(`ESC O Q`) passes against the same installed editor. The missing mappings belong
to Nerd's `std.term`, before ME receives any key event. The fix adds F1–F4 CSI
finals and traditional 11–14 tilde numbers there, preserving existing modifier
and event-action handling. ME has no terminal-decoding workaround.

The editor transport regression checks all four legacy forms plus enhanced CSI
and tilde press/release pairs, cancellation without buffer edits, then ordinary
rename preview/cancel/apply, per-buffer undo, stale replies and file races. It
fails against the previous binary and passes when built with the fixed modules.
The real Nerd rename scenarios and existing enhanced-key, diagnostics and
Ctrl+HJKL terminal scenarios also pass against that debug build.

Nerd `d34a821d` passed its complete debug/release gate (79 passed, zero failures,
two platform skips), whole-repository formatting and the formatted terminal
module's 110 native tests. The fix is pushed on `agent/fix/term-function-keys`
and `agent/main`; `just install` ran directly in `~/nerd` on `main` at that
revision. Installed compiler and terminal module bytes match the source release.
The clean merged worktree/local branch were removed after retention/process
checks; `~/nerd` is the sole remaining Nerd checkout.

With the installed compiler/modules, ME type checking, all 225 native tests
(112 ME + 113 imported), Python compilation and diff checks passed. Five focused
debug and five release terminal scenarios passed: rename transport, real Nerd
rename, enhanced-key actions, keyboard diagnostics and Ctrl+HJKL. The real-server
regression now starts its Unicode rename using CSI F2 rather than a command,
then checks preview, save, undo and redo. Required ME commit/push and `just
install` follow; final revision and installed rename checks are recorded on the
sole agreed-task panel. ME source needs no change: rebuilding incorporates the
fixed standard-library decoder.


## T25 — Rename interaction and semantic highlights

F2 and bare :rename now open a dedicated name field prefilled from the current
Nerd identifier, with its bytes selected. Typing replaces the selection;
Backspace/Delete clear it and Left/Right collapse it to the corresponding edge.
Unchanged/invalid names remain editable with feedback. Direct commands and
provider/plan validation failures retain the entered name in that same field.
Reference discovery retains the existing asynchronous progress and stale-state
guards. No additional protocol request or lexical reference guessing is used.

The ready plan is an opaque bottom overlay over the ordinary pane geometry,
with an accented heading, correctly pluralised counts, files and locations,
source-ordered before/after snippets with bounded neighbouring grapheme context,
and fixed Apply/Cancel/scroll controls. Enter/Y applies; Escape/N/Ctrl+G cancels.
Arrows, Page keys, j/k and the existing Alt+Page keys scroll. Deferred composite
source glyphs are masked beneath the overlay, including on small terminals.
All visible affected panes use the exact staged edit ranges for amber occurrence
backgrounds; a binary search over descending non-overlapping ranges avoids
scanning the complete edit list for every grapheme. Spelling-only lookalikes are
not highlighted. Cancellation/application removes the overlay and highlights.
Shared-view adjustments, all-file validation, unsaved state and one undo unit
per buffer retain their earlier behaviour. Success messages pluralise correctly.

A confirmed Nerd compiler bug interrupted implementation: early return-context
seeding inferred local slice initialisers before their enclosing optional or
other pattern bindings had types, producing a false unknown-member/type error.
Fix ff1efe32 defers slices and their aliases to the ordinary body walk, which
still validates every bound. Regressions cover optional/enum/loop bindings,
aliases, strings and byte slices in LLVM/C debug/release. The old compiler fails
the regression, while a separate invalid-string-bound probe remains rejected.
The complete Nerd gate passed (79 passed, zero failures, two platform skips),
followed by formatting. The fix is pushed on agent/fix/pattern-return-local and
agent/main and installed directly from ~/nerd on main at ff1efe32. Installed
binary identity was checked; the clean merged worktree/local branch were
removed after retention/process checks, leaving only ~/nerd.

Native coverage checks field selection and rejected names without edits, exact
range boundaries and shared-pane highlight colours, unchanged pane geometry,
gap position/undo history, clearing on cancellation and tiny resize rendering.
The new terminal scenario checks selection colours, unchanged/invalid names,
direct-command recovery, Left collapse, all six F2 encodings through existing
transport coverage, pinned controls, visible source and semantic colours,
scroll/cancel, enhanced Enter press/release, unsaved application and undo.
Real-server Unicode/imported renames remain covered. A rendered three-occurrence
greet → welcome preview was inspected; this prompted source ordering and plain
code snippets rather than JSON-escaped code. All 228 native tests and the three
final focused debug rename scenarios passed with the installed compiler.

Final verification passed: all 228 native tests (115 ME + 113 imported), all 79
debug terminal scenarios, eight focused release scenarios and three focused
debug rename scenarios after the final preview text/order adjustment. Release
coverage includes rename UX/transport/real Nerd, command completion, search and
buffers, word motions, Ctrl+Q and enhanced-key actions. Type checking, reviewed
source formatting, Python compilation, UTF-8 and diff checks passed. Required ME
commit/push and release installation follow; final revision, installed rename
checks and binary identity are recorded on the sole agreed-task panel.


## T26 — Rename entry beside the symbol

The rename field now floats beside the rendered source caret within the focused
pane. It prefers the row below the source and moves above when needed, clamping
at horizontal and vertical edges. Placement follows gutter width, horizontal
scrolling, split geometry and resize. The ordinary source viewport and status
line keep their geometry. The popup provides a title, selected initial name,
validation feedback and Enter/Escape hints; tiny panes prioritise the input.
Complete deferred grapheme glyphs beneath the opaque popup are removed from the
paint queue. Enter retains the existing bottom review overlay and semantic
highlights; cancellation leaves text, caret and undo history intact. The name
field is excluded from search-query painting. No Nerd changes were required.

A native renderer regression covers initial selection, below/above placement,
split boundaries, a covered composite emoji, tiny dimensions, source caret,
gap position and undo history. A new terminal scenario covers source placement,
horizontal scrolling, both vertical placements, split panes, resize, retained
input and cancellation. Existing rename UX, transport and real Nerd scenarios
retain their validation/application/undo coverage. The rendered popup was
inspected against a real source example.

Verification passed: all 229 native tests (116 ME + 113 imported), 11 focused
debug terminal groups and the same 11 release groups. Besides the four rename
groups, these cover command completion, search/buffers, buffer picker preview,
leader overlay, mode presentation, graphemes/resize and pane controls. Type
checking, reviewed source formatting, Python compilation, UTF-8 and diff checks
passed. Required commit/push and release installation follow; final revision,
installed rename checks and binary identity are recorded on the sole panel.


## T27 — Direct Nerd rename

The asynchronous Nerd rename reply now enters the existing validated application
path immediately. Confirming the floating name field (including enhanced Enter)
or using `:rename name` is the only confirmation. The field hints say Enter
rename. The old preview renderer/plan presentation remain available internally
for possible later modes; Markdown rename and its preview policy are undecided.
This supersedes T25/T26's preview transition for Nerd.

Application is shared with the retained preview handler. It still revalidates
all targets, preserves pane focus, leaves edits unsaved and creates one undo
unit per affected buffer. Provider/parse/application failures reopen the name
field with the entered name. Requests cancelled by changed state or Escape
cannot apply delayed replies. No Nerd changes or additional protocol calls
were needed.

The terminal rename scenarios now assert immediate semantic application with no
review controls, enhanced Enter press/release behaviour, field error recovery,
unsaved multi-file edits and per-buffer undo. Delayed requests test both caret
movement and Escape cancellation, including no closed-target mounting or late
source mutation. Version rejection retains the entered name. Real Nerd checks
Unicode-sensitive positions, imported symbols and undo/redo. Existing native
plan tests retain stale/overlap/resource-operation and all-target atomicity
coverage; there is no longer an interactive pause between parsing and applying
in which to run the former preview-time disk-change scenario.

Verification passed: all 229 native tests (116 ME + 113 imported) and the four
focused rename terminal groups in both debug and release. Type checking,
reviewed source formatting, Python compilation, UTF-8 and diff checks passed.
Required commit/push and release installation follow; final revision, installed
rename checks and binary identity are recorded on the sole agreed-task panel.


## T28 — Rename highlights during name entry

The T27 removal of the bottom preview also removed the only state that painted
semantic occurrences. Name entry now has a separate read-only discovery state:
a same-name Nerd LSP rename supplies exact ranges, and the parser optionally
retains unchanged replacements for painting. The default application parser
continues to discard unchanged edits. Discovery never applies its plan or
changes buffer text, caret, gap position or undo history. Its reply does not
replace text already typed in the field. Visible affected panes use the existing
exact-range painter, including shared views and exclusion of spelling lookalikes.

Enter cancels discovery and sends the actual new-name request, preserving T27's
immediate validated application and per-buffer undo. Closing the field cancels
both ready and pending discovery; Escape reaches the normal prompt handler even
while a read-only request is pending. Old response IDs are discarded after
cancellation or replacement. The existing source/caret/dependency/language checks
also invalidate read-only ranges. Discovery errors keep the field editable.
No bottom preview, extra confirmation, lexical guessing or Nerd changes were
introduced.

Native coverage retains unchanged semantic ranges without mutating the real
buffer and checks shared-pane colours, unchanged geometry and cancellation.
Terminal coverage checks fake and real Nerd highlights while the field remains
open, typed input before delayed discovery, Escape before/after reply, early
confirmation superseding discovery, semantic application, unsaved state and
undo. Existing transport/version/error and cross-file tests are retained.

Verification passed: all 230 native tests (117 ME + 113 imported) and all five
focused rename terminal groups in debug and release, including real Nerd.
Type checking, reviewed source formatting, Python compilation, UTF-8 and diff
checks passed. The edge-placement renderer check now accepts variable feedback
height while requiring the title above the source in the focused pane.
Required commit/push and release installation follow; final revision, installed
rename checks and binary identity are recorded on the sole agreed-task panel.


## T29 — Standalone modifiers in labelled find

The find key handler treated every event without an associated character as a
cancelling command. Enhanced terminals report physical Shift separately before
the uppercase text, so pressing Shift after f cancelled find. The handler now
ignores standalone left/right Shift, Control, Alt and Super events while find
is active, both before character collection and during label selection. Release
filtering remains in its existing position. Printable modified text and actual
cancelling commands retain their earlier behaviour. No Nerd changes were needed.

The new PTY regression fails on the prior installed bc41367 binary at the first
Shift press. It covers left/right Shift press/repeat/release reports, uppercase S
excluding lowercase s, choosing a label after modifier events, Escape and arrow
cancellation, and unchanged backing text. A native editor regression covers all
eight standalone modifier scan codes, uppercase target ranges, label selection,
cancellation and unchanged text/undo history. Existing labelled-find and enhanced
key handling scenarios remain relevant neighbours.

Verification passed: all 231 native tests (118 ME + 113 imported) and four
focused terminal groups in debug and release: modifier-aware labelled find,
existing labelled find, enhanced key actions and keyboard diagnostics. The
uppercase event uses Kitty's associated-text field, matching the requested
protocol flags. Type checking, reviewed source formatting, Python compilation,
UTF-8 and diff checks passed. Required commit/push and release installation
follow; final revision, installed checks and binary identity are recorded on
the sole agreed-task panel.


## T30–T32 — Completion, line changes and test cadence

Tab in an active filename list now accepts its selected candidate like Enter.
For a directory it also starts the next component's completion, stopping at an
ambiguous list. Repeated Tabs continue through unique components; Up/Down and
live filtering still choose among matches. Tab never executes :e/:w. Command
completion retains its earlier cycling. Regression coverage includes filtered
single matches, selected directories, successive components and deferred command
execution; the existing native completion fixture is updated for acceptance.

Normal unselected c is pending until the second c. cc and linewise c share a
line-change helper that removes content from the first selected line's first
non-whitespace through the last selected line's end, retaining the first indent
and last separator. qc therefore leaves an empty indented line instead of
removing it. Word/character selections still change normally. Status shows the
pending c; cancellation, undo, shared-view notifications and semantic recording
use existing paths. ChangeLine is appended to the command enum. Tests cover
CRLF, tabs, Unicode, blank/empty/last lines, multiple-line and word selections,
prefix cancellation, undo/redo and recording/replay. Terminal regressions cover
both cc and qc with CRLF and tabs. No Nerd changes were needed.

The user requested fewer test invocations while retaining regression creation.
The queued full run was interrupted; validation now uses focused line-change
native tests and relevant release terminal checks, without a repeated build
matrix. AGENTS.md and docs/testing.md record a manual 8–10-round full-suite
cadence, with broader checks sooner when warranted. This combined implementation
is the first round under that policy. Last complete native evidence is T29's
231 tests; last complete terminal evidence is T25's 79 then-existing groups.

Focused verification passed: two native line-change tests and five release
terminal groups (Tab completion, existing file completion, cc/qc, live filtering,
command completion). Type checking, reviewed source formatting, Python
compilation, UTF-8 and diff checks passed. No full suite or repeated
native/debug/release/installed test matrix is claimed for this round. Required
commit/push and release installation follow; final revision and binary identity
are recorded on the sole panel.


## T33/T34 — Ranked file matches and an empty final pane

File consumers opt into ranking on the reusable picker. Without a slash in the
query, exact folded basenames precede basename prefixes, contiguous substrings,
fuzzy basename matches and path-only matches. Slash queries rank full relative
paths. Fuzzy quality uses longest consecutive runs, fewer runs/gaps and earlier
matches; ties use shorter folded paths, folded alphabetical order, displayed
spelling and IDs. Eligibility remains Unicode-folded subsequence matching.
Empty queries retain discovery order and buffer lists retain MRU/source order.
A KMP failure table is built once per query for linear contiguous matching.
Scores are cached per candidate; bounded new batches are merge-sorted and merged
with the prior sorted prefix rather than rescoring/resorting the entire list.
Default selection follows the best result; deliberate navigation retains the
same file across new batches. Query edits clear results and reset that choice.
Local search/sort facilities are recorded as standard-library candidates.

The final-pane close path previously did nothing when the layout could not
remove its only pane. It now mounts a fresh unnamed Normal document, leaving the
old buffer, unsaved edits and undo intact and accessible through the buffer list.
Already fresh unnamed empty documents are reused; named empty documents and
empty documents with history receive a fresh replacement. Ctrl+W and Space w c
share the operation. Other pane closing still preserves its buffer.

A confirmed Nerd parser bug took priority: comparison-pattern lookahead in AST
and CST scanned past a following statement-form on and used its arrow, truncating
comparison returns after formatting collapsed their blocks. Fix ce8cf2af stops
lookahead at that statement boundary. Runtime regressions cover nested member
comparisons, all six comparison operators and existing same-line guarded
patterns; formatter coverage checks collapse and idempotence. The full Nerd gate
passed (79 passed, zero failures, two platform skips), including LLVM/C debug/
release, followed by formatting review. The fix is pushed on
agent/fix/format-return-comparisons and agent/main, installed by just install
directly in ~/nerd on main at ce8cf2af, and its installed binary identity checked.
The clean merged development worktree/local branch were removed after retention
and process checks, leaving only ~/nerd. ME uses the installed fix without a
workaround.

Focused ME verification passed: three native file-ranking tests cover tiers,
compact/repeated-prefix matches, path queries, Unicode folding, deterministic
ties, unchanged buffer ordering and incremental/default/manual selection. Two
release terminal scenarios cover actual ranked opening and Ctrl+W through split
panes to a fresh final pane, repeated empty closes and unsaved-buffer recovery.
A native final-pane fixture is added for later suite runs. Type checking,
reviewed formatting, Python compilation, UTF-8 and diff checks passed. No full ME
suite or repeated build matrix was run under T32; this is cadence round two.
Required ME commit/push and installation follow; final revision and installed
binary identity are recorded on the sole agreed-task panel.


## T35 — C mode and incremental highlighting

Added exact `.c`/`.h` recognition, C status and a four-space fallback. C source
uses a Nerd-written lexer and an optional document cache shared by panes.
Keywords, built-in types, literals/numbers, comments, prefixed and escaped
strings/characters, directive markers/names and include header names use the
existing palette; ordinary identifiers remain neutral. `%` now excludes C
comments and quoted spans. C saves remain byte-preserving, with no C LSP,
formatter, library dependencies or Nerd compiler changes.

Backslash-LF/CRLF groups are joined before tokenisation, covering split keywords,
comment delimiters, strings and continued `//` comments/directives. Token ranges
map back to original physical rows; continuation backslashes use operator colour.
Edits rewind to the start of affected groups and reuse unchanged suffix groups
when block-comment state converges. Logical-line boundary checkpoints are
explicit; interior physical-row checkpoints cannot terminate propagation.
Metadata is detached on mode changes and remains absent in Plain Text. Macro
expansion, preprocessing-condition evaluation, semantic identifiers, legacy
trigraph translation and alternative directive introducers remain outside scope.

Verification: four focused native tests passed for recognition, token categories,
CRLF/logical continuations and incremental equivalence to full lexing through
120 deterministic edits with undo/redo and C/Nerd/Markdown/Plain Text changes.
The metadata test passed again after adding explicit continued-comment removal
and split-token edits that must recolour earlier physical rows. It checks cached
repaints do not move the gap, local edits analyse one row and block-comment edits
propagate. The release `c_highlighting` PTY scenario passed for actual colours,
brace navigation past comments/strings (including continued comments), shared
pane presentation, `.h` save-as and Plain Text mode changes with byte fidelity.
Type checking, reviewed source formatting, Python compilation, UTF-8 and diff
checks passed. No full ME suite or duplicate debug/release/installed matrix was
run; this is cadence round three. Required commit/push and `just install` follow;
final revision and installed binary identity are recorded on the agreed panel.


## T37–T40 — Portable PC features and Nerd integration

Fetched both repositories. Linux ME main was already at 2c21b67. The portable
features from origin/windows-support were selectively applied with adapted
cherry-picks from a2c3684 (compact LSP state/F12), 31f73da (sliding scrollable
issues overlay) and f3f60d9 (soft pending startup/analysis). Windows platform
files, build/install helpers, harnesses and validation claims remain on their
source branch; the existing Linux implementation and task history are retained.
T36 is recorded as branch-only rather than a Linux main delivery.

Named Nerd panes show LSP starting/synchronising/current/failure state, including
compact panes. F12 shares Normal gd lookup/history and rejects modifiers/counts.
Space d and :diagnostics open an opaque animated bottom overlay with wrapped,
live reports, bounded scrolling and consumed modal input. Startup/analysis show
elapsed pending time; actual launch/transport/protocol failures remain errors.
Definition/rename retain individual deadlines, but queued complete replies are
parsed before expiry and late replies cannot overwrite completed requests.

Nerd's published fix-impl-target-signatures at 28bd1b51 diverged from Linux main,
with an older base missing 112 commits on the Linux side. In a dedicated
integration worktree, applied the new fixes from ffc76657/28bd1b51 while retaining
libc removal, existing parser/sema/backend fixes, documentation and library
layout. The unrelated simple-window example edit remains on its source branch.
Net new compiler behaviour covers loop bodies/nested conditions, scoped imports
and re-exported defaults, type-size versus same-named fields, platform-scope
formatting, Unicode Windows arguments/input and duplicate key-release text.
Previously equivalent assertion/string-formatting fixes remain intact.

The first build caught a truncation caused by the conflict-resolution script;
the affected files were restored from complete three-way inputs and the diff
reviewed. The subsequent full compiler matrix completed with 78 passed gates,
two platform skips and one outdated definition-line fixture. The two-line input
change moved term_init; after adjusting its expected coordinates, all six
selected debug/release LSP gates passed. Formatting made no additional changes.
Integration ec35c669 is backed up on agent/integrate/pc-changes and published on
agent/main. Installed directly with just install from ~/nerd on main; release
and installed binaries match. The clean merged auxiliary worktree/local branch
were removed after retention and process checks. No additional compiler fixes
were introduced beyond resolving this integration.

ME verification with that installed compiler: type checking, eight focused native
LSP/F12 tests and six release terminal scenarios passed. Native tests cover
lifecycle rendering at 24/40/80 columns, modal scrolling, small/resized overlays,
framing and delayed/late/backlogged requests. PTYs cover actual issue scrolling,
blocked editing, save fidelity, startup and analysis each delayed over ten
seconds, edits during stale analysis, real server/transport failure and recovery,
real diagnostics, and F12 with cross-file cursor history including UTF-16 text.
Reviewed formatting, Python compilation, UTF-8 and diff checks passed. This is
cadence round four; no full ME suite or duplicate build matrix was run. Required
ME commit/push and just install follow; final commit and installed identity are
recorded on the agreed-task panel.


## T43 — Local diagnostic filenames and navigation submenu

Diagnostic locations now display local filenames, including percent-decoded
spaces and UTF-8. Structured related-information filenames are decoded when
building fallback details. For compiler-rendered details, convert only file URI
location labels at presentation time; retain the original payload, ANSI colours
and surrounding source/layout bytes. Ordinary URLs and malformed/unsupported
URIs remain intact; decoded path bytes use safe single-line display.

Space d is a Diagnostics group. Space d d opens the existing scrolling panel;
:diagnostics remains available. Space d n and Space d p navigate current groups
in deterministic filename/line/UTF-16 position order, wrapping and skipping the
current position when another location exists. Shared definition preflight and
caret placement preserve unsaved open buffers and pane geometry. Successful
moves enter Alt+Left/Right history and show the short diagnostic message. Stale
or failed batches refuse navigation; no diagnostics leaves the view in place.

This exposed Nerd's false unused-binder error for a valid value-form on inside a
loop nested in an on branch. A minimal reproduction confirmed that repeated
reference resolution made a new branch scope while reusing binder indices in
the old scope; shadowing references then resolved to the outer variable.
Fix 81da4101 retains/reparents branch scopes in semantic side tables and carries
them through generic snapshots/instantiations and cleanup. ME retains its
original expression, without a compiler workaround. The new runtime regression
passes debug/release compiler builds; generated C passes both compilers and
both target modes. Existing loop and generic fixture groups passed too.
Today's already successful daily gate (81 passed, two skips) was checked rather
than repeated. Formatting was reviewed, the fix pushed on agent/fix/diagnostic-binder
and agent/main, and just install ran directly in ~/nerd on main at 81da4101.
Installed and release compiler binaries match. Clean retained development
worktree/local branch removed after process checks.

With the installed compiler, nine focused native diagnostic tests and three
release Linux PTY scenarios passed. New coverage checks local/Unicode locations,
ANSI and payload preservation, related information, invalid URI handling, sorted
unordered targets, both wrapping directions, d/dd dispatch, cross-file movement,
UTF-16 caret coordinates, Alt+Left history and unchanged files. Existing scrolling
panel and real installed Nerd diagnostics passed; the real check explicitly
rejects file URI presentation. Type checking, reviewed Nerd formatting, Python
compilation, UTF-8 and diff checks passed. Windows rich-diagnostic harness binding
was updated and syntax-checked, without a Windows runtime claim. This is cadence
round one since today's broad Linux validation; no full ME suite was repeated.
Required ME commit/push and installation follow; final commit and binary identity
are recorded on the sole agreed-task panel.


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


## T46 — F8 aliases next diagnostic — done

F8 invokes the same navigation as Space d n, including wrapping and cursor
history. Extend existing function-key coverage for modifiers, releases and counts,
and exercise F8 alongside dn/dp in the diagnostic-navigation terminal scenario.
Focused native test and release Linux PTY passed; type checking, reviewed
formatting, Python syntax and diff checks passed. No Nerd changes or full-suite
repeat. Commit/push and installation evidence are recorded on the agreed panel.


## T47 — Diagnostic navigation popup experiment — done

F8 and Space d n/p display the selected full diagnostic beside the source line,
below in the upper screen half and above in the lower half. Reuse panel
formatting for colours, related notes, excerpts and local filenames. Any keypress
dismisses and performs its normal action; releases/paired text preserve a newly
opened popup. Keep pane geometry and source unchanged, hide stale details, wrap
within the focused pane and show a full-panel hint when space is insufficient.

Ten focused native diagnostic tests and two release Linux PTYs passed
(diagnostic_navigation and lsp_issues). New coverage checks both placement
directions, ANSI colours, composite-glyph masking, tiny terminals, input
continuation, releases, paired text and stale dismissal. Extended navigation PTY
checks full notes/help, F8/dn/dp cycling, movement dismissal and cursor history.
Type check, reviewed formatting, Python syntax and diff checks passed. No full
suite repeated; cadence round five. No Nerd changes. Commit/push and installation
evidence are recorded on the agreed panel.


## T48 — Python mode, Run/Build and full Linux validation — 2 December 2026

Python has an optional incremental lexer/cache alongside Nerd, Markdown and C,
colon-suite indentation, Ruff configuration-aware format-on-save and a separate
Ruff LSP session. Pull diagnostics are collected as a revision-checked batch
across open Python documents. Existing navigation, popups, gutters and panels
use the current mode's provider. F-string contents currently share string colour;
Python definition/rename/type checking is not enabled.

Mode Run/Build hooks map F5/F7 and :run/:build to Nerd run/build or Python
uv run/ruff check. A bounded asynchronous process worker captures stdout/stderr
in the sliding Output overlay, preserves the environment, isolates terminal
input and stops its process group on cancellation/quit. Escape hides without
stopping; :output reopens and Ctrl+G stops. Missing tools and unsaved buffers
produce actionable errors. Windows process/formatter paths were adapted but
not executed on this Linux machine.

All 261 native tests and all 92 Linux terminal scenarios passed with the installed
compiler. The first two PTYs passed before the legacy Ctrl+G fix; all 90 remaining
scenarios passed after it. The command-completion scenario also passed on release
after its prefix was updated for the new build command. Type checking, release
build, reviewed source formatting, Python syntax and diff checks passed. Native additions cover modes/hooks, lexer
state, optional cache lifecycle/convergence, function keys and Ruff diagnostic
batch/stale-response handling. PTY coverage includes actual Ruff and uv.

A confirmed Nerd formatter bug removed quotes from string-valued branches
inside interpolations when the fallback formatter was used. For example,
`yes => "Build" else => "Run"` became unquoted identifiers. A per-interpolation
brace-depth stack preserves quoted expression values and nested interpolation
state. Regression and format documentation are in compiler commit `ee20010f`.
All 36 format fixture groups pass with the fixed debug compiler; fixed release
regression and ME format idempotence checks pass. The once-daily complete Nerd
gate passed 81 checks, zero failures and two platform skips. Its initial debug
build preceded the fix; the release build included it, with focused fixed-debug
format validation afterwards. Evidence retained at:
`/home/matt/nerd/_test-results/20261202T091035Z-ab411815/summary.json`.

The pre-existing Nexus formatting change passes type checking and all five
release Nexus gates, including LLVM/C and network contracts. It is committed
separately as `82f8fc8e`; evidence:
`/home/matt/nerd/_test-results/20261202T092033Z-7c417a7f/summary.json`.
Both commits are published on Nerd agent/main. Required direct ~/nerd installs
passed, with the final checkout on main at 82f8fc8e. The merged fix worktree and
branch, old diagnostic-binder branch and merged ME windows-support remote branch
were removed after retention checks. User scratch files in ME remain untouched.


Full ME logs: `_tmp/t48-native-final.log`, `_tmp/t48-terminal.log` (initial
pass/failure), `_tmp/t48-terminal-remaining.log` (all 90 remaining passed),
`_tmp/t48-completion-final.log`, `_tmp/t48-check-final.log` and
`_tmp/t48-release-final.log`. Broad validation resets the iteration count to zero.
Commit/push and required installation evidence are recorded on the agreed panel.


## T49 — Persistent macros and : command playback — 5 December 2026

Linux verification of the pulled completion/hover/signature and viewport features
passes against the installed release. New PTYs keep these integrations covered.
Completed recipes now persist per startup folder in a versioned, checksummed,
bounded atomic sidecar under the existing continuation lock. Restarts and -r
retain the recipe; [] clears it; cancelled drafts/quit leave the previous one.
Corrupt files remain untouched and report an error. Pending command input is
owned by its normal UI; record only submitted command text, resolving unnamed
save filename prompts before capture. Byte filenames retain their bytes.

Command recording supports explicit file/buffer changes and establishes an undo
correction boundary after each command. Corrections use an action-scope boundary
as well as a document history index, preventing collisions across buffers.
Playback stores indices rather than pointers into document arrays, groups edits
between commands, pauses for formatting/modal decisions/output, shows PLAY and
stops future steps on Ctrl+G, save refusal or failure. Completed side effects
remain. Text-only playback retains the existing grouped undo/redo behaviour.

Seven recording, twelve repeat-focused and one Ctrl+G native checks pass (some
coverage overlaps); three earlier assistance checks pass. Four new release macro
PTYs and the three existing repeat/cancellation debug PTYs pass; two assistance/
viewport Linux PTYs pass. Type/release/format/Python/diff checks pass. Detailed
logs and the unchanged full-suite cadence are in testing.md. No new Windows run.

The Nerd formatter converted a valid escaped byte such as "\xff" into raw 0xff,
invalidating UTF-8 source. Fixed strict sequence handling in all string emitters
in e74c0be4. Valid UTF-8 stays readable; isolated, truncated, overlong, surrogate
and out-of-range bytes stay escaped. Debug/release format fixtures/workflow and
LLVM/C runtime byte assertions pass. A stale array-view LLVM snapshot is updated
separately in 04cb0e83; focused checks resolve the daily gate's two failures.
Both are merged/pushed to Nerd main and installed directly from ~/nerd. The
completed clean worktree and local/remote branch are removed, with logs retained.

Commit/push and ME installation are reported in the session. The configured
PanelCraft space e0efb8b4-1017-4492-80db-9b5e4af606c2 is not present on this
machine's server, which exposes only Life and the legacy ME — MS1 space. The
legacy panel was left unchanged rather than recreating the missing panel or
rewriting the dashboard IDs established on the other PC.

## T51 selection-unit revision — 8 December 2026

Character/word/line movement and Shift fine-tuning are implemented, with w as
word starter, q as line starter, active-end Escape and Z hover. Starters preserve
an existing range and change its unit. Continuation v5 retains that unit and
migrates versions 1–4. Structural sf selection remains an open design topic.
Windows native, ConPTY selection/migration/macro and real-LSP checks pass;
see testing.md for counts and compiler-fix evidence. ME 9728299 is pushed to
origin/main and installed on Windows, with matching installed/release hashes.

## T53 staged Home and moving line selections — 8 December 2026

Home/Normal 0 now stages through indentation, column one and file start, with
Alt+Left/H jump-back and Alt+Right/L forwards. Unnamed jump targets use stable
runtime identities. Alt+Up/Down moves complete line selections, preserving the
selection and ordinary history/macro semantics, including missing final newlines.
Partial line ranges report an error. Paragraph/function units remain future
work. Native and real-terminal verification details are in testing.md.
Commit 2f14bbc is pushed to origin/main and installed on Windows; executable
hashes match the release build.

## T54 Normal binding revision — 8 December 2026

Normal q safely quits with snapshot preservation; Ctrl+Q is unbound. v selects
lines, y/x/p copy/cut/paste, and n/N selects next/previous matches. :q! remains
explicit, Insert/prompt text remains literal, and persisted semantic macros keep
their meaning. Keyboard, quit, line and real-input snapshot/clipboard/search
regressions pass; updated selection and Home/line-movement suites also pass.
See testing.md for evidence and platform scope.
Commit d4ae88e is pushed to origin/main and installed on Windows; installed and
release executable hashes match.
