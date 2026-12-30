# Agreed tasks

This list backs the single PanelCraft task panel. Only explicit agreements become
tasks; optional ideas and open interaction choices remain labelled as such.
Tasks are listed newest first; lettered follow-ups (such as T3a) sit beneath
their parent in letter order. Dated reconciliation notes are under Notes.

## T117 — Interrupt the shell with Ctrl+C from Normal — done

Matt asked on 30 December 2026 for Ctrl+C in a Normal shell view to interrupt
the running command without entering Insert. Forward ETX through the existing
shell transport, retaining Normal mode, caret and selection. Share Ctrl+D's
modal/pending-command ownership and event suppression; preserve Insert and
text-buffer input. Add native and real-shell PTY regressions, then follow the
normal commit, push and installation workflow. Today's Nerd gate is already
recorded under T112; do not repeat it.

Normal Ctrl+C now shares Ctrl+D's guarded shell-control path. The expanded
native pipe test and both real-shell interrupt/EOF PTY scenarios pass: legacy
and enhanced Ctrl+C interrupt a foreground sleep with status 130, retain Normal
and leave bash usable. Type checks and debug/release builds pass. Existing
Ctrl+D, text-buffer bindings and Insert forwarding are verified. See testing.md;
PanelCraft refresh is blocked by its offline local server.

## T116 — Add whole-line yy and counted yanks — done

Matt asked on 30 December 2026 for Normal `yy` and `<num>yy` to yank whole
lines while retaining `vy`. Preserve selected `y`, typed clipboard metadata,
system clipboard export and existing line-ending/EOF behaviour. Add regression
coverage for counts and cancellation, and follow the normal workflow.

yy and counted forms now copy complete lines, retaining selected y/vy,
CRLF/final-line fidelity, typed paste and system export. Pending y cancellation
and saved macro counts are covered. All 436 native tests and four focussed PTY
scenarios pass; type checks and debug/release builds pass. See testing.md.

## T115 — Send shell EOF with Ctrl+D from Normal — done

Matt asked on 30 December 2026 for Ctrl+D in a Normal terminal view to reach
the shell. Send the ordinary EOT byte, retaining Normal mode and existing modal
input ownership; keep text-buffer duplication and Insert shell input unchanged.
Verify legacy/enhanced reports and shell exit, then commit, push and install.
Today's Nerd daily gate is recorded under T112 and must not be repeated.

Normal Ctrl+D now sends one EOT byte through the existing shell transport,
preserving caret/selection and Normal mode. Legacy and enhanced reports,
paired-character suppression, prompt/pending input ownership, foreground read,
bash exit and unchanged text duplication are verified. The full native suite
and the existing terminal-pane scenario pass. PanelCraft refresh remains blocked
by its offline local server.

## T114 — Export Linux yanks to the system clipboard — done

Matt reported on 30 December 2026 that yanking does not reach the system
clipboard. Linux currently has only the internal clipboard, while Windows has
native integration. Export explicit Linux copy/cut operations through the
terminal's OSC 52 clipboard protocol, preserving ME's internal typed clipboard
and paste behaviour. Verify encoded Unicode, control bytes, long selections,
cut, linewise paste and empty/no-selection behaviour. Use no helper executable
or external library; follow normal checks, commit, push and installation.
Today's Nerd daily gate is already recorded under T112.

Interactive Linux copy/cut now exports via std.term OSC 52 using bounded
Base64 encoding. Internal linewise/characterwise paste and native Windows
integration remain intact. Three focussed native tests and the independent
PTY export/cut/paste/boundary scenario pass, along with type checks and both
build configurations. Empty operations do not clear the host clipboard. Actual
host acceptance depends on terminal support/permissions and was not exercised
in a GUI session. PanelCraft refresh is blocked by its offline local server.

## T113 — Add sjasmplus Z80/Z80N mode — done

Matt agreed on 30 December 2026 to one combined Z80/Z80N sjasmplus mode:
syntax highlighting, automatic `.s`, `.asm`, `.z80` and `.inc` recognition,
and manual `:m z80` selection. Tab stops follow Odin: labels at column 1,
mnemonics at 17 and operands at 25. Preserve the existing Justfile build/run
workflow. Reuse incremental syntax/mode infrastructure, add regressions and
follow the normal commit, push and installation workflow. Today's Nerd daily
gate is recorded under T112 and must not be repeated.

The combined mode is implemented, including case-insensitive extensions,
persistent overrides, incremental nested-comment/Lua state, assembly field Tab
stops and label newline indentation. All 432 native tests pass, along with the
Z80 PTY scenario and read-only recognition of Odin's actual src/main.s. Type
checks and debug/release builds pass. Source/line-ending fidelity and the
existing Justfile commands are verified. Detailed evidence is in testing.md;
PanelCraft refresh remains pending because its local server is offline.

## T112 — Keep Space leader working with keyboard lock states — done

Matt reported on 30 December 2026 that launching ME from a folder containing
`.git` does not bring up the project's files with Space Space. Reproduce the
startup/root/discovery/input behaviour, identify the cause, and correct it if
it is an ME bug. Preserve project-root and ignore-file policies and add a
regression for any confirmed failure. Follow the normal verification, commit,
push and installation workflow.

Matt confirmed Num Lock is the trigger. Enhanced Space reports with Caps Lock
or Num Lock cancelled the leader sequence. Editor command matching now ignores
those lock-state bits while preserving real modifiers, terminal-supplied text,
raw keyboard diagnostics and embedded-terminal events. Five native leader
checks and four project-picker/leader PTY scenarios pass. The fixed build also
opens src/main.s from the actual Odin folder with both lock bits enabled,
without changing the file. Project-root and ignore policies are unchanged.

## T111 — Preserve enclosing delimiters while typing nested pairs — done

Matt reported on 26 December 2026 that typing inside an existing matched pair
can consume its original outer closer. Investigate closer reuse for braces,
parentheses and brackets, and preserve the enclosing pair when a newly typed
inner delimiter needs its own closer. Follow T110, with regression tests and
the normal development, commit, push and installation workflow.
Matt confirmed: from `(|)`, typing `(` then `)` must produce `(()|)`,
preserving the original outer closer.

Original enclosing-pair ownership now follows source edits, so each typed inner
pair receives its own closer. Generated inner partners and the eventual outer
closer remain reusable. All 424 native tests pass; the broad terminal run passes
118 scenarios with one optional-tooling skip, and final-build nested/indentation
checks pass. See testing.md for build scope and verification evidence.

## T110 — Escape after empty or pending completion — done

Matt reported on 26 December 2026 that a zero-candidate completion leaves an
invisible assistance popup active, so Escape fails to leave Insert. Clear empty
completion results; Escape without visible assistance must cancel pending work
and return to Normal immediately. Preserve Escape-to-dismiss for visible
completion popups, and ignore late replies after cancellation or replacement.
Add regressions and follow the normal check, commit, push and install workflow.
Nerd's exposing completion issue is already fixed and installed at 06b459c8;
this task changes ME only.

Empty/filtered results clear UI/request state. Escape cancels invisible pending
assistance and reaches the ordinary mode handler; visible lists retain their
first-Escape dismissal. Bare character Escape now has the same ordinary
binding, with paired-event suppression preserved. All 422 native tests and
controlled completion/real Nerd assistance PTY scenarios pass.

## T109 — Complete only freshly typed Nerd opening delimiters — done

Matt reported on 26 December 2026 that returning to the top of an existing
scope and pressing Enter inserts another closing brace. Generate a missing
partner only when Enter immediately follows typing the opening delimiter.
Preserve existing indentation and matching-closer reuse, including brackets
and parentheses. Navigation, mode changes, paste and other commands must not
rearm completion for an existing opener.

The pending opener is tied to its view, revision and caret and consumed by the
next command. Eleven focussed native newline/indentation checks and the
extended intelligent_indentation PTY scenario pass, including fresh openers,
existing scopes, loaded unmatched openers and cancellation after other edits.

## T108 — Support large LSP documents without stopping the provider — done

Matt reported on 26 December 2026 that Vulkan's 3,096,572-byte generated Nerd
bindings exceed ME's didOpen limit and cause it to terminate a healthy server.
Support large didOpen/didChange messages, review framing/queue/JSON and other
limits, replace the expensive document-symbol synchronisation barrier where
appropriate, and preserve bounded non-blocking transport. Individual document
limits must not stop the provider; distinguish size rejection from queue
exhaustion. Verify the real VkInstance definition chain, restart with both
files open, language services and unsaved edits to the large document.
Nerd a8c0f5a0 is installed and independently verified; do not repeat today's
Nerd full suite or modify Nerd for this client-side failure.

Implemented 16 MiB encoded messages, a separate 32 MiB output queue, direct
escaped-text append and deferred snapshot batches. Oversized documents/replies
and diagnostic bounds are isolated and reported; supported documents retain
the provider. An EOF definition probe replaces the large documentSymbol barrier.
All 418 ME native tests and six focussed PTY scenarios pass, including the real
main.n → VkInstance → VkInstance_T chain, restart, completion, hover, diagnostic
error/clear and unsaved edits/undo. See testing.md for scope and evidence.

## T107 — Restore mouse input after closing Run output — done

Matt reported on 26 December 2026 that clicks and wheel input stop after F5
followed by Escape to close the output/diagnostics panel. Fix panel dismissal
so it releases mouse input, preserving the agreed short-file scrolling limit.

Closing the shared panel now clears both its open flag and the Output flag.
Native checks cover key/character Escape and restored click/wheel input; real
PTY checks cover F5 followed by Escape, F4 and Tab+Enter location navigation.
Captured Output and its file-location list remain available.

## T106 — Put the hover title below its content — done

Matt requested moving the hover title to the bottom of the popup on 26 December
2026. Keep the label and controls on a fixed final row, with styled and
scrollable information above it.

Eight focussed popup native tests and the real Nerd `language_assistance` PTY
check pass. The hover regression verifies the title below the heading and
immediately below the final scrolled content row in narrow panes.

## T105 — Verify Linux clicks and mousewheel input — done

Matt reported on 26 December 2026 that clicking and scrolling do not work on
Linux, and requested that the mousewheel also work when the file is shorter
than the pane. Matt confirmed that scrolling may put the final line at the
top while leaving the caret in place, and subsequently confirmed that mouse
input works in WezTerm. No configuration or production-code change was needed.
Real PTY checks verify clicks and wheel input, including the short-file limit;
the same behaviour was reproduced with the executable from the older running
session. See testing.md.
T107 records the subsequently reproduced F5/Escape state-specific failure.

## T104 — Render Markdown in symbol information — done

Matt requested formatted symbol information on 26 December 2026 because the
hover popup currently shows raw Markdown. Render headings, emphasis, code,
lists, quotes and links with terminal styling; hide their markup delimiters,
retain readable link destinations and preserve plaintext/code contents.
Keep the existing Z binding, pane bounds, scrolling and dismissal.

The display projection reuses ME's Markdown lexer and carries byte-aligned
styles through wrapping. Native tests cover the projection, LSP content kinds,
colours, narrow panes and scrolling; the real Nerd `language_assistance` PTY
scenario and the existing signature-popup regression pass. See testing.md.

## T103 — Show source method names and explicit arguments in signature help — done

Matt reported on 26 December 2026 that method signature help shows an internal
name such as `__impl_FrameSystem_poll` and highlights the implicit receiver.
Show the source method name and highlight the explicit argument being entered.

Fixed in Nerd `8252ca88`, published on `agent/main` and installed directly from
`~/nerd`. Signature recovery retains receiver type facts while an argument is
unfinished. Instance calls hide the implicit receiver; type-qualified calls
retain an explicit receiver and show the source method name. All 24 Linux LSP
fixtures pass in debug and release; two Windows-only fixtures are skipped.

## T102 — Complete Nerd delimiter pairs on Enter — done

Matt requested matching closing braces, brackets and parentheses on 26 December
2026. Enter after a code opener keeps the existing indentation and supplies a
missing closer on its own line. Existing matching closers are reused. Typing a
matching code closer under the caret advances past it without inserting another.
Strings, comments, other modes and literal paste keep their existing behaviour.

Native checks cover missing/existing partners, lexical exclusions, tabs, CRLF,
undo/redo and the existing method-receiver fill-in. The focussed
`intelligent_indentation` PTY scenario passes with generated pairs and closer
reuse. See testing.md for the compiler prerequisite and daily-gate evidence.

## T101 — Start backtick shells in the project folder — done

New terminals use the project folder with the usual startup folder fallback.
Hiding and showing a terminal keeps the running shell's directory.

## T100 — Run or build the active file with Ctrl+F5 or Ctrl+F7 — done

Matt asked for Ctrl+F5 and Ctrl+F7 to use the active file's mode hooks even
inside a project with a Justfile. The same saved-file checks and Output
controls apply.

- Native tests cover modifier dispatch and both shortcuts in Diagnostics.
  The `justfile_commands` PTY check runs both project recipes, reports the
  missing Markdown hook, and runs and builds a Nerd file whose name contains
  spaces.

## T99 — Open files in the running ME from its shell — done

Matt asked on 20 December 2026 whether `me file` in ME's shell mode could open
the file in the current session, and approved the socket design (see design
§"Opening files from ME's shell — T99").

- `src/remote.n` holds the transport, messages and command-line side; the editor
  places files and releases `--wait`. The Windows named pipe is written but has
  not been compiled or run on Windows.
- Native: `remote requests keep awkward paths and wait for their final field`,
  `files named by me in the shell open in the pane used before it`, `me --wait
  finishes when its buffers are killed and errors keep the shell focused`, `a
  file opened from a lone terminal pane is placed beside it`. PTY:
  `shell_open_files`, which includes a real `git commit`.
- Needs the Nerd fixes for a platform block after a constant and for `on`
  arguments to dynamic-array methods.

## T98 — Ctrl+Space inserts a sole completion candidate — done

Matt asked on 20 December 2026 for Ctrl+Space completion to complete the word
directly when there is only one option.

- A manual (Ctrl+Space) completion whose list has exactly one candidate inserts
  it as one undoable edit instead of opening the popup. Automatic
  trigger-character lists are unchanged.
- Native: `Ctrl+Space inserts a sole completion candidate but trigger lists
  still show`.

## T97 — Ctrl+W in the final pane closes its buffer — done

Matt reported on 20 December 2026 that Ctrl+W on an empty named file (with
another file open) made a new unnamed buffer instead of showing the other file;
a new unnamed buffer should only appear once the session's last buffer closes.

- In the final pane Ctrl+W now closes the buffer (Y/N for unsaved work, as
  Space b k) and shows the most recently used other buffer; closing the last
  buffer leaves one fresh unnamed buffer. Split panes still just close the pane.
  Space w c is unchanged. Refines T72.
- Native: `Ctrl W in the final pane shows the previous buffer and makes an
  unnamed one only after the last`; updated T72 test. PTY: `pane_ctrl_w`.

## T96 — Fill in the method receiver after `fn (` — done

Matt asked on 20 December 2026 for typing `fn (` inside an `impl` block to fill
in `self: ^Self,` as the first parameter, in Nerd files only (see design
§"Method receiver fill-in — T96").

- In Insert, `(` typed after a code `fn` keyword whose innermost enclosing
  block is an `impl` (or a `trait`) inserts `(self: ^Self, `. A Backspace
  straight afterwards removes the whole receiver for static functions, and a
  `)` straight afterwards drops the separator, giving `(self: ^Self)`.
- Native: `fn ( in a Nerd impl or trait fills in the receiver, which Backspace
  removes`, `trailing fn and impl or trait headers recognise method
  declarations`.

## T95 — Yank clears the selection and reports its size — done

Matt asked on 20 December 2026 for `y` to clear the selection after yanking and
show a status message saying how many characters were yanked.

- `y` copies the selection, collapses it to the grapheme under the caret (as
  Escape does) and reports `Yanked N characters` (`Yanked 1 character` for one).
  Characters are graphemes, so a CR LF line ending counts as one. Cut and paste
  are unchanged.
- Native: `y clears the selection and reports how many characters it yanked`,
  plus the updated selection-lifecycle test.

## T94 — Open file locations from Output — done

Matt asked on 20 December 2026 for filenames in the diagnostics/Output panel to
be detected so they can be opened, and chose click, Tab/Shift+Tab with Enter,
and F4/Shift+F4 (see design §"Output file locations — T94").

- Existing-file locations are painted as links; Tab highlights; Enter or a
  click opens at line/column; F4/Shift+F4 step through Output with the panel
  closed.
- Native: `output locations cover common compiler, linter and traceback
  formats`, `location lists keep existing files, step with wrapping and survive
  growth`, `Output file locations open by click, Tab and Enter, and F4`,
  `F4 and Shift+F4 step through file locations`.

## T93 — Selections include the caret's grapheme — done

Matt asked on 20 December 2026 for selections to extend up to and including the
character under the cursor rather than stopping before it.

- Normal selections include both the grapheme under the caret and the grapheme
  they started from (Shift+Right on `a` in `abc` selects `ab`; crossing the
  anchor keeps its grapheme). Word and line selections keep their ranges; their
  caret now sits on the final selected grapheme. Extending with End stops on the
  line's final grapheme; extending word motions stop on a word's final grapheme
  or the grapheme before the next word. Escape collapses to the grapheme under
  the caret. Insert keeps the caret at the boundary where typing inserts.
- Shift+Ctrl+arrows (and Shift+Ctrl+L) already extended selections in ME, but
  WezTerm's default bindings took them for pane switching and its debug
  overlay. With Matt's agreement those defaults are disabled in
  `~/.wezterm.lua`.
- Native: `Normal selections include the grapheme under the caret`, plus
  updated selection, Home, word-motion and paint tests; PTY selection, delete
  and Escape scenarios updated.

## T92 — Language-server failure log — done

Matt reported on 20 December 2026 that LSP diagnostics often stopped until he
restarted, with no way to pass the failure on. He agreed three changes:

- A persistent log, `~/.config/me/lsp.log` (beside ME's other state). ME
  appends an entry when a server fails, when diagnostics are 30 seconds late
  (logged once per batch; the server is not stopped), and on `:lsp-restart`.
  Each entry has the UTC time, provider, server command, root, how the process
  ended (exit status or signal), open documents and the server's most recent
  stderr. Stderr goes through a non-blocking pipe drained every tick (Linux;
  Windows still discards it); only the last 32 KiB is kept, with lines cut at
  400 bytes because Nerd logs whole documents. The file is trimmed to its
  newest 512 KiB once it passes 1 MiB.
- `:lsp-log` opens the log at its newest entry, re-reading it if unmodified.
- A failure is announced on the message line with its reason; "unavailable"
  messages and the Diagnostics panel name the reason and `:lsp-log`.
- Automatic restart was deliberately left out until the log shows the causes.
- Native: stderr tail bounds and UTF-8 cutting, UTC stamps, log append/trim,
  log entry contents and one-shot announcements. PTY: `nerd_lsp_failures`
  checks the logged exit status and stderr, the announcement, `:lsp-log` and
  the restart entry.
## T91 — Ctrl+. opens code actions — done

Matt asked on 20 December 2026 for Ctrl+. to open code actions in Insert and
Normal mode.

- Ctrl+. runs the same request as Normal Space a, at the caret or over the
  selection. In Insert the actions popup replaces any completion popup, and
  Insert stays active after an action applies (one undo step, as before). A
  count before it is refused; any `.` text the terminal pairs with it is not
  typed.
- It needs the Kitty keyboard protocol (WezTerm sends `CSI 46;5u`); legacy
  terminals send a plain `.` for Ctrl+., which keeps its usual meaning. WezTerm
  has no default binding for Ctrl+., so `~/.wezterm.lua` needed no change.
- Native: `Ctrl+. asks for code actions in Insert and applies them without
  leaving Insert` and a keyboard mapping case. PTY: `code_actions_transport`
  opens and closes the popup with Ctrl+. in both modes.

## T90 — Ctrl+Delete deletes the next word — done

Matt reported on 20 December 2026 that Ctrl+Backspace and Ctrl+Delete did not
delete words in Insert (WezTerm with the Kitty keyboard protocol).

- Ctrl+Delete had no binding of its own and deleted one character. It now
  mirrors Ctrl+Backspace: the selection if any, otherwise the rest of the word
  and the whitespace after it (as Ctrl+Right moves), stopping at the line end.
  With only whitespace before the line end, the lines join and the next
  line's indentation goes. Normal deletes only a selection; prompts delete the
  next word. It is one undoable, recordable edit.
- Ctrl+Backspace already deletes a word whenever the terminal reports Ctrl
  with Backspace, including WezTerm's Kitty form `CSI 127:8;5;8u` (now a PTY
  case). The legacy `0x08` byte stays ordinary Backspace, as agreed earlier;
  Matt's `:keys` screenshot shows WezTerm reporting Ctrl, so `0x08` is not
  involved. Replaying those events, with the Ctrl press and the releases,
  deletes the word in ordinary Insert text, both now and before this task.
- Native: `Ctrl+Delete deletes following words or selections as one
  mode-preserving edit`, keyboard mapping and recording codec cases. PTY:
  `word_delete` gains Ctrl+Delete and line-join cases.

## T89 — `:` commands with the diagnostics panel open — done

Matt asked on 20 December 2026 to be able to enter `:` commands while the
Diagnostics or Output panel is showing.

- `:` (as a key event or a plain character) opens the command line while the
  panel is open. The panel stays open and ends above the message area, so the
  command line and its completions remain visible. The command line owns the
  keyboard until it runs or is cancelled; Escape cancels it first, and a
  second Escape closes the panel. Other keys keep their panel behaviour.
- Native: `: opens the command line while the diagnostics panel stays open`,
  `a command line opened over the diagnostics panel stays visible below it`.

## T88 — F5/F7 with the diagnostics panel open — done

Matt asked on 20 December 2026 (from `features.md`) for F5 and F7 to work
while the Diagnostics or Output panel is showing, so F5 can be pressed
repeatedly without closing the panel.

- Unmodified F5/F7 presses reach Run/Build while the panel is open; the panel
  stays open and shows the new Output. A command still running reports that
  Ctrl+G stops it, as before. Other keys keep their panel behaviour.
- Native: `F5 and F7 run and build while the diagnostics panel stays open`.

## T87 — XML mode — done

Matt asked on 18 December 2026 for XML support with an XML mode, and agreed:

- Files: `.xml` plus the MSBuild/.NET formats `.csproj`, `.vcxproj`,
  `.props`, `.targets`, `.resx`, `.xaml`, `.config`, `.nuspec`
  (case-insensitive); `:m xml` selects it.
- Tooling: prettier with `@prettier/plugin-xml` formats; no language server.
- Indentation: two spaces by default, tag-aware (Enter after a start tag
  indents; between `<a>` and `</a>` the end tag goes on its own line).
- Tag closing: typing `</` completes the innermost open element's name and
  `>`, taking that element's indentation at the start of a line. Nothing is
  inserted while typing a start tag.
- Native: modes recognition, prettier arguments, lexer, open-tag tracking and
  the editor's Enter / `</` behaviour.
- Follow-up (18 December 2026, Matt: "Install and test"): installed the plugin
  here. Prettier 3 could not find a global plugin by name and the default
  `strict` whitespace never re-indented, so ME now passes the plugin's entry
  file and `preserve`. A native test formats a `.csproj` through ME when
  prettier and the plugin are installed.

## T86 — Click to move the cursor — done

Matt asked on 15 December 2026 for mouse control: a click puts ME into Normal
and moves the cursor (design §"Viewport controls").

- A left click focuses the pane under the pointer, enters Normal, clears pending
  keys and popups and places the caret on the clicked character, through the
  gutter, horizontal scroll and wide characters; the pane does not scroll.
- A status-line click only focuses; dividers, the message area and modal UI
  ignore clicks.
- Native: `a clicked cell maps to the character drawn there, allowing for
  scroll, gutter and wide characters` and `a left click focuses the pane under
  the pointer, enters Normal and moves the caret`.

## T85 — Stale continuation parsers in PTY checks — done

Matt agreed on 15 December 2026 to fix the three PTY checks that had failed on
`main` since T74: `selection_units`, `undo_caret` and `nerd_format_history`.

- Root cause: the checks decode the continuation snapshot themselves, and none
  had been updated for the per-document mode override that `ME/MS1/7` added
  after the special-report flag (`:m`, commit c893790). The editor was right;
  the parsers read the mode field as the document text.
- The parsers now read the mode field, and the legacy v1–v5 snapshots they
  build drop it together with the report flag.
- PTY: the three checks pass and `just test-terminal` runs to the end.

## T84 — Whole-pane horizontal scrolling and horizontal wheel — done

Matt reported on 15 December 2026 that long lines do not scroll left or right,
and asked for horizontal mouse-wheel support (design §16).

- The horizontal offset applies to every visible line, follows the caret
  whenever it moves or is revealed (with a 4-column margin that never scrolls
  past the line end) and is no longer reset when the caret changes line.
- A horizontal wheel notch (xterm 66/67, Shift+wheel, Windows) scrolls the
  pane under the pointer 8 columns without moving focus or the caret.
- Native: `the whole pane scrolls sideways to follow the caret`, `a horizontal
  wheel scrolls the pane under the pointer sideways without moving the caret`
  and the `src.view` follow/wheel tests.

## T83 — Alt+Q mode-based wrap — done

From Matt's feature backlog (`features.md`), agreed 15 December 2026
(design §"Alt+Q mode-based wrap — T83").

- Alt+Q rewraps the comment or paragraph at the caret, or every one a
  selection touches, to 80 columns as one undoable edit; the caret stays on its
  word.
- `--`, `//` and `#` comment runs, and C/C# `/* … */` comments with their
  repeated decoration; blank lines separate paragraphs; Nerd `--|` lines are
  kept as written.
- Markdown, plain text and `*commit*` paragraphs, with list and quote markers;
  headings, tables, rules and code blocks are untouched.
- Native: the `src.reflow` tests and `Alt+Q rewraps the paragraph or comment at
  the caret as one undoable edit`.

### T83a — Alt+Q aligns Markdown tables — done

Matt asked on 15 December 2026: in Markdown mode, Alt+Q inside a table formats
it so the columns line up (design §"Alt+Q mode-based wrap — T83").

- Neighbouring `|` rows outside code form the table; every row is rewritten
  with padded cells, keeping `:---`, `:---:` and `---:` alignment.
- Plain text and other modes leave tables alone.
- Native: `Alt+Q aligns a Markdown table's columns and keeps its alignment
  colons`.

## T82 — `@/` project-folder paths — done

Matt agreed on 15 December 2026 that a `:` command-line path starting with `@/`
means the project folder (design §"Project folder — T80", T82 note).

- `:e`, `:w`, `:w!` and `:ww` paths beginning `@/` resolve from the project
  folder; other relative paths still use the startup folder.
- Tab completion lists the project folder for `@/` and keeps the prefix; a
  literal `@` folder completes as `./@/`.
- Native: `completion expands @/ against the project folder`; the project-folder
  and home-path tests cover opening, saving and expansion.

## T81 — Justfile Run and Build — done

Matt asked on 15 December 2026: if the project folder contains a Justfile, F5
runs `just run` and F7 `just build`, taking precedence over mode hooks
(design §"Justfile precedence").

- `Justfile`, `justfile` or `.justfile` in the project folder (not its parents)
  is used via `just --justfile <path>`, so recipes run from the project folder.
- Applies to every mode, including those without a hook; a modified current
  file must be saved first. `:run`/`:build` follow F5/F7.
- Native: `project folder is the nearest ancestor with .git, else the startup
  folder` also checks `find_justfile`. PTY: `justfile_commands`.

## T80 — Project folder detection — done

Matt asked on 15 December 2026 for ME to detect the project folder.

- At startup, ME walks up from the startup folder to the nearest folder
  containing `.git` (folder or worktree file); without one, the startup folder is
  the project folder (design §"Project folder — T80").
- Space Space searches from the project folder, and the status line shows the
  filename relative to it.
- Native: `project folder is the nearest ancestor with .git, else the startup
  folder`. PTY: `project_folder`.

## T79 — Ctrl+G hint and compact code-action popup — done

Matt asked on 15 December 2026:

- The file picker's footer names Ctrl+G ("show ignored", or "hide ignored"
  while they are included).
- Code actions (Space a) open as a small popup at the caret, like completion,
  instead of the full-screen picker. Filtering, selection, ★ preferred marks,
  Enter and Escape are unchanged; a typed query shows on its own row.
- Native: `code actions open as a compact caret popup and the file picker hints
  Ctrl+G`; existing popup and code-action tests pass.

## T78 — Hide ignored files from the file picker — done

From Matt's feature backlog (`features.md`), agreed 15 December 2026
(design §26):

- Discovery never lists `.git`, and skips paths excluded by the root and nested
  `.gitignore` files and `.git/info/exclude`. ME parses these itself (`src/ignore.n`):
  comments, escapes, trailing spaces, `!` negation, trailing `/` for directories,
  leading/inner `/` anchoring, `*`, `?`, `[...]` and `**`. The global excludes
  file is not read. Ignored directories are not entered, so, as in git, nothing
  inside one can be re-included.
- **Ctrl+G** in the file picker toggles ignored files and rescans, keeping the
  query; the title reads "Files + ignored" while they show. The choice lasts
  until ME exits. (Ctrl+H was proposed first, but pickers already use it for
  Ctrl+HJKL navigation.)
- Native: the `gitignore …` matcher tests and `discovery hides .git always and
  .gitignore'd paths unless asked to show them`, which walks a real tree on
  Linux and Windows.
  PTY: `file_picker` checks ignored files are hidden by default and that
  Ctrl+G shows and hides them again.

## T77 — Backtick toggles the terminal — done

From Matt's feature backlog (`features.md`), agreed 15 December 2026
(design §"Terminal panes"):

- Normal backtick in the focused terminal pane hides it. The shell keeps
  running; the next backtick shows the terminal again in a split placed like
  Space w s. A split pane closes; as the final pane it switches to the most
  recently used other buffer.
- From another pane backtick still focuses a visible terminal rather than
  hiding it, and with no terminal it still opens one.
- In the terminal's Insert mode backtick is typed into the shell, so hiding
  from there is Escape then backtick.
- Provisional: a shown-again terminal keeps the mode it was hidden in.
- Native: `backtick hides the focused terminal and shows it again` (all
  platforms, no shell needed).

## T76 — Git status letters, one stage key and automatic refresh — done

Matt reviewed Git mode on 15 December 2026 and asked for fewer keys and terser,
coloured statuses (design §"Git mode — agreed 15 December 2026").

- File lines show git's status letter (`M`, `A`, `D`, `R`, `C`, `T`, `?`, or a
  two-letter unmerged code such as `UU`) in a colour per kind instead of words.
- `s` toggles: staged files are unstaged, all others staged; `u` is removed.
- `*git*` refreshes itself when it becomes the active buffer and after every
  save; `r` stays as a fallback at Matt's request. Other keys are unchanged.
- Native: Git mode render/style tests and the real-git Git mode test (toggle,
  auto-refresh after a save and on returning to `*git*`). Merged into `main`
  with T74 on 15 December 2026 at Matt's approval; all 338 native tests pass
  on Windows.

## T75 — Red Normal, green Insert — done

Matt asked on 15 December 2026 to swap the mode colours: the cursor and status
bar are red in Normal ("stop typing") and green in Insert ("go and type").
Green accents (borders, highlights) and red error markers are unchanged; they
now use their own `ACCENT`/`ALERT` colours in `src/terminal.n`.

- Native: `mode presentation uses contrasting red Normal/green Insert cursors…`.
- Linux PTY `mode_presentation` expectations swapped; not run on Windows.

## T74 — Git mode: a Magit-style status buffer — done

Matt asked on 15 December 2026 for a Git mode in ME and chose a Magit-style
status buffer (design §"Git mode — agreed 15 December 2026").

- Space g g and `:git` open or refresh the special `*git*` buffer, rooted at
  the repository top level of the active file's folder (or the startup folder).
- `*git*` lists the branch, upstream ahead/behind, and Unmerged, Staged,
  Unstaged and Untracked files. Normal keys: `s` stage/unstage (T76), `x`
  discard (Y/N), Tab inline diff, Enter visit, `r` refresh, `c` commit, `a`
  amend, `l` log, `q` close, `?` help popup listing these keys (any key or
  Escape dismisses it; added at Matt's request the same day).
- `*commit*` commits on save (`git commit -F`); `*git-log*` and `*git-show*`
  are read-only, with diff colouring.
- Git runs asynchronously as an argument vector (no shell) through
  `ToolProcess`; failures show git's output in the message area.
- Out of scope this round: push/pull, branches, stash, hunk staging, gutter
  markers. Matt approved merging `git-mode` into `main` on 15 December 2026
  (with T76); installed on Windows.

## T74a — `*git*` lists files inside untracked folders — done

Matt reported on 15 December 2026 that he could not see individual files within
folders in the Git view: git collapsed a new folder to one `dir/` line.

- The status fetch now passes `--untracked-files=all`, so every untracked file
  is listed and `s`, `x` and Enter act on it individually. Tracked sections
  always list files, so no other section collapses folders.
- Native: `Git mode lists each file inside an untracked folder` (fails without
  the flag).

## T73 — `G` opens go-to results in a new split — done

Matt asked on 15 December 2026 for `G` to do the same as `g`, but open the
result in a new window split in the default direction.

- `Gd` goes to the definition like `gd`, but splits the focused pane
  automatically (as Space w s) when the location arrives and shows it in the
  new pane, leaving the origin pane untouched. A failed lookup or visit leaves
  no extra pane. Escape and counts behave as for `g` (design §"`G` opens go-to
  results in a new split — T73").
- Shift+F12 does the same as `Gd`, as F12 does for `gd`.
- Native: `G prefix requests a split definition and shares g cancellation`,
  `F5 F7 F8 and F12 aliases ignore modifiers and release actions, Shift+F12 splits`.
  PTY: `nerd_definition_split`.

## T72 — Ctrl+W closes the pane, not the buffer — done

Matt reported on 15 December 2026 that Ctrl+W should close the panel rather
than the buffer.

- Ordinary Ctrl+W now closes the focused pane exactly like Space w c, leaving
  its buffer (and any unsaved work) open in the buffer list. The final pane
  stays open on a fresh unnamed buffer. Picker Ctrl+W, Space b k and `:kill`
  are unchanged. This reverses T45 (design §"Ctrl+W closes the pane — T72").
- Native: `Ctrl W closes the focused pane and keeps its buffer open`; keyboard
  mapping tests. PTY: rewritten `pane_ctrl_w`.

## T71 — Mousewheel scrolls the pane under the pointer — done

Matt asked on 15 December 2026 for the mousewheel to scroll whichever split pane
the pointer is over, not only the focused one.

- The wheel now scrolls the view in the pane under the pointer without changing
  focus or any selection. Compact layouts, dividers and the message area fall
  back to the focused pane, as before.
- Native: `PaneLayout.pane_at` lookup test and a two-pane wheel routing test.

## T70 — Tab completes a sole candidate directly — done

Matt asked on 15 December 2026 for Tab completion to insert the candidate
directly when there is only one option, rather than showing the list.

- A first Tab with one match already completed immediately. An open list that
  typing narrows to one candidate now also inserts it on Tab, including command
  and `:m` mode lists, which previously only cycled. Several candidates keep the
  existing list behaviour.
- Native: new cases in the command-name and `:m` completion tests.

## T69 — Backspace returns to the logical indent — done

Matt asked on 13 December 2026 for Backspace in whitespace-only leading text to
delete back to the line's logical indent rather than one Tab's worth of spaces.

- With only whitespace before the caret and the caret beyond the logical
  indent, Backspace deletes straight back to it as one undoable edit. At or
  within the logical indent, the existing one-Tab step still applies, so a
  further Backspace keeps outdenting.
- `Editor.logical_indent` takes the nearest earlier text line's leading
  whitespace (blank lines are skipped), one level deeper after a block opener
  (Nerd/JSON/C# brackets, Python `:`, YAML `:`/`|`/`>`) and one level
  shallower when the caret's line starts with a closing bracket.
- Native tests: new Backspace caret cases in editor.n and the logical-indent
  language test (Nerd, JSON, Python, YAML).
- Found on the way: a Nerd parser bug where a same-line comparison at the end of
  a value-table branch swallowed the next branch's head. Fixed in Nerd first.

## T69b — Backspace after a multi-line call — done

Matt reported on 14 December 2026 that after a multi-line call whose arguments
are aligned under the open bracket, Backspace should return to the statement's
indent (under the `_` of `_window := XCreateSimpleWindow(...)`), not the
argument alignment.

- `Editor.logical_indent` now walks up from the previous text line while its
  brackets close ones opened earlier (ignoring strings and comments) and takes
  the indent of the line where they balance.
- Native: two new cases in the logical-indent test (Nerd call, bracket inside a
  string). PTY: `backspace_insert` gains a multi-line call case.

## T69c — Enter after a multi-line call — done

Matt reported on 14 December 2026 that pressing Enter after the last line of a
multi-line call left the caret under the arguments rather than at the
statement's indent.

- `Editor.newline` takes its base indent from the statement's first line, found
  with the same bracket balancing as T69b (`Editor.statement_line`, ignoring
  strings and comments). Lines whose brackets are still open keep their own
  indent, so the argument alignment continues.
- Native: new Enter test (closed Nerd call, plain-text call, still-open call).
  PTY: `intelligent_indentation` gains a multi-line call case.
- Found on the way: a Nerd sema bug where same-named function-local types in
  different functions resolved typed literals to the wrong type. Fixed in Nerd
  first (6cf239a0).

## T69a — Ctrl+Backspace joins lines at the last text — done

Matt asked on 13 December 2026 that Ctrl+Backspace crossing the line start
delete only the previous line's trailing whitespace, stopping at its last
non-whitespace character.

- Word deletion that would cross the line start now ends just after the
  previous line's last non-whitespace character (or at its start when it is
  blank), so the lines join without losing the previous word.
- Native tests: word-deletion cases in editor.n. PTY: `word_delete` gains a
  line-join case.

## T68 — Alt+Up/Down moves the current line — done

Matt asked on 13 December 2026 for Alt+Up/Down to move the whole current line
in Normal and Insert mode without selecting it first.

- With no complete line selection, Alt+Up/Down moves the caret's line, or every
  line a character selection touches, past its neighbour in one undoable edit.
  The caret (and any selection) keeps its column on the moved line, and Insert
  mode stays active so typing continues there. Complete line selections move
  as before (T53), and counts still apply in Normal mode.
- `View.move_caret_lines` reuses `move_lines`' separator handling, so final
  newlines and CRLF endings are preserved.
- Native test: the Alt line movement test in editor.n. PTY:
  `home_line_movement` gains caret-line, CRLF and Insert-mode cases.

## T67 — LSP code actions — done

Matt asked on 13 December 2026 for LSP code actions and chose Space a to open
them.

- ME advertises `textDocument.codeAction` (literal actions with kinds,
  preferred, disabled and data support), `workspace.applyEdit`, versioned
  `documentChanges` and `executeCommand`. Nerd's own server enables its code
  actions on that capability; Ruff advertises quick fixes, fix-all and import
  organisation. No Nerd change was needed.
- Space a sends the caret position or selected range with the published
  diagnostics on those lines, verbatim (Ruff keeps fixes in diagnostic `data`).
  Actions appear in a picker, preferred first (★); disabled actions explain
  themselves. Replies for changed text, caret or buffers are discarded.
- Edits reuse the validated rename staging (now `RenamePlan.parse_edit`, with a
  larger replacement limit) and apply as one undo step per buffer, unsaved.
  Commands run through `workspace/executeCommand` after the server has seen an
  action's edit; server `workspace/applyEdit` requests are applied only while
  ME's command runs. Actions without an edit or command are resolved with
  `codeAction/resolve` when the server supports it.
- Native tests cover JSON raw spans, reply parsing and ordering, context,
  picking, undo, cancellation, resolve, commands and applyEdit. PTY scenarios:
  `code_actions_transport` (fake server) and `code_actions_real` (Nerd's `:`→`::`
  fix and Ruff's unused-import fix).

## T66 — Vim-style `r` replace — done

Matt asked on 13 December 2026 for Normal-mode `r` to replace the character
under the cursor, as in Vim. `r` was previously unbound.

- `r<char>` replaces the grapheme cluster under the cursor; `3rx` replaces three.
  A count past the end of the line changes nothing ("Not enough characters to
  replace"). Line breaks are never replaced. The caret ends on the last
  replacement, as in Vim.
- Enter replaces the counted characters with one line break in the buffer's
  line ending; Tab is literal; Escape or a non-text key cancels. The character
  after `r` is always the replacement, including digits, Space and command
  letters. The pending `r` (and its count) shows in the status line.
- With a selection, `r` replaces every grapheme in it and keeps line breaks;
  Enter replaces the selection with one line break. A count with a selection is
  refused.
- Each replacement is one undoable edit (`Command.ReplaceCharacters`), recorded
  for `.` replay (repeat tag 23, validated on load).
- Native tests cover the helpers, keyboard pending state, counts, graphemes,
  Enter/Tab/cancel, selections, undo and record/replay; the `replace_character`
  PTY scenario covers CR LF files, the status indicator, undo and replay.

## T65 — Bracketed paste — done

Matt agreed on 13 December 2026 to add bracketed paste: pasted text is inserted
literally as one undoable edit, whatever the mode, with no auto-indent, no
auto-pairing and no keys interpreted as commands.

- `std.term` did not expose paste boundaries (Linux dropped `CSI 200~`/`201~`
  as unknown keys), so the boundary contract was added there with Matt's
  agreement: `TermInputEvent.PasteStart`/`PasteEnd`, mode 2004 enabled by
  `term_init` and disabled on shutdown, Escape bytes kept literal inside a
  paste, and the Windows console's key-record form of the markers decoded.
  ME has no suspend (Ctrl+Z) support, so there is no suspend path to restore.
  Matt approved the `std.term` change; it is merged and installed as Nerd
  079022ec.
- ME collects the text between the boundaries (across input steps), normalises
  CR/CR LF to the buffer's line endings and applies `Command.PasteText` as one
  replacement of the selection. Prompts and pickers take one line and are never
  submitted by a paste; modal confirmations ignore it; half-typed key sequences
  are cancelled. Recordings store pastes (repeat tag 22).
- A Nerd compiler bug found on the way was fixed first: statements after an
  unconditional loop containing a `return` were left untyped, failing LLVM
  lowering (Nerd 762d922b, pushed and installed).
- Native tests cover the helpers, every mode, CR LF buffers, prompts, split
  input steps and the recording codec; the `bracketed_paste` PTY scenario
  covers Normal, Insert, prompt, undo and mode 2004 enable/disable.

## T64 — PanelCraft MCP access for Claude Code — done

Matt asked on 13 December 2026 for the PanelCraft MCP server
(`http://127.0.0.1:8765/mcp`) to be available when working on ME, so the agreed-task
panel can be maintained from Claude Code as well as Codex.

- Registered as `panelcraft` (HTTP transport) in the project-scoped `.mcp.json`,
  matching the existing Codex entry in `~/.codex/config.toml`.
- Verified on 13 December 2026: PanelCraft 0.3.0 answers over HTTP with tools
  `list_spaces` and `panelcraft`. The ME · Agreed tasks panel was refreshed
  through it, with completed entries reordered newest first to match this list.
- Also tidied this list into newest-first order and corrected stale platform and
  language-service statements in AGENTS.md and README.md.
- Committed, pushed to origin/main and installed with `just install`.

## T63 — Backtick bash terminal pane — done

Backtick opens a bash terminal mode in a new split using Space w s placement.
Windows uses Git Bash and Linux uses bash. Shell configuration comes later.
Shell-first emulation; Normal mode treats the transcript as a read-only text
buffer (navigation, search, copy) and Insert sends input to bash with the caret at
its live cursor. Backtick focuses an existing terminal pane, otherwise opens one.
Exiting bash closes the pane; terminals are not restored by continuation.

Matt asked on 15 December 2026 for Windows to use Git Bash when installed and
PowerShell otherwise, and for shell mode to live on its own branch for separate
testing before merging. Matt approved merging `shell-mode` into `main` on
15 December 2026; it is installed on Windows.

- `src/vt.n` emulates the shell's screen (UTF-8, wide and combining characters,
  CR/LF/BS/TAB, CSI cursor movement, erase, insert/delete, scroll regions,
  16/256/truecolour SGR, bold and inverse, the alternate screen, bounded
  3,000-line scrollback, status replies; OSC/DCS strings are ignored).
- `src/shell.n` chooses the shell, owns the pseudo-terminal (Linux
  `/dev/ptmx` via syscalls with `setsid`/`TIOCSCTTY`; Windows ConPTY in
  `src/windows_pty.n`), propagates pane resizes and encodes keys and pastes.
- The `*terminal*` buffer is read-only and runtime-only: `:m`, saves and edits
  refuse; Normal `p` pastes ME's clipboard into the shell. It starts in the
  editor's startup folder through `Editor.terminal_folder`, the single hook for
  a later project root.
- Native: `src/vt.n` emulation tests, key/paste encoding, Git Bash location,
  a real pseudo-terminal round trip in `src/shell.n`, continuation exclusion in
  `src/workspace.n`, and editor tests for opening, typing, read-only Normal mode,
  refocusing, exit and buffer kill. PTY: `terminal_panes`.
- Windows: the shell choice failed to type-check (a defaulted `second`
  argument passed positionally); fixed in 9e10f6a. All 328 native tests pass
  on Windows. The pseudo-terminal round trip and PTY `terminal_panes` check are
  Linux-only, so ConPTY is exercised only by Matt's live Windows testing.

## T62 — `:m <mode>` buffer mode selection — done

Switch the active buffer's mode. Allowed only for text, language-based modes;
special modes such as `*doctor*` refuse. `:m` alone reports the mode and its
source; `:m auto` returns to filename detection. Selections persist in the
continuation (snapshot ME/MS1/7) and drive language services and formatting.
Tab after `:m ` lists mode names (case-insensitive), cycling like commands.

## T61 — Concise highlighted signature popup — done

Remove the heading and argument-index line; highlight the active argument in a
compact signature popup. Preserve completion and hover presentation. Include
Unicode, wrapping, overload and invalid-metadata regression coverage.
ME f0aa96a is pushed to origin/main; three focussed native tests, the real Windows
Nerd popup check and type checking pass. After the user closed ME, `just install`
completed on Windows; installed/release SHA-256 hashes match.

Nerd formatter blocker f254b7f4 is validated, pushed to main and installed from
~/nerd. It escapes literal braces in wrapped string continuations; the dedicated
worktree and local branch are removed. Today's daily full gate was reused.

## T60 — PATH tool discovery — done

Use inherited PATH in order, including native version-manager executable shims
and npm global/local .bin layouts. Do not independently query mise configuration.

T58–T60 are delivered in a8b6f0a, pushed to origin/main and installed on Windows.
All 287 native tests and Windows terminal suites pass; installed/release hashes
match. See testing.md for coverage and Linux validation limits.

## T59 — Named reusable special buffers — done

Non-file mode buffers use `*<mode>*` names and are reused. Doctor is currently the
only such buffer; repeated reports refresh `*doctor*` without adding buffers.

## T58 — Buffer submenu — done

Space bb picker, bk kill with Y/N discard confirmation, bi information, bd
current-buffer diagnostics, bn new and bs save. Ctrl+W shares confirmation;
Space dd shows diagnostics across language providers.

## T57 — Read-only, non-savable Doctor reports — done

Make reports read-only, reject all file saves, and allow immediate Ctrl+W close
without an unsaved-work prompt. Preserve these restrictions on session recovery.
All 284 native tests and the full Windows terminal runner pass, including Doctor
recovery/close and migration from snapshot versions 1–5. See testing.md.
Commit 7ead758 is pushed to origin/main and installed on Windows; installed and
release SHA-256 hashes match.

## T56 — Cross-platform :doctor — done

Analyse language tools and external dependencies on Windows and Linux, run
`nerd doctor`, and generate a report buffer with dedicated coloured presentation.
Implemented and Windows-validated with real successful and missing-tool reports.
Linux shares the implementation and test scenarios; execution remains unverified.
Delivered in 517dd0a, pushed to origin/main and installed on Windows.

## T55 — JSON, YAML and C# language support — done

Recognition, highlighting, indentation, brace matching, language-server features
and formatting on save. Include cross-platform tooling and regression checks.
Implemented and Windows-validated, including C# hover/rename and ignored-file
formatting protection. Full native/terminal and focussed results are in testing.md.
Commit 517dd0a is pushed to origin/main and installed on Windows; installed and
release executable hashes match.

## T54 — Normal quit, line, clipboard and search bindings — done

- Normal q safely quits; remove Ctrl+Q, leaving :q! as explicit discard.
- v selects lines, y copies, x cuts, p pastes, and n/N selects next/previous matches.
- Retain selection repetition/counts, snapshot safeguards, macro compatibility
  and literal Insert/prompt text. Update regressions and current documentation.
- Focused native and Windows terminal checks pass. Commit d4ae88e is pushed to
  origin/main and installed on Windows; installed/release hashes match.

## T53 — Staged Home and moving line selections — done

- Add Normal 0 as Home, preserving embedded count zero and Insert literals.
- Share Home's three stages and record changed destinations in jump history;
  Alt+Left/H back, Alt+Right/L forwards, including unnamed buffers.
- Move complete line selections with Alt+Up/Down, retaining selection and normal
  undo/redo, counts, line-ending fidelity and macro persistence.
- Paragraph/function selection units remain future work.
- 272 native tests, a focused unnamed-history regression and the broader Windows
  terminal runner pass. Commit 2f14bbc is pushed to origin/main and installed;
  installed/release hashes match. Details are in testing.md.

## T52 — Restore repeated selection starters — done

- Repeated w/W selects successive words; repeated q selects successive lines.
- Preserve range and anchor when changing to a different unit. Keep counts and
  Shift fine-tuning boundary restoration consistent with plain unit movement.
- Native and real-terminal regressions pass. Fix db22b5c is pushed to origin/main
  and installed on Windows; installed/release hashes match.

## T51 — Selection units — done

- Implement the agreed character/word/line model, lowercase w and Z hover.
- Preserve the unit during Shift fine-tuning and the range when changing units.
- Persist selection units, migrate older snapshots, retain macro/history support.
- Fix Nerd compiler bugs before continuing ME; nested returning on branches
  required fix 77a8c2d4, validated and pushed on fix-nested-result-return.
- After coordination, Nerd main and compile-progress include the fix at 2902dd85;
  both are pushed to hub and installed directly from ~/nerd. Temporary fix
  worktree and branch removed. Validation details are in testing.md.
- ME 9728299 is pushed to origin/main and installed on Windows; installed/release
  hashes match. Native, terminal, migration, macro and real-LSP checks pass.
- Structural selection such as sf remains a separate open design topic.

## T50 — Absolute numbers during command entry — done

- Show absolute line numbers in every visible pane while the `:` prompt is open.
- Restore usual numbering on closing the prompt; search prompts keep their usual
  behaviour. Preserve current-line emphasis, gutter width and viewport state.
- Add a focused rendering regression for scrolled split panes and prompt closure.
- Windows rendering regression, type check, reviewed formatting and release
  build pass. Commit 1417f70 is pushed to origin/main and installed on Windows;
  installed/release hashes match. Daily Nerd gate evidence is in testing.md.

## T49 — Linux assistance validation, persistent macros and command playback — done

Validate the pulled LSP completion/signature/hover and viewport controls on
Linux, then finish the agreed macro persistence and : command playback work.
Completed recipes persist per startup folder with atomic/checksummed bounded
storage. Empty recordings clear them across restart; cancelled drafts and quit
preserve the previous recipe. Capture submitted command/filename arguments,
including complete unnamed saves. Deliberate buffer changes establish separate
correction scopes. Replay pauses for asynchronous saves and modal decisions;
Ctrl+G, overwrite refusal and save failure stop later steps. Editing between
commands remains grouped for undo; format retains its own step.

Validation, commit/push and installation evidence are recorded in testing.md and
ms1-progress.md. The original PanelCraft mapping is absent on this machine. Matt requested an
all-panel refresh on 9 December; the existing local-server task panel is now
updated using the alternate mapping in docs/dashboard.md.

## T48 — Python mode and mode Run/Build hooks — done

Add `.py`/`.pyi` recognition, optional incremental lexical highlighting,
four-space fallback and colon-suite indentation. Ruff provides undoable
asynchronous formatting on save, using the destination filename for project
configuration, and live `ruff server` lint diagnostics with existing panels,
gutters, counts and navigation. Python semantic navigation/rename is deferred;
Ruff is a lint/format server and ty is not automatically enabled.

F5/`:run` invokes `nerd run` or `uv run`; F7/`:build` invokes `nerd build` or
`ruff check`. Mode hooks require a saved named buffer. An asynchronous Output
panel captures both streams and exit status; Escape hides it, `:output` reopens
it and Ctrl+G stops it. Literal arguments, inherited environment/working folder,
EOF input, one running job and a 4 MiB capture limit are initial delivery choices.

The full native suite passes 261 tests and all 92 Linux terminal scenarios pass.
Type checking, release build, reviewed source formatting, Python syntax and diff
checks pass. Windows execution was not repeated here. The new terminal scenarios exercise real Ruff configuration, linting,
format undo, Python indentation, real Nerd/uv execution, filenames with spaces,
dirty-file refusal, output hiding/reopening and cancellation. Full-suite findings
corrected stale command-completion expectations and legacy Ctrl+G suppression.

Nerd formatter regression `ee20010f` preserves quoted values in fallback
interpolation expressions, including nested interpolations. Fixed in a dedicated
worktree, backed up, merged/pushed to main and installed directly from ~/nerd.
Existing Nexus formatting was separately validated and committed as `82f8fc8e`.
Unused merged remote branches and the completed compiler worktree were removed;
only main checkouts remain. Commit/push and installation evidence are recorded
on the agreed panel.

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

## T46 — F8 aliases next diagnostic — done

F8 invokes the same navigation as Space d n, including wrapping and cursor
history. Extend existing function-key coverage for modifiers, releases and counts,
and exercise F8 alongside dn/dp in the diagnostic-navigation terminal scenario.
Focused native test and release Linux PTY passed; type checking, reviewed
formatting, Python syntax and diff checks passed. No Nerd changes or full-suite
repeat. Commit/push and installation evidence are recorded on the agreed panel.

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

## T44 — Diagnostics title bar — done

The sliding panel has a full-width, distinct-background Diagnostics title bar.
The redundant Nerd diagnostics/UTF-16 report heading is removed. Existing native
overlay coverage now checks title text, edge backgrounds and contrasting body;
the focused test and release lsp_issues/nerd_diagnostics PTYs passed. Type check,
reviewed formatting, Python syntax and diff checks passed. Windows expectations
updated but not executed. Commit/push and installation recorded on the panel.

## T43 — Local diagnostic filenames and navigation submenu — done

- Decode file URI location labels for display, preserving stored rendering,
  ANSI colours and source text; decode structured related filenames as well.
- Space d d opens the panel, Space d n / Space d p navigate current diagnostics
  across files with deterministic position ordering, wrapping and cursor history.
- Fix confirmed Nerd nested-loop branch-scope reuse bug first: 81da4101 is pushed
  on agent/main and agent/fix/diagnostic-binder and installed directly from
  ~/nerd main. Focused LLVM/C, loop and generic checks passed; today's existing
  full gate (81 passed, two platform skips) was not repeated. Worktree cleaned.
- Add focused native and Linux PTY regressions; update the Windows harness binding.

T43 verification: nine focused native diagnostic tests and three release Linux
PTY scenarios passed (new Unicode/cross-file navigation, existing scrolling
issues panel with dd, and real Nerd diagnostics with local location labels).
Tests cover decoding/ANSI retention, related information, malformed URI handling,
unordered targets, forward/backward wrapping, submenu dispatch and cursor history.
Type checking, reviewed formatting, Python syntax, UTF-8 and diff checks passed.
Windows harness binding updated and syntax-checked; no new Windows execution.
This is the first round since the latest broad Linux validation. Commit/push and
ME installation evidence are recorded on the agreed panel.

## T42 — Compiler diagnostics and Alt-only right-aligned summaries — done

- Right-align inline messages within each pane; show them only while Alt is held,
  preserving the gutter triangle. Unsupported key-release input keeps them hidden.
- Display the exact ANSI diagnostic produced by Nerd's CLI renderer via the new
  optional LSP data payload, retaining older-server fallback.
- Six focused diagnostic tests and release build pass. Windows ConPTY on Matt's
  actual Day 01 file verifies the excerpt, primary annotation, note and help;
  source bytes remain unchanged. No full Nerd suite repeated.
- Nerd d87e035b is pushed on fix/lsp-rendered-diagnostics and installed from the
  isolated worktree. Main integration/install awaits coordination with concurrent
  compiler/hash/map edits in ~/nerd. Pull this Nerd fix alongside the Me change
  until it lands on main.

- Me 1db0dd7 is pushed to windows-support and installed successfully; release and
  installed executable hashes match. This also clears the earlier running-editor
  install block from T40/T41. PanelCraft space remains unavailable.

## T41 — Rich diagnostics and inline summaries — done

- Preserve full multiline LSP messages and related notes/help in the scrolling
  issues panel; decode ANSI colours into display cells.
- Red error triangle (amber for other severities), with the highest-severity
  short message after each affected line. Inline text is provisionally always
  visible; Alt-only display remains Matt's open preference.
- Five focused diagnostic tests, two ANSI parser tests, release build and Windows
  ConPTY pass. A Nerd required-value bug in dynamic-array push was found and fixed
  in an isolated worktree and pushed to Nerd main as ef8736e4. The full debug gate
  passed; the release gate was stopped at Matt's request to adopt daily testing.
- Me aea98d2 is committed and pushed to windows-support. `just install` rebuilt
  successfully but failed with WinError 32 because the installed editor is open.
  Close ME and rerun `just install`; the installed version remains older.
- PanelCraft returned Space not found; this document retains the task record.
- Nerd full validation now runs once daily before the first work, with focussed
  checks during iteration, per Matt's instruction.

## T40 — Windows main integration, new-file status and clipboard — done

- Merge main `cecee53` into windows-support, preserving the Windows port and
  portable LSP behaviour; retain Linux terminal coverage imported by main.
- New unsaved named buffers no longer acquire a false ?missing warning.
  Deleted previously saved files still report missing. Empty/no-separator
  buffers show LF; existing CRLF/mixed contents are preserved.
- Windows y/x/v copy, cut and paste use Unicode system text. Linewise metadata
  survives only while the clipboard sequence still matches ME's copy.
  Busy/non-text clipboards report errors; failed export does not cut text.
- 226 native tests and release Windows ConPTY pass. Baseline installed build
  reproduced ?missing/NONE for absent main.n; fixed build passed new-file,
  LF-save and backing-file-deletion checks. Live clipboard round-trip remains
  unverified: non-text user formats preserved, private window station denied.
- PanelCraft returned Space not found; this document is the task record.

## T39 — LSP slow-work handling, stage 1 — done

- Replace fatal ten-second startup/analysis timeout with soft pending status and
  elapsed time; preserve failures for actual server/transport/protocol errors.
- Process incoming replies before definition/rename expiry, respecting the
  four-frame budget and deferring expiry while complete frames remain queued.
- Ignore late replies after completion/expiry. No server cancellation/progress
  architecture or Nerd changes in this stage.
- Five focused native regressions passed. The delayed Windows fake-server test
  passed slow startup/analysis, editing, stale-batch recovery and actual server
  exit failure; the previous installed build failed its startup-delay baseline.

## T38 — Sliding LSP issues panel — done

- Matt requested a scrolling issues panel sliding up like the Space menu.
- Manual access through Space d or `:diagnostics`; live server state/failure
  details and current diagnostics wrap inside an opaque bottom overlay.
- Up/Down, PageUp/PageDown, Home/End scroll; Escape closes. Input is consumed,
  existing pane geometry/message/caret retained, and tiny terminals stay bounded.
- All 223 native tests and release Windows ConPTY passed. The terminal check
  exercises opening, scrolling, blocked typing, closing/reopening and unchanged
  saved contents after process exit. Reviewed formatting and diff checks passed.
- No Nerd changes required. The PanelCraft space remains unavailable.

## T37 — Compact LSP status and F12 definition — done

- Show `LSP…` while starting, `LSP~` while synchronising, `LSP` when current and
  `LSP!` on failure in named Nerd buffers, including panes at least 24 columns.
  Narrow Nerd panes use the compact mode badge; wide panes retain diagnostics.
- F12 aliases Normal-mode `gd`, with the same asynchronous lookup/history;
  modifiers and release events are ignored, and counts are rejected.
- All 221 native tests pass, including lifecycle rendering at 24/40/80 columns
  and F12 handling. Release ConPTY passes a real F12 jump plus LSP status,
  Unicode/CRLF saves, continuation, discovery and formatting.

## T36 — Windows port — done

- Native Windows IO, locking, discovery and child processes use platform blocks;
  shared editing and `std.term` remain common to both platforms.
- Windows uses UTF-16 APIs, atomic replacements, nonblocking pipes and owned jobs.
- Matt authorised integrating compiler prerequisites directly into `~/nerd` on
  its existing `fix-impl-target-signatures` branch. Commit `ffc76657` restores the
  required compiler/runtime fixes; `28bd1b51` assertion and formatter fixes keep
  native tests and source formatting correct. The unrelated image-viewer edit
  is preserved. Compiler branches are backed up on `hub`; the final compiler
  is installed directly from `~/nerd` after its full test/format/install gate.
- Initial Windows debug/release and ConPTY checks passed. The final native suite
  passes 221 tests with this checkout's matching modules (the earlier isolated
  compiler included additional module tests and reported 235).
- `windows-support` is pushed to origin; installation uses `just install`.
- PanelCraft returned “Space not found”; this document remains the task record.

## T35 — C mode and incremental source highlighting — done

- Recognise `.c`/`.h`; highlight C tokens, comments, literals and preprocessor
  directives using optional shared document metadata and existing syntax styles.
- Tokenise joined backslash-continuation groups, map spans to physical source
  lines and propagate edits until unchanged lexer state converges.
- Make `%` ignore comments and strings; keep identifiers neutral, byte-preserving
  saves and no new dependencies. C LSP/formatter selection remains future work.
- Added lexical, mode recognition, incremental/history and terminal regressions.
  Four focused native tests and the release C terminal scenario passed; type
  checking, reviewed formatting, Python compilation and diff checks passed.
  No full-suite run this round (T32 cadence round three). Commit/push and
  installation evidence are recorded on the sole agreed-task panel.

## T34 — Replace the final pane with an empty buffer — done

- Ctrl+W/Space w c leaves the last pane displaying a fresh unnamed Normal buffer,
  retaining the previous buffer, unsaved edits and undo history as hidden work.
- Already fresh empty unnamed panes do not create repeated empty buffers.
- Add native coverage and update the existing Ctrl+W terminal regression.

T33/T34 verification: three focused native file-ranking tests and two release
terminal groups (ranking and Ctrl+W panes) passed. Type checking, reviewed
formatting with installed Nerd ce8cf2af, Python compilation, UTF-8 and diff checks
passed. Native final-pane regression added for later suite runs. No full ME
suite or repeated build matrix was run, following T32. Required commit/push and
installation follow; final revision and binary identity are recorded on the panel.

## T33 — Rank file-picker matches — done

- Exact basenames, prefixes, substrings and compact fuzzy filename matches
  precede path-only matches; slash queries rank full paths. Keep Unicode folding,
  deterministic shorter-path/alphabetical ties and buffer MRU order.
- Merge ranked discovery batches, follow the best result by default, retain
  deliberate selected identity and reset it on query edits.
- Nerd fix ce8cf2af corrects comparison-pattern lookahead consuming a following
  on statement's arrow. Both parsers are fixed; runtime/formatter regressions and
  its full gate passed (79 passed, zero failures, two platform skips). Pushed on
  agent/fix/format-return-comparisons and agent/main; installed directly from
  ~/nerd on main. Clean merged worktree/local branch removed. No ME workaround.

## T32 — Reduce test invocation frequency — done

- Keep writing regression tests. Use relevant focused checks as needed, with a
  full native/terminal run roughly every 8–10 implementation rounds or sooner
  when broader validation is warranted. Avoid routine duplicate matrices.
- Policy recorded in AGENTS.md and docs/testing.md, with a manual cadence and
  honest last-full-run evidence. Interrupted the queued full run for T30/T31;
  use focused validation instead. This changes testing policy, not coverage.

T30/T31 verification: two focused native line-change tests and five release
terminal groups passed (Tab completion, existing file completion, cc/qc,
live filtering and command completion). Type checking, reviewed formatting,
Python compilation, UTF-8 and diff checks passed. Full suites and repeated
build matrices were deliberately not run under T32. Commit/push and installation
follow; final revision and installed binary identity are recorded on the panel.

## T31 — Indented line changes with cc and qc — done

- Make unselected c pending; cc changes the current line and qc changes the
  linewise selection, retaining indentation and a line separator.
- Enter Insert at the retained indentation. Keep word/character selection c,
  cancellation, undo and recording; cover CRLF, tabs, empty/last/multiple lines.

## T30 — Tab accepts filename completion — done

- Tab accepts the selected filename like Enter; accepting a directory continues
  completion into it, stopping at the next ambiguous choice.
- Retain live filtering, zero-match handling, Up/Down choice, command-name
  cycling and the separate Enter required to execute the command.

## T29 — Keep labelled find active when Shift is pressed — done

- Ignore standalone modifier-key events during character entry and label
  selection; allow `fS` to find uppercase S in enhanced keyboard protocols.
- Preserve case-sensitive matches, source/undo state and ordinary cancellation.
- Reproduce against the prior installed binary; verify both Shift keys,
  press/repeat/release reports, uppercase targets, labels and cancellation.
- Verified: all 231 native tests (118 ME + 113 imported) and four focused
  terminal groups in debug and release passed: modifier-aware labelled find,
  existing labelled find, enhanced key actions and keyboard diagnostics.
  Type checking, reviewed formatting, Python compilation, UTF-8 and diff
  checks passed. Commit/push and release installation follow; final revision,
  installed checks and binary identity are recorded on the sole panel.

## T28 — Restore semantic highlights during rename entry — done

- Highlight server-confirmed occurrences across visible affected panes while
  the floating name field is open; exclude unrelated spelling matches.
- Discover ranges with a read-only same-name LSP request, preserving text,
  undo history and input typed before its reply.
- Keep Enter as the single confirmation, immediate validated application and
  per-buffer undo. Escape cancels pending discovery and the field together;
  discard stale/late replies and clear highlights on cancellation/application.
- Verify real Nerd, shared panes, unchanged edits, delayed discovery, early
  confirmation, cancellation and existing rename transport/error/undo paths.
- Verified: all 230 native tests (117 ME + 113 imported) and all five focused
  rename terminal groups passed in debug and release, including real Nerd.
  Type checking, reviewed formatting, Python compilation, UTF-8 and diff checks
  passed. Required commit/push and release installation follow; final revision,
  installed rename checks and binary identity are recorded on the sole panel.

## T27 — Apply Nerd rename without a preview step — done

- Enter in the floating name field, or `:rename name`, requests the LSP rename
  and immediately applies the validated reply without another confirmation.
- Keep name feedback/recovery, stale-state cancellation, all-target validation,
  unsaved edits, pane focus and one undo unit per affected buffer.
- Retain preview machinery for possible future modes; Markdown policy remains
  undecided and no Markdown rename is added.
- Verify field confirmation, direct commands, enhanced Enter, real Nerd and
  cross-file application/undo, invalid replies and delayed cancellation.
- Verified: all 229 native tests and all four focused rename terminal groups
  passed in debug and release, including real Nerd and cross-file undo.
  Type checking, reviewed source formatting, Python compilation, UTF-8 and
  diff checks passed. Commit/push and release installation follow; final
  revision and installed checks are recorded on the sole agreed-task panel.

## T26 — Rename entry beside the symbol — done

- Float the existing selected-name field near the source caret, below when it
  fits and above otherwise; clamp to the focused pane at its edges.
- Keep pane geometry, source position, name editing and validation unchanged.
  Show feedback and Enter/Escape hints inside the popup; mask covered glyphs.
- Preserve the bottom review overlay and semantic highlights after Enter.
- Verify split panes, horizontal scrolling, edge placement, tiny/resized
  terminals, selected text, cancellation, validation and ordinary rename undo.
- Verified: all 229 native tests (116 ME + 113 imported), 11 focused debug
  terminal groups and the same 11 release groups passed. Coverage includes
  rename UX/transport/real Nerd, command completion, buffers, leader menu,
  presentation, grapheme resize and pane controls. Type checking, reviewed
  formatting, Python compilation, UTF-8 and diff checks passed. Rendered popup
  inspected. Required commit/push and release installation follow; final
  revision and installed rename checks are recorded on the sole panel.

## T25 — Rename presentation and occurrence highlights — done

- Prefill and select the current Nerd identifier in a dedicated rename field;
  retain entered names with validation feedback and show pending work.
- Use a bottom preview overlay with counts, grouped before/after snippets,
  persistent Apply/Cancel controls and scrolling; preserve underlying panes.
- Highlight the server-confirmed occurrence ranges in every visible affected
  pane while the preview is open; never highlight unrelated spelling matches.
- Retain snapshot/version checks, cancellation, unsaved edits, caret/focus and
  one undo unit per buffer. Enter applies the preview; Y/N remain aliases.
- Nerd fix `ff1efe32` corrects premature inference of returned local slices
  inside pattern bindings. Its full gate passed (79 stages, zero failures, two
  platform skips). Pushed on `agent/fix/pattern-return-local` and `agent/main`,
  installed directly from `~/nerd` on `main`; completed worktree/local branch
  removed. ME uses the installed compiler without a workaround.
- Verified: all 228 native tests (115 ME + 113 imported), all 79 debug terminal
  groups, eight focused release groups and the three final debug rename groups
  passed. Type checking, reviewed source formatting, Python compilation, UTF-8
  and diff checks passed. Rendered preview inspected. Required ME commit/push
  and release installation follow; final revision and installed checks are
  recorded on the sole panel. Details: design §44 and ms1-progress.

## T24 — F2 terminal compatibility — done

- Fix F2 failing to reach rename when terminals send CSI or tilde forms instead
  of SS3. Correct Nerd's terminal decoder rather than add an ME workaround.
- Cover legacy and enhanced F2 press/release reports through the real editor
  input path, including cancellation and ordinary rename preview/apply/undo.
- Nerd fix `d34a821d` passed the complete gate (79 passed, zero failures, two
  platform skips), formatting and all 110 terminal-module/imported native tests.
  Pushed to `agent/fix/term-function-keys` and `agent/main`, then installed
  directly from `~/nerd` on `main`. Installed compiler/modules match the source
  release; the clean merged worktree and local temporary branch are removed.
- ME type checking and all 225 native tests (112 ME + 113 imported) passed.
  Final terminal/release and installation evidence is in ms1-progress and the
  sole agreed-task panel.

## T23 — Whole-word W selection and Ctrl+Q — done

- Keep lowercase `w/e/b`; `W` selects the whole current word initially, then
  extends through the next word per press/count. Remove Normal `E/B` bindings.
- Preserve Unicode/BOM safety, counts, reversed selection spans and recording.
- Ctrl+Q invokes `:q` semantics, including snapshots, non-persisting/checkpoint
  failure safeguards, pending UI input and recording cancellation. See design §42.
- Verified: 214 native tests (102 ME + 112 imported), nine focused debug and
  nine release terminal groups passed: word motions, Ctrl+Q, normal/line deletion,
  macro failure/playback, recovery, confirmation recovery and picker recovery.
  Type checking, stable formatting, Python compilation, UTF-8 and diff checks
  passed. Required commit/push/install follow; final revision and installed
  verification are recorded on the sole panel.
- Nerd formatter UTF-8 boundary fix `b7a92b00` passed its full gate (77 passed,
  zero failures, two skips), was pushed on its fix/libc branches and installed
  directly from `~/nerd` on `remove-linux-libc`. Local Nerd main is integrated;
  remote Nerd main is unchanged. Completed worktree/local branch removed.

## T22 — Word movement and Shift selection — done

Uppercase selection policy superseded by T23; lowercase movement remains.

- Deliver before the T21 navigation work: lowercase `w/e/b` move; `W/E/B`
  extend selection using the corresponding word-start/end/backwards motion.
- Keep counts, anchor/reversal behaviour, Unicode/grapheme safety, Insert/prompt
  literal input and macro support. Initial boundary policy is in design §41.
- Replace terminal fixture uses of the former whole-word `w` binding with the
  appropriate explicit Shift selection before deletion/copy.
- Verified: 211 native tests (99 ME + 112 imported) and seven focused terminal
  groups on both debug and release passed: word motions, normal deletion,
  counted line deletion, macro failure/playback, Ctrl+HJKL and HJKL/line selection.
  Type checking, idempotent formatting, Python compilation, UTF-8 and diff
  checks passed. Required commit/push and installation follow; installed
  verification and the final revision are recorded on the sole panel.

## T21 — Navigation and selection follow-ups — done

- F2/:rename with an affected-file/edit preview and Apply/Cancel choice.
- `*`: next instance of the word under the cursor.
- `%`: matching brace.
- `f<character>`: monochrome buffer with highlighted labels replacing visible
  matches; one-key selection, or two-character labels when required. `fse`
  jumps to the `s` labelled `e`. Presentation only; never alter buffer bytes.
- The user settled interaction policies; detailed behaviour and initial bounds
  are in design §43/questions.
- Verified: 224 native tests (112 ME + 112 imported), all 78 debug terminal
  groups and 15 focused release groups passed. Real Nerd tests cover Unicode
  and imported cross-file rename, preview/cancel, saves and undo/redo; transport
  fixtures cover delayed/stale replies, document versions and disk races.
  Native checks cover all-buffer preflight, malformed/overlapping ranges,
  clipping, monochrome/wide-glyph masking and resize cancellation.
- Type checking, idempotent formatting, Python compilation, UTF-8 and diff
  checks passed with installed Nerd `1f3e4478` from published main. Required
  commit/push/install follow; final revision and installed checks are recorded
  on the sole panel. No Nerd changes were needed for T21.

## T20 — Go-to-definition and cursor navigation history — done

- Normal `g` is the go-to prefix; implement `gd` using the installed Nerd LSP.
- Alt+Left/Right move backwards/forwards through jump cursor positions.
- Reuse buffers, retain other pane views and guard asynchronous responses.
- Verify same/cross-file jumps, return positions, history branching, UTF-16,
  failed targets and responses delayed across navigation/editing. See design §39.
- Verified 208 native tests (96 ME + 112 imported), all 71 debug terminal groups,
  and six final focused groups on both debug and release using the updated
  installed Nerd. Type checking, idempotent formatting, Python compilation,
  UTF-8 and diff checks passed. Required commit/push/install follow.
- Nerd UTF-16/JSON surrogate fixes passed its complete gate (77 passed, zero
  failures, two skips), were pushed and installed directly from `~/nerd` on
  `remove-linux-libc` at `428d6826`. Local Nerd main is integrated; remote Nerd
  main is unchanged. The completed worktree/local branch have been removed.

## T19 — Verify formatting undo and recovered history — done

- Keep existing self-contained before/after undo records; do not introduce
  external snapshot files or change continuation/exit semantics.
- Verify edits before/after multiple formats, full undo/redo, byte-offset changes,
  UTF-8/endings, and checkpoint recovery at every applied history position.
- Exercise real terminal undo/redo and restart with both undo and redo entries;
  confirm memory history operations preserve disk bytes and the saved baseline.
- Cover unchanged saves preserving redo and reformatting replacing its redo branch.
- Verified: all 202 native tests (90 ME + 112 imported) and four focused
  terminal groups on both debug and release passed: formatting history,
  formatting save, continuation recovery and undo carets. Type checking,
  idempotent formatting, Python compilation, UTF-8 and diff checks passed.
  No runtime/history-alignment fix was needed; the release binary is unchanged.
  Commit/push and installation follow; the panel records installed verification.
  See design §38 for scope and behaviour.

## T18 — Format Nerd files on save — done

- Run the installed `nerd format` on a private copy before committing all Nerd
  saves, including clean buffers and save-as into `.n`.
- Retain overwrite approval and revalidation, atomic replacement and source edits
  on formatter failure. Keep successful formatting undoable and repair all views.
- Formatting runs outside the terminal loop with a 30-second child deadline,
  isolated standard descriptors and cancellation/timeout termination/reaping.
  Guard revisions/target identity and serialise save-and-quit; see design §37.
- Verified: 201 native tests (89 ME + 112 imported), all 68 debug terminal
  groups and eight focused release groups passed. Nerd picker fixtures now
  expect the formatter's trailing newline; affected/remaining groups passed on
  rerun. Type checking, idempotent formatting, Python compilation, UTF-8 and
  diff checks passed. Required commit/push and installation follow; the panel
  records the final revision and installed smoke results.

## T17 — Normal initial state, intelligent indentation and character cuts — done

- Always begin new/opened/restored buffers in Normal, including Ctrl+N and
  empty/BOM-only files; merely focusing existing work retains its state.
- Intelligent Enter/o/O indentation: retain whitespace and local line endings,
  add lexical Nerd delimiter rules and Markdown list/quote/task continuation.
  Keep generated edits as single undo units and update shared views.
- `x` without selection cuts one complete grapheme, including indivisible CRLF,
  into the characterwise clipboard. EOF preserves clipboard/history.
- Initial implementation details are in design §36; general mode configuration
  remains open. This supersedes empty-buffer Insert and no-auto-indent policies.
- Verified: 199 native tests (87 ME + 112 imported), all 64 debug terminal
  groups and five focused release groups passed. Type checking, idempotent
  formatting, Python compilation, UTF-8 and diff checks passed. Commit/push and
  release installation complete this slice; installed editing smoke follows.

## T16 — Nerd mode and LSP support — first delivery complete; further services queued

- Recognise `.n` as Nerd, use detected indentation or a four-space fallback,
  and provide incremental stateful lexical highlighting through an optional
  typed cache shared by panes. Handle comments, strings/triple strings, packed
  integers and nested interpolation without regex matching or source mutation.
- Start the installed `nerd lsp` lazily for named Nerd buffers. Keep bounded,
  non-blocking protocol transport independent of syntax metadata. Synchronise
  opens, full-content changes and closes using document revisions/versions.
- Show current diagnostics in the gutter and wide status line; `:diagnostics`
  displays details and `:lsp-restart` retries failures. Suppress stale results
  across every open Nerd buffer, including dependency edits. Crash/timeout and
  malformed-message handling preserve editing; teardown is bounded and reaped.
- First-delivery defaults and limits are in design §35. Completion, hover,
  additional navigation and provider/recognition configuration remain later
  scope; T18 adds Nerd formatting on save and T20 adds go-to-definition/history. This does not select a Markdown provider.
- Three independently reproduced Nerd bugs took priority: indexed compound
  assignments, array-field indices mistaken for box type arguments, and packed
  literals hiding source tests. Dedicated worktrees and complete compiler gates
  precede direct installation from the existing libc-fix branch. Detailed
  evidence and final ME verification are recorded in MS1 progress.
- Verified: 195 native tests, all 62 debug terminal groups and eight focused
  release groups passed. Type checking, formatting idempotence, Python compilation
  and diff checks passed. Commit/push and release installation complete this slice;
  the installed Nerd scenarios and release-binary identity are checked afterwards.

## T15 — Restore snapshot-based :q — done

- Restore ordinary :q checkpointing unsaved/unnamed work before exit.
- Keep refusal on checkpoint failures and for unsafe non-persisting sessions.
- Keep macro draft cancellation, :wq/:q! behaviour and T13's overwrite confirmation.

- Verified 181 native tests and nine focused terminal groups on both debug and
  release, including actual :q recovery, unnamed work, macro cancellation,
  checkpoint failures, non-persisting sessions and overwrite confirmation.
  Type checking, idempotent formatting, Python compilation and diff checks passed.
  Required commit/push and installation follow, with installed recovery and
  confirmation checked afterwards.

## T14 — Refuse :q with unsaved changes — withdrawn

Delivered in 14e9410, then withdrawn by Matt after recalling snapshot recovery.
Ordinary :q should checkpoint unsaved work and quit, as it did before T14.

## T13 — Confirm existing save-as targets — done

- :w/:ww to a different existing target show File <file> exists - save? (Y/N).
- Resolve home-relative/relative/absolute paths consistently. Y saves and
  reassociates; N/Escape preserve target and buffer path. Same-inode aliases use
  ordinary save/conflict rules; :w! remains explicit force.
- Revalidate source revision and approved target identity, metadata and bytes.
  Keep confirmation input isolated and resume :wq only after successful approval.
- Verified 181 native tests and six debug plus six release terminal groups,
  including relative/home/absolute paths, spaces, completion, cancellation,
  reassociation, same-inode aliases, symlink retargeting, target/source changes and
  :wq continuation. Type checking, idempotent formatting, Python compilation and
  diff checks passed. Required commit/push and installation follow, with an
  installed confirmation check afterwards.

## T12 — Backspace selection rules and legacy reports — done

- Insert Backspace deletes backwards or removes the selection; Normal Backspace
  only removes a selection, with no effect on text/caret/history otherwise.
- Legacy 0x08 and 0x7f both mean ordinary Backspace. Explicit Ctrl+Backspace retains
  word deletion in Insert and selection-only deletion in Normal.
- Retain interaction state, selection replacement, history, prompt editing and
  playback; keep the existing Insert Tab-space grouping policy.

- Verified 181 native tests and six focused terminal groups on both debug and
  release (both Backspace groups, word deletion, both repeat groups and Normal
  deletion). The new Normal no-selection regression fails on the previous release.
  Formatting is idempotent; type checking, Python compilation and diff checks
  passed. Required commit/push and installation follow, with installed Backspace
  checked afterwards.

## T11 — Backspace retains Insert — done

- Ordinary, legacy and Ctrl+Backspace preserve the interaction state, including
  at the start of a buffer or in an empty buffer.
- Preserve existing grapheme/word deletion, selection, history and prompt behaviour.
- Verified typing immediately afterwards, including macro playback and empty-buffer
  no-ops, across ordinary/legacy/enhanced reports and paired release events.
- The new terminal regression fails against the previous installed release.
  All 181 native tests and four focused terminal groups on both debug and release
  passed, including existing word-deletion and repeat checks. Formatting is
  idempotent; type checking, Python compilation and diff checks passed.
  Required commit/push and installation follow, with installed Backspace checked
  afterwards.

## T10 — Cancel unfinished recordings — done

- Ctrl+G cancels in Normal or Insert without reverting edits or replacing the
  previous completed macro. Keep the current interaction state.
- Quitting cancels the draft; `:q`, `:q!`, `:wq` and terminal signals preserve
  their ordinary continuation/save/discard behaviour.
- `[]` clears the completed macro. Release and paired text events act once;
  cancellation also clears pending counts/delete commands.
- Verified 181 native tests (69 ME + 112 imported), all 48 debug terminal
  scenarios, release cancellation and both repeat scenarios, idempotent formatting,
  type checking, Python compilation and diff checks. Required commit/push and
  release installation follow, with installed cancellation checked afterwards.

## T9 — Modes M1: foundation and Markdown — in progress

- Introduce customisable systems based on recognised file type.
- Modes determine LSP, formatting, syntax highlighting, indentation and related
  file-type behaviour and provider choices.
- First modes milestone: foundations plus Markdown support as the first mode.
- Add LF/CRLF and recognised file type to the status line.
- Matt requested implementation of Markdown support after activating T9.
- Built-in delivery: case-insensitive .md/.markdown recognition, buffer-owned
  revision-cached source highlighting shared by panes, actual LF/CRLF/MIXED/NONE
  status, Plain Text fallback and two-space Markdown indentation fallback.
  Existing indentation detection and Enter behaviour remain in use.
- Successful save-as and restoration rederive mode; failed/cancelled saves retain
  it. Narrow panes prioritise existing status and warnings over added metadata.
- Configuration/schema, overrides and LSP/formatter providers remain open T9 work;
  this delivery does not complete the whole customisable modes milestone.
- Agreed follow-up: fully optional buffer-owned line metadata and incremental
  Markdown highlighting. Then begin LSP support with Nerd mode (T16).
  Other later modes milestones remain unscoped; the macro follow-ups are delivered by T49 below.
  See design §35 and questions.
- Built-in delivery verified with 187 native tests, all 57 debug terminal groups
  and nine focused release groups, plus final Markdown/lexer regression checks.
  Type checking, idempotent formatting, Python compilation and diff checks passed.
  Required commit/push and release installation follow; detailed evidence is in
  ms1-progress.
- Incremental follow-up delivered: optional typed line metadata, edit-derived
  invalidation, line-relative spans and propagation until lexer state converges.
  Plain Text allocates no cache; panes share analysis. Setext dependencies and
  fences are retained. Document projection/index rebuilding remains linear.
- Verified 189 native tests, all 58 debug terminal groups and 13 focused release
  groups, including full-analysis comparisons through batched edits/history and
  real terminal fence/setext undo. Type checking, idempotent formatting, Python
  compilation and diff checks passed. Required commit/push/install follow, with
  installed Markdown checks afterwards. T16 is the next agreed mode/LSP work.

## T8 — Pending d and counted dd line deletion — done

- d immediately deletes an existing selection; otherwise it waits for dd.
- dd deletes the current line; a numeric prefix such as 3dd deletes that many.
- Show pending d/count, allow Escape cancellation, and preserve Insert literals.
- Keep clipboard, one-operation undo, shared views and semantic repeat support.
- See design §34 for cancellation, final-line/BOM/ending and explicit-count policies.
- Verified 180 native tests (68 ME + 112 imported), all 47 debug and 47 release
  terminal groups, plus final focused deletion checks on both profiles for the
  explicit-count/selection refinement. Formatting is idempotent; type checking,
  Python compilation and diff checks passed. Required commit/push and installation
  follow, with installed deletion checks afterwards.

## T7 — Normal d deletes — done

Historical delivery: T8 supersedes unselected single-d behaviour after Matt's
pending-command clarification; selected d remains immediate.

- Bind Normal d to the existing Delete command: selection or one forward grapheme.
- Keep Normal, clipboard contents, ordinary undo/redo and repeat integration.
- Retain literal d in Insert/prompts/pickers and existing Ctrl+D duplication.
- Follow existing Delete behaviour at line endings/EOF and for unsupported counts.
- Verified 177 native tests (65 ME + 112 imported) and the focused Normal d PTY
  scenario on debug/release builds. Coverage includes Unicode graphemes, selected
  text, EOF, clipboard preservation, undo/redo, repeat, literal Insert/prompt text
  and unsupported counts. Formatting/idempotence, type checking, Python compilation
  and diff checks passed. Required commit/push and release installation follow,
  with the installed deletion scenario checked afterwards.

## T6 — Explicit repeat recording and playback — done

- Implement the agreed recording/replay direction in design §12: Normal-state
  `[` starts recording, `]` ends it and `.` replays; brackets remain text in Insert.
- Recording uses normal individual undo units; one replay is one undo unit.
- Preserve the agreed failure policy: retain completed edits as a single undoable
  group and report the failure, rather than automatically rolling them back.
- First scope: current-buffer editing/navigation and one recording per session,
  reusable in another buffer. Capture semantic mode/selection changes, correct
  recipes on undo/redo, refuse file/pane/buffer/Space actions and retain grouped
  history in continuation. Initial policies and bounds are in design §32.
- Verified 176 native tests (64 ME + 112 imported), all 45 debug and 45 release
  terminal groups, and final focused repeat checks on both profiles, including
  count refusal. Formatting is idempotent; type checking, Python compilation
  and diff checks passed. Required commit/push and release installation follow,
  with installed recording/failure PTY scenarios checked afterwards.

Language intelligence, desktop clipboard and configuration are not added to this
queue by implication.

## T5 — Split-pane UI — done

- Support pane creation, focus and closing, with independent views of shared text.
- Keep shared buffer history and semantic position adjustment across views.
- Space w opens the Windows submenu: h splits side by side; v above/below;
  s chooses the longest axis, accounting for terminal cell proportions; c closes
  the current pane; w picks a file before automatic splitting.
- Space h/j/k/l or Space plus cursor keys focus the corresponding neighbour.
  Stay put when none exists; do not wrap.
- h/v/s share the current buffer with a new independent view and focus it.
- Closing a pane keeps its buffer open. Keep the last pane rather than quitting.
- Space w w creates/focuses a pane only after a successful file selection/open;
  cancellation or failure preserves the layout. Space Space stays as it is.
- Document initial ratios, minimum sizes, neighbour ties and resize policy while
  implementing. See design §28 and questions for the agreed scope.
- Implemented as a bounded split tree with one view per leaf and global overlays.
  Continuation v4 retains tree/focus/views; versions 1–3 migrate to a single pane.
  Buffer deletion rebinds affected panes without collapsing the layout.
- Initial policy: equal splits, one-cell dividers, 12 columns by 4 rows minimum,
  at most 16 panes. Small terminals retain the tree and show the focused pane.
  Directional ties use facing-edge distance, physical centre and stable slot.
- Verified 166 native tests (54 ME + 112 imported), all 40 debug and 40 release
  PTY groups, format/type checking, Python compilation, diff checks and a rendered
  three-pane preview. The final relative-status-path refinement has native and
  focused debug/release pane coverage. Required release installation follows
  commit/push, with both pane groups checked against the installed executable.

## T5a — Pane feedback, split naming and terminal exit — done

- Brighten the focused pane background, including blank space and composite glyphs.
- Correct Space w h to side by side and Space w v to above/below. Retain automatic
  orientation and existing layouts; make menu/help descriptions unambiguous.
- Fix queued/delayed terminal reports reaching the shell on exit, in Nerd std.term.
  Verify normal, forced and signal exits with clean subsequent shell input.
- Nerd terminal cleanup `68c2f47d` and assertion-value fix `2b3f6987` each passed
  the full 77-stage gate with two platform skips. Both are pushed on their fix
  branches and remove-linux-libc, integrated into local main and installed directly
  in ~/nerd on remove-linux-libc. Completed worktrees/local branches are removed.
- ME verification: 166 native tests, all 41 debug and 41 release terminal groups,
  formatting/type checking/idempotence, Python compilation and diff checks passed.
  A rendered preview was visually checked. Required ME installation follows
  commit/push, with installed exit/pane/leader smoke checks.

## T5b — Ctrl+W closes the focused pane — done

- Ordinary Ctrl+W uses pane closing rather than buffer deletion. Collapse only
  the focused pane, retaining buffers and unsaved work; keep the last pane open.
- Preserve other panes' buffer identities and navigation, including shared views.
- Retain selected-buffer deletion/refusal inside the buffer popup and :kill[!].
- Regression coverage includes three distinct buffers, shared/unsaved buffers,
  legacy control bytes, enhanced reports, ignored releases and paired text.
- Verification: 167 native tests (55 ME + 112 imported), all 42 debug PTY groups
  and all eight release pane/buffer-picker groups passed. Formatting is
  idempotent; type checking, Python compilation and diff checks passed. The final
  prompt-cancellation preservation also passed native and focused release checks.
- Required commit/push and release installation follow verification, with installed
  Ctrl+W pane and selected-buffer popup regression checks.

## T5c — Ctrl+N creates an unnamed buffer — done

- Create/focus a new unnamed buffer in the current pane. Originally entered
  Insert; T17 supersedes that policy with Normal.
- Preserve existing buffers, unsaved work and other panes.
- Support legacy and enhanced reports; ignore releases and suppress paired text.
- Retain normal continuation and popup input scope; reject counts.
- Verified 168 native tests (56 ME + 112 imported), all 43 debug terminal groups,
  the release Ctrl+N scenario, type checking, idempotent formatting, Python
  compilation and diff checks. Required commit/push and release installation
  follow, with the installed new-buffer scenario checked afterwards.

## T4 — File picker and Space leader — done

- Discover and filter file candidates without blocking normal input.
- Support cancellation and opening/focusing a selected file.
- Settle discovery roots, matching, hidden/ignored files and symlink policies.
- Reuse T3; retain Linux filename fidelity and validate stale candidates.

Agreed delivery: startup-folder root, Unicode case-insensitive subsequence
matching, Normal Space Space/`:files`, all hidden/ignored files included, and
file/directory symlinks followed with ancestry-based cycle detection. The Space
leader shows its known-key menu after one second. Other roots, toggles and
previewing unopened contents are separate choices.

Discovery uses a cancellable child and non-blocking pipe; query filtering and
candidate publication advance in bounded simulation batches. Reopening scans
fresh; no-match/stale/error cases retain the popup. Existing buffers are reused,
unsaved work survives cancellation/opening, and Ctrl+W never closes a file row.

Verification: installed Nerd `c80d7775` on `remove-linux-libc`; formatting,
checking, all 159 native tests (47 ME + 112 imported), all 36 debug and 36 release
PTY groups, Python compilation and diff checks passed. Both ME profiles have no
ELF shared-library dependencies or interpreter. Release installation uses
`just install`; the focused installed picker checks cover both new PTY groups.

## T4a — Ctrl+HJKL navigation — done

- Ctrl+H/L mirror Ctrl+Left/Right word movement; Ctrl+J/K mirror Ctrl+Down/Up
  scrolling. Preserve interaction mode and existing count/Shift behaviour.
- Use enhanced key reports; retain ambiguous legacy Backspace/Enter behaviour.
- Suppress associated text and ignore releases while retaining repeats.
- Verified formatting/type checking, 160 native tests (48 ME + 112 imported),
  all 37 debug PTY groups and the focused release Ctrl+HJKL group, plus Python
  compilation and diff checks. Installation uses the tested release build.

## T4b — Sliding Space menu overlay — done

- Show the Space menu as a styled overlay sliding up from the bottom, retaining
  the one-second delay and immediate Space Space action.
- Preserve underlying views/messages and mask native/composite text underneath.
- Prepare declarative grouped sequences, path headings and parent navigation.
- Historical: Space b d was illustrative; T58 now assigns buffer diagnostics.
- Verified formatting/checking, 162 native tests (50 ME + 112 imported), all 38
  debug and 38 release PTY groups, Python compilation and diff checks. A rendered
  PTY preview was visually checked; release installation uses `just install`.
- Follow-up: reduce the menu delay to one second. Native checks cover the
  999/1,000 ms boundary; focused debug overlay/file-picker and release overlay
  checks verify the updated timing.

## T3 — Popup/picker foundation, buffer switcher and Ctrl+W — done

- Normal `,` opens a large popup with a reusable top fuzzy-search widget.
- Case-insensitive ordered-letter matching; Unicode 16 default full case folding.
  Keep MRU result order, current first, second row selected initially. Enter chooses.
- Escape cancels; Up/Down/Page keys select/scroll; query edits never edit documents.
  Keep input/focus, query, candidate selection and dismissal separate from buffers.
- Original delivery: Ctrl+W closes the active saved buffer; T3d below adds
  highlighted-row closing. Otherwise show
  an error. No implicit save/discard; retain `:kill!` for explicit forced removal.
- Persist validated MRU order in continuation v3 with v1/v2 import. Keep view IDs,
  history and typed-buffer fidelity independent; preserve literal comma in Insert.
- Fix cross-view associated-text suppression, not just Ctrl+W's immediate case.
- Found/fixed two Nerd formatter issues in dedicated worktrees: empty defaults at
  the wrap boundary and CST slice-assignment targets. Full gates/install/push and
  cleanup follow the compiler policy; no ME syntax workaround.
- Nerd `5535aaf9` / `46c711eb` pushed to their fix branches and retained on local
  main; each full gate passed (72 passed, 2 platform skips). Both direct installs
  passed from unchanged libc-removal `174a4576`; integration there remains pending.
- ME verification: 154 native tests (42 project + 112 imported), all 30 PTY groups
  on debug/release, format/check/Python compilation and Unicode regeneration
  idempotence. Installed picker/recovery/Unicode-byte-path checks follow push/install.

## T3a — Multiple CLI files — done

Initial startup/failed-reset policy below is superseded by T3b; opening multiple
buffers and displaying the first successful argument remains unchanged.

- Accept `me [-r] [filename ...]`: load all paths into buffers and display the
  first successful filename. Keep restored work unless reset was requested.
- Reuse existing buffers/inode aliases and retain history/view state. Keep missing
  files unwritten until explicit save. Continue after individual open failures;
  exit 2 only if no buffers remain, preserving any old recovery snapshot.
- Keep existing option rejection, `-r`, home expansion and byte-safe paths.
- Verification: 154 native tests (42 project + 112 imported); 31 PTY groups on
  debug/release. New CLI checks cover first-file display, picker access, aliases,
  missing files, recovery, partial/all failures, spaces/home/raw bytes and options.
- Installed multi-file CLI regression/help checks follow commit/push/install.

## T3b — Fresh filename startup and opt-in continuation — done

- Plain `me file1 file2` erases the prior snapshot and loads only those buffers,
  no extra unnamed buffer. Display the first successful path.
- Bare `me` restores. Explicit `+filename` restores then adds/reuses files without
  losing other buffers/history/view state. Strip one plus before path expansion.
- Reject plain/+ mixtures, `-r`/+ and bare `+` before touching continuation;
  preserve literal leading-plus paths through `./+name` / `++name` respectively.
- Erase the snapshot before any opens, even if every path fails; erasure failure
  is fatal. `-r` also erases. Hold the continuation lock; second instances must
  never delete the owner's snapshot. Normal checkpointing records new work.
- Regression PTYs cover old unnamed work, exact buffer counts, bare restoration,
  +path focus/reuse, mixed-mode safety, failed opens/erase and terminal restoration.
  Existing recovery/alias tests now explicitly use +paths when restoration is intended.

## T3c — Right-hand buffer preview — done

- Read-only preview follows the highlighted picker entry without switching buffers.
- Render live in-memory text (including unsaved changes) from the first line,
  clipping rows/long lines with Unicode/grapheme/tab-safe rendering and no I/O.
- Preserve all view selections, history and MRU. No matches clear preview.
- Keep the query full-width; narrow/short screens show only the full-width list.
- Native and PTY checks cover selection changes, unsaved data versus disk,
  cancellation/no switching, empty results, Unicode/tabs/controls and resize.
- T3b/T3c verification: 155 native tests (43 project + 112 imported), all 33 PTY
  groups on debug/release, format/check/Python compilation/idempotence passed.
  Installed startup, CLI, preview/picker and help regressions follow push/install.

## T3d — Close the highlighted buffer from the picker — done

- Ctrl+W closes the highlighted buffer while the list is open; outside it, close
  the active buffer. A query with no matches makes Ctrl+W a no-op.
- Retain unsaved/new/missing-buffer refusal. The picker stays open on success
  or refusal, preserving query/caret and the selected row clamped to remaining
  matches. Rebuild candidate identities and preview after removal; empty results
  remain open. This refines the initial T3d dismissal behaviour.
- Closing another buffer preserves active work; closing the active buffer uses
  the existing MRU fallback, or a fresh empty buffer after the last close.
- Cover legacy/enhanced input, associated text and release suppression, filtering,
  dirty active/selected buffers, retained query/selection and last-buffer fallback.
- Verification: format/check, all 156 native tests, all 34 debug PTY groups,
  all five release buffer-picker PTY groups, Python compilation and diff checks
  passed. Pushed and installed at `b5be63e`; installed selected-close smoke passed.

## T2 — Open files with filename completion — completed

- Add `:e <path>` to open an existing file or create a new file-backed buffer.
- Reuse/focus an already-open file rather than duplicate its buffer.
- Do not discard other unsaved buffers; include opened buffers in continuation.
- Tab completes filenames using the folder prefix already typed.
- Retain Linux filename fidelity, including spaces and non-UTF-8 names.

### Agreed interaction and implementation

- User accepted Tab-triggered common-prefix expansion and unique completion;
  directory matches append `/`.
- Ambiguity opens a selectable list in the existing message area, not a live popup.
  Up/Down or further Tab selects, Enter accepts without executing the command,
  and Escape dismisses only the list, retaining the typed path.
- Further Enter executes the command. T2a below refines editing/filtering and
  keeps the input anchored at the bottom.
- The same path completion works for `:w`, `:w!` and `:ww`.
- Implementation choices: case-sensitive byte-prefix matches, deterministic
  byte ordering, dotfiles only when the current component starts with a dot,
  accessible symlink targets, and explicit no-match/directory errors.
- Paths after the first separator preserve bytes (including whitespace); no shell
  quoting or variable expansion. T2g adds leading `~`/`~/` home expansion.
  Presentation sanitises controls/invalid UTF-8 without
  changing the underlying filename bytes.
- Synchronous discovery is capped at 65,536 entries and 4,096 matches; exceeding
  either bound reports an error instead of pretending partial results are complete.

Delivery verification (`c153e0f`): 25 project native tests across 17 files and
all 18 PTY scenario groups on both debug and release passed, including actual Tab
events, list selection/cancellation, unsaved-buffer reuse, byte-safe paths and resize.

No split panes, generic command palette or language services are bundled into T2.

## T2a — Command completion and persistent bottom-anchored filtering — completed

- Tab completes command names before their separating space, including an empty
  command prompt. File commands switch to filename completion after that space.
- Use the same common-prefix, ambiguity-list, selection and accept/cancel rules.
  Completing/accepting a command must never execute it.
- Keep the command-entry line on the terminal's bottom row; show matches above it.
- Once open, keep filtering on typing and deletion, including one/zero matches.
  Do not silently expand the typed query while filtering; Enter accepts a match.
- Backspace can widen results beyond the original prefix. No-match navigation and
  Enter are harmless; Escape still dismisses the list without losing the query.
- Reuse a directory snapshot within the same folder prefix; changing folders
  rebuilds it. Closing/reopening completion refreshes discovery.
- Command-name completion ends when entering unsupported non-file arguments
  (for example, the number in `:buffer N`); numeric argument completion is not
  included. Cursor navigation still dismisses the list.

Verification: 26 project native tests across 17 files and all 20 PTY scenario
groups on both debug and release passed. Native checks also prove snapshot reuse,
fresh discovery on reopening, safe acceptance and no-match handling.

## T2b — Second-slash replace-all and confirmation — completed

- A second unescaped `/` switches forward search into replacement:
  `/old/new` replaces all non-overlapping matches throughout the buffer.
- Remove `:replace` and the `g` option; accept an optional closing slash.
- `/old/new/c` confirms: Y replaces, N skips, A applies all remaining, Escape
  stops while preserving approved edits. One complete/stopped operation is one undo.
- Preserve literal/case-sensitive matching, escaping, BOM/endings and shared-view
  semantic adjustment. Do not search newly inserted replacement text.
- Ordinary `/term` remains search; literal slashes must be escaped. T2c corrects
  the mistaken removal of the existing `//` origin; `??` also remains.
- Preview/cancel/malformed input never edit the document. Checkpoints during
  confirmation already contain a complete grouped history record.
- Implementation safety: other commands are blocked during confirmation; abort
  on unexpected document revision changes. Stop confirmation before saving.
- Verified: 28 project native tests across 17 files and all 22 PTY scenario
  groups on debug and release. Coverage includes partial-history codec/recovery,
  shared views, original-match semantics, skips, stopping, deletion, UTF-8/BOM/
  line endings and single undo/redo. Installed-binary checks run at completion.

## T2c — Retain double-slash search origin — done

- Restore `//term` as forward search from the document beginning; `/term`
  continues from the caret and `??term` remains backward from document end.
- Parse the optional leading origin before looking for replacement separators.
  `//old/new` and `//old/new/c` remain valid replacement forms.
- Preserve escaped literal slashes, remembered terms, preview cancellation and
  undo/confirmation semantics. An origin prefix alone never triggers an edit.
- Verified: 29 native tests and all 23 debug/release PTY groups. A confirmed
  compiler local-table use-after-free was fixed separately in Nerd `98883071`
  before rerunning the complete native suite. Installed checks run at completion.

## T2d — Colocate native tests — done

- Move the maximum number of native tests into source `test` sections, with
  helpers and test-only imports excluded from normal builds.
- All 29 named tests and 24 helpers moved across 14 implementation modules;
  remove all 17 standalone native test files. Cross-layer tests belong in the
  highest relevant module, without reversing production dependencies.
- `just test` runs `nerd test main.n`, discovering imported tests once. Keep real
  terminal/process checks in `tests/terminal.py`.
- Generate all 1,093 Unicode vectors into a marked `src/characters.n` test section,
  preserving handwritten code and tests. Update formatting and contributor docs.
- Verified: all 138 native tests pass (29 ME + 109 imported library tests);
  original ME test inventory is preserved exactly once; generation/formatting
  are idempotent; release binary is byte-identical to the pre-migration build.
  All 23 PTY groups pass on debug and release. Installed help/origin smoke passed;
  installation and smoke are repeated after pushing the completed change.

## T2e — Normal HJKL navigation and q line selection — done

- Add Normal `h`/`j`/`k`/`l` as arrow-equivalent left/down/up/right movement,
  including counts, grapheme boundaries, preferred columns and selection clearing.
- Reassign line selection from `l` to `q`, retaining counts/repeated extension and
  typed linewise clipboard behaviour. Arrow bindings remain available.
- Preserve literal HJKL/q input in Insert and prompts; leave uppercase bindings
  unchanged. Update help, references and native/real-key regressions.
- Verified: 140 native tests (31 ME + 109 imported), all 24 PTY groups on debug
  and release, and formatting idempotence. Installed HJKL/q and help smoke run
  after committing/pushing and installing the release executable.

## T2f — Keyboard diagnostics and std.term negotiation audit — done

- Add `:keys` for capabilities and decoded key/action/modifier/text inspection;
  test Ctrl+H versus Ctrl+Backspace without editing or saving. Escape closes;
  Alt+Page Up/Down scroll. Keep bounded, safe, non-persistent event history.
- Expose actual Kitty flags and probe completion in Nerd; distinguish zero,
  negative and pending replies. Fix partial-flag capability overclaims and fully
  consume private CSI replies. Keep negotiation in `std.term`, not local escapes.
- Add native and actual-protocol PTY regression coverage, command completion and
  docs. Dedicated Nerd worktree/full gates precede toolchain integration.
- Nerd `7cd7e0ec` is pushed and retained on local main; its full gate passed
  (72 passed, 2 platform skips). Required direct `~/nerd just install` passed from
  unchanged libc-removal `174a4576`; coordinated integration there remains pending.
- ME verification: 144 native tests (33 project + 111 imported), all 25 PTY groups
  on debug/release, and focused status/DA/key/resize/scroll checks. Installed checks
  run after push/install. No local protocol implementation was introduced.

## T2g — Home-relative opening, saving and completion — done

- Fix the reported `:e ~/.wezterm.lua` / `:e ~/.we<Tab>` failure: expand a complete
  leading `~`/`~/` from `HOME` consistently in file opening, saving and discovery.
- Keep `~/` in completed prompt paths; bare `~` completes to `~/` first. Preserve
  dotfile rules, live filtering, spaces/non-UTF-8 bytes and Linux symlink/`..`
  semantics. Do not add shell quoting, variables or `~user` lookup.
- Reject missing/non-absolute HOME without changing files/buffers. Keep literal
  leading tilde entries accessible with `./~`; completion adds `./` where needed
  rather than accidentally redirecting a literal cwd entry into the home folder.
- Colocated native regressions cover expansion edge cases and escaped literal
  completion; actual-key PTYs cover the reported dotfile case, buffer reuse,
  filtering, nested directories, all save forms, literal paths and symlink `..`.
- Verification: 146 native tests (35 project + 111 imported) and all 26 terminal
  scenarios pass on debug/release. Formatting/checks and Python compilation pass;
  final installed home-path/completion checks run after commit/push/install.

## T2h — Enhanced key releases must not execute commands — done

- Reproduce reported double cursor movement with actual `CSI 1;1:1C` /
  `CSI 1;1:3C` press/release bytes. Fix Nerd's shared CSI parser to retain event
  types for cursor, Home/End and tilde keys, not only CSI-u. Keep legacy presses
  and intentional key repeats working; do not work around parsing in ME.
- Ignore decoded releases before ordinary editor UI handlers, including message
  scrolling, while retaining releases in `:keys` diagnostics.
- Colocated native regressions cover key/action/modifier decoding, navigation
  counts, message scrolling and diagnostic capture. PTYs cover all four cursor
  directions, repeats, Home/End, Shift selections, deletion, prompts and traces.
- Nerd `40a30f21` pushed and retained on local main: full gate 72 passed with
  2 platform skips; formatting, native rerun and direct Nerd install passed from
  unchanged libc-removal `174a4576`. Coordinated integration there is still pending.
- ME: 148 native tests (36 project + 112 imported), all 27 PTY groups on debug and
  release, checks/format idempotence/Python compilation passed. Installed enhanced
  navigation and diagnostic regressions run after commit/push/install.

## T1 — Improve mode and status readability — completed

- Normal state: green cursor and green status bar.
- Insert state: red cursor and red status bar, signalling editing danger.
- Use a clearer UTF-8 status presentation without requiring a special font.
- Retain textual mode labels, file/modified/conflict/persistence information,
  position and buffer identity. Keep narrow terminals and resizing safe.
- Validated native cell contrast, mode colours, narrow warnings and layouts;
  real PTY output includes both palettes, UTF-8 markers and complex-glyph RGB.
- Full verification: 23 project native tests across 16 files and 16 PTY scenario
  groups on both debug and release builds. Committed/pushed as `02b938d` and
  installed; installed-binary presentation smoke passed.

## T0 — Replace the ME panels — completed

Removed the previous progress, design and feature panels. Created one agreed-task
tracker. Detailed design and verification evidence remain in repository documents.

## Notes

Dated reconciliation and historical context, newest first.

### Panel reconciliation — 9 December 2026

The existing local-server panel is refreshed from this task record and verified
results. T9 remains partial for customisation/configuration; T16's initial Nerd
services, later completion/signature/hover and formatting/navigation deliveries
are installed, while provider/recognition configuration remains open. T49 clears
the old macro follow-up. T41's historical install block and T42's compiler-main
integration wait are resolved: their work is retained in current main and the
current editor/compiler are installed.

ME main/origin/main is fad5035 and Nerd main/agent/main is b40fde6d. No outstanding
branch commits or stashes remain. December 8 Linux coverage: 296 native tests,
102 terminal scenarios passed, one external JSON/YAML/C# group skipped for absent
tools. December 9 debug/release builds with 16 workers and CLI help pass; installed
release matches. These Linux results do not replace recorded Windows evidence.
Personal hello.n and test.txt stay local by Matt's explicit instruction.

### LSP assistance — validated; installed on Linux, 5 December 2026

Completion, signature help and Shift+K hover are implemented and validated: 259
Windows-native tests and both Windows ConPTY suites pass; final viewport-prefix
regressions (three tests) and release rebuild pass. See design.md for controls
and request/ownership rules. Linux real-LSP and viewport checks pass after the
GitHub update and installation. Both stages are installed on Linux; no new
Windows installation is claimed.

### Viewport controls — 2 December 2026

Mousewheel scrolls the active document viewport by three lines per notch without
moving the selection, in either editing mode. Modal panels retain input ownership.
Normal zz centres the cursor line, zt places it one row below the top, and zb one
row above the bottom. Go-to-definition places its target one-quarter down the
viewport, clamped at the start of the file. Two focused viewport tests pass,
covering selection preservation, boundaries, tiny views and chord cancellation.

### Agreed bug follow-ups — delivered by T49

- Persist completed macros across restarts and record `:` commands for playback;
  quitting must discard the draft and preserve the previous macro.
- Delivered and installed by T49; this is no longer a pending task.

### Agreed MS2 work

The following tasks were explicitly accepted after T1/T2. T3's detailed
interaction is agreed and implemented; T4/T4a/T4b, T5/T5a and T6 are complete. T2's filename
completion still uses the existing message area, separate from the reusable popup.
