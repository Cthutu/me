# ME — Matt's Editor

Space b opens the buffer menu: b picker, k kill, i information, d diagnostics, n
new and s save. Killing a modified buffer asks Y/N; Escape also cancels. Ctrl+W
closes the focused pane and keeps its buffer open. Special reports use reusable
names such as `*doctor*`. Tool discovery uses the editor's inherited PATH,
including mise shims.

See [Language tools and doctor](docs/languages.md) for Z80/Z80N, JSON, YAML, C# and XML
support, tool installation and `:doctor` reports.

ME is a modal Linux and Windows terminal editor written in **Nerd**, using
`std.term`. MS1 is implemented and debug/release regression-tested, providing
precise, Notepad-level text editing with persistent continuation, shared buffer
history, and independent view state. MS2 adds split panes and a file picker with
cancellable discovery under the project folder. Nerd, JSON, YAML and C# have
language-server diagnostics, definitions, completion, hover and signatures, with
rename and formatting where their tools support them; Space a (or Ctrl+.) offers the
server's code actions (quick fixes and refactorings); C, Python and Markdown
have highlighting modes, and XML has highlighting, tag-aware indentation and
closing-tag completion with prettier formatting. sjasmplus Z80/Z80N mode
recognises `.s`, `.asm`, `.z80` and `.inc`, with highlighting and assembly-column
Tab stops. Facets remain future work.

## Build and run

Requires Linux with procfs mounted or a Windows console, Nerd with the fixes
listed in [MS1 progress](docs/ms1-progress.md), `just`, and an interactive
terminal. Python 3 is needed for developer tooling, not for the editor at
runtime. No external terminal library is used.

```sh
just build
just run [filename ...]
just release                  # _bin/me-release
just install                  # release build → ~/.local/bin/me
just check
just test                     # nerd test main.n: colocated native tests
just test-terminal            # real PTY integration checks
just test-all
just format
just clean
```

`just install` creates `~/.local/bin` if needed and installs the release binary
as `me` (`me.exe` on Windows). Ensure `~/.local/bin` is on your `PATH`; no root
privileges are needed.

Recipe aliases: `b` → build, `r` → run, `rel` → release, `c` → check, `t` →
test, `tt` → test-terminal, `ta` → test-all, and `f` → format. Aliases accept
the same arguments as their full names, e.g. `just r README.md`.

Native tests live beside their implementations in `src/*.n` as named `test
"description" { ... }` sections. Helpers and test-only imports live in bare
`test { ... }` sections; normal editor builds exclude them. `just test` runs
`nerd test main.n`, discovering imported-module tests once. A focused run, for
example `nerd test main.n --filter src.editor`, selects the editor tests. The
1,093 generated Unicode conformance vectors occupy a marked test section in
`src/characters.n`; `just unicode` regenerates it without changing handwritten
code or tests. The separate `tests/terminal.py` runner exercises real processes
and terminal input on debug/release executables.

Debug and release builds request 16 compiler workers (`-j 16`).
Builds use the installed `nerd` and its matching installed modules. Generated
outputs live in `_bin`, `_obj` and `_tmp`; `just clean` removes those outputs.
See [toolchain status](docs/ms1-progress.md) for compiler fixes and validation.

```sh
NERD=/path/to/nerd NERD_LIB_PATH=/path/to/mods just build
_bin/me --help
_bin/me [-r] [filename ...]
_bin/me [+filename ...]
_bin/me [--wait] [--new] [filename ...]
```

| Invocation         | Startup behaviour                                                       |
| ------------------ | ----------------------------------------------------------------------- |
| `me`               | Restore this folder's snapshot, or open one empty buffer if none exists |
| `me file1 file2`   | Erase the old snapshot, load only those files, display `file1`          |
| `me +file1 +file2` | Restore the snapshot, add/reuse those files, display `file1`            |
| `me -r`            | Erase the snapshot and open one fresh empty buffer                      |

**Plain filenames and `-r` discard the previous continuation without confirmation,
including unsaved recovered work.** The snapshot is erased after taking the
folder's continuation lock, before opening any files, even if every open fails.
A second instance that cannot take the lock never touches the owner's snapshot.
Failure to erase an owned snapshot is fatal rather than silently resuming it.
Normal quit/checkpointing records the new workspace as usual.

`me file1 file2` creates exactly two buffers for distinct files, with no extra
unnamed buffer. Open the Normal `,` picker to switch. Repeated paths/inode aliases
reuse a buffer. `+filename` retains existing view/history and unrelated recovered
buffers. A nonexistent path stays a named, unwritten buffer until explicit save.

Failed paths report errors without stopping later arguments. The first successful
path is displayed; if all fail, `+filename` keeps recovered buffers open, whereas
fresh startup exits with status 2 when no buffers remain. Do not mix plain and
`+` filenames, or `-r` and `+` filenames: these combinations fail before changing
continuation. Bare `+` is an error. Use `./+name` for a literal leading-plus fresh
filename, or `++name` to add it to continuation. Prefix leading `-` paths with
`./`; unknown options remain errors. Inside ME's own shell, `me filename` opens
the file in the ME already running; see [Terminal panes](#terminal-panes).

## Editing

All buffers start in **Normal**, including empty, new and recovered buffers.
Use `i` to enter Insert. Text input
in Insert replaces a selection, if present. Escape returns to Normal without
throwing the selection away. In Normal, Escape collapses selection to the
grapheme under the caret. Plain movement extends an active selection by its character, word or line
unit. In Normal, a selection always includes the grapheme under the caret and
the grapheme it started from: Shift+Right on `a` in `abc` selects `ab`, and the
caret of a word or line selection sits on its final grapheme. Extending with
End stops before the line ending. Insert keeps the caret between graphemes,
where typing goes. Shift movement starts character selection or fine-tunes an existing range
without changing its unit. Normal `h`/`j`/`k`/`l` also move left/down/up/right;
these letters remain literal text in Insert and prompts.

| Keys                                | Action                                                                                                                                                                          |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Cursor keys                         | Grapheme/line navigation                                                                                                                                                        |
| `h` / `j` / `k` / `l`               | Normal-only left / down / up / right; same movement as arrows                                                                                                                   |
| Normal Space d d                    | Open the scrolling Diagnostics panel                                                                                                                                            |
| Normal Space d n or F8 / Space d p  | Jump to the next / previous diagnostic                                                                                                                                          |
| Normal `gd` / F12                   | Go to definition through Nerd LSP; `g` waits for a suffix                                                                                                                       |
| Normal `Gd` / Shift+F12             | As `gd`, but open the definition in a new automatic split, leaving this pane alone                                                                                              |
| Alt+Left/Right or Alt+H/L           | Backwards/forwards through jump cursor positions, including Home movements                                                                                                      |
| Ctrl+Left/Right or Ctrl+H/L         | Word movement                                                                                                                                                                   |
| Home (also Normal `0`) / End        | Successive Home presses: first non-whitespace, column 1, top of file / line end                                                                                                 |
| Alt+Up/Down                         | Move the current line (Normal or Insert) or a line selection up/down; one undoable edit                                                                                         |
| Alt+Q                               | Rewrap the comment or paragraph at the caret (or every one a selection touches) to 80 columns; one undoable edit                                                                |
| Ctrl+Home/End                       | Document edges                                                                                                                                                                  |
| Page Up/Down                        | Visible-page movement                                                                                                                                                           |
| Ctrl+Page Up/Down                   | Paragraph movement                                                                                                                                                              |
| Ctrl+Up/Down or Ctrl+K/J            | Scroll without moving the caret                                                                                                                                                 |
| `i`                                 | Insert, preserving selection                                                                                                                                                    |
| `a` / `A`                           | Insert after character / at line end                                                                                                                                            |
| `I`                                 | Insert at first non-whitespace                                                                                                                                                  |
| `o` / `O`                           | New line below / above with intelligent indentation                                                                                                                             |
| `w` (also `W`)                      | Select the current word; repeat to extend; switch an existing selection to word units                                                                                           |
| `e` / `b`                           | Current or next word end / previous word start                                                                                                                                  |
| Shift+HJKL / Shift+arrows           | Start character selection, or fine-tune the active end by character                                                                                                             |
| `Z`                                 | Symbol hover                                                                                                                                                                    |
| `*`                                 | Next case-sensitive whole-word instance, wrapping at EOF; counts supported                                                                                                      |
| `%`                                 | Matching nested `()`, `[]` or `{}` under the cursor, with mode-aware exclusions                                                                                                 |
| `f` then a character                | Label visible matches in the focused pane, then type a label to jump                                                                                                            |
| F2                                  | Prompt for a Nerd symbol rename and apply on Enter                                                                                                                              |
| Normal Space a                      | Code actions at the caret or selection: pick one to apply its fix or refactoring                                                                                                |
| Ctrl+.                              | Code actions as Space a, in Normal or Insert (Insert stays active); needs a terminal with the Kitty keyboard protocol                                                           |
| F5 / F7                             | `just run` / `just build` when the project folder has a Justfile; otherwise run / build or lint the saved current file using its mode                                           |
| Ctrl+F5 / Ctrl+F7                   | Run / build or lint the saved current file using its mode, even when the project folder has a Justfile |
| F4 / Shift+F4                       | Open the next / previous file location from the last Output (Tab/Enter or click inside the panel)                                                                               |
| `v`                                 | Select the current line; repeat to extend; switch an existing selection to line units                                                                                           |
| `y` / `x` / `p`                     | Copy / cut / paste using the typed clipboard (copy/cut also export to the system clipboard); `y` clears the selection and reports how many characters it copied; `x` without selection cuts one grapheme              |
| `yy` / `3yy`                        | Yank the whole current line / three lines, clamping at EOF; `vy` still works and selected `y` copies immediately |
| `c` / `cc`                          | Change a selection / current line and enter Insert; line changes retain indentation and the line ending                                                                         |
| `r` then a character / `3rx`        | Replace the grapheme under the cursor / three graphemes, as one undoable, recordable edit; Enter splits the line, Escape cancels, and a count past the line end changes nothing |
| `r` with a selection                | Replace every grapheme in the selection, keeping its line breaks; Enter replaces the selection with one line break                                                              |
| `d`                                 | Delete an existing selection immediately; otherwise begin pending `dd`                                                                                                          |
| `dd` / `3dd`                        | Delete the current line / three lines; retain Normal and clipboard                                                                                                              |
| Backspace                           | Insert: delete backwards or delete selection; Normal: delete selection only                                                                                                     |
| Ctrl+Backspace                      | Insert: delete selection or previous word; Normal: delete selection only; preserve mode                                                                                         |
| Ctrl+Delete                         | Insert: delete selection or next word (joining lines at a line end); Normal: delete selection only; preserve mode                                                               |
| Ctrl+D                              | Duplicate selected lines below (keeping the copy selected), or the current line at the same display column; clear character selections; one undo                                |
| Ctrl+Z / Ctrl+R                     | Undo / redo                                                                                                                                                                     |
| Ctrl+S                              | Save active document; unnamed opens `:w `                                                                                                                                       |
| Normal `q`                          | Quit like `:q`, preserving unsaved work in the continuation snapshot; Ctrl+Q is unbound                                                                                         |
| Ctrl+N                              | New unnamed buffer in the current pane; start in Normal                                                                                                                         |
| Normal `[` / `]` / `.`              | Start recording / finish recording / replay                                                                                                                                     |
| Ctrl+G                              | Cancel recording or pending playback; preserve completed edits and the previous macro                                                                                           |
| `,`                                 | Normal-only buffer picker; Enter switches, Escape cancels                                                                                                                       |
| Normal Space Space / `:files`       | Open files; hold after the first Space for the key menu                                                                                                                         |
| Space w h / v / s                   | Split side by side / above/below / automatically                                                                                                                                |
| Space w c                           | Close the pane, keeping its buffer; the last pane shows an empty unnamed buffer                                                                                                 |
| Space w w                           | Pick a file, then open it in a new automatic split                                                                                                                              |
| Space h/j/k/l or Space + cursor key | Focus the neighbouring pane without wrapping                                                                                                                                    |
| Normal Space g g / `:git`           | Open or refresh the `*git*` status buffer (see [Git mode](#git-mode))                                                                                                           |
| Ctrl+W                              | Close the pane, keeping its buffer; in the final pane, close the buffer; in the buffer picker, remove the highlighted saved buffer                                              |

In Normal mode, `gd` or F12 goes to the definition under the cursor in a named
Nerd buffer. Alt+Left/Right move backwards/forwards through jump positions.
Definitions reuse open buffers and appear in the current pane; `Gd` instead
opens them in a new automatic split, as does Shift+F12. Escape cancels a pending
`g` or `G`. The compact status indicator shows `LSP…` while starting, `LSP~`
while syncing, `LSP` when ready and `LSP!` after failure. Narrow panes use a
shorter mode badge; wide panes also show diagnostic counts. Retry `gd` or F12
once `LSP` is ready. Use `Space d d` or `:diagnostics` to open the Diagnostics
panel. It slides up from the bottom and shows server state, failure details or
current diagnostics. Up/Down, PageUp/PageDown and Home/End scroll; Escape closes
it. The Run and Build shortcuts also work while it is open, replacing it with Output. Typing `:` opens the command line below it without closing it; Escape cancels the command line first and then closes the panel. Long messages wrap, and the panel updates as diagnostics arrive. Opening is
manual. Diagnostic location labels use decoded local filenames. `Space d n`
(also F8) / `Space d p` jump through current diagnostics in filename/position
order, wrapping at the ends. These jumps join Alt+Left/Right cursor history;
stale diagnostics wait for fresh analysis. Each jump also shows a temporary
coloured popup with the full diagnostic, including excerpts and related notes.
It opens below lines in the upper half of the screen and above lines in the
lower half, within the focused pane. Any keypress dismisses it and still
performs its normal action; cycling opens the next diagnostic. If the details
exceed the available space, use Space d d for the full scrolling panel. `Space
d` opens the Diagnostics submenu. Startup and analysis stay pending while the
server works; the panel shows elapsed time instead of failing after ten seconds.
Definition and rename requests retain a ten-second response timeout; delayed
replies cannot overwrite an expired result.

Jump history is retained for the current session; revisiting edited files clamps
saved line/character coordinates to valid cursor positions.

Only `i` preserves selection on Insert entry; other entry commands clear it.
Ctrl-bound editing commands enter Normal even on failure/no-op; Ctrl+N starts a
fresh unnamed buffer in Normal, retaining all existing work. Ctrl navigation
preserves state. Each terminal character event, deletion, paste and duplicate is
its own undo operation. Undo/redo clears selection and restores the operation's
before/after caret, rather than replaying subsequent navigation. Older history
without caret hints falls back to the start of the affected edit.

Normal `[` starts a repeat recording; perform edits/navigation, leave Insert with
Escape, then `]` finishes. The active pane shows `REC`. `.` runs the completed
sequence from the current caret/selection. Brackets and dots remain text in Insert.
For example, `[iHello`, Escape, `]` records insertion of `Hello`; moving elsewhere
and pressing `.` inserts it there.

Recording retains ordinary per-operation undo. Undo removes its edit and the
subsequent navigation from the recipe; redo reinstates that edit and its preceding
positioning. Undo cannot cross the recording's start or its last `:` command.
A new edit discards the undone branch in that scope. Text-only playback is one
undo/redo unit; command recordings group each stretch of editing between commands.
Formatting keeps its own undo step. On failure, completed edits remain undoable
and playback stops before later steps.

Record editing, selection, navigation and mode changes, plus submitted `:`
commands such as `:120`, `:e path`, `:buffer 2` and `:w`. Prompt editing and Tab
completion are not recorded; the submitted command and filename are. An unnamed
`:w` records its completed filename submission. Copy/cut/paste use the current
internal clipboard. Direct search, file/buffer/pane shortcuts and Space commands
remain unavailable during recording. Editing follows the destination buffer's
normal policies, including line endings.

Completed recordings persist per startup folder in a private `snapshot.repeat`
file alongside continuation. The file is versioned, checksummed, bounded and
replaced atomically when `]` finishes a recording. Ordinary restarts, plain
filename starts and `-r` retain it; `[]` clears it persistently. Non-persisting
sessions keep recordings only in memory. Corrupt files report an error and stay
untouched. A failed recording write keeps the new recipe in memory and reports
that it could not be persisted.

Starting a draft preserves the previous completed macro. Ctrl+G cancels a draft
in either editing mode, preserving edits and that previous macro. Quitting also
cancels the draft; `:q`, `:q!` and `:wq` keep their usual save/discard behaviour
and are never recorded as playback commands.

Playback shows `PLAY` while waiting for formatting, a command's output or an
interactive decision. Save-as approval is requested again during playback;
refusal or save failure stops it before subsequent edits. Other interactive
commands reopen their normal UI. Ctrl+G cancels remaining playback steps;
already completed edits and saves remain. Ordinary editing while a background
command is pending also ends playback. Nested recording/replay and counted
record/replay commands are unsupported; `.` has no implicit last-change action.
Recordings are bounded to 4,096 actions (including a reserved final Escape) and
1 MiB of owned text/filename bytes. External changes cancel a draft outside its
own pending command; deliberate command changes establish a fresh correction
scope in the resulting buffer.

Ctrl+H/L move by word and Ctrl+J/K scroll down/up, matching Ctrl+arrows in
Normal and Insert. Normal counts and Shift selection extension follow the same
rules as the corresponding arrows. These letter shortcuts require enhanced
keyboard reports; key releases are ignored and repeats repeat the movement.
In pickers, Ctrl+J/K select rows and Ctrl+H/L move the query caret, just like
the corresponding modified arrows.

Legacy bytes `0x08` and `0x7f` both mean ordinary Backspace. In Insert it deletes
backwards, or removes the selection; in Normal it removes only a selection and is
otherwise a no-op. Enhanced Ctrl+Backspace retains word deletion in Insert.
Backspace preserves the interaction state so typing can continue in Insert.
Legacy Ctrl+H/Ctrl+Backspace remappings cannot be distinguished from ordinary
Backspace without configuration or enhanced keyboard reporting.

Positive Normal counts prefix arrows, `h`/`j`/`k`/`l`, word/paragraph/page
movement, `w`/`e`/`b`, `W`, `*` and `v`. For example, `3j` moves down three
lines and `3v` selects three lines; `vjj` or `vvv` also selects three lines.
Repeating the current starter extends forwards by its unit: `www` selects three
words, as does `w2w`. Changing to a different starter preserves the exact range
and anchor and changes only its movement unit. Repeats after Shift fine-tuning
first restore the boundary. A word selection ends after the word's final whole
grapheme, with the caret on that grapheme. `w` initially selects the entire word containing the caret, including
text before it; on whitespace it selects the next word. `wl` extends through the
next word, including intervening separators; `3w` initially selects three runs.
Word j/k targets the word nearest the preferred column on the adjacent logical
line. Words include letters/digits/underscores, with punctuation forming
separate runs. In line selection, h/k move towards the previous line and l/j
towards the next. Shift H/L fine-tunes by grapheme; Shift J/K uses the adjacent
line and preferred column. The original unit survives fine-tuning: `wlH` selects
`one tw`, the next `l` restores `one two`, and another `l` includes `three`.
Fine-tuned line ranges use characterwise clipboard operations until they cover
complete lines again. `E` and `B` have no Normal-mode binding. Letters remain
literal in Insert/prompts.

Home and Normal `0` share a three-stage sequence, even when two destinations
coincide. Other navigation restarts it; after the third stage, Home stays at the
top. `0` within a count remains a digit (`10j`), and is literal in Insert/prompts.
Changed Home destinations enter cursor jump history, including unnamed buffers.
Alt+Left/H walks back through them; Alt+Right/L walks forwards. Shift+Home uses
the same stages while extending the selection.

Alt+Up/Down moves complete selected lines past their neighbours. Counts move
past several lines in one edit. The selection keeps its direction and line unit;
the clipboard is unchanged. File-edge moves stop without changing text/history.
Without a complete line selection, in Normal or Insert mode, Alt+Up/Down moves
the caret's line (or every line a character selection touches) instead; the
caret keeps its column on the moved line and Insert mode stays active. Internal
line endings travel with each block; separators between the swapped blocks and the
presence/absence of the final newline are preserved. Paragraph/function movement
will use this operation when those selection units are implemented.

Alt+Q rewraps text to 80 columns, in Normal or Insert, keeping the caret on its
word. Code modes wrap whole-line comments only: a run of `--` (Nerd), `//` (C,
C#) or `#` (Python, YAML) lines sharing indentation and marker, or a C/C#
`/* … */` comment, whose repeated decoration such as ` * ` is reproduced on new
lines. Markdown, plain text and `*commit*` wrap paragraphs, keeping list markers
with a hanging indent and quote markers; headings, tables, HTML, rules and code
blocks are never changed. Blank lines, including blank comment lines, separate
paragraphs, and Nerd's `--|` lines are left as written, as `nerd format` does.
Code after `/*` or before `*/` on the same line means it is not a whole-line
comment, so nothing wraps.

`*` uses the whole Unicode letter/digit/underscore word at the active caret,
ignores partial and differently cased words, and wraps. `%` requires a brace
under the caret and skips Nerd/C strings/comments and Markdown code spans/fences.
Plain Text matches braces literally. Successful `*`, `%` and labelled-find jumps
also participate in Alt+Left/Right history for named buffers.

For labelled find, type `f` and the desired character; `fS` finds uppercase S.
Standalone Shift and other modifier events leave find active. Visible matches in
the focused pane become highlighted home-row labels; the remaining source turns
monochrome. Type a label to jump, or Escape/Ctrl+G to cancel. More than 26 matches
use a group letter and then a target letter in the same cells. Labels follow
`asdfghjklqwertyuiopzxcvbnm` in screen order, with capacity for 676 matches;
more matches report an error rather than an incomplete list. View changes,
resizing or edits cancel stale labels. No source text or undo history changes.

F2 or `:rename` opens a small popup beside the source caret, with the Nerd
identifier prefilled and selected; typing replaces it and Enter requests the
rename. The popup moves above the caret near the bottom and stays within the
focused pane. While the field is open, server-confirmed occurrences are
highlighted across visible affected panes, excluding unrelated spelling matches.
Discovery is read-only and does not change text or undo history. Invalid names
remain editable. `:rename new_name` requests it directly. The installed LSP
resolves the semantic occurrences, and ME applies
its validated edits immediately without another confirmation. Changes remain
unsaved, with one undo unit per affected buffer and other panes retained. Every
target is revalidated before application. Pending replies are cancelled after
source/caret/dependency changes. Provider and validation errors return to the
name field with the entered name intact. Find and rename are
unavailable during macro recording; `*` and `%` are recordable semantic commands.

## Code actions

Normal **Space a**, or **Ctrl+.** in Normal or Insert, asks the buffer's
language server for code actions
(`textDocument/codeAction`) at the caret, or over the selection when there is
one. Diagnostics on the caret's line (or overlapping the selected lines) are sent
back as context exactly as the server published them, so fixes that depend on
diagnostic data (such as Ruff's) work. The actions appear in a small popup at
the caret, like completion, preferred fixes first and marked ★; type to filter by
title or kind (the query shows on its own row), arrows select, Enter applies and
Escape cancels. Disabled actions stay listed and explain why on Enter.

An action's edit is staged and validated like a rename (open buffers, closed
files and versioned edits; no file creation or deletion) and applied as one undo
step per buffer, left unsaved. An action that only names a command runs through
`workspace/executeCommand`; one with both an edit and a command applies the edit,
waits for the server to see it, then runs the command. While its command runs, ME
applies the server's `workspace/applyEdit` requests; at any other time they are
declined. Lazily computed actions are resolved with `codeAction/resolve` first.
Editing, moving or switching buffer before the reply arrives cancels the request.

Nerd's own server offers quick fixes (for example `:` to `::` on a function
definition, unused locals, missing imports, plex fields, enum variants and trait
stubs) with the caret on the problem. Ruff offers quick fixes, "fix all" and
import organisation for Python. The JSON, YAML and C# servers offer whatever
actions they advertise.

Normal `q` uses the same checkpoint/failure safeguards as `:q`, without saving
backing files. Quitting cancels a draft recording and preserves the previous
completed macro. `q` remains literal in Insert and prompts; popups retain their
own input handling. Ctrl+Q is unbound in both enhanced and legacy terminal input.
`:q!` remains the explicit discard command.

A count also prefixes `dd` for line deletion. Pending `d` waits for its second
`d`; Escape cancels, and an invalid continuation cancels with an error.
Unsupported combinations report an error and consume the count. `:120` jumps to
line 120's first non-whitespace; out-of-range lines are clamped. Vertical motion
retains a preferred display-cell column through shorter lines. Intentional
scroll-away is preserved until caret motion or editing reveals it.

Enter and `o`/`O` preserve leading whitespace. Nerd adds one indent step after
opening delimiters, separates matching delimiter pairs on Enter, and outdents
closing delimiters typed after leading whitespace. Strings and comments are
recognised by the Nerd lexer. Enter immediately after typing a Nerd opener
supplies a missing `}`, `]` or `)` on its own line. Returning to an existing opener keeps
normal indentation without generating another closer. Typing a matching closer
already under the caret, or following an otherwise empty body line, reuses it
without duplicating it. Typing a new inner pair preserves the original outer
closer. Existing tab indentation is retained. Markdown
continues bullet/numbered lists, quotes and task items (new tasks are unchecked);
Enter on an empty item ends it. Fenced/indented code uses ordinary indentation.
Each generated newline and its indentation form one undo operation.

Python adds one indentation step after a suite's trailing colon, ignoring
colons in strings and comments. Its fallback indentation is four spaces.

In document text, Tab inserts four spaces by default, with a small
existing-indentation heuristic. At leading/trailing whitespace, Backspace
removes a matching Tab-sized run of spaces; elsewhere it removes one grapheme.
Existing tabs are never converted. Words are Unicode letters/decimal
digits/underscore; punctuation forms separate runs. Line selections include
their existing ending. Linewise paste without a selection inserts below; with a
selection, paste replaces precisely that range.

## Buffer picker

Press **`,` in Normal** to open a large popup. Its top search bar filters paths
by **case-insensitive ordered subsequence**: `btt` matches `BetaTest.n`. Matching
uses Unicode 16 default full case folding, without accent removal or Unicode
normalisation. Results retain **most-recent-access order**, not fuzzy scores:
current buffer first, then previously accessed buffers. The **second row starts
selected**, so `,<Enter>` switches straight to the previous buffer. With only one
buffer, that row is selected instead.

- **Up/Down** selects; **Page Up/Down** moves by a page. Releases do not move
  it.
- **Enter** chooses immediately; **Escape** cancels without switching or
  changing the originating buffer's caret/selection. Enter with no matches does
  nothing.
- Typing edits the query, including Normal-command letters and commas.
  Backspace, Delete, Left/Right and Home/End edit/navigate it; the query is
  bounded at 4,096 bytes. The list stays open with one or zero matches.
- `>` marks the current buffer and `*` unsaved work. Startup-folder paths are
  shown relative to it; other paths remain absolute. Display sanitisation never
  changes the underlying filename/identity, including non-UTF-8/control bytes.
- Access order survives continuation; accepting a buffer updates it. Cancelling
  or merely moving the selection does not. Each buffer keeps its own
  view/history.

**Ctrl+W closes the focused pane** when the window is split, without killing or
saving its buffer: unsaved work stays in the buffer list. In the final pane it
closes the buffer instead, asking Y/N about unsaved work, and shows the most
recently used other buffer. A fresh unnamed buffer appears only after closing the
session's last buffer; a lone fresh, empty unnamed buffer is left as it is. This
also works from Insert and enters Normal. Space w c never closes a buffer: in the
final pane it switches to a fresh unnamed one. Use Space b k or `:kill` to close a
buffer in any pane.

Inside the buffer picker, **Ctrl+W removes the highlighted saved buffer**.
With no matches it does nothing. The picker stays open after a close or refusal,
retaining the query/caret and selecting the same result row (or the last remaining
row). Closing the final match leaves the query open with no matches.
Unsaved/new/missing work reports an error without writing or discarding it.
Closing another buffer preserves the active buffer; closing the active one
focuses the most recent survivor. Closing the last one leaves a fresh empty buffer.
`:kill`/`:kill!` remain available; `:kill!` is explicit discard.
Comma remains literal in Insert and command/search prompts.

A **read-only preview on the right** follows the highlighted buffer without
switching it. It shows the buffer's current text, including unsaved edits, from
the first line; long lines/extra rows are clipped, not wrapped. Tabs and Unicode
use the editor's display widths. No-match queries clear the preview. Narrow or
very short terminals fall back to the full-width list; widening restores preview.
Previewing never changes carets, selections, history or MRU order and does no I/O.

The owning fuzzy-list model, popup layout and renderer are reusable. This first
consumer does not implement asynchronous file discovery, an overlay stack or
split-pane focus routing.

## Project folder

The folder ME starts in is the startup folder. The project folder is the
nearest folder, starting there and walking up through its parents, that
contains a `.git` entry (a folder, or the file Git uses for worktrees and
submodules). If none is found, the startup folder is the project folder.
Space Space discovers files from the project folder, and the status line shows
a file's path relative to it. Continuation snapshots, `:e` completion,
relative command paths and new terminals still use the startup folder; start a
command path with `@/` to make it relative to the project folder instead, as in
`:e @/README.md`.

## File picker

**Space Space** in Normal, or **`:files`**, opens a workspace-wide file list
rooted at the project folder. Caps Lock and Num Lock can remain enabled;
they do not modify editor command chords or change the terminal-supplied text.
The picker opens immediately while discovery runs separately. Type to filter using the buffer picker's Unicode case-insensitive
ordered subsequence matching, including directory components. With a query,
exact filenames rank first, followed by filename prefixes, contiguous substrings,
compact fuzzy filename matches and path-only matches. Consecutive characters and
fewer gaps improve fuzzy matches. Queries containing `/` rank the full path.
Ties use shorter paths, then alphabetical order. An empty query retains discovery
order. Up/Down and Page Up/Down select; Left/Right/Home/End, Backspace and Delete
edit the query. Newly discovered results are ranked too; a deliberately selected
file stays selected while discovery continues. Changing the query selects its
best match again.

Discovery skips `.git` and anything your `.gitignore` files exclude: the root and
nested `.gitignore` files plus `.git/info/exclude`, with git's patterns (`*`, `?`,
`[...]`, `**`, `!` negation, a trailing `/` for directories, a leading or inner
`/` to anchor). Your global git excludes file is not read. **Ctrl+G** in the
picker switches ignored files on or off and rescans, keeping the query; the
footer names the key, the title reads "Files + ignored" while they show, and the
choice lasts until ME exits. `.git` stays hidden either way.

**Enter** opens the selected existing regular file or focuses its existing buffer,
including inode aliases, without discarding other work. It dismisses the picker
on success; a disappeared/non-regular/unreadable/invalid-content candidate reports
an error and leaves it open. **Escape** cancels discovery and preserves the
originating buffer, caret, selection, scroll and editing mode. Query edits clear
old matches immediately; Enter with no current match does nothing. Ctrl+W has no
action in the file picker. File contents are not previewed during discovery.

Space starts a leader sequence in Normal. After one second, a bordered menu
slides up over the bottom of the editor, with coloured key labels and action
names. The slide takes 180 ms. It overlays the text without resizing the view or
replacing messages. Escape closes it and reveals the editor underneath.
The second Space works immediately, without waiting for the menu. Unknown keys
cancel the sequence without executing an editing command. Spaces remain ordinary
text in Insert and prompts. Enhanced key releases and held-key repeats do not
invoke menu commands. Menu definitions support future nested groups, with path
headings and Backspace to return to the parent. Space w opens the Windows
submenu and Space g the Git submenu (g g: status); directional focus also works
directly after Space.

Discovery includes hidden names but skips `.git` and, until Ctrl+G shows them,
files excluded by `.gitignore`. Symlinks to files and directories are followed. Each opened
directory's device/inode identity is checked against its current ancestry, so
cycles are skipped while distinct aliases remain discoverable. Links can lead
outside the project folder. Broken links and special objects are omitted.
Raw Linux filename bytes are retained; only display labels are sanitised.
Opening the picker again starts a fresh scan.

Discovery and filtering use bounded batches. A scan is capped at 32,768 candidates;
unreadable directories or other discovery limits explicitly mark the list
**incomplete** and show an error. Available results remain usable.
Cancellation also works while the discovery helper is blocked; it never waits for
filesystem traversal to finish before returning input to the editor.

## Git mode

**Space g g** or **`:git`** opens (or refreshes) `*git*`, a Magit-style status
buffer for the repository that contains the active file, or the startup folder.
Like `*doctor*` it is a reused, read-only special buffer that refuses `:m` and
saves. It shows the branch, its upstream with ahead/behind counts, and the
Unmerged (when present), Staged, Unstaged and Untracked files. Each file shows
git's coloured status letter: `M` modified (amber), `A` added (green), `D`
deleted (red), `R`/`C` renamed or copied (cyan), `T` type change (purple), `?`
untracked (grey), and git's two-letter code such as `UU` for unmerged files
(bright red). Git runs in the background without a shell; failures show git's
own message.

| Key in `*git*` (Normal) | Action                                                                                                                                        |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `s`                     | Stage the file under the caret, a whole section from its heading, or every file a selection touches; on staged files it unstages them instead |
| `x`                     | Discard changes (or delete untracked files) after a Y/N question; unmerged files are refused                                                  |
| Tab                     | Show or hide the file's diff inline; Tab on a diff line hides it                                                                              |
| Enter                   | Visit the file; on a diff line, visit that line                                                                                               |
| `r`                     | Refresh (`*git*` also refreshes itself whenever it is shown and after each save)                                                              |
| `c` / `a`               | Write a commit / amend the last one in `*commit*`                                                                                             |
| `l`                     | Show the last 200 commits in `*git-log*`; Enter there shows one in `*git-show*`                                                               |
| `q`                     | Close the Git buffer (also `*git-log*` and `*git-show*`)                                                                                      |
| `?`                     | Show a popup listing these keys (also in `*git-log*` and `*git-show*`); any key closes it                                                     |

Other movement keys work as usual (`l` opens the log instead of moving right).
`*commit*` is ordinary text and starts in Insert, with `#` comment lines listing
the staged files. **Ctrl+S** (or `:w`) commits with `git commit -F`, ignoring
`#` lines; an empty message is refused. Escape then `q`, Space b k or `:kill`
abort. Diffs colour added lines green, removed lines red and hunk headers cyan.
Push, pull, branches, stash, hunk staging and gutter markers are not supported yet.

## Panes

In Normal, **Space w** opens the Windows submenu. **h** creates panes side by
side; **v** stacks panes above and below; **s** chooses automatically using the
pane's physical proportions (one cell is treated as twice as tall as wide).
The new pane appears below/right, is focused, and shows the same buffer with an
independent caret, selection and scroll position. Edits and undo history are shared.

**Space h/j/k/l**, or **Space** followed by a cursor key, focuses a neighbour.
There is no wrapping at an edge. **Space w c** closes the focused pane without
killing or saving its buffer, even with unsaved work. Closing the final pane
keeps the pane open with a fresh unnamed Normal buffer; its previous buffer and
unsaved edits remain available in the buffer list. Closing an already fresh,
empty unnamed final pane does nothing.

**Space w w** opens the file picker first. Successful opening creates and focuses
an automatic split for that file; Escape or an open failure preserves the layout.
Space Space opens a file in the current pane. Buffer switching also affects only
the current pane, with an independent view when that buffer is visible elsewhere.

Splits divide available space equally, allowing one cell for a divider. Panes
have a status row and require at least 12 columns by 4 rows; at most 16 panes
are open. A split that cannot fit is refused. Automatic splits try the other
orientation when needed. When resizing leaves too little space, only the focused
pane is shown; enlarging the terminal restores the retained tree. Directional
focus uses that retained geometry. Layout, focus and each view's positions
survive continuation. Status paths inside the startup folder are shown relative
to it, keeping filenames visible in narrow panes. The focused pane has a
slightly brighter background across its text and blank space; other panes keep
the darker background. The status bars, shared bottom messages and popups stay
distinct.

## Terminal panes

Normal **\`** (backtick) opens a shell in a new split placed like Space w s, or
focuses the terminal pane when one is open. In the focused terminal (Normal, so
Escape then **\`** from Insert) backtick hides it while the shell keeps running;
the next backtick shows it again. Hiding the final pane switches to the most
recently used other buffer. Linux runs `bash`; Windows runs Git
Bash when installed, otherwise PowerShell (`pwsh`, then `powershell`). The shell
starts in the project folder (the startup folder when no Git root is found).
Hiding and showing a shell preserves its current directory. If a Bash startup
script changes directory, it can check for a non-empty `ME_SOCKET` to skip
that step in a connected ME shell.

The `*terminal*` buffer starts in Insert, where keys, Alt combinations and pastes
go to the shell and the caret sits on its cursor. **Escape** returns to Normal,
where the transcript (scrollback and screen) is read-only text to navigate,
search, select and copy; **i**/**a** return the caret to the shell's cursor and
**p** pastes ME's clipboard into the shell. **Ctrl+C** interrupts the foreground
command from Normal, retaining that mode and the transcript caret. **Ctrl+D**
also reaches the shell from Normal; at an empty bash prompt it exits. Prompts
and pending editor commands keep input ownership.
Colours, cursor movement, clearing,
resizing and scrollback suit shells; full-screen programs may render poorly.
When the shell exits its pane and buffer close. Terminals are not saved and are
not restored by continuation; `:m` and saving refuse.

### Opening files from the shell

`me filename ...` typed in ME's shell opens those files in the running ME, in the
pane used before the shell, and returns to the prompt with `Opened in ME`. Paths
are relative to the shell's current folder; a leading `+` makes no difference
there. The shell keeps its pane; if it is the only pane, ME splits it. Errors
such as a folder or a non-UTF-8 file appear in the shell with exit status 2.

- `me --wait filename` returns only once the file's buffer is killed (`:kill` or
  Space b k), not merely saved. ME's shell sets `GIT_EDITOR` to `me --wait`, so
  `git commit` there edits its message in ME. Closing a split pane with Ctrl+W
  keeps the buffer open, so the command carries on waiting; in the final pane
  Ctrl+W closes the buffer too and so releases it. Outside ME's shell
  `--wait` changes nothing, making it safe in `EDITOR`.
- `me --new filename` starts a separate ME inside the pane.
- `me` and `me -r` are refused there, leaving the running session alone.

A request waits while ME has a prompt, picker, menu or panel open. ME passes a
private endpoint to the shell in `ME_SOCKET`: a Unix socket readable only by you
(in `XDG_RUNTIME_DIR`, otherwise `~/.config/me`), or a local named pipe on
Windows. If that ME has gone, `me` starts normally.

## Search and replacement

- `/term` searches forwards; `?term` backwards, literally and case-sensitively.
- `//term` searches forwards from the document beginning; `??term` searches
  backwards from its end. These leading origin prefixes are not replacement
  separators. A later slash can still introduce replacement: `//old/new`.
- Escape literal slashes in forward queries, e.g. `/src\/old` searches for
  `src/old`, and `/\/name` finds `/name`. Use `\\` for a literal backslash.
- Typing previews and highlights visible matches, wrapping at document edges.
- Enter keeps the match-start caret without selection/highlights. Escape
  restores the pre-search caret/scroll and clears selection. Arrows cancel the
  preview before moving from that restored position.
- `n` always selects the next match; `N` always selects the previous one. The
  active selection has a different background from passive matches. Repeats
  skip the active occurrence. Ordinary movement/editing clears highlights.
- Confirmed and cancelled terms are remembered; an empty prompt reuses the last
  term. `c`, then typing, can replace the selected occurrence.
- **`/old/new` replaces all non-overlapping occurrences in the whole buffer.**
  An unescaped slash after the search term switches the prompt to replacement,
  after parsing the optional leading `//` origin prefix.
  Press Enter to apply; typing/preview never changes text, and Escape cancels.
  An optional trailing slash is accepted: `/old/new/`. `/old/` deletes all matches.
- **`/old/new/c` confirms each original match:** Y replaces, N skips, A replaces
  all remaining matches, and Escape stops while keeping approved edits.
  Answers are case-insensitive; other input (including save/undo) is ignored
  until confirmation finishes or is stopped. Matches are highlighted/revealed.
- A complete or stopped replacement is **one undo operation**, including approved
  edits checkpointed during confirmation. Ctrl+Z restores the pre-replacement
  caret; redo restores the final caret. Saving still requires Ctrl+S.
- `\/` and `\\` escape slashes/backslashes in either field. Other escapes such as
  `\n` are literal, not newline conversion requests. Empty search terms are
  rejected; replacement text is not recursively searched. Identical old/new
  text reports no change. The `replace` command and `g` flag have been removed.

## Keyboard diagnostics

Run **`:keys`** to inspect the terminal's keyboard reporting. The diagnostic view
shows the actual Kitty flags (including a valid zero reply), whether probing has
completed, and reliable physical-key/release/modifier/associated-text capabilities.
It retains the six most recent decoded key/text events, including key name,
press/repeat/release, modifier bits and Ctrl/Shift/Alt, and decimal character/label
codepoints. These are decoded events, **not a raw byte capture**. Outside
diagnostics, releases do not move the caret or execute commands; held-key repeat
events still work.

Press Ctrl+H, then Ctrl+Backspace. Enhanced input can show `H` and `Backspace`
with Ctrl separately. Legacy byte `0x08` is explicitly labelled ambiguous;
protocol support cannot undo terminal bindings that map both combinations to the
same bytes. The view captures keys without editing/saving. **Escape** closes it;
Alt+Page Up/Down scroll long output, including on narrow terminals. The trace is
bounded in memory, cleared on reopening, and never saved to the workspace.

No Kitty reply before the following Device Attributes reply means the current
terminal/multiplexer path did not acknowledge Kitty reporting. With no response
at all, probing remains pending and input uses conservative legacy capabilities;
we do not infer lack of support from a timeout or `$TERM`. This is Kitty/native
capability reporting, not detection of every terminal-specific protocol.

## Files and continuation

| Command           | Behaviour                                                                                                                                         |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `:diagnostics`    | Show live diagnostics for the current mode                                                                                                        |
| `:lsp-log`        | Open the language-server log (`~/.config/me/lsp.log`) at its newest entry                                                                         |
| `:lsp-restart`    | Restart the current mode's language server after failure                                                                                          |
| `:run` / `:build` | Same as F5 / F7                                                                                                                                   |
| `:output`         | Reopen the latest command output                                                                                                                  |
| `:keys`           | Inspect keyboard protocol/capabilities and decoded key events; Escape closes                                                                      |
| `:files`          | Discover/filter files below the startup folder and open a selection                                                                               |
| `:e path`         | Open/create a file-backed buffer, or focus its existing buffer without discarding other work                                                      |
| `:w`              | Save active document; unchanged existing files are not written                                                                                    |
| `:ww`             | Force a write, but do not bypass external conflicts                                                                                               |
| `:rename [name]`  | Apply a Nerd symbol rename; prompt for the new name if omitted                                                                                    |
| `:w!`             | Force writing including conflict overwrite                                                                                                        |
| `:w filename`     | Write and reassociate; confirm an existing different target with Y/N                                                                              |
| `:wq`             | Save all modified documents and quit only on success                                                                                              |
| `:q`              | Quit, checkpointing unsaved/unnamed work and undo history                                                                                         |
| `:q!`             | Remove every unsaved buffer, including recovered work, and quit                                                                                   |
| `:buffers`        | List retained workspace documents                                                                                                                 |
| `:buffer N`       | Focus a retained document's view in the single pane                                                                                               |
| `:kill`           | Kill active buffer and all its views; refuse unsaved work                                                                                         |
| `:kill!`          | Kill active buffer and all its views, discarding unsaved work                                                                                     |
| `:m [mode]`       | Show the active buffer's mode, or select `text`, `markdown`, `nerd`, `c`, `python`, `json`, `yaml`, `csharp`, `xml` or `z80`; `auto` follows the filename again |

`:m` names are case-insensitive, with short forms `md`, `py`, `yml`, `cs` and
`c#`. The selection replaces filename recognition for highlighting, indentation,
F5/F7 hooks, language servers and format-on-save, persists in continuation and
survives saving under another name. Special buffers such as `*doctor*` refuse
mode changes. A language server may still treat a file by its extension; prettier
receives an explicit parser.

### Command and filename completion

Before a command's separating space, **Tab** completes command names. `:bu`
offers `buffer` / `buffers`; Tab at an empty `:`
prompt lists all supported names. Acceptance never executes the command.
After `:m `, **Tab** lists mode names (including `auto`), matched
case-insensitively; Tab cycles through them and Enter accepts one.

Saving as a different existing file asks `File <file> exists - save? (Y/N)`.
Y saves and associates the buffer with that path; N or Escape cancels without
changing the buffer path or target. Relative, absolute and home-relative paths
follow the same rules. Approval is rejected if the target changes or disappears;
retry after reviewing it. `:ww filename` also asks; `:w! filename` explicitly
forces overwriting. Saving to the current backing file keeps its existing
external-change conflict checks.

After the separating space in `:e`, `:w`, `:w!` and `:ww`, **Tab** completes
the path at the end of the prompt. For example, type `:e src/ter` and press Tab. Relative paths use the
startup folder; absolute paths also work. Unique matches complete immediately;
directories append `/` so you can continue into them.

Ambiguous matches expand their common prefix and open a list in the existing
bottom message area **above the command-entry line, which stays on the terminal's
last row**. **Up/Down** changes the selected match. For filename matches,
**Tab** or **Enter** accepts it into the prompt **without executing the command**;
Tab on a directory also completes its next component until another choice is
needed. Further Tabs continue through unique path components. Command-name
lists retain Tab cycling and Enter acceptance. Press Enter from the ordinary
prompt to open/save. **Escape** dismisses only the list, retaining your
path; another Escape cancels the prompt. While the list is open, typing and
Backspace keep filtering it, even with one or zero matches. Filtering does not
silently expand your typed query; Tab/Enter accepts a valid filename match,
and with no matches either does nothing. Once filtering leaves a single
candidate in any list (filename, command or mode), Tab inserts it directly
instead of cycling. Deletion can widen results again. Moving the prompt caret closes
the list. Entering non-file arguments (such as the number in `:buffer N`) also
ends command-name completion. No-match/directory errors leave files intact.

Paths preserve bytes after the first separating space: spaces need no quotes,
and trailing spaces are significant. A complete leading `~` or `~/` expands from
`HOME` for opening, saving and completion: `:e ~/.we<Tab>` can complete
`~/.wezterm.lua`. Tab after bare `~` adds `/` first. The prompt retains `~/` rather
than substituting the absolute home path. An unset/non-absolute `HOME` produces an
error without creating or saving a file. There is no shell quoting, variable
expansion or `~user` lookup; other tildes are literal. Use `./~` or `./~/file` for
a literal leading tilde filename/directory (completion supplies that prefix when
necessary). Symlinks and `..` remain resolved by Linux, not lexically collapsed.
A leading `@/` names the [project folder](#project-folder) in the same places:
`:e @/src/ed<Tab>` completes `@/src/editor.n` from anywhere inside the project,
and `:w @/notes.md` saves at the project root. The prompt keeps `@/`. A bare `@`
or an `@` elsewhere in a path is literal; use `./@/` for a folder literally named
`@` (completion supplies that prefix).
Matches are case-sensitive, ordered by filename bytes, and hidden
entries appear only when the current component begins with `.`. Accessible
symlink targets are followed for file/directory classification; non-regular
objects and inaccessible/broken links are not suggested. Filenames selected by
completion retain control/non-UTF-8 bytes internally, with safe single-line
presentation. Opening filename completion or changing its directory builds a
bounded synchronous snapshot; subsequent same-directory query filtering uses
that snapshot without more filesystem reads. Close/reopen the list to refresh
changed directory contents. Discovery is capped at 65,536 directory entries and
4,096 matches; an exceeded limit reports an error, not incomplete results.
The future non-blocking file picker is separate work.

### File fidelity

UTF-8 is required for editable **content**. Invalid/unsupported encodings are
refused without rewriting the file. A UTF-8 BOM is retained but hidden/protected
from ordinary editing. Existing tabs, mixed LF/CRLF endings and absent final
newlines are preserved. New endings use a local/majority inference, with LF as
the fallback. Loading preserves source bytes. Saving preserves them too, except
that T35 adds C mode for `.c` and `.h` with incremental stateful source highlighting.
It colours keywords, built-in types, numbers, strings/characters, comments and
preprocessor directives/header names. Backslash continuations are joined for
lexing and mapped back to the original physical lines, including CRLF. Panes
share an optional document cache; edits propagate until lexical state converges.
Ordinary identifiers stay neutral. `%` ignores comments and quoted text.
C uses a four-space indentation fallback and byte-preserving saves; no C LSP or
formatter is enabled. This is lexical highlighting without macro expansion,
conditional-preprocessor evaluation or legacy trigraph translation.

Nerd-mode saves run the installed `nerd format`; Python uses `ruff format`.
Intelligent indentation applies when editing.
Linux byte filenames are retained exactly and sanitised only for display.
Dot segments are resolved by Linux, not lexically collapsed across symlinks.

Saving uses exclusive same-directory temporaries, file/directory flushing and
atomic replacement. Existing symlinks are followed, not replaced. Ownership,
mode, ACLs and extended attributes are copied; inability to preserve required
metadata fails rather than silently dropping it. A dangling symlink is refused.
Bytes and file identity are rechecked near commit. As with ordinary rename-based
editors, an uncooperative writer still has a final check/rename race; this is not
a transactional filesystem or an advisory lock on other programs.

External files are polled at 250 ms, using two matching metadata samples before
reload (normally about 0.5–0.75 seconds). Unedited content reloads as one undoable
edit, retaining history and updating the known disk content. Edited content
produces a conflict. Deletion retains text/path and marks missing; only an
explicit save recreates it. Reappearance uses the same reload/conflict policy.

Continuation lives in `~/.config/me/<folder-hash>/`, keyed by the startup folder
and verified against its full path. Checkpoints include document
content/history, paths, view positions/scroll/preferred columns and active
surface. Startup normalises interaction state as above; prompts are not resumed.
Typing is debounced by 400 ms, with an attempted maximum two-second interval
during continuous edits; normal quit checkpoints synchronously. Prompts,
messages, search and clipboard are transient.

Snapshots now use format **v3**, retaining v2 undo/redo caret hints and adding
validated buffer access order. Existing v1/v2 snapshots are imported without
dropping content/history; the next checkpoint upgrades them to v3. Legacy access
order starts with the restored active buffer, followed by document order because
older snapshots did not record recency. Older ME binaries cannot read v3.

`:q!` removes every buffer with unsaved work entirely, including recovered,
unnamed, modified file-backed and missing-file buffers. It does not reset them to
saved contents. Saved unchanged buffers survive; no backing file is deleted or
reverted. The next continuation omits the removed buffers and their history.

`:kill` removes the active buffer only, refusing unsaved work unless `!` is used.
All views of that buffer are removed; affected panes mount another surviving
view. If none remain, an empty default is created. Surviving buffer order is
preserved. Killing is not a text undo operation; backing files remain untouched.
A persisting session checkpoints the removal immediately, reporting failures
and retrying rather than pretending the continuation was updated.

Only one process per startup folder owns continuation. A second starts empty,
warns, and neither reads nor writes snapshots. There, `:q` refuses unsaved work;
`:wq` or explicit `:q!` is required. Recovery/checkpoint failures remain indicated
and unsafe normal quit is refused. A damaged snapshot is retained, not overwritten
by a fallback session. SIGTERM/SIGHUP/SIGINT request a safe checkpoint/exit;
SIGKILL recovery is limited to the last successful checkpoint. Normal quit,
`:q!` and handled-signal shutdowns disable input reporting and clear pending
reports before restoring the terminal to the shell.

## Display, limits and development

The gutter is absolute in Insert and while the `:` command prompt is open in all
panes. Normal otherwise uses relative numbers with an absolute current line;
closing the command prompt restores that numbering. Search prompts retain
relative numbers in Normal. The current line number is gold on a highlighted
gutter background; other numbers remain muted. Normal uses a **red cursor and
status bar** ("stop typing"); Insert uses **green** ("go and type"). The status
has contrasting `◆ NORMAL` / `✎ INSERT` badges, `│`-separated details and a `●`
modified marker, using ordinary Unicode rather than special-font glyphs. Narrow
terminals use compact `N` / `I` badges to leave room for warnings. Cursor text
stays dark and legible on either accent colour. Complex graphemes use the same
RGB palette as ordinary cells.

Long lines are not wrapped: the whole pane scrolls sideways together, so every
visible line, selection and search highlight stays aligned (T84). The pane
follows the caret after any movement or edit, keeping up to 4 columns of
context beyond it where the line has more text, and never scrolls a line that
fits. Messages
wrap/grow to half the terminal; Alt+Page Up/Down scroll overflow. Escape dismisses
messages without changing caret/selection. `!C` marks checkpoint failure, `~` a
non-persisting session, `!conflict` and `?missing` backing-file conditions.

MS1 originally omitted the file picker, pane controls and language services
delivered above. Mouse input beyond wheel scrolling and left clicks, Linux
system clipboard reading and general configuration remain unimplemented.
On Linux, `y` and `x` also export copied/cut text through OSC 52 to the terminal's
system clipboard, supported by WezTerm. The terminal must allow clipboard
writes; unsupported or restricted terminals may ignore them or impose size
limits. No helper program is needed. Normal `p` retains ME's typed clipboard;
use the terminal's paste shortcut (for example Ctrl+Shift+V) for external text.
Terminal pastes use bracketed paste: `std.term` enables it on start and disables
it on exit, and ME inserts the pasted text literally, in any mode, as one undo
operation. Pasted keys are never commands and receive no intelligent indentation
or bracket pairing; line breaks adopt the buffer's line endings. Prompts and
pickers take a paste as one line and are never submitted by it. Terminals
without bracketed paste still deliver pastes as typing, so enter Insert first
there. Internal clipboard paste retains its literal bytes. In legacy keyboard
mode, the current Linux `std.term` backend rounds its Escape ambiguity timeout
to a 100 ms termios tick; enhanced keyboard terminals can disambiguate Escape.
Unicode width follows Unicode 16 with narrow ambiguous characters;
terminal/font conventions can still differ.

A small local compositor bridges `std.term`'s single-codepoint cells to full
Unicode graphemes; ordinary cells use the retained framebuffer. Complex glyph
updates arrive on the following simulation step. Document projections/indexes
are cached between edits but currently rebuilt on mutation: this is **not** a
large-file scalability claim.

See [MS1 progress and verification](docs/ms1-progress.md),
[design agreements](docs/design.md), [open design questions](docs/questions.md),
and [standard-library candidates](docs/standard-library-candidates.md).
`python3 build/benchmark.py --binary _bin/me-release` measures PTY delivery latency.
`just unicode` fetches checksum-pinned build inputs and regenerates the Unicode
16 tables and 1,093 official grapheme vectors. Unicode data is covered by
[its own licence](LICENSE-UNICODE.txt).


Active milestone T9: **Modes M1 — foundation and Markdown**. Built-in Markdown
recognition uses `.md` and `.markdown` (case-insensitive). Source highlighting
covers headings, list/quote markers, rules, fenced/indented/inline code, emphasis
and links, without hiding or changing text. Markdown attaches an optional,
line-indexed analysis cache shared by its panes; Plain Text allocates none.
Edits reanalyse from a suitable earlier line until lexer state converges, retaining
unchanged spans. Fences can propagate changes to EOF; setext headings retain
backward dependencies. Document projection/index rebuilding is still linear.
Markdown uses a two-space indentation fallback; existing indentation detection
still takes precedence. Enter keeps its existing behaviour.

At 72 columns or wider, each pane's status includes the recognised file type and
actual `LF`, `CRLF`, `MIXED` or `NONE` line endings; unknown/unnamed files use
`Plain Text`. Narrow panes prioritise existing status and warnings. Recognition
updates after successful save-as and snapshot restoration.

Customisation, recognition overrides and formatter/provider configuration remain
open milestone work.
The highlighter is a lightweight source lexer, without embedded-language parsing
or complete CommonMark container/nested-emphasis handling.

T16 adds `.n` Nerd mode with incremental stateful lexical highlighting and a
four-space indentation fallback. Named Nerd buffers start the installed
`nerd lsp` from PATH. Live diagnostics show gutter markers and E/W status counts;
`:diagnostics` shows details, and `:lsp-restart` retries a failed provider. A
failure is announced on the message line with its reason. ME appends an entry
to `~/.config/me/lsp.log` when a server fails, when diagnostics are 30 seconds
late, and on `:lsp-restart`: the time, server command, root, exit status or
signal, open documents and the server's most recent stderr (long lines cut at
400 bytes; stderr is captured on Linux only). Transport-limit notices are
also logged. Messages allow 16 MiB of encoded JSON, with a separate 32 MiB
outgoing queue. An oversized document is excluded locally while supported
documents retain their server; shrinking it retries synchronisation. See
[language tools](docs/languages.md) for the bounded transport policy.
The log is shared by all ME instances and trimmed to its newest half once it passes 1 MiB; `:lsp-log` opens
it, so the file can be sent along with a bug report. Editing
invalidates stale results immediately. The terminal stays responsive while the
provider runs or fails. Definition navigation, rename, completion, signature
help and hover are delivered; further provider configuration remains future work.

Nerd-mode saves run the installed `nerd format` from PATH on a private temporary
copy before atomic replacement. This includes Ctrl+S, `:w`, `:ww`, `:w!` and
`:wq`; save-as uses the destination extension. Successful formatting updates
every view of the buffer and adds one undo step if the text changed. Ctrl+Z
restores pre-format bytes; further undo reaches earlier edits, and Ctrl+R redoes
them in order. Ordinary `:q` retains this undo/redo history through continuation
recovery. Saving Nerd text again applies formatting again. Overwrite approval
comes first. Missing/failing/timed-out formatters refuse the save and preserve
buffer edits and the destination. Formatting runs in the background with a
30-second child-process deadline; formatter output never reaches the terminal.
Editing its buffer cancels the pending save. Quitting or killing a buffer also
cancels pending formatting. `:wq` waits for each formatted buffer before
exiting; changing any buffer during its pending save cancels save-and-quit.
Plain Text, C and Markdown saving remain byte-preserving. See [design
§35](docs/design.md#35-file-type-modes-m1-t9--in-progress) and [agreed
tasks](docs/tasks.md).


Python mode recognises `.py` and `.pyi`. Its optional incremental lexer colours
keywords, numbers, comments and quoted/triple-quoted strings; f-string expressions
currently share the surrounding string colour. Named Python buffers start
`ruff server` from PATH for live lint diagnostics, gutter/status indicators and
F8/Space d n/p navigation. Ruff handles linting and formatting; Python definition
navigation and rename are not yet enabled. Astral's separate `ty` provider is
not configured automatically.

Python saves use `ruff format --stdin-filename <target> -`, preserving the
project's Ruff configuration and the same asynchronous save, overwrite protection
and undo behaviour as Nerd formatting. Install `ruff` on PATH to use this mode's
formatting and diagnostics. A missing or failed formatter refuses the save and
retains edits.

If the project folder contains a `Justfile` (or `justfile`/`.justfile`), F5
runs `just run` and F7 runs `just build` there, whatever the current file's mode.
Otherwise F5 and F7 use the current file's mode. Ctrl+F5 and Ctrl+F7 always use
the current file's mode, including in projects with a Justfile. For Nerd this
runs `nerd run <file>` or `nerd build <file>`. For Python this runs
`uv run <file>` or `ruff check <file>`. Python execution requires `uv` on PATH.
Save changes before running either command. Other modes report
that the hook is unavailable. Commands inherit ME's working directory and
environment and receive literal filename arguments, including spaces.

The Output overlay captures both output streams and shows the command and exit
code. Escape hides it while the command continues; `:output` reopens it. Ctrl+G
inside Output stops the command. The Run and Build shortcuts and `:` commands
work while Output is open. Only one command runs at a time, and captured output
is limited to 4 MiB. Commands receive EOF on standard input; interactive
programs need a separate terminal. `:run` and `:build` alias F5 and F7.

File locations in Output and Diagnostics, such as `src/a.n:12:5`, `a.py:7`,
`b.cs(30,9)` and Python's `File "a.py", line 7`, are shown as links when the
file exists (relative paths are tried from the project folder, then ME's
folder). Click one, or pick one with Tab/Shift+Tab and press Enter, to open it
at that line and column and close the panel. With the panel closed, F4 and
Shift+F4 step through the last Output's locations, showing each line in the
message area. These jumps join Alt+Left/Right history.


Development validation follows the [iteration test cadence](docs/testing.md):
keep adding regression tests, use focused checks as needed, and run the full
suites roughly every 8–10 implementation rounds or when broader checks are warranted.

Windows support uses native Unicode file APIs and `std.term`, with no additional
runtime dependencies. `just test-terminal` selects the ConPTY suite on Windows
and the existing PTY suite on Linux. See [testing](docs/testing.md) for current
validation and prerequisite compiler integration status.

On Windows, Normal `y`/`x`/`p` use the system clipboard for Unicode text. ME's own
linewise copies retain linewise paste behaviour until the clipboard changes.
Other clipboard formats are not pasted as text; a busy clipboard reports an
error. Empty/no-newline buffers display LF as their default.

### Viewport and Nerd assistance

- Mousewheel scrolls the pane under the pointer without moving the cursor or
  focus, even if the file fits in the pane; the final line may reach the top.
  A horizontal wheel or trackpad swipe, or Shift+wheel, scrolls it
  sideways 8 columns per notch, stopping at the first column and once the
  longest visible line's end is in view; the next caret movement or edit brings
  the caret back into view; Normal `zz` centres it, `zt` places it near the top,
  and `zb` near the bottom. Definition jumps use quarter-height placement.
- A left click focuses the pane under the pointer, switches it to Normal and
  moves the caret to the clicked character, clearing any selection. Clicking
  either half of a wide character, or anywhere in a tab, lands on it; past the
  end of a line lands at its end, in the gutter at the line's start, and below
  the text at the end of the file. A click on a pane's status line only focuses
  it. Clicks are ignored while a prompt, picker, menu or panel is open.
- In Nerd Insert mode, `.`/server triggers or Ctrl+Space open completion.
  Up/Down selects, Tab/Enter accepts, Escape closes a visible list. Empty
  results leave no popup; Escape cancels pending completion without visible
  content and returns to Normal immediately.
- Function calls show a compact signature popup with the active argument highlighted.
- Normal `Z` opens symbol hover; PgUp/PgDn scrolls and Escape closes.
  The title and controls sit below the information, on the popup's bottom row.
  Markdown headings, emphasis, code, lists, quotes and links use terminal
  colours with their formatting markers hidden. Link destinations remain
  readable; provider plaintext and language-tagged code stay literal.
