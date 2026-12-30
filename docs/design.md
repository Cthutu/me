# ME design

## Normal shell Ctrl+C — agreed 30 December 2026 (T117)

Ctrl+C in an unblocked Normal terminal view sends ETX through the existing pty
transport, allowing the foreground command's normal terminal settings to deliver
an interrupt. Keep Normal mode, transcript caret and selection. Share Ctrl+D's
ownership checks and legacy/enhanced event suppression: prompts, pickers,
panels and pending editor commands must keep their input, and paired text or
release reports must not send a second control byte. Insert shell input and
text-buffer bindings retain their existing behaviour. This extends T115's
Normal shell control shortcuts without introducing a process-kill command.

## Whole-line yanks — agreed 30 December 2026 (T116)

Normal `yy` copies the caret's whole line; a leading count, such as `3yy`,
copies that many lines forward, clamped at EOF. Preserve local line endings
and an unterminated final line exactly, with the existing linewise paste
metadata. `vy` and selected `y` remain immediate selection copies. An unselected
`y` waits for the second `y` and displays the pending count; Escape cancels and
other continuations report an error without copying or executing that key.
Insert-mode y remains literal. This supersedes the previous error for an
unselected y key. Empty copy commands still leave the clipboard unchanged.

Reuse the existing Copy operation for selection clearing, character-count
messages and system clipboard export. Counted line yanks have a semantic macro
action: recording tag 26 carries the positive line count, with previous tags
unchanged in `ME/REPEAT/1`. Clipboard contents remain transient.

## Normal shell Ctrl+D — agreed 30 December 2026 (T115)

In a focused Normal terminal pane, Ctrl+D sends one EOT byte to the shell and
keeps Normal mode, transcript caret and selection. The foreground command
interprets Ctrl+D as usual; at an empty bash prompt it exits the shell through
ME's existing pane/buffer cleanup. Legacy control bytes and enhanced reports
(including their paired character and release events) must not duplicate input.
Text-buffer Ctrl+D remains line duplication, and Insert shell input is unchanged.
Prompts, pickers, panels and pending editor commands retain input ownership.

## Linux clipboard export — agreed 30 December 2026 (T114)

Interactive Linux copy/yank and cut export the selected bytes to the host
terminal's system clipboard with OSC 52 (`c` selection). This supersedes the
Linux export part of the original internal-only clipboard policy. Windows
continues using its native clipboard API. Empty/no-selection yanks and cuts at
EOF never clear the host clipboard. Deletion commands do not export text.

ME keeps its characterwise/linewise internal clipboard and existing Linux `p`
semantics. Paste from another application with the terminal's paste shortcut;
no OSC 52 clipboard-read query is sent. Base64 carries UTF-8, line endings and
control bytes safely. Output is one command streamed through a fixed 4096-byte
encoding buffer, without a full encoded allocation or helper process. Headless
Editor instances do not emit clipboard commands; interactive startup enables
export. Terminal clipboard permissions, support and size limits still apply;
OSC 52 offers no acknowledgement, so ME cannot confirm host acceptance. WezTerm
supports writes; querying is intentionally unsupported by its documented API.

## sjasmplus Z80/Z80N mode — agreed 30 December 2026 (T113)

One combined Z80/Z80N mode recognises `.s`, `.asm`, `.z80` and `.inc`
case-insensitively. `:m z80` selects it explicitly (`z80n` and `sjasmplus` are
aliases); `:m auto` restores filename recognition. Overrides use continuation
mode code 10, preserving all earlier codes and the existing snapshot version.

Highlight instructions, Z80N extensions, directives, macro invocations, labels,
registers, condition codes, numbers, strings and comments. Keep nested block
comment state across lines; treat `LUA` through `ENDLUA` bodies as opaque code.
This is lexical presentation, not assembler validation. Reuse the shared
incremental line cache, including convergence after edits and invalidation on
mode changes. Sources and their line endings remain unchanged on save.

Tab inserts spaces up to mnemonic column 17, then operand column 25, then
ordinary eight-column stops. Inside opaque Lua blocks use eight-column stops.
Enter after a column-one label/code line starts the mnemonic field at column
17; indented instruction lines retain their existing indentation. Blank,
comment-only and Lua lines use ordinary whitespace continuation. Existing
Justfile run/build commands remain the project workflow. This version has no
Z80 language server, formatter or direct sjasmplus command integration.

## Explicit buffer modes — agreed 9 December 2026

`:m <mode>` switches the active buffer's file-type mode. Only text buffers with
language-based modes may change; special modes such as `*doctor*` refuse.
Provisional implementation choices (not yet agreed): `:m` alone reports the
current mode and its source; `:m auto` restores filename recognition; names are
case-insensitive with short aliases; the selection persists in continuation
(snapshot `ME/MS1/7`) and survives save-as; format-on-save follows it.

## Terminal panes — agreed 9 December 2026

The backtick key opens a bash terminal mode in a new split, using the same
placement logic as Space w s. Windows uses Git Bash; Linux uses bash. Shell
configuration is deferred.

Agreed 9 December 2026 in follow-up answers:

- Shell-first emulation: bash/readline prompt editing, colours, cursor movement,
  clearing, resize and scrollback. Full-screen programs may render poorly until
  a later round.
- Treat the terminal like a text buffer. Normal mode navigates, searches,
  selects and copies its transcript; Insert mode sends input to bash, and
  entering Insert moves the caret back to bash's live prompt/cursor.
- Normal backtick focuses an existing terminal pane, otherwise opens one.
- Matt, 15 December 2026 (T77): Normal backtick in the focused terminal pane
  hides it without ending the shell, and the next backtick shows it again in a
  split placed like Space w s. As the final pane it switches to the most
  recently used other buffer. Backtick from another pane still focuses a
  visible terminal; in the terminal's Insert mode backtick reaches the shell,
  so hiding from there is Escape then backtick.
- When bash exits its pane and buffer close. Terminals are not saved in
  continuation, so a restart opens none.

Provisional (not yet agreed): Escape in a terminal's Insert mode returns to
Normal, as in other buffers, so it is not sent to bash; Alt-modified keys still
reach bash. Terminal buffers are special and refuse `:m`.

Matt's update, 15 December 2026: on Windows use Git Bash when it is installed,
otherwise PowerShell. Develop shell mode on its own branch (`shell-mode`) so it
can be tested separately before merging.

Implementation choices on `shell-mode` (not separately agreed): Git Bash is
found beside `git.exe` on PATH or under the usual Program Files and local
application folders; PowerShell means `pwsh.exe` when on PATH, otherwise
`powershell.exe`. New shells start in the project folder (T101).
Terminal panes have no line-number gutter, so the shell's width is
the pane's. Normal `p` pastes ME's clipboard into the shell. Scrollback keeps
3,000 lines; resizing does not reflow earlier output.

## Opening files from ME's shell — T99, agreed 20 December 2026

Agreed with Matt: `me file` run in ME's shell opens the file in the running ME,
in the pane used before the shell, rather than nesting an editor. ME passes a
private socket (a named pipe on Windows) to the shell in `ME_SOCKET`. `--wait`
returns when the file is closed and is set as `GIT_EDITOR` for the shell; `--new`
starts a separate ME; plain `me` and `me -r` are refused.

Implementation choices (not separately agreed):

- The endpoint opens with the first shell and lasts until ME quits. If it cannot
  be created, the shell still starts, without `ME_SOCKET`, and ME says so. An
  endpoint inherited from an outer ME is never passed on.
- The earlier pane is the one showing the most recently used buffer that is not
  the terminal. A lone terminal pane is split; when there is no room the file
  takes its place and the shell stays hidden but running.
- "Closed" means the buffer is killed. Saving, or closing only a pane, does not
  release `--wait`, because the buffer can still be edited.
- The command resolves paths against its own folder, and `@/` against that
  folder's project. A bare name that does not exist opens as an unwritten
  buffer, as it does at startup.
- Requests are deferred while another interaction owns the keyboard. Requests
  over 1 MiB are dropped.
- When nothing answers at `ME_SOCKET`, `me` starts an ordinary editor.

## Signature popup — agreed 8 December 2026

Show only the function signature, without a title, argument index or help text.
Highlight the current argument within that signature, including wrapped rows.
Size the popup to its content within the active pane. Use the server's selected
signature and parameter labels (UTF-16 ranges or text). Invalid/missing ranges
leave the signature visible without inventing an argument highlight.

## Buffer commands and special names — agreed 8 December 2026

Space b opens Buffers: b picker, k kill, i information, d current-buffer
language diagnostics, n new and s save. Information and diagnostics use the
existing scrolling panel. Space dd shows diagnostics from all language providers.
Modified buffers require Y/N before discard; picker Ctrl+W shares this behaviour.
N or Escape cancels. Confirmation is tied to the buffer identity and revision;
a changed target cancels the close. Clean and special report buffers close at once.

Non-file mode buffers use `*<mode>*` names and are reused. Doctor is currently the
only special buffer: :doctor refreshes and focuses `*doctor*`. Diagnostic/output
panels remain overlays. Reports retain their name and restrictions on recovery.

Tool discovery uses the launching process's PATH in order. Windows accepts native
.exe shims (including mise) and known npm entry points behind PATH command shims,
including node_modules/.bin. Linux uses executable PATH entries. No independent
version-manager configuration lookup or installation-directory fallback is used.

## Doctor report lifecycle — agreed 8 December 2026

Doctor reports are read-only and non-savable. Space b k and :kill close them immediately
(T72 made ordinary Ctrl+W close the pane instead; in the final pane it closes the
report again since T97).
Selection, navigation, search and copy remain available. Save-all skips reports;
recovered reports retain their presentation and restrictions.

## JSON, YAML, C# and doctor — agreed 8 December 2026

Add JSON, YAML and C# support including language servers and formatting.
Add `:doctor` to analyse language tooling and external dependencies on Windows
and Linux, run `nerd doctor`, and generate a report buffer with coloured Doctor
presentation. Provider choices, lexical highlighting, background execution,
and the 60-second probe limit are implementation
choices described in [languages.md](languages.md), not additional requirements.

## XML mode — agreed 18 December 2026

Add an XML mode (T87) for `.xml` and the MSBuild/.NET XML formats (`.csproj`,
`.vcxproj`, `.props`, `.targets`, `.resx`, `.xaml`, `.config`, `.nuspec`).
Formatting uses prettier with `@prettier/plugin-xml`; there is no language
server. Indentation defaults to two spaces and is tag-aware. Typing `</`
completes the innermost open element's closing tag; nothing is inserted while a
start tag is typed. Details are in [languages.md](languages.md).

This document records the initial design discussion. **Agreed** items reflect
explicit agreement in that discussion. **Proposed** items are recommendations
still subject to discussion. Examples illustrate possibilities, not promised
first-release scope.

## 1. Identity and goals — agreed

- Name: **ME**, or **Matt's Editor**.
- A text-based terminal editor, implemented in **Nerd**.
- Primarily for developing Nerd programs, but not restricted to Nerd source.
- Use the standard library for terminal interaction, specifically `std.term`.
- Use a standard Nerd development environment supported by `just` recipes.
- Discuss the design thoroughly before implementing the editor.
- Modal interaction, but not a requirement to reproduce Vim.
- Start with selected Vim-inspired editing commands, not Vim compatibility.
  Movement uses cursor keys and Normal `h`/`j`/`k`/`l` for left/down/up/right.
  The later HJKL decision supersedes the original cursor-keys-only policy.
- Fast startup and responsive editing are architectural priorities.
- Support panes, independent views, shared buffers, transformed presentation, and
  popups, including global file-navigation popups.

## 2. Architectural principles — agreed

1. Buffers, views, panes, commands, and keybindings are separate concepts.
2. A keyboard state machine interprets input and emits command invocations.
3. Views determine interaction, commands, keybindings, and presentation.
4. Panes are layout devices, not document or interaction owners.
5. Buffers hold content and can represent more than text files.
6. Multiple independent views can reference the same buffer.
7. Commands have explicit targets: a view or the workspace.
8. Keyboard parsing does not calculate document byte ranges; views resolve
   semantic editing requests against their content and state.
9. Keep editing logic testable without a live terminal.

## 3. Terminology — agreed

- **Buffer:** shared underlying content.
- **View:** an interaction and presentation of a buffer.
- **Pane:** a layout surface within the workspace's split layout.
- **Popup:** a temporary surface above the pane layout, mounting a view.
- **Interaction state:** modal keyboard behaviour, such as Normal, Insert,
  Select, or an operator-pending substate.
- **Facet:** a composable specialisation of a view. The original terminology
  compared facets with Emacs modes. The later file-type mode decision (§35)
  introduces modes explicitly; Normal/Insert remain interaction states.
- **File-type mode:** a customisable system selected for a file type that
  determines LSP, formatting, syntax highlighting, indentation and related
  file-type behaviour. Its relationship with composable view facets is to be
  specified in the future modes milestone.
- **Workspace:** manages buffers, views, surfaces, focus, and shared services.

Distinguish a buffer's content kind, a view's fundamental interaction kind, and
facets that specialise that view. A popup is not a facet or a buffer kind.

## 4. Entity model — agreed

```text
Workspace
  ├── Buffers
  ├── Views → reference buffers
  ├── Pane layout tree
  │     └── Panes → mounted views
  └── Overlay stack
        └── Popups → mounted views
```

These are independently managed entities, not a chain of exclusive ownership.

### Buffers

A text buffer owns text, revisions, concrete edits, shared undo history, optional
file association, and saved/modified state. Other buffer kinds can have different
content-specific operations and history policies.

Possible non-text buffers include structured diagnostics, directory entries,
repository status, image data, and debugger state. Do not force all content into
text or require an oversized universal buffer interface.

### Views

A view references a buffer and owns interaction and presentation state:

- Cursor, selections, navigation, and scrolling where applicable.
- Interaction state and keyboard-machine context.
- Active facets and effective keybindings.
- Folding, wrapping, filters, grouping, and other presentation choices.
- Rendering and translation between buffer and displayed positions.

Two views of one text buffer have independent cursors and scrolling but share
content and modification history.

Examples of view kinds: text editing, image inspection, navigable lists, and diff
comparison. Compatibility between views, facets, and buffers should be explicit.

### Panes and lifetime

Panes receive layout rectangles and mount views. They do not implement editing.
Changing a split should not reconstruct a view. Closing a pane need not destroy
its view; destroying a view need not discard its buffer. Exact retention and
closing policies remain to be specified.

Initial agreed direction: one active view per pane and a view mounted in at most
one surface at a time. Displaying one buffer in two places creates two views.

Use a split tree initially: leaves are panes; internal nodes describe horizontal
or vertical splits and proportions. A general docking system is not required.

## 5. Input and commands — agreed architecture

```text
std.term event
  → normalised key/text event
  → focused surface's view input context
  → keyboard state machine
  → command invocation
  → explicit view/workspace target
  → content operation or workspace operation
```

The keyboard machinery is reusable infrastructure; its active state belongs to
the view/input context. Views can retain different interaction states.

The state machine can represent counts, partial key sequences, pending operators,
cancellation, and eventually register prefixes or ambiguous-sequence timeouts.
These are possible capabilities, not all required for the first milestone.

Separate:

1. Input grammar: operators, motions, counts, prefixes, cancellation.
2. Bindings: keys mapped to grammar actions or direct commands.
3. Context: view kind, interaction state, active facets, temporary input context.

Illustrative initial bindings:

| Input | Semantic command |
| --- | --- |
| Left arrow | Move left, cancelling selection |
| Down arrow | Move down, cancelling selection |
| `dw` | Delete using forward-word motion |
| `i` | Enter Insert state |
| Character input in Insert | Insert text |

For `dw`, the keyboard system emits a semantic delete-plus-motion invocation.
The text view resolves cursor/selection/word behaviour into a concrete range;
the buffer applies an edit transaction. The parser does not know byte offsets.

Vertical navigation can mean displayed-row movement in text, selection movement
in a list, or panning in an image. Reuse genuine common intents without forcing
all views into an excessively abstract universal command vocabulary.

Workspace commands include splitting/focusing panes, opening files, closing
views, and quitting. Unsupported view commands must fail safely. Prefer explicit
scope to broadcasting until a handler accepts a command.

### Policies still proposed

- Cancel incomplete sequences/counts when focus changes, but preserve persistent
  interaction state.
- Deterministic keymap precedence, initially considering temporary input context,
  view-local bindings, facet bindings, view-kind defaults, workspace defaults.
- Make conflicts inspectable and support explicit unbinding.
- Resolve effective keymaps when context changes, not on every keypress.

The command schema, motion semantics, routing details, and transaction API are
not yet designed.

## 6. Facets — agreed direction

Facets can add substantial behaviour, not merely syntax colours:

- Commands and keybindings.
- Rendering decorations and transformed presentation.
- Indentation and language behaviour.
- Lifecycle participation and language-service integration.

Examples: Nerd development, Org-like outlining, Git status, whitespace display,
search highlighting, and read-only behaviour.

Keep access and responsibilities bounded; do not replace explicit subsystem
contracts with unrestricted callbacks.

Facets declare required capabilities. A Nerd facet needs text capabilities;
other facets may need structured repository content or image data.

Shared content-derived work belongs outside individual view instances where
appropriate. Two views of one Nerd buffer should not create duplicate language
servers or independent copies of document analysis. A view facet can expose a
shared language service.

### Org-like example

A text buffer stores source; a text view with an outlining facet adds heading
navigation, folding, task operations, and concealed/rendered markup. Fold state
is view-local. Parsed outline structure can be shared and cached by revision.

### Git-interface example

A structured repository-status buffer feeds a list view with Git actions. Stage,
unstage, refresh, and similar commands request service operations rather than
pretending to be ordinary text edits. Results update the shared buffer. Diffs can
use specialised views. An interface can use multiple cooperating buffers/views.

These examples establish architectural capability, not initial implementation
commitments.

## 7. Transformed presentation — agreed

Views may:

- Fold content.
- Conceal or visually replace source markup.
- Insert virtual rows.
- Show non-editable annotations.
- Present structured content without treating it as file text.

Maintain a view-owned mapping between buffer positions and displayed positions.
Cursor placement, mouse hit-testing, navigation, and popup anchoring must use
that mapping. Do not assume a document line equals a screen row.

Text coordinates must distinguish byte offsets, logical positions, and terminal
cell columns. Tabs, wide Unicode characters, combining characters, and LSP
position encodings need explicit treatment. Initial Unicode guarantees remain
open; avoid baking byte-equals-character assumptions into public contracts.

Shared edits require anchors or an equivalent tracked-position model so cursors,
selections, bookmarks, and diagnostic ranges remain meaningful across changes.
Anchor behaviour and text storage representation remain undecided.

## 8. Popups — required and proposed design

**Required:** support popups, including global overlays across panes for file
navigation. Popups should participate in the same decoupled view architecture.

**Proposed detailed model:** a popup is another surface mounting a view, with
placement, preferred dimensions, anchor, input-capture policy, dismissal policy,
and overlay-stack order.

### Placement scopes

- Workspace-relative: file picker, command palette, buffer switcher, workspace
  search, confirmation.
- View-anchored: completion, hover, signature help, contextual actions.

Anchoring is separate from clipping. A cursor-anchored popup may extend beyond
its source pane but must fit within the terminal. Start with preferred placement,
flipping when needed, and constraining to available space.

### Input and focus proposals

- Capturing popups take input, e.g. a file picker.
- Non-capturing popups show information without stealing focus.
- Cooperative popups, such as completion, work with the owning text view.
- Rendering order and keyboard focus are related but not identical.
- Closing restores the previous valid focus target and preserves underlying
  view state; partial input sequences must not leak between contexts.
- Escape is interpreted by the active context, not an unconditional global
  dismiss action.
- Support a small overlay stack, including confirmation above a picker.

### Global file navigation

A service discovers candidates, a structured picker buffer holds results, and a
picker view manages query interaction, selection, scrolling, and commands. The
global popup supplies placement, not filesystem behaviour.

Capture the originating pane or explicit destination before transferring focus.
Accepting a path opens/reuses a buffer, creates/selects a view, mounts it in the
destination, dismisses the picker, and restores focus. Validate destination IDs
if entities may have disappeared. Future commands can open in a new split.

Show the picker promptly; discover/filter results without blocking input;
ignore stale query results and cancel outstanding work on dismissal. Begin with
simple directory navigation if appropriate; indexing and fuzzy matching can
come later.

## 9. Performance — agreed goals, proposed mechanisms

Fast startup and editing are requirements. Proposed constraints:

- Draw the first useful frame without waiting for LSP or project-wide scanning.
- Start services lazily.
- Keep expensive analysis/subprocess work out of terminal input callbacks.
- Use one main input/presentation loop, including popups.
- Render visible content and update affected indexes/caches incrementally.
- Use `std.term` dirty-cell presentation; do not build another terminal renderer.
- Prefer stable IDs, typed arguments, compact command IDs, reusable scratch
  storage, revision-based caches, and explicit lifetimes.
- Decoupling must not imply per-keypress heap allocation or string dispatch.
- Measure startup-to-first-frame, input-to-present latency, and representative
  editing workloads before setting quantitative budgets.

A threading/asynchronous-service model has not yet been selected.

## 10. Nerd foundation — initial research

This section records the initial investigation. Current implementation and
verification are tracked in [ms1-progress.md](ms1-progress.md).

Research references in the local `~/nerd` checkout:

- `docs/stdlib-term.md`
- `docs/idiomatic-nerd.md`
- `docs/learn/23-Building-and-Configuring-Programs.md`
- `docs/lsp.md`
- `README.md`, `Justfile`, and `mods/std/term/term.n`

Documented `std.term` facilities include raw input, alternate-screen management,
ordered key/Unicode/mouse events, enhanced keyboard reporting with fallback,
input/presentation hooks, terminal dimensions, clipped framebuffer drawing, and
dirty-cell presentation. Normal loop exit restores terminal state; abnormal exit
behaviour still needs verification.

Nerd has an existing `nerd lsp` server. Prefer an eventual LSP client/service to
embedding compiler internals. Potential features include diagnostics, completion,
navigation, semantic tokens, and code actions. Initial integration scope is open.
Code actions were agreed and delivered as T67 (Space a, see docs/tasks.md).

Still investigate paste boundaries, clipboard support, Unicode/grapheme editing,
subprocess communication, resizing, and failure recovery before promising exact
behaviour.

### Multiple-file CLI — agreed and implemented

`me file1 file2` starts fresh, loading only those distinct files, without an
extra unnamed buffer, and displaying the first successful path. Plain filenames
and explicit `-r` erase the old snapshot after acquiring its exclusive lock,
before attempting opens, even if all opens fail. Erasure failure is fatal; a
second instance never deletes another process's snapshot. Fresh work checkpoints
normally thereafter. This deliberately supersedes the old failed-reset retention.

Bare `me` restores continuation. `me +file1 +file2` explicitly restores it before
adding/focusing files, reusing identity/view/history and keeping unrelated work.
Strip exactly one `+` before normal home/byte-safe path resolution; `./+name`
is a literal fresh filename, `++name` an appended literal-plus filename. Reject
bare `+`, mixed plain/+ paths and `-r`/+ paths before touching continuation.

Open in argument order, then refocus the first successful view. Workspace access
tracking records real focus changes; picker order is still MRU, not argument
order. Missing paths remain unwritten until explicit save. Report failures and
try later arguments; if all fail, keep explicitly restored buffers or exit 2 if
none remain. Unknown flags remain errors; no initial-position syntax is added.

### First popup consumer: buffer switcher — agreed and implemented

Normal `,` opens a capturing, workspace-relative popup occupying most of the
terminal. A reusable owning fuzzy-list model keeps IDs, safe labels, annotations,
query/caret, filtered indices, selection and scroll distinct from document text,
view selection and undo. A shared bounded layout and generic renderer overlay
it after the document/status. Opaque popup drawing clips existing complex-glyph
overlays; tiny/resized terminals remain bounded. Search input stays at the top.

Matching is Unicode 16 default full-case-folded codepoint subsequence matching,
not substring-only search or score ranking. Paths retain MRU source order. Start
with the current document first and the second entry selected (first if alone).
Up/Down/Page keys navigate; Enter immediately accepts a valid candidate; no-match
Enter is a no-op; Escape cancels. Letters, commas and digits edit the query,
not Normal commands. Query editing is grapheme-aware and bounded at 4,096 bytes.

Workspace access tracking is separate from document/view array order. All focus
paths update it. Continuation v3 adds validated unique document IDs in access
order; v1/v2 imports preserve content/history and seed restored-active-first order.
Popup/query state is transient. A read-only right-hand preview follows the
highlighted document's current in-memory text, including unsaved edits, from the
first line. It clips by grapheme/display width, expands tabs, and shares safe
Unicode rendering without I/O or mutations of view/history/MRU. No selection
clears it. Keep the top query full-width; hide preview on narrow/short terminals
and give the list the full width. This first consumer does not yet implement the
proposed overlay stack, asynchronous discovery or pane destinations.

Outside popups, Ctrl+W closes the focused pane, retaining its buffer and all
other panes' buffers and navigation state. It enters Normal, including from
Insert, and keeps the final pane open. Unsaved work is retained. This supersedes
the original active-buffer deletion binding (T5b). In the final pane it closes
the buffer instead (T97).

Ctrl+W removes the highlighted buffer when the buffer picker is open, only when saved. No matches means no action. Keep the picker
open after success or refusal, retaining query/caret and selecting the same result
row, clamped to the last remaining row. Rebuild candidate IDs/annotations/preview
after removal; an empty result set stays open. Closing another buffer preserves
the active buffer.
Unsaved/new/missing work errors without writing/discarding it; explicit `:kill!`
remains the force path. Closing the active buffer focuses MRU surviving work or
creates a fresh empty buffer. Picker Ctrl+W enters Normal on both
success/failure; newly created replacement buffers also start in Normal.
Key/text suppression follows the input stream across view changes/destruction,
so an associated Enter/Ctrl+W text event cannot affect the destination buffer.

### Enhanced key actions — agreed

Keyboard commands and ordinary UI handlers execute on press/repeat, never on
release. T112 (30 December 2026): Caps Lock and Num Lock are lock-state
metadata rather than editor command modifiers. Ignore those two bits when
matching editor chords, including Space Space and leader continuations; retain
Shift/Ctrl/Alt/Super/Hyper/Meta and the supplied character/label/action. Raw
keyboard diagnostics and embedded-terminal forwarding retain the original
event, including its lock flags. This does not change the case of typed text.
Diagnostic capture is the exception: `:keys` retains releases for
inspection. This applies to message scrolling as well as buffer/prompt movement.
Nerd's parser must preserve event-type subparameters for traditional CSI cursor,
Home/End and tilde-key encodings, not just CSI-u; a missing event type remains a
legacy press. ME must not infer actions or filter escape-sequence bytes itself.

### Home-relative file paths — agreed

File opening, saving and filename completion expand a complete leading `~` or
`~/` using the process `HOME`. The remainder stays byte-literal, including spaces
and non-UTF-8 bytes. Missing/non-absolute HOME is an error, not a fallback into a
cwd `~` directory. Other tildes, `$HOME` and quotes remain literal; no `~user`
lookup or general shell expansion is introduced. Keep OS symlink/`..` semantics.

Completion resolves the home directory only for discovery; candidates retain
`~/`. Bare `~` completes to `~/` first. Literal cwd entries named `~` are completed
with `./~` to avoid semantic redirection; callers can type this explicitly too.
Shared local path expansion belongs beside the Linux environment/path helpers,
not separately in the prompt, workspace and directory enumerator.

### Keyboard protocol diagnostics — agreed

`:keys` captures keyboard input without editing or saving, showing actual
`std.term` capabilities, Kitty reply flags, query completion and a six-event
bounded decoded trace. Key names, actions, modifiers and numeric character/text
values are safe to render; no terminal-supplied controls are replayed. Escape
closes the view, Alt+Page Up/Down scroll, and reopening clears the trace. The
existing message surface expands while diagnostics are active; this is not the
popup/picker framework. Neither trace nor active mode is persisted.

Capability detection lives in Nerd, not an ME escape-sequence workaround. Partial
Kitty flags must not overclaim reliable held/physical keys. A zero reply differs
from no reply; the following DA reply completes a negative probe. Missing replies
leave legacy fallback pending rather than pretending a timeout proves absence.
Terminal/multiplexer filtering and custom key remappings can still make Ctrl+H
and Ctrl+Backspace indistinguishable. Diagnostics report decoded events, not raw
bytes, and do not claim support detection for every terminal-specific protocol.

## 11. Project environment

**Agreed:** standard Nerd project with `just` recipes.

**Proposed recipes:**

| Recipe | Purpose |
| --- | --- |
| `just build` | Debug executable under `_bin/` |
| `just run [args…]` | Build/run ME |
| `just release` | Optimised executable |
| `just check` | Compiler checking without linking |
| `just test` | `nerd test main.n`, discovering colocated headless tests |
| `just format` | Nerd source formatting |
| `just clean` | Remove this project's generated outputs |

Use installed `nerd` by default and allow explicit compiler/library overrides for
working against a checkout. Do not require a hard-coded `~/nerd` absolute path.
Follow Nerd idioms and underscore-prefixed generated output directories.

Native tests are colocated with their implementation modules in named `test`
sections. Helpers and test-only imports belong in bare `test { ... }` sections,
excluded from normal builds. Cross-layer integration tests live at the highest
relevant layer; do not reverse production dependencies just to colocate a test.
The generated Unicode conformance test occupies a marked section in
`src/characters.n`, maintained by `build/generate_unicode.py`. Real process/PTY
checks remain in Python under `tests/terminal.py`.

`nerd init` offers a standard scaffold, including `main.n`, `Justfile`, VS Code
configuration, `.gitignore`, and an initial Git commit. Decide how to use/adapt it
before running it. No scaffold, repository, or initial commit has been created.

## 12. Editing experiments, undo, and repeat — agreed

### Selection-first exploration

Explore selection-first editing incrementally in a working playground rather
than adopting Helix wholesale or fixing the entire keymap in advance. Try one
feature at a time; experimental bindings are welcome and can change in response
to hands-on feedback. The user does not currently recall specific Helix choices
to avoid, so do not invent a list of objections.

Latest clarification supersedes the earlier statement that cursor movement
always enlarges selections:

- In Normal state, ordinary cursor movement cancels the selection. Normal-state
  movement does not extend it automatically.
- In Insert state, ordinary arrows move the caret; Shift+arrows extend selection.
- Explicit selection commands can choose units such as words. Exact behaviour
  of `w` when starting inside a word remains to be explored.
- Character-, word-, or line-based cursor types were raised as a possible
  experiment, not adopted as an architectural requirement.

Use an anchor and active end to represent directional selections (proposed).
Exact cancellation destination and Normal-state explicit extension bindings
remain open.

Escape behaviour is agreed: in Insert, return to Normal without discarding the
selection; in Normal with pending input, cancel that input first; otherwise,
collapse a selection to its active end.

Inclusive caret (T93, agreed 20 December 2026): in Normal a selection includes
the grapheme under the caret and the grapheme it started from, so the caret of
a forwards selection sits on its final grapheme. Escape collapses to the
grapheme under the caret. Insert keeps the caret at the boundary where typing
inserts.

### Fine-grained buffer undo

Undo history belongs to the buffer, shared across views. Ordinary editing uses
one undo unit per operation: inserting a character is an operation. Do not
implicitly coalesce typing into words, pauses, paragraphs, or Insert sessions.
A semantic action may contain multiple low-level mutations; paste, selection
replacement, automatic paired edits, and indentation boundaries still need
explicit confirmation.

Undo can reverse the latest buffer change regardless of its originating view.
Exact cursor restoration policy remains open; agreeing on buffer ownership did
not separately settle restoration in every view.

### Explicit repeat recording

- In Normal state, `[` begins recording and `]` ends recording.
- In Insert state, brackets remain literal text. Leaving Insert before ending
  recording is acceptable.
- Recorded actions execute normally while the sequence is being built.
- During recording, undo remains single-operation, not sequence-sized.
- `.` replays the completed sequence.
- **One replay is one undo unit:** undo reverses the entire execution of the
  sequence, not one internal operation at a time. Redo preserves that
  grouping (delivered under T6).

This explicitly supersedes the earlier proposal to preserve individual undo
boundaries during replay. The same commands can execute as separate history
entries during recording and as a compound history entry during replay.

Proposed mechanism: record semantic command invocations rather than physical
keys or absolute document offsets, and execute playback inside an explicit
buffer history group. That group does not imply UI/input state is buffer-owned.

Do not record undo commands for playback. The agreed direction is for undo
while recording to remove the undone operation from the captured sequence, so
playback reproduces the corrected edit rather than an intermediate mistake plus
an undo. T6's initial correction and history-boundary policies are recorded in
§32 below.

If replay fails partway, keep the partial result as a single undoable group and
report why/where it stopped. Do not automatically roll back its completed edits.
This supersedes the proposed rollback policy.

T6 delivers the first current-buffer editing/navigation implementation, with one
recording per session. Its initial policies for transitions, selections,
corrections, scope and storage are recorded in §32. Named macros, cross-buffer
recording and implicit last-change capture remain outside this task.

## 13. First milestone — agreed direction

The first milestone should be **functionally equivalent to Notepad in editing**.
Establish familiar, reliable text editing before implementing the broader modal,
facet, structured-buffer, pane, and popup ambitions. Preserve the architectural
boundaries, but do not treat every long-term feature as a milestone-one promise.

The exact Notepad-equivalent checklist still needs agreement: ordinary typing,
caret movement, selection, replacement/deletion, clipboard operations, undo/redo,
file opening/saving, search, and related details are candidate scope, not yet an
approved feature list. Terminal clipboard support must be investigated.

No decision has been made to abandon modal interaction or selection-first
experiments; they should be introduced incrementally on a solid editing base.
### Startup interaction state — agreed

Always start in Normal, including empty/BOM-only, newly created and restored
buffers. This supersedes the former empty-buffer Insert rule (T17).
No-argument, fresh-file and explicit-continuation CLI policies are now specified
in “Multiple-file CLI” above; nonexistent paths stay unwritten until saved.

### MS1 entry and deferred features — agreed

For MS1, deal with command-line support for opening files rather than building
interactive file-navigation popups. Panes and global file pickers are not MS1
requirements; retain the long-term design without implementing them now.
CLI/startup policy is now specified above; save/save-as interaction is specified
below. This does not mean the editor itself is non-interactive.

Explicit repeat recording (`[` / `]`) and playback (`.`) can wait for a later
milestone. Their agreed semantics remain part of the long-term design.

## 14. MS1 interaction, commands, and errors — agreed

### Language convention

Use **British spelling everywhere** in project-authored code identifiers,
comments, documentation, UI text, and diagnostics wherever applicable. Preserve
external API names, protocol identifiers, and literal compatibility requirements.

### Saving and command prompt

- Ctrl+S consistently returns the editing view to Normal state, whether saving
  succeeds or fails. On failure, retain all edits and show the status-line error.
- On an unnamed buffer, Ctrl+S transitions the view to Normal and opens the `:`
  prompt prefilled with `w `, ready for a filename. Cancelling the prompt leaves
  the view in Normal. Do not introduce a separate save dialogue.
- `:` opens a command-line prompt.
- Support `:q`, `:w`, `:wq`, and `:q!` (the user's `q!` denotes the command entered
  at the `:` prompt).
- These commands provide the save/discard/cancel workflow rather than requiring
  a separate Save/Discard/Cancel dialogue.
- With continuation (see section 15), ordinary quitting preserves unsaved work
  for restoration rather than requiring a save/discard prompt. `:q!` remains an
  explicit way to remove every unsaved buffer, including recovered work.
- `:w` and Ctrl+S save the active document.
- `:wq` saves all modified documents, then quits only if every required save
  succeeds. Obtain filenames for unnamed documents; cancellation or any save
  failure leaves ME open. Successful writes before a failure remain saved:
  multi-file saving is not atomic. Each successful save updates that document's
  known disk content; later unsaved work is discarded by removing the buffer.
- `:w` and Ctrl+S perform no filesystem write for an unchanged existing buffer.
  Ctrl+S still returns the view to Normal; its save action alone is a no-op.
- Add `:ww` to force writing even when unchanged, without bypassing external
  conflict protection.
- `:w!` explicitly forces a write, including an unchanged buffer, and authorises
  overwriting an external-change conflict. A separate `:ww!` is unnecessary
  (recommended interpretation, awaiting confirmation).
- `:w <filename>` writes regardless of the current buffer's modified state.
  On success, that path becomes the document's backing file; future Ctrl+S uses
  it. Failed writes must not reassign the document's backing path.
- Saving as a different existing destination with :w/:ww asks
  `File <file> exists - save? (Y/N)`. Y authorises that overwrite and reassociates
  only after a successful write; N/Escape cancel without changing path or target.
  Relative, absolute and home-relative paths use the same resolved-path/inode
  checks. An alias of the current backing file follows ordinary save/conflict
  rules. :w! explicitly forces overwriting without a confirmation.
- Confirmation owns the resolved path, target bytes/metadata and source revision
  across input frames. Reject approval if the source revision or target identity,
  metadata or bytes changed; do not silently approve a replacement. Block other
  editing/navigation commands while waiting. Sanitize the displayed path only,
  preserving Linux filename bytes. :wq continues only after a successful approved
  save; cancellation leaves the editor open. Pending decisions are not persisted.
- A new buffer without an existing backing file still needs a first write even
  if empty.
- Safe writes: write a temporary file in the destination directory, then
  atomically replace the destination where supported, preserving permissions.
  Follow symbolic links and save their targets rather than replacing the links.
  Exact race handling, durability, hard-link behaviour, and metadata guarantees
  remain implementation details to investigate.
- Command cancellation, filename parsing, and remaining argument syntax still
  need specification.

### Errors

- Provide errors rather than silently failing.
- Command-line error output supports ANSI colour escape sequences (referred to
  as colour ASCII codes in discussion).
- Provide an error message in the editor status line.
- Clear/reset the status-line error when buffer content changes. Cursor movement
  is not itself a content change.
- Exact colour auto-detection, redirected-output behaviour, and whether status
  errors are view-, buffer-, or workspace-scoped remain open.
- Render interactive errors using `std.term` styling rather than writing raw
  escape sequences into framebuffer text (proposed implementation).

### Insert-state entry and selection

- In Insert state, typing replaces an existing selection.
- In Normal state, letters invoke commands rather than inserting text.
- `i` enters Insert and preserves an existing selection, allowing the next typed
  character to replace it.
- Also support `a`, `A`, `I`, `o`, and `O` as Insert-entry commands.
- Only `i` preserves selection for now, because it does not reposition the
  cursor. `a`, `A`, `I`, `o`, and `O` clear selection before repositioning.
- Proposed Vim-inspired meanings: `a` inserts after the caret; `A` at line end;
  `I` at first non-whitespace (confirmed, with behaviour overridable later);
  `o` opens a line below; `O` opens a line above.
  Exact remaining caret-boundary semantics and undo boundaries still need
  agreement.
- Use cursor keys for movement in either state, plus `h`/`j`/`k`/`l` in Normal.
  HJKL share arrow movement/count semantics and remain text in Insert/prompts.

### Indentation — agreed

The original MS1 no-automatic-indentation decision is superseded by T17 below.
Enter and `o`/`O` now preserve indentation, with initial Nerd and Markdown rules.
Keep mode-specific behaviour customisable through the future modes system.

### Tabs, configuration, and line joins — agreed

- By default, Tab inserts **exactly four spaces**, independent of the current
  column; it does not advance to the next tab stop. This is one user operation.
- Facets can hook into Tab handling to redefine its behaviour, including
  conversion to tabs. A concrete hook/composition API has not been designed.
- Backspace should remove the spaces created by one Tab as a unit when in
  leading whitespace or at the end of the line. In the middle of a line it
  removes one space. The leading/trailing examples discussed were confirmed.
  Provenance versus heuristic grouping and intervening-edit behaviour remain
  open.
- When only whitespace lies between the line start and the caret, and the caret
  is beyond the line's logical indent, Backspace deletes back to that indent in
  one step (agreed 13 December 2026, T69). The logical indent is the nearest
  earlier text line's leading whitespace (or, when that line closes brackets
  opened on earlier lines, the leading whitespace of the line that opened them,
  agreed 14 December 2026), one level deeper after a block opener
  (the same openers Enter indents after) and one level shallower before a
  closing bracket. At or within the logical indent, the one-Tab rule applies.
- Enter at the end of a line that closes brackets opened on earlier lines (for
  example the last line of a multi-line call) indents the new line from the
  statement's first line, not the argument alignment; while the brackets are
  still open, the new line keeps the alignment (agreed 14 December 2026, T69c).
- Explore a heuristic to infer spaces-per-Tab for existing files. Four remains
  the fallback default; the detector's rules, confidence, facet precedence, and
  how the inferred width affects Backspace are not yet specified. Detection must
  not modify the file.
- Preserve literal tabs already in a file. Their display width remains to be
  specified independently of the four-space insertion default.
- A configuration system is wanted later. Its format, scopes, and initial timing
  are not yet specified; avoid designing an entire system before it is needed.
- Backspace at the start of a line joins it to the previous line. Delete at the
  end joins it to the next line. Each join is one undoable operation.

### File fidelity and line endings — agreed

- **No file should ever change unless explicitly edited by the user.** Do not
  silently normalise, reformat, convert tabs, trim whitespace, or otherwise alter
  content on load or save. Explicit user actions may invoke facet behaviour;
  enabling a facet alone is not permission to rewrite a file.
- Preserve each existing LF/CRLF line ending, including mixed-ending files.
  Use a heuristic to guess the default ending for newly inserted lines; use LF
  for new files. The discussed approach of local line style with an inferred
  file default is acceptable in direction; exact precedence/ties remain open.
  Detection never authorises normalising existing endings.
- Preserve whether the document ends with a newline. Never automatically append
  one: a single-line file without a newline is valid and must remain possible.
- Opening/viewing a file must not modify it. A no-edit save should preserve its
  content exactly; ordinary saving of unchanged existing files performs no
  filesystem write. Explicit `:ww` and `:w <filename>` are exceptions.

## 15. Continuation — required for MS1

ME should support continuation, similar to Sublime Text:

- Users can quit with unsaved documents and retrieve them on the next startup.
- Store unsaved content privately in the user's configuration area, not in the
  document's original file. Include unnamed documents.
- Restore layout and associated editor state.
- Associate continuation state with the folder ME was started in. Starting in a
  different folder gets that folder's independent/default setup, not another
  folder's session. A previously visited folder can restore its own session.
- Ordinary quit should preserve work rather than force the user to save/discard.
- `:q!` removes every buffer with unsaved work entirely and quits, including
  recovered, unnamed, modified file-backed and missing-file buffers. It never
  deletes or reverts backing files. Saved unchanged buffers survive.
- This supersedes all earlier invocation/startup/last-save rollback policies:
  recovered unsaved content has no special protection.
- `:kill` kills the active buffer, refusing unsaved work; `:kill!` forces it.
  Remove all referencing views, preserve surviving order, and mount another
  surviving view or an empty default. Buffer kill is not text-undoable.
- Checkpoint during editing as well as on normal quit, providing crash recovery.
  A short debounced checkpoint is the proposed mechanism; interval and durability
  guarantees remain to be specified. Do not synchronously write each keystroke.
- Continuation is part of **MS1**, not a deferred feature.

This supersedes the earlier proposed conventional `:q` refusal on unsaved work.
Continuation does not write unsaved content into original files and does not
weaken the no-unexpected-file-changes rule.

### Storage direction

Use `~/.config/me` as the configuration/continuation area. The user suggested
hashing file locations to produce storage filenames. Hashes are storage keys,
not encryption; preserve original paths in metadata.

Proposed structure (not yet a committed on-disk format):

```text
~/.config/me/
  workspaces/
    <hash-of-startup-folder>/
      workspace.json
      buffers/
        <document-id>.snapshot
```

Workspace keys derive from startup-folder identity; named documents can derive
IDs from absolute file paths, while unnamed documents need generated IDs. Keep
snapshots workspace-local so different unsaved versions of one file in different
workspaces do not overwrite each other. Use private permissions, atomic writes,
and original-file content fingerprints to detect external changes (proposed).

### Recovery and startup policies — agreed

- If checkpointing fails, show a persistent/reasserted error indication until
  resolved. Ordinary `:q` refuses to exit if unsaved content cannot be safely
  stored; `:q!` is the explicit discard route. This refines the rule that ordinary
  status errors clear on content changes: an ongoing persistence failure must
  not disappear merely because editing continues.
- If a backing file changes externally and the recovered buffer has user edits,
  retain recovered content and flag a conflict. Do not overwrite the external
  version automatically. Explicit conflict-resolution/save commands remain to
  be designed.
- If the buffer has no user edits, reload changed backing-file content rather
  than presenting an unnecessary conflict. How this rebases or invalidates
  restored history/anchors still needs definition.
- `me file.n` restores the startup folder's workspace, then opens or focuses
  `file.n`. Never replace its recovered unsaved content with disk content merely
  because the file appears on the command line.
- `me -r file.n` resets the current folder's workspace instead of restoring it,
  then opens `file.n`. Reset includes discarding restored undo history. No reset
  confirmation. Bare `me -r` starts an empty default workspace. Whether reset
  should become durable only after successful file opening remains proposed.
- Undo history survives ordinary restarts. `-r` starts without restored history.
- Normal quit commits current continuation state. Discarded/killed buffers and
  their histories are omitted from subsequent snapshots.
- `:q!` preserves surviving layout, removing every unsaved buffer rather than
  resetting it to any earlier content. No recovered/new distinction applies.
- Explicit disk writes are never undone. No backing file is deleted by kill.
- `:kill` and `:kill!` affect only the active buffer, including every view that
  references it. A persisting session checkpoints the removal immediately;
  failure remains indicated and retried. Use an empty fallback if no view survives.

Still to specify:

- Exact persistence format, hashing scheme, and folder/path canonicalisation.
- Checkpoint debounce, maximum data-loss window, and durability guarantees.
- State included: buffers, views, layout, positions, folds, facets, undo history,
  interaction states, and any pending UI/input state.
- CLI reset safeguards and argument details.
- Missing/moved files, explicit conflict resolution, and history handling after
  external reload or deliberate discard.
- Multiple ME processes in the same folder are allowed. One instance owns
  continuation; a further instance starts with a default workspace instead of
  restoring it and does not save snapshots or overwrite continuation state.
  Show a warning at startup explaining that the workspace is already in use
  and this session will not save continuation snapshots. This is a
  non-persisting editor session, not read-only file access.
- Ownership detection/locking, stale-owner recovery, atomic writes, permissions,
  persistence failures, and corrupt state recovery still need specification.
- In a non-persisting session, `:q` refuses to quit while documents have unsaved
  changes. `:wq` saves all modified documents and quits only if every required
  save succeeds; `:q!` explicitly removes all unsaved buffers
  and quits. No continuation state belonging to another instance is changed.
- Still define `-r` when another instance owns continuation and whether ownership
  can transfer.
- Whether transient overlays should ever be restored (not assumed).

Retention of layout does not imply that split-pane UI must be implemented in
MS1; persist the layout actually supported by each milestone.

## 16. MS1 display, navigation, and search

### Agreed

- No soft wrapping by default; use horizontal scrolling.
- Horizontal scrolling moves the whole pane (T84, replacing the earlier
  current-line-only experiment). It follows the caret after any movement or
  edit, keeping up to 4 columns of context without passing the line end, and
  horizontal wheel notches scroll the pane under the pointer by 8 columns.
- Show line numbers in a gutter. Normal uses relative numbers with an absolute
  current line; Insert uses absolute numbers. Agreed revision, 8 December 2026:
  while the `:` command prompt is active, show absolute numbers in every pane.
  Closing the prompt restores the usual numbering; search prompts retain the
  usual Normal numbering.
- Distinguish the current line number using a brighter colour and a highlighted
  gutter background; other numbers remain muted. This applies in both states.
- No mouse support for MS1. The user has further keyboard-navigation plans;
  do not assume click/drag/wheel support is required yet. (Later: wheel
  scrolling, then left click to place the caret — T86, 15 December 2026.)
- `/` starts forward search; `?` starts backward search.
- `n` always navigates forward to the next match; `p` always navigates backward,
  independent of whether `/` or `?` initiated the search.
- Start with literal, case-sensitive matching; no regular expressions for MS1.
- Search wraps at document boundaries.
- Preview incrementally as the query changes and highlight all matches visible
  on screen, not just the current match.
- Enter commits the preview position and removes the transient selection.
- Escape restores the pre-search caret and scroll position, leaving no selection.
  Cursor movement does the same cancellation first, then executes ordinary
  movement from that restored position.
- Enter places the caret at the start of the current match and clears selection.
- Cancelling or confirming hides all match highlights but retains the current
  search term. Do not restore an older term merely because a search was cancelled.
  Later `n`/`p` navigation continues from the actual caret, not a stale preview
  position, and brings visible-match highlights back.
- `n`/`p` select the entire active match as an **editing selection**, enabling
  later selection commands such as `c`. Other visible matches use a distinct
  highlight colour and are not editing selections. This supersedes the proposed
  caret-only behaviour for `n`/`p`; Enter confirmation still clears selection.
- Confirming an empty search prompt reuses the remembered term. If none exists,
  show `No previous search`.
- Repeated `n`/`p` move to the next/previous occurrence rather than selecting
  the same active match again.
- Ordinary cursor movement after `n`/`p` clears the editing selection and passive
  highlights, without undoing the search jump. This is distinct from cancelling
  an in-progress search prompt, which restores pre-search position.
- `c` deletes the editing selection and enters Insert. The deletion is one undo
  operation; subsequently inserted characters remain individually undoable.
  Behaviour of `c` without a selection still needs definition.
- Selection direction/active end, highlight dismissal on Escape or edits after
  `n`/`p`, and status indication on wrap still need definition.

### Search origin prefixes — agreed

- `/text`: forward from the current position.
- `?text`: backward from the current position.
- `//text`: forward from the start of the document. The user explicitly retained
  this origin prefix alongside replacement; parse it before later separators.
- `??text`: backward from the end of the document.
- A backslash escape permits a literal leading delimiter in the query; exact
  escape parsing, including literal backslashes, still needs specification.
- The first delimiter opens the prompt. A second leading delimiter selects the
  alternate origin. Only a later unescaped `/`, after a non-empty search term,
  selects replacement; escape literal slashes in forward queries.
- Later `n`/`p` operate from the current caret, rather than restarting at the
  explicit search origin.

## 17. Selection-first Normal commands — agreed experimental vocabulary

These are Normal-state commands; their letters remain ordinary text in Insert.
Do not reserve `v` for a separate selection state. The later agreed HJKL
navigation assigns `l` to right movement and moves line selection to `q`.

| Key | Action |
| --- | --- |
| `y` | Yank/copy the selection, then clear it and report the character count (T95) |
| `x` | Cut the selection; leave the caret at the deletion point |
| `v` | Paste, respecting characterwise versus linewise content |
| `c` | Delete selection as one operation, then enter Insert |
| `q` | Select a line, including its line ending when present |
| `w` | Historical whole-word selection; superseded by T22 (§41) |

- Characterwise paste replaces an existing selection or inserts at the caret
  when none exists. One paste is one undo operation.
- Preserve whether yanked/cut content is **characterwise or linewise**, not just
  its text. `v` must interpret that distinction. Without a selection, linewise
  paste inserts below the current line. Exact behaviour with an existing
  selection still needs agreement.
- Historical `w` whole-word selection is superseded by T22 (§41). Word motions
  and Shift selection now begin at the active caret.
- `q` includes an existing line ending, enabling whole-line cut without leaving
  an extra empty line. On a final unterminated line, never invent a file newline
  just to select it; exact cut/paste boundary handling remains open.
- Historical repeated `w` selection is superseded by T22. Repeated `q` extends
  the selection by another line: `qqq` selects three
  lines. This does not imply a persistent unit cursor model.
- Counts now prefix word motions and Shift selection as settled in T22 (§41).
  `<num>q` still selects that many lines, including line endings where present.
- Word selection treats letters, digits, and underscores as a word, so
  `my_variable` is one word. Punctuation forms separate selectable runs;
  whitespace is skipped when extending to the next word, while remaining inside
  the contiguous selected range. Exact Unicode classification remains open.
- Backspace in Insert deletes backwards, or removes the active selection. In
  Normal it deletes only a selection; without one it leaves text, caret and
  history unchanged. Preserve the interaction state. Existing Tab-space grouping
  and line-join policies apply to Insert deletion.
- Explicit Ctrl+Backspace in Insert deletes the selection, or back to the previous
  Ctrl+Left word boundary (including intervening whitespace), as one undo operation.
  When that would cross the line start, it joins the lines instead, deleting only
  the previous line's trailing whitespace: it stops just after that line's last
  non-whitespace character (agreed 13 December 2026, T69a).
  In Normal it deletes only a selection. In prompts it edits the prompt.
- Both legacy `0x08` and `0x7f` are ordinary Backspace. This supersedes the earlier
  legacy-0x08 word-delete interpretation: a terminal sending the same byte for
  plain Backspace and Ctrl+Backspace cannot distinguish them. Use enhanced Ctrl
  reports for word deletion. Diagnostics continue to expose the ambiguity.
- Ctrl+D duplicates the whole line-selection block below itself, retaining the
  copied block as a line selection so duplication can repeat. Without a non-empty
  line selection, duplicate only the caret's current line, clear any character
  selection and move to the copy at the same display column. Either form is one
  undo operation and enters Normal under the Ctrl-command policy.
  Preserve source line endings; prepend a local/inferred ending when duplicating
  an unterminated final line or block.
- Ctrl+command shortcuts apply in both Normal and Insert where appropriate.
- **Save, undo, redo and line duplication leave Insert and execute in Normal**,
  including on failure or a no-op. This supersedes Ctrl+D's earlier state-preservation
  rule. Backspace/word deletion preserve state, superseding their earlier Normal
  transition. Ctrl+N creates a Normal buffer; Ctrl+G cancellation preserves the current state.
- Ctrl-modified navigation, such as word movement, preserves the interaction
  state. Classify this explicitly in binding/action metadata rather than
  treating every Ctrl key as an instruction to leave Insert.
- ME retains an **internal typed clipboard** with characterwise/linewise
  metadata. Windows uses native system integration (T36); Linux copy/cut exports
  through OSC 52 (T114). Linux `p` uses the internal clipboard; use terminal paste
  for external text. Clipboard contents are transient.
- Ctrl+Z is the sole undo binding and Ctrl+R the sole redo binding, available
  in both Normal and Insert. Do not add `u`, Ctrl+Y, or other aliases.
- Avoid redundant keybindings for the same command. This does not remove the
  explicitly agreed Ctrl+S / `:w` shortcut-and-command-prompt access paths.
- Navigation is independent of buffer undo/redo: viewed positions belong to
  views, while undo/redo records document edits. Navigation does not add buffer
  history entries. Any future navigation/jump history is a separate facility.
- On undo/redo, the invoking view restores the editing operation's before/after
  caret and clears its selection. Capture these hints only when an edit is made;
  navigation neither rewrites them nor creates history entries. Older/unannotated
  history falls back to the affected edit's start. Other views still track content
  changes through anchors. Persist optional hints in snapshot v2, importing v1
  without losing its document/history.
- Ctrl+Z and Ctrl+R always enter Normal under the agreed Ctrl-command policy,
  including when there is no edit to undo/redo.
- `d`, Ctrl+C/Ctrl+X/Ctrl+V, and no-selection errors were discussed as
  possibilities, not adopted bindings/policies. Do not add aliases speculatively.

## 18. Navigation baseline — agreed

| Keys | Action |
| --- | --- |
| Left/Right | Move one character |
| Up/Down | Move one line, retaining the preferred column |
| Ctrl+Left/Right or Ctrl+H/L | Move by word |
| Home | Move to first non-whitespace; when already there, move to column zero |
| End | Move to line end |
| Ctrl+Home/End | Move to document start/end |
| Page Up/Down | Move by one visible page |
| Ctrl+Page Up/Down | Move by paragraph |
| Ctrl+Up/Down or Ctrl+K/J | Scroll the view by one line |
| Shift + navigation | Extend selection for caret-moving navigation |

- Explicitly agreed Ctrl+H/J/K/L aliases mirror Ctrl+Left/Down/Up/Right:
  H/L move by word; J/K scroll without moving the caret. They preserve Normal
  or Insert, support Normal counts and use existing Shift selection semantics.
  Recognise enhanced physical key/modifier reports, suppress paired text events,
  ignore releases and honour repeats. Legacy `0x08` uses ordinary Backspace and
  legacy newline keeps Enter; explicit Ctrl reports distinguish word deletion.
  In picker popups the same aliases use existing arrow semantics: J/K select
  rows and H/L move the query caret. Paired text remains suppressed there too.
- Home uses smart-home behaviour: first non-whitespace, then column zero on
  another press when already at that position. This supersedes the earlier
  absolute-column-zero rule. `I` still enters Insert at first non-whitespace.
  Further presses and whitespace-only-line details remain to be specified.
- Ctrl navigation preserves interaction state, unlike Ctrl editing commands.
- Paragraph navigation is redefinable by facets; the Nerd facet may navigate
  language-level bindings instead. No Nerd-specific implementation is required
  for MS1.
- Default paragraphs are runs of non-blank lines separated by one or more blank
  lines. Whitespace-only lines count as blank. Facets may redefine these units.
- Ctrl+Up/Down scroll without changing the caret's document position, allowing
  it to go off-screen. A subsequent caret movement or text insertion scrolls the
  view as needed to reveal it.
- Typing numeric prefixes in Normal must **not** reveal an off-screen caret;
  leave the scrolled view intact while building a relative-movement count.
  Executing the eventual movement reveals its destination.
- Entering `:` command mode and typing a line-number destination likewise must
  not snap back to the old caret. Reveal the destination on executed navigation.
  A bare line number at the prompt, e.g. `:120` followed by Enter, goes to
  absolute line 120. A Normal numeric prefix followed by an arrow repeats its
  movement; `12` then Down moves down 12 document lines.
- Relative gutter numbers remain measured from the actual caret line, even
  while that caret is off-screen.
- Out-of-range movement clamps to document boundaries; e.g. `:9999` in a
  100-line document goes to line 100. Absolute line jumps place the caret at the
  destination's first non-whitespace character.
- Vertical arrow movement retains a preferred column separately from the
  currently reachable caret column. A short line clamps the caret to its end
  without reducing that preference; a later longer line restores the preferred
  column. This applies to counted vertical arrow movement as well.
- Left/Right, Home/End, explicit jumps, and editing establish a new preferred
  column at the resulting caret position.
- Measure preferred column in display cells, accounting for tabs and wide
  characters, not bytes. If the target falls inside a tab or wide character,
  choose the nearest valid text boundary. Tie-breaking remains unspecified.
- Escape cancels a pending count. A completed command consumes it. Unsupported
  count-command combinations report an error and clear the count, so it never
  leaks into another command. Zero/overflow parsing still needs specification.
- Page overlap, word-motion boundaries, Shift variants of scroll-only actions,
  and reveal behaviour for other non-moving actions remain to be specified.

## 19. Encoding, characters, and external changes

### Agreed

- MS1 editable text is UTF-8. Preserve an existing UTF-8 BOM.
- Refuse unsupported encodings or invalid UTF-8 with a clear error; never
  silently replace undecodable input. A prompted conversion-on-load feature
  may be considered later, but is not required now.
- Caret character movement and character deletion should operate on
  user-perceived characters (grapheme clusters), not individual UTF-8 bytes or
  combining code points. Investigate Nerd facilities and implementation support;
  this requirement must not be silently reduced to code-point editing.
- External changes to an unedited open document should become visible as soon
  as reasonably possible. Save-time/focus-only checking is insufficient as the
  primary detection strategy. Exact watching/polling mechanism is not yet agreed.
- Retain the existing policy: reload unedited buffers; preserve edited content
  and flag conflicts.
- A successful external reload is one undoable buffer operation, not a history
  reset. Undoing it restores the previous content and marks the buffer modified
  relative to disk. Preserve prior history. An unchanged reloaded buffer survives
  `:q!`; one modified afterwards is removed entirely.
- If a backing file is deleted externally, keep the buffer content visible and
  mark the file missing. Do not empty or close the buffer. An explicit save may
  recreate the file; saving must not incorrectly no-op merely because the user
  has not edited the retained content.
- A document whose backing file was deleted follows new/unsaved-document
  continuation rules: normal quit retains its in-memory content for recovery,
  even if the user made no text edits. Preserve its known path and missing-file
  status, and do not silently recreate the file on quit or restoration.
- Missing-file buffers count as unsaved work: `:q!` removes them entirely,
  including recovered content, without recreating or deleting a backing file.
- If the missing file reappears, use ordinary external-change handling: reload
  if there are no user edits; preserve content and flag a conflict otherwise.

### Proposed next discussion

Use directory watching where available and periodic metadata polling as a
fallback, with content verification as needed. Watch parent directories to detect
atomic replacement, not only writes to an old file handle. Avoid blocking the
input loop, avoid partial-write reloads, and do not rewrite the original file.
Debounce/stability checks, latency, missing files, and error policy remain open.

## 20. Status bars and workspace command/message area — agreed

- Normal uses a green cursor and status bar; Insert uses red to signal editing
  danger. Improve status readability using UTF-8 presentation, retaining clear
  textual mode labels and file/error/position information.
- Each pane has its own status bar, separate from a workspace-wide bottom area.
  Show interaction state, document identity/state, caret position, and pending
  input/counts as appropriate. Exact formatting remains open.
- Do not use the verbose `no continuation` text as a permanent status label;
  it consumes too much space. Keep the required startup warning; a compact
  persistent indicator remains to be chosen.
- Reserve the workspace's bottom line for commands and messages (`:`, search,
  errors, warnings, and other feedback). This refines the earlier status-line
  error requirement: message text belongs in the bottom area; pane status bars
  can retain compact document-state indicators.
- The bottom section grows to fit multi-line messages and shrinks again when
  those messages disappear. It is outside individual panes, not a popup.
- If a layout/available-height change forces a previously visible view caret
  off-screen or outside its view, recentre that view on the caret. Apply this to
  all affected visible views, not just the focused one.
- This resize-induced recentering is distinct from intentional Ctrl+Up/Down
  scrolling: preserve the established ability to scroll away from the caret
  without immediately snapping back. Define precise interaction if the caret
  was already deliberately off-screen before a resize.
- Cap the bottom message area at half the terminal height; allow scrolling for
  longer messages. Exact rounding and minimum usable dimensions remain open.
- If a caret was already intentionally off-screen before resizing, preserve the
  view position rather than recentering. Recentring is triggered only when the
  resize pushes a previously visible caret out of view.
- Automatic content-driven sizing is sufficient for MS1; manual resizing is
  deferred.
- Escape dismisses displayed messages without moving the caret or changing the
  selection. Message dismissal consumes that Escape rather than also applying
  ordinary selection-collapse behaviour.
- Ordinary editing can clear transient messages. Ongoing failures, such as a
  checkpoint failure, remain indicated until resolved; dismissing their message
  does not imply the condition is fixed.
- Message-scroll bindings, exact prompt focus/precedence rules, compact persistent
  failure indicators, and tiny-terminal sizing still need specification.

## 21. Replaceable buffer implementation — agreed direction

- Put buffer interactions behind a trait or traits, using Nerd `impl` blocks.
- Do not introduce compile-time implementation substitution or a generic backend
  selection framework. If storage changes later, refactor the implementation
  behind the contracts.
- Exact trait boundaries, signatures, and dispatch details remain to be designed
  against Nerd's actual facilities.
- Proposed access contracts should not require contiguous text or expose stable
  raw pointers into storage; these would unnecessarily constrain future changes.
- A gap buffer is a candidate, not an agreed storage choice.
- Buffer-owned undo history is agreed. Views own their carets, selection
  anchors, and other navigation positions; buffers report concrete edits so
  views adjust those positions themselves. Other consumers own and update their
  own tracked ranges. Shared adjustment logic is fine; a central buffer-owned
  anchor registry is not the chosen initial model. Navigation is not buffer
  undo history.

### Declarative, position-explicit editing — agreed

- Prefer declarative interfaces: callers describe the edit and its document
  position, not the storage manipulation needed to perform it.
- Insertions include the desired document position. The implementation translates
  that position to physical storage indices and repositions a gap if necessary.
- Do not expose gap movement, a storage cursor, or physical buffer indices as
  prerequisites for editing. Reads, caret movement, selection changes, and view
  scrolling do not reposition gaps.
- If a gap buffer is used, reposition the gap only when an actual mutation
  requires it, including insertion, deletion, or replacement. Do not move it in
  anticipation of editing, during navigation, or during reads. This clarifies
  and supersedes the earlier insertion-only wording.
- Deletion can move the gap to the start of the requested range, then expand
  the gap over the deleted content. Avoid movement when the range is already
  adjacent or another equivalent local adjustment suffices. Storage mechanics
  remain private to the implementation.
- Document positions use **logical UTF-8 byte offsets**, excluding the gap or
  other storage artefacts. They are not physical storage indices, character
  counts, or terminal columns.
- Resolve line/column and grapheme boundaries through buffer queries; views
  handle display-cell mapping. Character movement/deletion still operates on
  whole grapheme clusters, not individual bytes.
- Default cross-view position adjustment: insertion exactly at another view's
  caret leaves it before the inserted text (left affinity). The editing view
  explicitly advances its own caret as required by its command.
- Deletion containing another view's caret collapses it to the deleted range's
  start. Views perform this adjustment from edit notifications; the buffer does
  not own their positions.
- For an existing non-empty selection affected by edits from elsewhere:
  insertion at its range start stays outside (start advances past inserted text);
  insertion at its range end stays outside (end remains before inserted text);
  insertion strictly inside becomes part of the selected range. These rules use
  ordered range boundaries regardless of anchor/active-end direction.
- Deleting the whole selection collapses it to the deletion point. If another
  view replaces exactly the entire selected range with non-empty text, the
  selection follows the replacement text. Treat replacement as one semantic
  edit, not separate notifications whose insertion affinities would exclude it.
- The editing view may explicitly choose its own resulting selection. An empty
  selection uses the caret's left-affinity rule, not opposing endpoint affinities.
- Proposed edit notification: replaced range in the previous revision, inserted
  byte length, and previous/resulting revision IDs. Exact notification/trait
  signatures, valid-boundary enforcement, replacement-boundary semantics, and
  line-index maintenance still need design.

## 22. Implementation and toolchain policy — agreed

- MS1 targets **Linux only**. Use Nerd's standard-library APIs for terminal and
  operating-system interaction where available.
- ME/user code must not directly reference libc or introduce external-library
  dependencies. If low-level functionality is required, investigate Nerd's
  `syscall` facilities and standard-library patterns.
- Explicit temporary exception: existing `nrt.c` runtime dependencies and the
  current native toolchain linkage are allowed. Normal Nerd executable builds
  and tests may proceed. This does not authorise direct libc FFI in ME, new
  external libraries, or expanding the existing runtime dependency.
- The user considers libc involvement in compiled Nerd programs a Nerd bug.
  Removing the existing runtime dependency is deferred under this exception,
  not resolved or accepted as the intended long-term design.
- Respect Nerd idioms, particularly expressive `on`/`for` constructs and pattern
  matching. Read the language documentation and `docs/idiomatic-nerd.md` before
  designing concrete implementations. Do not mechanically translate another
  language's style.
- Run `nerd format` periodically during source editing and review its changes.
- **Compiler bugs are top priority.** Do not work around them in ME. Investigate
  and fix confirmed compiler bugs in a **dedicated Git worktree of `~/nerd`**,
  since another agent is working in the main checkout. Do not modify shared
  compiler sources/build/install state without coordination. Follow the
  worktree's current README workflow, tests, documentation, formatting, installation, commit, and
  push requirements. Read the current instructions rather than relying on this
  summary. Distinguish unsupported features from confirmed compiler bugs.
- Recommended missing standard-library functionality should first be implemented
  locally in ME and documented for later evaluation as a standard-library
  addition. Do not automatically upstream it or add an external dependency.
- Track such candidates in [standard-library-candidates.md](standard-library-candidates.md).

## 23. Historical scope agenda

This was the initial agenda. Later agreed sections above supersede settled
items; the current implementation is described separately below.

- Exact initial Vim-like subset and interaction-state transitions.
- Command representation, motions, transaction mechanics, undo cursor policy,
  repeat capture/playback details, redo, and any later named macros.
- Text storage: gap buffer, piece table, or another representation.
- Anchor semantics and shared-view update rules.
- Unicode guarantees, tabs, wrapping, line endings, and invalid file encodings.
- File safety, external changes, recovery, and save policy.
- Facet composition, conflict resolution, and service lifecycle.
- Popup policies, focus restoration, and cooperative completion input.
- File picker search/discovery behaviour and project/workspace boundaries.
- UI defaults: tabs, line numbers, sidebars, status line, mouse behaviour.
- Supported platforms and terminals.
- First usable milestone and measurable performance targets.

Earlier suggestions of a modeless editor or postponing pane architecture have
been superseded by the agreed modal, pane-aware design. A permanent text-storage
choice, full Vim compatibility, and a plugin ABI have not been adopted.

## 24. MS1 implementation choices, not new user agreements

These are provisional answers used to ship the authorised first version. They
are distinguished from the explicit user agreements above and can be refined
through hands-on feedback. See the [README](../README.md) for the working keymap
and command reference, and [MS1 progress](ms1-progress.md) for verified gates.

- **Scope and scaffold:** one mounted text view/pane, zero or more CLI filenames,
  no initial-position CLI syntax. Dot-segment resolution is left to Linux so
  symlink/`..` paths select the correct file; existing aliases reuse inode identity.
  A nonexistent path is a new named document,
  created only by explicit save. `just` recipes and compiler/module overrides
  provide the standard environment. No interactive file picker was added.
- **Retained documents:** `:buffers` and `:buffer N` give keyboard access to
  recovered or CLI-opened documents without requiring pane-management UI.
  They do not add movement aliases or change buffer/view ownership.
- **Storage:** the initial backend is a trait-backed gap buffer. Document read
  projections and line indexes are cached across reads and rebuilt on edits.
  Incremental projection/indexing remains future performance work.
- **Unicode:** pinned Unicode 16 UAX #29, East Asian width, emoji, category and
  whitespace data. Ambiguous characters are narrow. Words use Unicode letters,
  decimal digits and underscore; other punctuation/symbols form separate runs.
  Whitespace is Unicode White_Space. A leading UTF-8 BOM remains in byte storage
  and history but the first editable line starts after it; normal view commands
  therefore neither copy nor duplicate the preamble.
- **History/input:** each terminal Unicode character event is an insertion
  operation. Grapheme movement/deletion is separate from terminal event
  granularity. Compound IME/paste-boundary grouping awaits a suitable terminal
  event contract; internal paste and replace-all are single operations.
- **Selection/paste:** ordinary movement starts from the active end and clears
  selection. Copy without selection reports an error and retains the clipboard;
  `c` without selection only enters Insert. Existing-selection paste replaces
  precisely that range, regardless of clipboard type. A final line without an
  ending keeps that content; linewise paste adds only separators required by its
  explicit insertion below another line.
- **Counts/positions:** positive bounded Normal prefixes, with unsupported
  combinations rejected/consumed. Home/End/document edges reject counts.
  Absolute numeric jumps saturate at the document edge, even for huge numbers.
  Display-cell navigation chooses the boundary before a tab/wide character when
  a preferred column falls inside it. There is no wrapping in the text view.
- **Indentation:** Tab-width inference uses a small GCD of leading-space samples,
  only choosing 2–8 spaces with sufficient evidence; otherwise four. Backspace
  groups an exact Tab-sized space suffix at leading/trailing whitespace, without
  historical provenance tracking. Intelligent newline indentation is specified in T17.
- **Search/replace:** literal, case-sensitive search and match selections follow
  the agreed contract, as refined by the later second-slash decision: `/old/new`
  replaces all non-overlapping matches in the whole buffer; `/old/new/c` confirms
  using Y/N/A/Escape. Completed/partial approved replacements are one history
  operation, valid at every checkpoint. `:replace` and `g` are removed, but `//`
  forward and `??` backward origins remain; parse origin prefixes before field
  separators. Slash/backslash escapes are lexical, not newline conversion
  syntax; forward literal slash queries must escape them.
- **External changes:** 250 ms polling, two stable metadata samples before a
  content read/reload. This is normally 0.5–0.75 seconds, not a hard latency
  guarantee. Ownership/mode/ACLs/xattrs are preserved on save or the save fails.
  A final check/rename race with uncooperative writers cannot be eliminated by
  ordinary Linux rename; no filesystem transaction is claimed.
- **Continuation:** `~/.config/me/<FNV-64-folder-key>/`, full-folder validation,
  a non-blocking flock, checksummed versioned snapshot, byte/history replay
  validation, 400 ms debounce and attempted two-second continuous-edit maximum.
  Positions/selection/scroll/preferred columns survive; startup normalises every
  view to Normal, regardless of content. Prompts/messages,
  clipboard/search, counts and incomplete commands do not survive.
- **Failure/discard:** plain CLI filenames and `-r` now erase the old snapshot
  before opens, including failures (superseding the original retention policy).
  A corrupt snapshot disables fallback-session persistence rather than
  overwriting evidence. `:wq` asks unnamed documents in document order, retains
  successful earlier saves, and focuses a later failed document. Killed/discarded
  documents and all referencing views are removed; surviving layout is retained with an empty fallback
  when necessary. A second instance, including `-r`, never touches snapshots.
- **Display:** absolute Insert/colon-command gutter, relative Normal gutter with an
  absolute current line, gold on a highlighted background; other numbers muted; horizontal scrolling moves the
  whole pane and follows the caret (T84; it was current-line-only before). Wrapped messages grow to half the terminal, with Alt+Page Up/Down
  scrolling. `!C`, `~`, `!conflict`, `?missing` are compact persistent markers.
  Tiny terminals prioritise the message/prompt area. Resize preserves deliberate
  scroll-away and recentres only a previously visible caret forced out.
- **Mode presentation:** bright green/red caret and mode badge, with a dark
  green/red status background. Dark caret text contrasts with both colours.
  Default Unicode badges are `◆ NORMAL` / `✎ INSERT`, `●` marks modifications,
  and `│` separates details. Below 32 columns, compact `N`/`I` badges leave room
  for warnings. These glyph/palette details remain implementation choices, not
  a requirement for a special font.
- **Terminal bridge:** ordinary cells use `std.term`'s retained framebuffer; a
  bounded local overlay bridges single-codepoint cells to complex graphemes.
  Linux signal descriptors request safe termination without libc handlers.
  Legacy Escape timeout resolution and bracketed-paste events remain investigated
  library gaps, documented in the README rather than silently patched upstream.

This does not settle later facets, split trees, popup composition, repeat
recording, system clipboard, configuration, or language-service APIs.

## 25. Agreed follow-on task queue

- Add `:e <path>` with filename Tab completion, preserving existing buffers and
  reusing already-open files. The user accepted Tab-driven common-prefix/unique
  completion and a selectable ambiguous-match list in the existing message area:
  Up/Down or Tab selects, Enter accepts, Escape dismisses while retaining the
  path. Enter from the ordinary prompt executes the command. Directory matches
  append `/`. The user additionally requested command-name completion, a command
  input anchored at the terminal bottom with matches above, and persistent live
  filtering when typing/deleting in an open list, including one/zero matches.
  A standalone automatically opened folder popup is not part of this implementation.
- The user also agreed the proposed MS2 sequence: shared popup/picker
  infrastructure first exercised by a buffer switcher; then a non-blocking,
  filterable, cancellable file picker; split panes with independent shared-buffer
  views; and explicit repeat recording/playback using section 12's agreed rules.
- Feature scope is agreed, not every binding, matching rule, popup interaction or
  implementation mechanism. Keep unresolved choices explicit before building.
- Track accepted tasks and actual status in `docs/tasks.md` and the single
  agreed-task panel. Do not restore the removed progress/design/feature panels.


## Project folder — T80

Agreed with Matt on 15 December 2026:

- The folder ME is started in is the startup folder.
- Look for a project marker in the startup folder; for now the only marker is
  `.git`. If it is absent, repeat in each parent folder. The first folder with a
  marker is the project folder; if none has one, the startup folder is.
- Space Space (and `:files`) discover files from the project folder.
- The status line shows a file's path relative to the project folder.

Implementation choices: a `.git` file (Git worktrees and submodules) counts as
well as a `.git` folder. Detection runs once at startup. Continuation snapshots
(keyed by startup folder), `:e` completion, relative command paths and the
buffer picker's labels keep using the startup folder.

**Terminal folder — T101.** New backtick shells use the project folder. Showing
an existing terminal preserves the shell's current directory.

**`@/` project paths — T82.** Agreed with Matt on 15 December 2026: a command-line
path starting with `@/` is relative to the project folder, for opening, saving and
Tab completion. `@/` was chosen over `//`, which already means a network share on
Windows and the filesystem root on Linux; bundlers such as Vite use `@/` for the
project root. Implementation choices: like `~/`, only a leading `@/` (or `@\`)
expands, the prompt keeps the typed prefix, a bare `@` stays literal, and
completion offers a startup-folder directory literally named `@` as `./@/`.

## 26. File picker (T4)

T4 implements the agreed non-blocking discovery/filter/open/cancel direction,
using the project folder (§"Project folder — T80") and the buffer picker's case-insensitive subsequence
matching. The input and discovery policies below are agreed; pane destinations
are implemented separately in §28. An overlay stack remains future work.

- Normal Space Space and `:files` open the existing generic popup; comma retains
  the buffer list. Space starts a leader sequence with a known-key menu after
  one second, as a bottom overlay (see §27); a second Space works immediately. Escape cancels; unknown keys
  cancel without running an editing command. Insert/prompts retain literal spaces;
  releases and Space repeats do not advance the sequence.
- Search includes relative directory components. Results retain traversal/source
  order; there is no fuzzy score sorting, index, external Git process or library.
- Include hidden files, as explicitly requested. Ignored files were included
  until T78 (Matt, 15 December 2026): discovery now skips `.git` and paths
  excluded by the root and nested `.gitignore` files and `.git/info/exclude`,
  parsed by ME itself (not the global excludes file). Ctrl+G in the picker
  toggles ignored files for the rest of the session; `.git` is never listed. Follow both file
  and directory symlinks, including targets outside the project folder. Compare
  device/inode identities of opened directories against the current ancestry
  to stop cycles; distinct non-cyclic aliases are retained. Broken links and
  non-regular objects are omitted.
- Enter revalidates existence/type, then uses normal workspace opening/reuse.
  Success closes the popup and enters Normal. Failure keeps it open with an
  error; merely browsing never reads file contents or changes views/history.
- Escape cancels promptly and preserves the originating interaction state.
  Ctrl+W has no action here. Query editing clears stale matches before another
  Enter can choose them. Reopening starts fresh; empty results remain open.

`src/file_picker.n` owns a Linux child process per scan. The child performs
filesystem traversal and streams NUL-delimited byte paths; the UI owns all
candidate/query/view state. Cancellation closes the pipe and kills the helper,
reaping without a blocking join. A parent-death signal prevents an abandoned
helper after editor termination. Each scan gets a new pipe/storage, so cancelled
results cannot enter a later popup. At most sixteen still-stopping children are
retained; another scan is refused explicitly until they can be reaped.

The parent receives at most 8 KiB and publishes at most 256 paths per simulation
step. Generic `FuzzyPicker` incremental filtering scans at most 512 candidates and stops after 64 KiB
of folded candidate labels per step and restarts on query edits. Buffer filtering remains synchronous and keeps
its existing MRU selection rules. File lists use the full popup width without
filesystem content preview. Existing buffer previews remain unchanged.

Bounds: 32,768 candidates, 64 MiB of path bytes, one million visited entries,
128 directory levels and 4,096-byte paths.
Errors and exceeded limits visibly mark results incomplete instead of implying a
complete scan. Enumeration order is not a stable sorting contract. Revalidation
uses normal Linux pathname operations, not a filesystem transaction against
concurrent writers.


## 27. Space menu presentation and nested-sequence foundation

The agreed presentation is a bottom overlay which slides upwards after the
one-second leader delay. Terminal row animation uses a 180 ms ease-out
and advances from elapsed monotonic time, without blocking input. The full-width
surface has a separating border, coloured key labels, action names and an Escape
hint. It clips on small terminals and does not resize text views, replace the
message area or change caret/selection/scroll state. Composite graphemes beneath
the surface are masked alongside native cells; dismissal restores the editor.

`src/leader_menu.n` declares entries by the sequence after the initial Space,
label and operation. Sequence keys are printable ASCII; labels may be Unicode.
Both dispatch and visible immediate-child hints use those entries. Group entries
select a prefix; the heading includes the group's label and Backspace returns to
its parent. A group entered before the initial delay reveals its menu immediately;
an already-visible menu updates in place. Fast complete sequences do not wait for
animation. Enhanced key labels without paired text, paired character events,
releases and repeats are handled without duplicate dispatch. Other non-menu keys
cancel and are consumed, so Enter cannot insert a newline beneath the overlay.

The Windows submenu and directional actions are now supplied by §28. Matt explicitly clarified that
Historical decision (superseded by T58): Space b d was an example, not a binding or
an agreed buffer-deletion task. Future groups/actions require agreement before
adding entries. This menu does not implement a general overlay stack or pane UI.


## 28. Pane controls and behaviour (T5)

Normal Space w opens the Windows submenu. The agreed commands are:

| Sequence | Action |
| --- | --- |
| Space w h | Split horizontally: panes side by side |
| Space w v | Split vertically: panes above and below |
| Space w s | Automatically split along the current pane's longest axis |
| Space w c | Close the current pane, keeping its buffer open |
| Space w w | Open the file picker, then automatically split for the chosen file |
| Space h/j/k/l or Space Left/Down/Up/Right | Focus the neighbouring pane in that direction |

Automatic splitting accounts for terminal cells being taller than they are wide.
The h/v/s commands show the current buffer in both panes and focus the new pane.
The panes have independent caret, selection and scrolling state while sharing the
buffer's edits and undo history. Directional focus stays put when no neighbour
exists; it does not wrap. Closing the last pane leaves it open rather than quitting.
Closing a pane never kills its buffer or implicitly saves/discards its contents.

Space w w opens the picker before changing the layout. Capture its originating
pane as the split destination. After a successful selection/open, create the
automatically oriented pane for that file and focus it. Escape leaves the layout
intact, as does an unsuccessful file open. The existing Space Space file opener
keeps its current behaviour.

Implementation choices (initial policy, not a general configuration interface):

- A binary split tree divides space equally, clamped to child minimum sizes, with
  one-cell dividers. New panes are below/right and receive focus. Closing collapses
  the parent into its surviving sibling and focuses that subtree's first leaf.
- Each pane requires 12 columns and 4 rows, including its own status row. There
  are at most 16 live panes. Explicit splits refuse insufficient space. Automatic
  orientation compares width with twice the height, then tries the other axis if
  needed. Hidden view slots and tree slots are reused.
- Neighbours must overlap on the perpendicular axis. Prefer the nearest facing
  edge, then the nearest physical centre (vertical cell distances count twice),
  then stable tree-slot order. Focus never wraps.
- On an undersized terminal, retain the tree and its minimum virtual geometry,
  show the focused pane across the available editor area, and refuse new splits.
  Resizing back restores all panes; directional focus still uses retained geometry.
- The renderer clips each view within its rectangle, offsets composite Unicode
  glyphs, draws only the active caret, and dims inactive status backgrounds.
  The focused pane uses a slightly brighter background for text, blank cells and
  composite glyphs; inactive panes retain the darker workspace colour.
  Status paths inside the project folder (§"Project folder — T80") are relative to it.
  Bottom messages, completion, file/buffer popups and leader menus remain global.
- Buffer replacement mounts only in the focused pane; an already-visible view is
  copied rather than mounted twice. Killing a buffer rebinds affected panes to
  independent surviving views and preserves the split tree.
- Continuation v4 stores the tree in bounded preorder with unique leaf view IDs;
  the active view identifies focus. Versions 1–3 import as a single pane. Decoding
  rejects duplicate/out-of-range view IDs, invalid kinds and excessive depth/nodes.

T58 now assigns Space b d to buffer diagnostics; it does not close a pane.


## 29. Pane feedback and clean terminal exit (T5a)

Matt corrected the directional naming after using T5: Space w h arranges panes
side by side; Space w v stacks them above and below. Automatic splitting retains
its physical-axis policy and existing continuation layouts retain their geometry.
Internal split requests name rows/columns to avoid confusing pane arrangement
with the divider's direction. Menu labels describe the resulting arrangement.

The focused pane is slightly brighter (`#1d2532`) than inactive panes (`#171d27`),
including blank space, ordinary text and deferred composite graphemes. Focus
changes recolour the complete pane; selections, matches and caret accents remain
visible. Global message/popup surfaces keep their own palette.

Terminal shutdown must stop keyboard/mouse reporting before giving the terminal
back to the shell. Nerd's Linux std.term cleanup drains queued and in-flight
reports with a 25 ms quiet period and a 100 ms drain bound, then atomically flushes
unread input when restoring terminal mode. ME uses this library behaviour rather
than a local escape/input workaround. PTY checks retain the slave after normal,
forced and signal exits and verify that fresh shell input has no report prefix.


## 30. Ctrl+W pane closing (T5b)

Route ordinary Ctrl+W through the same pane-close operation as Space w c, rather
than deleting a document and rebinding its views. Preserve the closed pane's
buffer, including unsaved work, and leave other panes' buffers, selections and
scrolling intact. Keep the final pane open. Both legacy control bytes and enhanced
key reports work; paired text and releases cannot close a second pane.
The buffer popup retains its selected-buffer deletion and dirty-buffer refusal;
`:kill[!]` remains explicit buffer deletion. T97 changes the final pane only:
Ctrl+W there closes the buffer.


## 31. New unnamed buffer shortcut (T5c)

Ctrl+N creates and focuses a fresh unnamed buffer in the current pane, starting
in Normal. It works from Normal and Insert, retains existing buffers and unsaved
work, and preserves other panes. Cancel an active command/search prompt before
creation. Popups, leader menus and confirmation retain their existing input scope.
Legacy byte 0x0e and enhanced Ctrl+N reports have the same action; ignore releases
and suppress associated text so a single press creates one buffer. Counts are
unsupported and consumed with an error. Each new buffer has its own empty
history; normal continuation includes it.


## 32. Explicit repeat implementation (T6)

Normal [ starts a draft, ] finishes and . replays the completed sequence. Brackets
and dots remain literal Insert text. A REC marker appears in the active pane.
The agreed first scope is editing/navigation in the current buffer with one
completed sequence held for the running editor session, reusable in any buffer.
The draft is bound to its original view/document; external text changes cancel
it. A completed sequence is transient, while its grouped undo history persists
through the normal continuation codec.

Initial delivery policies:

- Capture semantic Command invocations, including modes, movement counts,
  selection extension, indentation, Unicode text, deletion, duplication and
  clipboard operations. Own typed text separately from scratch/input storage.
  Copy/cut/paste use the current internal clipboard; searches, prompts, saves,
  file/buffer/pane operations and Space commands are refused during recording.
- Begin playback from the current caret/selection. Execute the original relative
  commands using the destination document's editing policies and retain the
  resulting state/selection. Do not copy absolute source offsets or source text.
  Escape capture represents actual mode/selection changes, excluding message or
  pending-count dismissal. Playback Escape is independent of transient messages.
- Undo during recording disables the corresponding captured edit and subsequent
  navigation, matching history's restored edit caret. Redo reinstates that edit
  and its preceding positioning. Keep the correction's Normal transition, rather
  than capturing an executable undo/redo command. A fresh edit discards the undone
  recipe branch. Refuse undo before the draft's history boundary and redo outside
  its captured edits. Ordinary recording still uses individual history records.
- Nested recording/replay and counts are refused. Starting a draft preserves the
  previous completed sequence; an empty finished draft clears it (`[]`). Ctrl+G
  cancels a draft in either interaction state, preserving edits, state and the
  previous completed sequence. Quitting cancels the draft too, including signal
  handling and :q/:q!/:wq. Failed quit/save attempts still cancel the draft;
  ordinary save/discard policies are unchanged. The command prompt is available
  for these quit commands; recording other : commands is an agreed follow-up.
  There is no implicit last-change capture. Up to 4,096 actions (one reserved for final
  Escape) and 1 MiB of owned typed text bound memory and replay duration.
- Playback executes synchronously in the editor callback with per-edit reports
  adjusting other shared views. Afterwards, collapse the newly appended history
  records into one replacement record spanning the minimal changed byte interval,
  widened to UTF-8 scalar boundaries. Retain invoking caret hints. No storage
  mutation occurs during history grouping, and a navigation-only playback retains
  the redo branch. Existing snapshot versions need no new format.
- Always finish history grouping, including on failure. Return a one-based failing
  step and its reason; completed edits stay as one undo/redo unit. Do not roll back
  completed text or replay clipboard side effects. BOMs and line endings remain
  governed by existing buffer/view rules.

Source: src/repeat.n owns recipes and correction metadata; src/editor.n handles
capture, execution and scope; src/document.n groups history; src/keyboard.n and
src/terminal.n provide bindings and the recording indicator.


## 33. Normal d deletion (T7)

Normal d invokes the existing Delete command: remove the active selection, or
one forward grapheme when there is no selection. Stay in Normal and retain the
internal clipboard. At end of buffer it is harmless; at a line ending it follows
Delete's existing line-joining policy. It is one ordinary undo unit, with existing
shared-view adjustment, recording and grouped playback support. Insert, prompts
and picker queries retain literal d; Ctrl+D retains duplication. Counts use the
existing non-counted command policy. No operator-pending d or dw/dd grammar is
introduced by this alias. The unselected single-d behaviour is superseded by
Matt's later pending-d clarification in §34; immediate selection deletion remains.


## 34. Pending d and counted line deletion (T8)

Matt clarified: d deletes an existing selection immediately. With no selection,
the first d is a pending command; dd deletes the current line and a positive
prefix such as 3dd deletes that many lines, clamped at the end of the buffer.
Show d/3d in the status line while waiting. Escape cancels without edits; invalid
continuations cancel with a message and do not run that key's command. Key
releases do not complete or cancel the prefix. Insert/prompts/picker queries
retain literal d. This supersedes §33's unselected single-d grapheme deletion;
the Delete key retains ordinary forward deletion.

Initial policies: counted dd operates from the caret's line, retains the clipboard
and Normal, and is one edit/undo unit with normal shared-view adjustment. Capture
one semantic DeleteLines(count) operation for recording and replay. Delete complete
line endings; an unterminated final line/trailing empty line also removes its
preceding separator so it disappears as a logical line. Preserve the UTF-8 BOM.
A bare d with an existing selection deletes it immediately; an explicit numeric
prefix starts counted dd even with a selection, using the active caret's line.


## 35. File-type modes M1 (T9) — in progress

Add customisable file-type modes. A mode determines the LSP service, formatter,
syntax highlighting, indentation and related file-type behaviour. These are
file-type systems; Normal/Insert remain interaction states. The earlier choice
to use only the term facet is superseded for this system, while the relationship
with view facets remains a design question.

The first milestone in this programme is **Modes M1: foundation and Markdown**.
Matt has selected this milestone after T15. It does not rename the completed
historical MS1 editor foundation or the delivered MS2 work.

Agreed scope:

- Foundations for recognising a file type, choosing its mode and customising the
  mode's behaviour and provider choices.
- Mode-owned selection/configuration of LSP, formatting, syntax highlighting,
  indentation and related file-type services.
- Markdown as the first supported file-type mode and consumer of that foundation.
- Extra status information, including LF/CRLF line endings and recognised file
  type, while retaining the editor's existing status information.

Matt subsequently requested implementation of Markdown support. The built-in
delivery below uses the stated defaults; customisation/storage interfaces,
recognition overrides and provider lifecycle/concrete providers remain open.
Later modes milestones are not yet scoped.
Originally recorded as future work alongside T8, T9 is now the active milestone.
T49 delivers the agreed macro-persistence and command-playback follow-ups below.

### Built-in Markdown delivery

- `src/modes.n` defines file-type recognition, labels and indentation defaults,
  independently of Normal/Insert. The final filename extension selects Markdown
  for `.md`/`.markdown`, case-insensitively; unnamed/unknown files use Plain Text.
  Recognition derives from the buffer path, so open, restore and successful
  save-as take effect immediately. Failed/cancelled saves retain the prior mode.
- Each document entry owns one revision-keyed Markdown syntax cache, reused by
  all panes. Line-ending counts are derived during the existing document index
  refresh. Neither analysis mutates text/history or moves the storage gap.
  The initial whole-file lexer has been replaced by the optional incremental
  line metadata described below. Document projection/index rebuilding still
  limits large-file scalability.
- Highlight visible source headings (ATX/setext), quote/list markers, thematic
  rules, fenced/indented/inline code, emphasis/strong emphasis and links/images.
  Fences retain state across lines and recognise delimiter size and quote depth.
  Unterminated/malformed syntax remains readable. Inline lookahead has a work
  budget to bound adversarial delimiter scans. Styles are built-in colours;
  search/selection/caret layers retain their existing priority.
- This is a lightweight source lexer, not a CommonMark parser. Nested container
  indentation, nested emphasis/link labels and embedded-language syntax are
  simplified. There is no concealment, preview, folding or list continuation.
- Markdown's fallback indentation is two spaces, Plain Text's is four; existing
  indentation detection (at least two useful samples) still takes precedence.
  Enter retains the current no-autoindent and local/majority ending behaviour.
- At pane width >=72, reserve status space for the file type and actual ending
  label: LF, CRLF, MIXED or NONE. NONE means no LF/CRLF separators; lone CR bytes
  keep existing non-separator semantics. Counts/labels never convert contents.
  Narrow panes keep the existing status priorities and hide this added detail.
- Configuration files/schema, manual overrides, provider commands and external
  LSP/formatting remain open T9 work. No external provider is installed or run.

The following broader configuration/provider proposals remain undecided; items
already delivered above describe current built-in behaviour.

### Proposed implementation boundaries — awaiting agreement

- A buffer owns its resolved file-type mode and content-derived analysis. Split
  views share that work. A view owns presentation and interaction state; a mode
  does not replace Normal/Insert or turn a popup into a facet. Workspace services
  own the registry/configuration and any shared provider processes. This follows
  the existing shared-analysis principle; the concrete interfaces remain proposed.
- Propose recognition precedence: explicit buffer override, project rules, user
  rules, built-in filename rules, then Plain Text. Start built-ins with Markdown
  extensions (.md and .markdown, case-insensitive); content sniffing and shebangs
  can be added through the same interface later. Exact override commands and
  configuration schema need agreement before implementation.
- Recompute automatic recognition after opening, restoration and successful
  save-as. A manual override should remain explicit rather than being replaced
  silently by a filename change. Failed/cancelled saves must not change the mode.
- Keep document text/history and file-type services independent. Mode detection,
  highlighting and status rendering must not edit the file. Cache syntax and
  line-ending analysis by buffer revision; do not rescan a whole file per pane
  on every terminal paint. Keep per-pane selection/search/caret layers legible.
- Propose a configuration data model for recognition rules, indentation policy,
  syntax styles, LSP command/arguments and formatter command/arguments. The open
  question is whether M1 executes external providers or initially stores their
  selection/configuration. A Markdown provider remains unchosen; Nerd mode/LSP
  is now agreed next, with its concrete integration still to design. Provider
  execution would need cancellation, document/version tracking, bounded messages
  and non-blocking IO; the existing blocking std.process runner is insufficient
  for the terminal event loop. Do not introduce direct libc or external libraries.
- If JSON is selected, implement a bounded local reader using Nerd facilities;
  no JSON module was found in the current standard-library inventory. Record any
  implemented library candidate locally rather than extending Nerd automatically.
  Proposed paths are ~/.config/me/config.json and optional .me.json in the startup
  folder, loaded at startup. Project/global precedence and error behaviour need
  agreement; malformed configuration must produce a useful diagnostic.

### Broader Markdown/configuration checklist — remaining proposals

- Recognise Markdown and show the recognised type in each pane's status bar.
- Source highlighting: headings, list/quote markers, fenced and inline code,
  emphasis and links. Preserve source text and navigation; rendering/concealment,
  previews, folding and embedded-language services are separate future choices.
- Mode-specific indentation policy and configurable width, retaining plain-text
  defaults. Whether Enter continues a list or copies indentation needs an explicit
  choice; T17 supplies initial built-in intelligent indentation.
- Propose status labels LF, CRLF, MIXED and NONE from actual buffer contents, and
  Plain Text for unrecognised files. Mixed line endings remain byte-for-byte
  preserved; labels do not silently select a conversion or alter Enter's existing
  local/majority line-ending policy. Narrow panes retain error/modified indicators.
- Verify new/opened/restored/renamed buffers, split views, malformed configuration,
  overrides, unknown file types, LF/CRLF/mixed/empty files, Unicode, edits/undo,
  horizontal scrolling and tiny terminal sizes. Provider execution, if selected,
  needs deterministic fake-process tests for failure, cancellation and stale data.

### Proposed delivery sequence — awaiting agreement

1. Mode definitions, recognition/configuration and line-ending/type status.
2. Shared Markdown syntax analysis and presentation.
3. Markdown indentation behaviour and configuration.
4. Provider configuration or working formatter/LSP integration, as agreed.

These steps organise T9; they are not additional accepted tasks or a reduction of
its agreed scope. Resolve the remaining configuration/provider choices before implementing them.


### Optional line metadata and incremental analysis — agreed follow-up

Matt explicitly requires line metadata to be optional and selected incremental
highlighting as the next implementation step. Afterwards, add LSP support with
the Nerd mode (T16). A line cache complements future syntax trees/range-based
analysis; it must not force every kind of analysis into lines.

- A document entry optionally owns typed Markdown line metadata. Attach it only
  when Markdown presentation requests analysis. Plain Text has no line-analysis
  rows or edit observer. Detach/free metadata when leaving Markdown; successful
  save-as to Plain Text also detaches it immediately. Derived state is not saved
  in snapshots and is reconstructed on demand after restoration.
- `src/line_metadata.n` observes position-explicit TextChange notifications and
  accumulates unchanged prefix/suffix line counts across edits, undo/redo and
  grouped editing. Revisions must be contiguous; missing notifications or whole
  replacement/restoration invalidate conservatively. It retains no text and
  allocates no heap storage. Ordinary documents leave observation absent.
- `src/markdown.n` stores line-relative syntax spans, entering/leaving typed
  lexer state and a setext dependency flag. State retains fence delimiter/size,
  quote depth and paragraph eligibility. `src/syntax.n` defines shared output
  categories/ranges independently of the Markdown analyser.
- Restart from the line preceding the earliest edit, preserving backward setext
  dependencies. Reanalyse through the dirty region, then stop when an unchanged
  suffix line has matching entering state. Unmatched fences can require analysis
  to EOF. Line splits/joins remap retained suffix rows without rewriting spans.
  Ordinary edits retain the line table allocation; changes in line count rebuild
  the row table while transferring unaffected rows and their span allocations.
- Analysis is shared across panes. Views still own wrapping, coordinates,
  selection, caret and width-dependent presentation. Cache reads/repaints never
  mutate document text/history or reposition the gap.
- This delivers incremental lexing, not an incremental syntax tree or full
  CommonMark parsing. The existing document projection/line index still rebuilds
  after mutation; row-table movement on line-count changes is also linear.

### T16 — Nerd mode and LSP support — first delivery

Matt requested starting Nerd support after incremental highlighting. The initial
implementation scope is source highlighting and live diagnostics; completion,
hover, navigation and provider configuration remain later
work. These are concrete first-delivery defaults, not a settled general-purpose
mode configuration schema:

- Recognise exact `.n` extensions as Nerd, including successful save-as and
  restoration. Use a four-space indentation fallback, with existing detection
  taking precedence. Source bytes and normal editing behaviour remain unchanged.
- Attach an optional typed Nerd line cache, sharing the existing edit observer
  and prefix/suffix convergence contract. Retain lexical context for comments,
  strings, triple strings, packed integers and nested interpolation. Classify
  keywords, built-in types, literals, numbers and operators. This is stateful
  lexing, not regular-expression matching or semantic/tree-based highlighting.
  Nesting checkpoints are bounded to 15 nested contexts; excessive nesting uses
  conservative string colouring. Plain Text keeps no highlighting metadata.
- Start one installed `nerd lsp` from PATH when named Nerd buffers are open.
  Use the startup folder as root URI. Synchronisation reads document revisions
  directly, independently of optional syntax metadata. Send didOpen/didClose
  and debounced full-content didChange messages with monotonically increasing
  per-document versions. An edit invalidates displayed diagnostics immediately.
- Keep transport non-blocking in the terminal loop, with 250 ms synchronisation,
  bounded queues/headers/JSON/messages and UTF-16 positions. Percent-encode file
  URIs without losing filename bytes. Sanitise diagnostic text for presentation.
  T108 bounds: 32 synchronised documents per provider, 16 MiB per encoded
  outgoing/incoming JSON message, 32 MiB of queued output and 4 KiB headers.
  JSON parsing permits 262,144 nodes, nesting depth 32 and 256 members per
  object. Source size alone is not the message size: escaping and the protocol
  envelope count towards the limit. Preflight full-content didOpen/didChange
  size before allocating the encoded snapshot; append escaped source directly
  to the queue. Defer further snapshots under backpressure, advancing versions
  only after queueing. Batch snapshots at 8 MiB (one larger permitted message
  may cross that threshold). Reads, writes and stderr draining each have a
  64 KiB poll budget; process at most four JSON messages per poll. Advance an
  output cursor rather than repeatedly shifting a large queued snapshot.
  Incoming storage is bounded to one maximum message plus header/read slack;
  drain oversized bodies incrementally without retaining them.
- A document exceeding its encoded size bound is excluded locally, with its
  path, actual size and limit reported in diagnostics/logs. Close its server
  snapshot if already open; retry after a later edit fits. Additional documents
  beyond the descriptor limit are excluded locally. Other documents keep their
  provider and language services. Distinguish individual message-size failure
  from queue exhaustion; neither silently drops a queued snapshot. Oversized or
  over-complex replies fail pending requests locally and preserve the stream
  for subsequent messages. Invalid framing/JSON and process/I/O failures still
  stop the provider. These policies never change source text.
- Diagnostics retain at most 128 files and 128 entries per file, 8192-byte
  short messages, 64 related entries and approximately 64 KiB of details per
  entry. Retained message/detail/raw payloads total at most 8 MiB per snapshot
  (previous and pending snapshots are separately bounded). Omit or truncate
  excess entries with a report/log notice instead of stopping the provider;
  empty Nerd publications consume no retained file slot. Other bounded UI and
  edit-review policies remain separate, including completion's 256 entries and
  rename's 8 MiB snapshot budget.
- Installed Nerd currently publishes diagnostics without document versions and
  analyses synchronously in its sequential message loop. A subsequent
  definition request at line 2147483647, character zero acknowledges the exact
  synchronisation batch. Nerd clamps it to EOF and returns null or one location,
  avoiding documentSymbol's potentially enormous generated-binding tree. Retry
  this small acknowledgement after a rejected incoming message. Retain
  diagnostics only when every synchronised named Nerd path/identity/revision
  still matches that batch, including dependency buffers. This barrier is
  Nerd-specific, not a guarantee for arbitrary LSP providers. Imported-file diagnostics may appear
  in the report. Diagnostic columns are explicitly labelled as UTF-16 units.
- Show `!` in the affected line's gutter and E/W counts in the wide status line.
  Pending results show `LSP…`; failures show `LSP!`. `:diagnostics` displays
  details, and `:lsp-restart` explicitly retries. Announce a failure's reason on
  the message line. Record failures, 30-second diagnostic stalls and manual
  restarts with the server's recent stderr in `~/.config/me/lsp.log`, shown by
  `:lsp-log` (T92). Keep editing available after
  malformed protocol input, crashes or timeouts (10 seconds). No automatic
  restart loop. Release the provider when no named Nerd buffers remain.
- Use syscall-only child transport, isolate stdio from the terminal, preserve
  the environment, and arrange parent-death termination. Try shutdown/exit on
  ordinary teardown with a bounded acknowledgement/exit wait; kill and reap
  unresponsive providers. No new external libraries or direct libc FFI.

Configuration, manual recognition overrides, completion/navigation/hover,
generic formatter configuration and asynchronous/versioned-provider policies remain
open. T18 below selects the installed Nerd CLI for formatting on save.
This does not choose a Markdown LSP or formatter. Syntax trees and range-based
services remain independent of optional line caches.

## 36. Normal initial state, intelligent indentation and character cuts (T17)

Matt explicitly requested these three changes. Every new/opened/restored buffer
starts in Normal, including BOM-only files, Ctrl+N and replacement buffers after
`:kill`. Existing buffers retain their state when merely focused.

`x` keeps selection cutting and, without selection, cuts one complete grapheme
under the caret into the characterwise clipboard. CRLF is indivisible. EOF is a
no-op preserving clipboard/history; caret stays at the cut position. Copy still
requires a selection. Existing count policy is unchanged.

Initial intelligent-indentation defaults (not a general formatting engine):
- Enter and `o`/`O` retain leading whitespace. Split indentation preserves the
  remaining original whitespace. Use the existing local ending inference and
  indentation-width heuristic; preserve tabs, adding a tab step when present.
- Nerd uses lexer categories to ignore string/comment delimiters. Increase one
  step after `{`, `[` or `(`; Enter between a matching pair inserts an indented
  body line and a closing line. `O` before a closing delimiter indents the new
  body line. Typing a closing delimiter as the first non-whitespace code on a line removes
  one indentation step. This is a lexical heuristic, not AST reformatting.
- Markdown continues quotes, bullets, ordered lists and task prefixes. `o`/Enter
  increment numbered items; `O` retains their number. New tasks are unchecked.
  Enter at the end of an empty item removes its marker without adding a line.
  Fenced/indented code gets whitespace continuation without list generation.
- Each generated edit is one history operation, including caret hints and shared
  view adjustment. Replacement selections still work. Prompts and internal clipboard
  paste remain separate from newline commands; loading never reformats. T18 below
  introduces formatting on Nerd saves.
  Terminal paste still lacks std.term boundary events, so its newlines trigger
  indentation like ordinary key input.

T102/T109 (26 December 2026) extend Nerd Enter immediately after typing a code
`{`, `[` or `(`: if its matching closer is missing, create it on a following
line at the opener's indentation, leaving the caret on the indented body line. Reuse an
existing matching closer, including one on a later line. Typing a code `}`,
`]` or `)` already under the caret advances past it without inserting another
character when it has a matching opener. On an otherwise empty body line,
typing the matching closer reuses the next closer past whitespace, removing
the intervening empty line and retaining the closer's indentation.
Strings/comments, other file modes,
literal paste and Normal `o`/`O` retain their existing behaviour. Generated
newlines and the closer form one undoable edit; advancing past a closer adds
no history entry; removing an intervening empty line is undoable. T109 ties
missing-partner generation to the immediately preceding opening-delimiter
insertion in the same view/revision/caret. Any intervening command, including
navigation, Escape/re-entering Insert, undo/redo or paste, cancels that state.
Returning to an existing opener only applies normal newline indentation;
splitting/reusing an existing matching pair remains available.

T111 (26 December 2026) preserves the original owner of an enclosing closer
while a new inner pair is typed. For example, from `(|)`, typing `(` then `)`
produces `(()|)` rather than consuming the original outer `)`. The policy
applies to all three delimiter kinds and to Enter-generated inner partners;
those partners remain reusable. Original pair endpoints follow reported text
edits, including undo/redo and changes from other shared views. Tracking is
runtime-only, with one record per tracked surviving original closer; closed
buffers, deleted endpoints and unobserved source replacements are discarded.
It does not reinterpret a newly loaded malformed file's original intentions.
Lexical exclusions are shared with structural matching. The backward opener
scan uses source bytes and skips whole ordered comment/string spans; partner
validation reuses structural matching.

Mode configuration and broader Markdown nesting/renumbering remain future work.


## 37. Nerd formatting on save (T18)

Matt requested running `nerd format` when saving in Nerd mode. This chooses the
installed Nerd CLI on PATH, independently of LSP availability; it does not choose
a Markdown formatter or a generic configuration system.

- Use the resolved destination's mode, including save-as into/out of `.n`.
  Ctrl+S, `:w`, `:ww`, `:w!` and `:wq` use the shared save path. Explicit saves
  format even clean Nerd buffers; save-all formats every named Nerd buffer.
- Resolve conflicts and obtain any overwrite approval before formatting. Run
  `nerd format <private-copy.n>` with an argument vector, without shell parsing.
  The copy lives in an exclusively created mode-0700 temporary directory; it
  never shares the target filename or modifies the target directly.
- Initial execution policy: poll the child without blocking the terminal loop,
  with a 30-second monotonic deadline. A measured format of ME's large editor
  module takes about 15 seconds, so a short synchronous timeout is insufficient.
  Redirect all three standard descriptors to `/dev/null`, reset inherited signal
  masks, arrange parent-death termination, and kill/reap a timed-out process group.
  Validate regular-file output, UTF-8 and a 64 MiB output limit. Remove the
  temporary copy/directory on success, cancellation or failure. Headless workspace
  saves wait using the same worker; interactive saves use start/poll.
- Keep one pending formatter save. Further saves report that formatting is in
  progress. Retain document ID/revision, resolved target metadata and any approved
  target bytes. Editing its buffer cancels the job before committing a stale
  result. For `:wq`, changing any buffer or the document set cancels the pending
  save-and-quit, so edits to an earlier saved buffer cannot be missed. Quitting or
  killing any buffer cancels pending work, preventing document index reuse.
  Merely navigating, resizing or changing panes remains responsive. `:wq`
  serialises Nerd saves and resumes at the next document; it waits to quit until
  all saves succeed, including filename prompts for unnamed work.
- A missing/failing/timed-out formatter reports a save error. Before successful
  atomic replacement, neither the source buffer nor its baseline/path changes.
  Revalidate target metadata/content after formatting, including explicit force
  saves. Existing durability/metadata/symlink and overwrite-confirmation rules
  remain in effect; post-rename durability errors retain their existing wording.
- Only after the durable write succeeds, apply changed output as one buffer edit
  and advance the disk baseline/path. Adjust every shared view near the same
  non-whitespace source character, repairing its caret and preferred column.
  Positions remain grapheme boundaries. The mapping is approximate when the
  formatter changes comments or source tokens.
  The invoking view retains undo/redo caret hints. Undo restores pre-format text
  as unsaved work without rewriting disk; a no-change format adds no history.
- Nerd owns the resulting layout and endings, including its trailing newline.
  Plain Text and Markdown saves preserve source bytes. This supersedes earlier
  blanket statements that saving never reformats; loading still preserves bytes.


## 38. Formatting undo and continuation verification (T19)

Matt agreed to strengthen verification of formatting within ordinary undo/redo
history and across restart. Keep the existing self-contained undo representation:
`EditRecord` owns removed and added bytes; a formatting edit stores the complete
before/after document as one record. No separate snapshot files or exit-time
cleanup mechanism are introduced. Smaller grouped diffs remain a possible future
optimisation, not agreed implementation work.

- Undo later edits, then formatting, then earlier edits against their respective
  document states; redo reconstructs the same states in order. Undo/redo never
  rewrites the backing file or advances the saved baseline.
- Ordinary continuation includes the history cursor and both undo and redo
  entries. Restore must validate both chains, including when every edit has
  been undone. Ordinary `:q` preserves history; it is not deleted on exit.
- Formatting is a normal edit: saving a still-formatted document after undoing a
  later edit preserves redo when no text changes. Saving unformatted text after
  undoing formatting adds a fresh format record and replaces the old redo branch,
  while earlier edits remain undoable.
- Native regression coverage mixes two formats with edits at changing byte
  offsets, UTF-8 comments, CRLF conversion and absent final newlines. Checkpoint
  and restore every history position, then undo and redo every recovered chain.
  Terminal coverage exercises real Ctrl+Z/Ctrl+R and restarts at each applied
  position, checking exact checkpoint text, history sizes and unchanged disk bytes.

## 39. Go-to commands and cursor history — agreed (T20)

- Normal `g` is a pending go-to prefix; `gd` requests the definition from the
  installed Nerd LSP. Escape cancels the prefix, unsupported suffixes report an
  error, and counts are not accepted. Insert and prompt text remain literal.
- Alt+Left and Alt+Right traverse cursor positions associated with successful
  jumps. Ordinary movement does not add entries. Returning forwards restores
  the position actually left, including movement after the original jump.
- Initial delivery uses the current pane, reuses open buffers (including their
  unsaved text), and opens definition files when necessary. Other panes retain
  their views. A new successful jump after going back removes the forward branch.
- Initial implementation retains at most 256 locations in memory for this ME
  session. Locations own absolute paths and logical line/UTF-16 coordinates;
  revisiting changed text clamps to an existing line and complete grapheme.
  These are saved coordinates, not edit-tracking marks or persisted history.
- Requests are asynchronous and require a synchronised named Nerd buffer. While
  the provider is starting/synchronising, report that `gd` can be retried.
  Responses are guarded against source/view/caret/selection/mode changes,
  recording/prompts/popups and revisions of every open Nerd dependency. Errors, missing/invalid destinations,
  cancellation and stale replies leave the pane and jump history unchanged.
- Accept LSP Location, Location arrays and LocationLink arrays, choosing the
  first returned destination. UTF-16 positions are validated before switching;
  cluster-internal positions land at the grapheme start. Requests time out after
  ten seconds. Provider configuration and a multiple-definition chooser remain
  outside this first delivery.

## 40. Navigation and selection follow-ups — agreed (T21)

After T20 and the T22/T23 word-command adjustments, deliver:

- Rename symbol through the language service, using F2/:rename and an edit preview
  with Apply/Cancel.
- Normal `*` jumps to the next case-sensitive whole-word instance and wraps.
- Normal `%` matches nested braces at the caret, excluding Nerd strings/comments
  and Markdown code spans/fences.
- Normal `f<character>` shows home-row labels over matching characters visible in
  the focused pane, with the remaining source monochrome. Press a label to jump;
  when more than 26 matches exist, choose a group letter then a target letter.
  Escape cancels. This is a presentation overlay, never a buffer mutation.

Detailed agreed interactions and initial implementation bounds are in §43.

## 41. Word movement and Shift selection — historical T22 delivery

The W/E/B selection policy below is superseded by T23 (§42); lowercase movement
remains delivered.

- In Normal, `w` moves to the next word start, `e` to the current/next word end,
  and `b` backwards to a word start. `W`, `E` and `B` extend selection using the
  corresponding motion. This supersedes the former `w` whole-word selector.
- Shift motions preserve the anchor, including repeated/count-prefixed motions
  and reversed selection. Lowercase motions move from the active caret and
  collapse selection at the destination. Neither rewinds a partial word merely
  to include its beginning. All three motions clear linewise selection metadata.
- Initial boundary policy: word ends are caret boundaries after the final whole
  grapheme, so `E` includes the last character. `e` from whitespace skips to the
  next run and reaches its end. `w` consumes the current run and following
  whitespace; `b` returns to the current run's start, or the previous run's start
  when already at a start. Adjacent punctuation forms its own run, as before.
- Retain Unicode letters/digits/underscores, punctuation and whitespace classes;
  preserve grapheme clusters, CRLF and the non-editable BOM. Clamp at file edges.
- Counts apply to all six keys. They remain literal text in Insert and prompts.
  Word movement creates no undo records and remains usable in macro recording
  and playback. Ctrl+word movement, `q` line selection and pending `d` retain
  their current behaviour. T21's other navigation work remains queued afterwards.

## 42. Whole-word W selection and Ctrl+Q — agreed (T23)

- Keep Normal lowercase `w/e/b` movement exactly as delivered in T22. Replace
  `W` with whole-word selection and remove the Normal `E` and `B` bindings.
- With no selection, `W` selects the entire containing word, including its
  beginning when the caret is inside it. On whitespace, select the next word.
  With a selection, extend from its end through the following word, keeping the
  full original span even when it was reversed. Repeated/count-prefixed `W`
  includes intervening separators. Retain word/punctuation run classification.
- Clamp at EOF, without adding trailing whitespace when no later word exists.
  Preserve whole graphemes and the non-editable BOM. `W` selects characterwise.
  All letters remain literal in Insert/prompts. Semantic selection remains
  recordable/replayable and adds no undo entries by itself.
- Ctrl+Q invokes the same safe-quit path as `:q`, from editing, prompts and
  popups. Honour legacy control bytes and enhanced physical reports; releases
  and paired text must not trigger another action. Cancel a pending go-to prefix.
- Quit checkpoints unsaved named/unnamed/hidden work, without writing backing
  files. Checkpoint failures and non-persisting dirty sessions prevent quitting.
  Cancel an unfinished recording while preserving the previous completed macro;
  never record the quit shortcut as a playback action. Pending prompt text is
  cancelled rather than executed.
- Deliver this adjustment before the other T21 navigation/selection work.


## 43. Navigation and selection interactions — agreed (T21)

- Normal `*` finds the next case-sensitive whole word under the active caret,
  using the existing Unicode letter/digit/underscore class. Skip partial words,
  punctuation and the current occurrence; wrap at EOF. Counts advance through
  occurrences. With no further occurrence, report an error and preserve position.
- Normal `%` requires a delimiter under the caret and matches nested `()`, `[]`
  and `{}` in either direction. Ignore Nerd string/comment spans (including
  multiline lexical state) and Markdown code spans/fences using the existing
  optional incremental syntax metadata. Plain Text matches literal delimiters.
  Mismatched nesting or an unmatched delimiter leaves the view unchanged.
- Successful discrete word/brace/find jumps clear selection, preserve Normal and
  add named-buffer positions to the existing Alt+Left/Right jump history. They
  never modify text or add undo entries. Word/brace commands support semantic
  macro recording; interactive find and rename are refused during recording.
- Normal `f` waits for a character, then replaces matching visible graphemes with
  highlighted labels, in screen order in the focused pane only. All surrounding
  source text becomes monochrome; document bytes remain untouched. Escape (or
  Ctrl+G) cancels. Pane, buffer, revision, caret or terminal-geometry changes
  invalidate the overlay rather than letting a stale label move the caret.
- Find labels use `asdfghjklqwertyuiopzxcvbnm`. Up to 26 targets use one key. More
  targets use a group letter, then a target letter; each stage occupies the same
  single cell, so adjacent matches and right-edge/wide glyphs cannot overwrite
  labels. Source graphemes are replaced as complete rendered units. Initial
  finite capacity is 676 matches; more matches produce an error rather than a
  truncated or ambiguous list. The pane can be narrowed to reduce matches.
- F2 and `:rename` prompt for a new Nerd identifier; `:rename name` requests it
  directly. Use the installed Nerd LSP asynchronously from a synchronised named
  Nerd buffer. Show proposed edits and affected files, with Y to apply and
  N/Escape/Ctrl+G to cancel; Alt+PageUp/Down scroll the preview. Do not save files.
- Before application, validate all ranges, UTF-16/grapheme/BOM boundaries,
  non-overlap, document versions and snapshots. Accept ordinary WorkspaceEdit
  `changes` and versioned `documentChanges`; reject file operations, annotations,
  aliased targets and malformed replies. Retain open unsaved content. Snapshot
  closed regular UTF-8 targets when preparing the preview and recheck identity,
  metadata and contents immediately before applying. Reject stale responses if
  source position or any synchronised Nerd dependency changes.
- Rename keeps pane focus/layout, mounts closed targets as buffers, adjusts every
  affected view through position-explicit edit reports and groups changes into
  one undo unit per buffer. Existing continuation persists those undo records.
  Validation failure changes no text. Each buffer is saved separately under the
  existing conflict/formatting policy; this is not a global undo operation.
- Initial implementation bounds: 10-second requests, 128 affected files, 8,192
  edits, 8 MiB of snapshots and 4 KiB per replacement. Provider JSON/transport
  retain existing bounds. Over-limit or unsupported replies are refused before
  applying edits. Further mode/provider configuration remains future work.


## 44. Rename interaction and highlights — agreed (T25)

- F2 or bare `:rename` opens a dedicated field containing the current Nerd
  identifier, initially selected. Typing replaces it; Backspace/Delete clear
  the selection. Left/Right collapse it to the beginning/end. Enter requests a
  preview; an unchanged or invalid name stays editable with feedback.
- Retain the entered name after identifier/provider validation failures. Direct
  `:rename name` uses the same recovery field on rejection. Show reference
  discovery progress while the asynchronous request is outstanding.
- Present the confirmed plan as an opaque bottom overlay above the source,
  retaining the ordinary pane geometry. Show occurrence/file counts and grouped
  locations with bounded neighbouring source context before and after each edit.
  Keep Apply/Cancel controls visible while scrolling: Enter or Y applies;
  Escape/N/Ctrl+G cancels; arrows, PageUp/Down, j/k and Alt+PageUp/Down scroll.
- Once the plan is ready, highlight every server-confirmed occurrence visible in
  any mounted affected pane. Use the exact edit ranges, including whole
  graphemes, rather than spelling matches; unrelated identifiers, strings and
  comments remain unchanged. Off-screen/closed-file edits remain in the preview.
  Highlights are presentation only and disappear on apply, cancellation or
  invalidation. Existing stale-source/dependency/target guards still apply.
- Rename retains pane focus and shared-view position adjustment. Changes remain
  unsaved and each buffer receives one undo unit. Report correctly pluralised
  occurrence/buffer counts on success. This augments §43's original preview UI.


## 45. Rename entry at the source — agreed (T26)

- F2/:rename's name field floats beside the current source caret instead of
  occupying the bottom command line. Preserve the prefilled selection, name
  editing, validation recovery and Enter/Escape actions described in §44.
- Prefer the row below the source. If it does not fit, place it above; constrain
  the popup to the focused pane and clamp at horizontal/vertical edges. Very
  small panes retain as much of the input and hints as fits.
- Keep the source viewport and pane geometry intact. Include feedback and
  action hints within the popup, and mask covered complete-grapheme overlays.
  Recompute placement on resize using the rendered caret/scroll coordinates.
- Enter transitions to the existing bottom review overlay and confirmed
  occurrence highlights. Escape dismisses the field without document edits.


## 46. Direct Nerd rename — agreed (T27)

- Confirming the floating name field with Enter requests Nerd's LSP rename;
  apply the validated semantic edits as soon as the reply arrives. Direct
  `:rename name` has the same behaviour. There is no second preview/Apply step.
  This supersedes the Nerd preview transitions in §§43–45.
- Retain the selected initial name, invalid-name feedback, asynchronous request
  cancellation and source/version/dependency checks. Provider, plan and apply
  validation failures return to the name field with the entered name retained.
- Edits remain unsaved and preserve one undo unit per affected buffer and pane
  focus. Use the existing all-target validation/application path.
- The preview machinery is retained for possible later use. Whether Markdown
  rename needs a preview remains undecided; Markdown rename is not delivered
  or newly committed by this change.


## 47. Rename highlights during name entry — agreed (T28)

- Keep the one-confirmation Nerd rename from §46 and restore exact semantic
  occurrence highlights while its floating name field is open. Show confirmed
  ranges across all visible affected panes, excluding spelling-only lookalikes.
- On opening the field, send a same-name LSP rename request solely to discover
  ranges. Retain unchanged edits for painting; never apply this read-only plan
  or create undo history. Typing the new name does not restart discovery or
  overwrite typed input when the reply arrives.
- Enter cancels the discovery session and requests the actual new-name rename,
  which retains §46's immediate validated application. Escape dismisses both
  pending discovery and the field in one press. Late replies, closed fields and
  changed source/caret/dependency/language state cannot leave stale highlights.
- No bottom preview or second confirmation is reintroduced. Markdown policy
  remains undecided.


## 48. Modifier events during labelled find — clarified (T29)

- Standalone left/right Shift, Control, Alt and Super press/repeat/release
  events do not cancel a pending character find or its label-selection stage.
  Enhanced terminals report these separately from the character they modify.
- `fS` targets uppercase S without including lowercase s. Keep the existing
  cancellation behaviour for Escape/Ctrl+G, navigation, unsupported modified
  commands, resize and stale views. No text or undo history changes.


## 49. Tab accepts filename matches — agreed (T30)

- In an open filename-completion list, Tab accepts the selected match like
  Enter, without executing the command. Up/Down chooses among ambiguous
  candidates; typing/deletion continues to filter, including one/zero matches.
- If the accepted match is a directory, Tab immediately completes the next
  component or displays its ambiguous list. Further Tabs continue through path
  components. Empty candidate lists are harmless. Command-name Tab cycling and
  Enter behaviour remain unchanged. This supersedes filename Tab cycling in §25.

## 49a. Tab inserts a sole remaining candidate — agreed (T70)

- Matt asked on 15 December 2026 for Tab to complete directly when there is
  only one option. A first Tab with one match already completed immediately;
  now an open list (filename, command or mode) that typing has filtered to a
  single candidate also inserts it on Tab rather than cycling. Lists with
  several candidates keep their existing Tab behaviour.

## 50. Change complete lines with indentation — agreed (T31)

- Unselected Normal c becomes a pending command; cc empties the current line's
  content, retains its existing whitespace indentation and line separator, and
  enters Insert at the first position after that indentation. Escape or an
  invalid continuation cancels the prefix without editing. Status shows c.
- A linewise selection followed by c uses the same operation. qc changes one
  line; a multiple-line selection collapses to one indented empty line, keeping
  the first line's indentation and final selected line's separator. Empty/last
  lines work without inventing a newline. Character/word selections retain
  ordinary change behaviour. Changes are reversible and recordable.
- This supersedes the earlier unselected-c immediate Insert behaviour.

## 51. Faster iteration while retaining regression tests — agreed (T32)

- Continue creating regression tests. Invoke focused checks as needed rather
  than all tests after every change. Run full native/terminal suites roughly
  every 8–10 implementation rounds, or sooner when judgement and risk warrant.
- Avoid routine repeated debug/release/installed matrices. Track cadence and
  actual broad results in docs/testing.md; keep formatting, appropriate checks,
  commit/push and installation requirements. This is a manual cadence, not a
  mandatory new gate or a reason to skip adding tests.


## 52. File-picker relevance ranking — agreed (T33)

- Keep Unicode case-folded subsequence eligibility and path searching. For a
  query without `/`, rank exact basenames first, then filename prefixes,
  contiguous substrings and fuzzy basename matches. Path-only matches follow.
- A query containing `/` ranks the complete relative path instead. Within fuzzy
  tiers, favour longer consecutive runs, fewer runs/gaps and earlier matches.
  Ties use shorter folded paths, alphabetical folded paths, displayed spelling
  and stable IDs. Empty queries retain discovery order. Buffer-picker MRU/source
  order is unchanged. This supersedes file traversal ordering in §26.
- Rank newly discovered batches as well. Follow the best result until the user
  navigates the list; thereafter preserve the chosen file's identity across
  merges. Query edits discard old matches and reset selection to the new best
  result. Keep query, discovery limits and raw-byte opening behaviour.

## 53. Closing the final pane — agreed (T34)

- Ctrl+W and Space w c still close panes without killing their buffers. Closing
  the final pane mounts a fresh unnamed empty Normal buffer in it, retaining the
  previous document, unsaved edits and undo history as a hidden buffer.
- Closing an already fresh empty unnamed final pane is a no-op. Named empty
  buffers and empty buffers with undo history still get a fresh replacement.
  This supersedes the earlier final-pane no-op in §§26/28 and Ctrl+W policy.

## 54. C source highlighting — agreed (T35)

- Recognise exact `.c` and `.h` extensions as C, including save-as and restored
  documents. Uppercase `.C` and C++ extensions retain the Plain Text fallback.
  C has a four-space indentation fallback, with existing detection taking
  precedence; this delivery adds no C-specific indentation rules.
- Use a stateful lexer written in Nerd, with the existing syntax span categories
  and optional document-owned metadata. Highlight C keywords and built-in types,
  literals, preprocessing numbers, quoted strings/characters with prefixes and
  escapes, comments, directive markers/names and include header names. Leave
  ordinary identifiers neutral; no typedef/function/macro role guessing.
- Join backslash-newline continuations before tokenisation, including CRLF.
  Map logical token spans back to physical lines without changing source bytes.
  This covers split words/comment delimiters, continued line comments,
  directives and literals. Continuation backslashes use operator colour.
- Cache physical rows in logical-line groups. Edit notifications retain known
  unchanged prefix/suffix rows; rewind edits within a continued group to its
  beginning. Reanalyse until an unchanged logical-line boundary has the same
  entering block-comment state. Plain Text allocates no highlighting rows;
  changing mode releases the old cache. Panes share the document cache.
- `%` excludes C comment and string/character/header spans. Source highlighting
  remains lexical: it does not evaluate preprocessing conditions, expand macros,
  parse declarations or apply semantic colours. Legacy trigraph translation and
  alternative preprocessing directive introducers are outside this delivery.
- No C LSP or formatter is selected. C saves preserve bytes. Semantic services
  remain future discussion rather than part of this highlighting task.

## Windows support — agreed 30 November 2026

Matt requested a native Windows port on `windows-support`, keeping platform
implementations under `on "linux"` and `on "windows"`. The original Linux-only
MS1 scope remains historical; shared editor behaviour stays common to both hosts.

## LSP visibility and definition shortcut — agreed 30 November 2026

Named Nerd buffers show a compact lifecycle indicator: `LSP…` starting,
`LSP~` syncing, `LSP` ready and `LSP!` failed. It remains visible in panes at
least 24 columns wide, using the compact mode badge below 72 columns; wider
panes retain diagnostic counts. Unnamed and non-Nerd buffers omit it.
Unmodified F12 aliases Normal-mode `gd`, with the same count rejection and
existing asynchronous request, cancellation and jump-history behaviour.


## LSP issues panel — 30 November 2026

Matt requested a bottom panel that slides in like the Space menu and scrolls LSP
issues. Implementation choices: manual opening via `:diagnostics` or Space d;
reuse the menu's 180 ms reveal, about half the screen (all of very short screens),
opaque over retained cells/composite glyphs without changing pane geometry.
Show live, sanitised, wrapped server status/failure details or current diagnostics,
preserving the report's existing staleness rules and size limits. Up/Down,
PageUp/PageDown and Home/End scroll within bounds; Escape closes. Other input is
consumed while open. Single-row terminals show the report without a heading.
No automatic opening policy has been agreed; opening remains manual.


## LSP slow-work handling, stage 1 — agreed 30 November 2026

Matt authorised replacing the fatal ten-second startup/analysis deadline with
soft pending status. The issues panel shows elapsed starting/analysis time;
`LSP!` remains for actual launch, transport and protocol failures. Existing
snapshot checks still hide stale diagnostics until the barrier completes.

Definition and rename retain individual ten-second deadlines. Each poll parses
incoming replies before checking expiry. The four-frame parsing budget remains;
if another complete frame is queued, request expiry waits for a later poll so
queued results are not rejected merely because of the budget. Completed or
expired requests ignore late/duplicate replies. Cancellation and server progress
reporting belong to a later stage and are not added here.

### Windows follow-up — 1 December 2026

Matt requests LF as the default line-ending status, including empty buffers and
files without separators. Existing CRLF/mixed bytes remain unchanged. This
supersedes the earlier NONE label policy. Windows system clipboard integration
is also requested, using the existing copy/cut/paste commands.


## Rich diagnostics (1 December 2026)

The issues panel retains full LSP message lines and related information,
including note/help text and referenced locations. ANSI SGR colours are rendered
as terminal cell colours: normal/bright palettes, 256-colour and RGB foregrounds
and backgrounds, reset/default colours, dim and inverse. Bold basic colours use
the bright palette. Semicolon parameter syntax is supported; other controls and
unsupported escape sequences are discarded, never sent to the terminal.
Nerd now supplies `data.nerdRendered` using the CLI renderer itself. Me displays
that payload verbatim with its colours, source excerpt, primary annotation, notes
and help. Older servers fall back to structured LSP messages/related information.

Fresh diagnostics use a red triangle in the error gutter (amber for other
severities). The highest-severity short message appears right-aligned at the pane's right edge only while Alt is
held. It is clipped to the space remaining after the source and a two-cell gap;
it never overwrites source text or affects selection/saved content. The triangle
remains visible when Alt is released. Held-modifier display requires reliable
key-release reporting (Windows native input or an enhanced Linux terminal such
as one supporting the requested Kitty protocol); legacy terminals keep inline
messages hidden. The issues panel remains available independently of Alt.
Stale diagnostics remain hidden.


## Diagnostic filenames and navigation — T43

Matt requested local filenames in diagnostic locations, Space d d for the panel,
and Space d n / Space d p for next/previous diagnostics. Space d is now a
Diagnostics group, superseding the single-key panel binding. :diagnostics stays
available. Update the shared menu declaration so dispatch and hints agree.

Delivery defaults: order current diagnostics by local filename bytes, then
zero-based line/UTF-16 character; wrap at either end and skip the current source
position when another one exists. Navigate across reported files through the
same preflight/open/caret logic as definitions; preserve unsaved open contents
and pane geometry, add successful moves to Alt+Left/Right history and show the
short diagnostic message. Refuse stale/failed batches; no diagnostics is a message.

Decode file URI location labels in compiler-rendered presentation, retaining the
stored payload and ANSI/source layout. Decode structured related-information
locations too; leave unsupported/malformed URIs and ordinary URLs alone. Decoded
filenames use the existing safe single-line path presentation. This supersedes
exact display bytes only for filename location labels, not the stored rendering.


## Diagnostics panel title — T44

Use a full-width title bar with a distinct background and the title Diagnostics
for the sliding panel. Remove the redundant Nerd diagnostics/UTF-16 heading from
the report body; cursor conversion still follows the LSP protocol.


## Ctrl+W buffer closing — T45

Ctrl+W closes the current buffer, including an empty unnamed buffer, and focuses
the most recent survivor. Only closing the final buffer creates a fresh empty
unnamed buffer. T58 supersedes the earlier unsaved-work refusal with Y/N
confirmation for Ctrl+W, :kill and the buffer picker; :kill! explicitly discards. Enhanced paired text/releases must not close
a second buffer. Keep pane geometry and independent surviving views.

This supersedes ordinary Ctrl+W pane closing in §§30/34 and T5b/T34. Space w c
continues closing panes while retaining buffers; picker Ctrl+W still closes its
selected clean buffer without dismissing the picker. A discard confirmation
replaces the picker until answered.

**Superseded by T72** (below): ordinary Ctrl+W closes the pane again.


## Git mode — agreed 15 December 2026

Matt asked for a Git mode (T74) and chose a Magit-style status buffer.

**Opening.** Space g g (the leader menu's new "g Git" group) and `:git` open
or refresh `*git*`. It follows the special-buffer rules of `*doctor*`: the name
is reused, the buffer is read-only, refuses `:m` and refuses saves. Its
repository root is `git rev-parse --show-toplevel` run from the active file's
folder, falling back to the startup folder; a Git buffer keeps its existing
root. One small function chooses the lookup folder so that project-folder
detection can replace it later. After a restart the restored Git buffers look up
the root again from the startup folder.

**Contents.** A key-help line, the repository root, the branch with its upstream
and ahead/behind counts (from `git status --porcelain=v2 --branch -z
--untracked-files=all`, so that files inside new folders are listed one by one;
T74a), then
Unmerged (only when present), Staged, Unstaged and Untracked sections, each with
a count and one line per file. Renames show `old -> new`. Each file line starts
with git's status letter rather than a word (T76): `M`, `A`, `D`, `R`, `C`, `T`,
`?` for untracked files, and git's two-letter code (`UU`, `AA`, `DU`, ...) for
unmerged files. Letters are coloured by kind: added green, deleted red,
modified amber, renamed/copied cyan, type change purple, untracked grey and
unmerged bright red. `*commit*`'s comment lines keep git's words.

**Keys in Normal mode in `*git*`.** Movement keys keep working, except that `l`
opens the log rather than moving right.

| Key | Action |
| --- | --- |
| `s` | Move the file, the whole section under a section heading, or every file line a selection touches to the other side: staged files are unstaged (`git restore --staged`; `git rm --cached` before the first commit) and all others staged (`git add -A`). If a selection holds both halves of a partly staged file, unstaging runs first, leaving it wholly staged. Replaces the separate `u` (Matt, 15 December 2026, T76) |
| `x` | After a Y/N confirmation: discard unstaged changes (`git restore`), discard staged and unstaged changes (`git restore --staged --worktree --source=HEAD`; `git rm -f` for new files), or delete untracked files (`git clean -f -d`). Unmerged files are refused |
| Tab | Toggle an inline diff below the file (`git diff`, `git diff --cached`, or a `--no-index` diff for an untracked file); on a diff line it collapses that file's diff |
| Enter | Visit the file; on a diff line, visit the file at that line of the new version |
| `r` | Refresh status and every open diff. Kept as a fallback: `*git*` also refreshes itself whenever it becomes the active buffer and after every save (T76) |
| `c` / `a` | Open `*commit*` / amend: `*commit*` pre-filled with the last message |
| `l` | Open `*git-log*` (`git log --oneline --decorate -n 200`) |
| `q` | Kill the Git buffer (also in `*git-log*` and `*git-show*`) |
| `?` | Help popup listing every Git key (also in `*git-log*` and `*git-show*`), drawn like the Space menu; any key or Escape dismisses it without acting (Matt, 15 December 2026) |

After `s` or a discard, the caret returns to the same position within
the section it acted in. Diff lines are coloured: additions green, removals red,
hunk headers cyan, file headers as headings.

**Commit.** `*commit*` is ordinary editable text and starts in Insert. Its
trailing `#` comment lines explain the keys and list the staged files. Ctrl+S
(or `:w`) strips every line starting with `#`, refuses an empty message, writes
the message to a temporary file and runs `git commit -F <file>` (with
`--amend` when amending), then deletes the file. Success kills `*commit*`,
reports git's summary and refreshes `*git*`; failure keeps the buffer and shows
git's output. Escape then `q`, Space b k or `:kill` abort without committing
(the usual Y/N applies to Space b k when the buffer has text).

**Log and show.** In `*git-log*`, Enter on a commit opens `git show` for it in
the read-only `*git-show*`, with the same diff colouring.

**Processes.** Git runs through the asynchronous `ToolProcess` with an argument
vector and no shell (`git` or `git.exe` resolved by the usual PATH discovery),
as `git -C <root> -c color.ui=never -c core.quotepath=false ...`. Requests queue
and run one at a time; the UI never waits. A failure shows git's combined output
in the message area and drops the rest of that request. Git buffers persist in
the continuation snapshot with their kind.

**Out of scope for this round:** push/pull, branches, stash, hunk-level staging
and gutter markers.


## Alt+Q mode-based wrap — T83, 15 December 2026

From Matt's feature backlog, agreed 15 December 2026. Alt+Q (Normal or Insert)
rewraps the paragraph through the caret, searching backwards for its start, or
every paragraph a selection touches, to a fixed 80 display columns as one
undoable edit. The caret keeps its place within its word.

- Code modes wrap whole-line comments: runs of `--`, `//` or `#` lines with the
  same indentation and marker (`---`, `///` and `//!` are distinct markers),
  and C/C# `/* … */` comments with nothing but whitespace before `/*` and after
  `*/`. A block comment's repeated decoration (such as ` * `), taken from its
  lines after the opener, including the closing line, starts every new line;
  without one, new lines align under the opener's text. Text on the opening and
  closing lines takes part, and ` */` stays at the end of the last line.
- Blank comment lines (`--`, ` *`) and blank lines separate paragraphs.
- Nerd `--|` lines, and `-- [` / `-- ]` region markers, are never wrapped,
  matching `nerd format`. Separator lines of three or more repeated `-`, `*`,
  `_`, `=`, `#` or `~` are kept.
- Markdown, plain text and `*commit*` wrap paragraphs. List items start a new
  paragraph and continue under their text; quotes keep `>` on every line.
  Headings (and commit `#` lines), tables, HTML lines, rules, fenced code and
  indented code after a blank line are not changed.
- In Markdown mode only, Alt+Q on a pipe table row (a line starting with `|`,
  outside code) aligns the whole table instead (T83a, Matt, 15 December 2026):
  cells are padded to their column's widest text, at least three columns; the
  delimiter row keeps its alignment colons and right/centre alignment applies
  to the other rows; short rows gain empty cells. Bars in code spans or escaped
  as `\|` do not split cells. The caret keeps its place in its cell.
- JSON and read-only special buffers have nothing to wrap. Alt+Q is a recorded
  command for repeat playback.

## `G` opens go-to results in a new split — T73, 15 December 2026

Matt asked for `G` to behave like the `g` go-to prefix but open its result in a
new window split in the default (automatic) direction. Normal `G` is a pending
prefix sharing `g`'s Escape cancellation and count rejection; `Gd` requests the
definition exactly as `gd` does. Only when the location arrives does the focused
pane split automatically, and the definition is visited in the new, focused
pane; the origin pane keeps its buffer and caret, including for a definition in
the same buffer. A failed visit closes the new pane again, and a pane too small
to split reports so without moving. The jump joins Alt+Left/Right history as
for `gd`. `G` remains literal text in Insert and prompts.

Matt then asked for Shift+F12 to do the same as `Gd`, mirroring F12 for `gd`:
it has F12's count rejection and release handling, while Ctrl/Alt combinations
with F12 and Shift with F2/F5/F7/F8 stay unbound.


## Ctrl+W in the final pane closes its buffer — T97, 20 December 2026

Matt reported that Ctrl+W on an empty named file, with another file open, made a
new unnamed buffer instead of showing the other file. An unnamed buffer should
appear only when the session's last buffer closes. In the final pane Ctrl+W
therefore closes the buffer, asking Y/N about unsaved work as Space b k does, and
shows the most recently used other buffer. A lone fresh, empty unnamed buffer is
unchanged. Split panes keep the T72 behaviour, and Space w c is unchanged.

## Ctrl+W closes the pane — T72, 15 December 2026

The final-pane behaviour below is superseded by T97 (above) for Ctrl+W.

Matt reported Ctrl+W closing the buffer as a bug: it should close the panel.
Ordinary Ctrl+W, from Normal or Insert, now performs the Space w c pane close
and enters Normal. The buffer stays open, including unsaved work, with no
confirmation. The final pane stays open on a fresh unnamed buffer; an already
fresh, empty unnamed final pane is unchanged. Enhanced paired text/releases must
not close a second pane. Picker Ctrl+W still removes its highlighted saved
buffer, and Space b k / :kill[!] still close buffers. This reverses T45.


## F8 diagnostic navigation — T46

F8 aliases Space d n, using the same next-diagnostic action and cursor history.
Like F12, modifier combinations and releases do not invoke it, and counts are
refused. Existing popup input handling continues to take precedence.


## Diagnostic navigation popup experiment — T47

F8 and Space d n/p show the selected diagnostic in a temporary overlay beside
its source line: below in the upper screen half and above in the lower half.
Retain the full provider rendering, colours, excerpts, related information and
local filenames, using the same single-diagnostic presentation as the panel.
Any keypress dismisses the popup and continues normal input processing; another
diagnostic navigation immediately opens its new popup. Releases and suppressed
paired character events must not dismiss a newly opened popup.

Delivery defaults for this experiment: fit the overlay to the focused pane, up
to 100 columns, with a distinct Diagnostic title bar. Wrap by display width;
keep the source line and pane status visible, without changing pane geometry.
Use the other side when the preferred side has no space. Bound oversized details
to available rows with a Space d d hint for the full scrolling panel. Hide
outdated popups after edits, view changes or loss of current diagnostics.

## Python mode and per-mode Run/Build hooks — T48

Python `.py`/`.pyi` buffers use optional incremental source highlighting,
four-space fallback indentation, Ruff formatting on save and the installed
`ruff server` for live lint diagnostics. Ruff is Astral's own LSP; ty is its
complementary type checker/navigation server, not installed or enabled here.
Formatting uses the original target filename for project configuration, validates
the saved snapshot and remains undoable using the existing formatting history.

F5 invokes the current mode's Run hook; F7 invokes Build. Nerd uses `nerd run`
and `nerd build`; Python uses `uv run` and `ruff check`. Modes without a hook
report that explicitly. Initial policy: require a named, saved file; no implicit
save, shell command expansion or interactive terminal input. Commands receive
literal filename arguments, the editor environment and its working directory.

Justfile precedence (T81, Matt, 15 December 2026): when the project folder
(§"Project folder — T80") contains a Justfile, F5 runs `just run` and F7
`just build` instead of the mode's hook, for any file mode, including modes
without a hook. Implementation choices: the names `Justfile`, `justfile` and
`.justfile` are recognised, in that order, in the project folder only; `just` is
started with `--justfile <path>` so the recipe runs from the project folder; a
modified current file must still be saved first, but an unnamed buffer is
allowed. A missing `run` or `build` recipe is reported by `just` in Output.

Ctrl+F5 and Ctrl+F7 (T100) always use the active file's Run and Build hooks,
respectively. They skip Justfile lookup and use the same saved-file checks,
working directory and Output panel as the existing mode hooks. They also
work while Diagnostics or Output is open.

Capture stdout/stderr asynchronously in a sliding Output panel with the same
scrolling and Escape dismissal as Diagnostics. Escape hides a running command;
Ctrl+G in Output stops its process group. `:run`, `:build` and `:output` expose
the operations and last output. Only one command runs at once; exit status is
shown, output is bounded to 4 MiB, and quitting cancels the child process.

## Output file locations — T94, 20 December 2026

Matt asked for filenames in the Output/Diagnostics panel to be detected so they
can be opened, and agreed all three proposed interactions:

- Locations are shown as links in the panel; a mouse click on one opens it.
- Tab/Shift+Tab move a highlighted location cursor (wrapping) and Enter opens
  the highlighted location. Up/Down keep scrolling.
- With the panel closed, F4/Shift+F4 open the next/previous location of the
  last Output, wrapping. In an open panel they use that panel's locations.

Opening a location closes the panel, opens the file in the focused pane at the
line and column, reports `n/total: <output line>`, and joins Alt+Left/Right
history. Implementation choices: recognised forms are `path:line`,
`path:line:column`, `path(line)`, `path(line,column)` and Python's
`File "path", line N`; the column is one-based in characters. A candidate needs
a `.`, `/` or `\` in its path and must name an existing regular file, absolute
or relative to the project folder first and then the editor's folder. The Output
panel and F4 share one cursor; a growing Output keeps it. Links use the syntax
link colour, as the terminal has no underline attribute in ME's renderer.

## Method receiver fill-in — T96, 20 December 2026

Agreed with Matt: in Nerd files, typing `(` in Insert directly after a code
`fn` keyword (with or without a space) inside an `impl` block fills in the
receiver, giving `fn (self: ^Self, ` with the caret after it. Trait blocks,
whose method signatures take the same receiver, are treated alike. The
innermost enclosing brace decides, so a nested function inside a method body
or a top-level function is left alone, as are comments and strings.

Static functions such as `init :: fn () -> Self` are one key away: Backspace
straight after the fill-in removes the whole receiver. A `)` straight after it
removes the trailing separator, giving `fn (self: ^Self)`. Any other command,
including moving the caret, ends this, and Backspace returns to deleting one
character. Other languages are unaffected.

## Viewport controls — 2 December 2026

Mousewheel scrolls the active document viewport by three lines per notch without
moving the selection, in either editing mode. Modal panels retain input ownership.
With split panes (15 December 2026) the wheel scrolls the pane under the pointer
without moving focus; over a divider or the message area it scrolls the focused
pane.

T105 (26 December 2026): vertical scrolling works even when the document is
shorter than the pane. The final document line may reach the top, revealing
blank space below it; scrolling stops there and leaves the caret in place.

T107 (26 December 2026): dismissing Output with Escape or by following a file
location releases its input ownership. The captured command output and its
file-location list remain available for `:output` and F4 navigation.

Left click (T86, 15 December 2026): a click focuses the pane under the pointer,
switches it to Normal (from Insert, including a terminal pane) and collapses the
selection at the clicked character. Pending counts and prefixes, completion and
diagnostic popups are dropped as Escape would. The cell is mapped through the
pane's gutter and whole-pane horizontal scroll; either half of a wide character
and every cell of a tab select that character, cells past the line end give the
line end, the gutter gives the line start and rows below the text give the end
of the file. A clicked character is already visible, so the pane does not scroll
for the caret margin. The status line only focuses; dividers, the message area
and clicks while a modal prompt, picker, menu or panel is open are ignored.
Other buttons, drags and Shift+click are not handled yet.
Normal zz centres the cursor line, zt places it one row below the top, and zb one
row above the bottom. Go-to-definition places its target one-quarter down the
viewport, clamped at the start of the file. Two focused viewport tests pass,
covering selection preservation, boundaries, tiny views and chord cancellation.

## Nerd language assistance — 2 December 2026

Insert mode requests completion on the server's advertised triggers (currently
`.` and `{`); Ctrl+Space requests it manually and, when only one candidate
matches, inserts it directly (T98). Further identifier input refreshes
the list. Up/Down selects, Tab/Enter applies the selected entry as one undoable
edit, and Escape dismisses a visible list without leaving Insert. T110
(26 December 2026) clears completion state after empty results, including null
results and lists whose unsupported entries are all omitted. Escape while a
request is pending without visible content cancels it and proceeds through the
ordinary mode/selection handler, returning Insert to Normal. Key and character
Escape reports follow the same policy. A bare Escape character uses the
ordinary Escape command; its paired character is suppressed when the key
event has already handled it. Cancelled request IDs and late replies
cannot reopen a popup or satisfy a newer request. Plain insertText and UTF-16
textEdit ranges are supported. Snippets and additional-edit entries are omitted
rather than partially applied; no snippet support is advertised. Lists are
bounded to 256 matching entries and the visible page follows selection.

Signature help follows advertised trigger/retrigger characters and subsequent
argument typing. T61 shows only the signature, highlighting the active argument. Normal
`Z` opens hover text (T54); PgUp/PgDn scrolls long help and Escape dismisses.
T104 renders hover Markdown as styled terminal text: headings, emphasis, inline
and fenced code, lists, quotes and links. Delimiters are hidden; link destinations
remain readable. Plaintext and legacy language-tagged code values remain literal.
The source-buffer Markdown highlighter continues to display source characters.
T106 places the hover label and controls on the popup's fixed bottom row,
below the scrollable information.
Popups are bounded to their document pane, including tiny terminals.

T103 (26 December 2026): Nerd method signatures use the source method name,
including while typing an unfinished argument. An instance call omits the
implicit receiver and highlights the explicit argument being entered. A
type-qualified call retains its explicitly supplied receiver. This is supplied
by Nerd's signature-help response; ME uses the provider's parameter ranges.

Requests wait asynchronously for document synchronisation. Replies are matched
by request ID and discarded when the document identity/revision, pane, cursor
or editing mode changes. Individual requests expire after ten seconds without
terminating the language server. This initial feature targets named Nerd files;
Ruff remains the Python diagnostics/format provider.


## Persistent recording and command playback — T49

Completed recipes persist per startup folder beside the continuation snapshot,
in `snapshot.repeat`. This separate, versioned/checksummed bounded file avoids a
snapshot migration and retains the completed recipe when ordinary file starts
or -r clear document continuation. Use the existing continuation owner/lock;
secondary/non-persisting sessions do not read or write this file. Persist only
on successful finish, including an empty finish to clear. Draft cancellation,
quit and failed loading leave the previous stored recipe untouched. Failed
writes report that the new recipe remains in memory; atomic replacement keeps
the previous disk file. Unknown tags/versions, excessive counts/bytes, malformed
text payloads, invalid directions and checksum/trailing data are rejected before
replacing the live recipe. Filename command payloads preserve arbitrary bytes.

Capture submitted : commands with owned raw arguments, after completion of the
prompt's editing/completion. An unnamed :w records its eventual filename command,
not an incomplete save prompt. Successful command dispatch is captured; an
asynchronous request that later fails remains a captured attempted command.
Quit commands retain cancellation semantics and are not captured. Direct
non-recordable keyboard commands remain refused. Commands may deliberately
change the current buffer; re-establish recording scope afterwards. Undo/redo
corrections cannot cross that boundary or affect actions from earlier buffers.

Playback executes semantic steps, pausing across formatting, modal decisions,
file selection, rename and output jobs. Interactive choices are requested again,
not implicitly approved. An overwrite refusal, save failure or Ctrl+G stops
pending playback before later edits. PLAY marks pending playback. Ordinary
editing outside a modal UI also stops a waiting replay. Completed side effects
are retained. Group each editing stretch between : commands as one undo step;
formatting retains its independent undo step. Text-only replay retains its
existing single undo unit, including partial failure and navigation-only redo.

These policies supersede the session-only/current-buffer/prompt restrictions in
section 32. The continuation document codec remains unchanged.

## Selection units — T51, 8 December 2026

Matt proposes selection starters choosing a character, word, line or structural
unit, with plain cursor/HJKL movement extending by that unit and Shift movement
fine-tuning character boundaries. Lowercase `w`, then `l`, selects the current
word and the next; `s` plus another key could introduce structural starters such
as `sf` for a function. Matt authorised implementing the character/word/line model
after discussion; structural units remain a future design topic.

Agreed details for the proposed model: Shift fine-tuning retains the original
selection unit. In word mode, plain j/k extend to the word near the same column
on the adjacent line. After fine-tuning inside a word, the next unit movement
first restores the word boundary before subsequent movement adds another word.
Escape leaves selection mode and collapses to the active end. Keep `q` for line
selection, with h/k extending towards the previous line and l/j towards the next.
Move symbol hover to uppercase `Z`, freeing Shift+K while preserving Space k for
pane focus. With no selection, starters select the current unit; changing an
existing selection to a different unit preserves the exact range and anchor.
Matt clarified that repeating the current starter extends forwards: www selects
three words, qqq three lines. Counts extend by that many units; Shift fine-tuning
retains the unit, so the next repeated starter first restores its boundary.
Subsequent movement aligns the active end to the new unit boundary. Structural
units remain open in questions.md. These rules supersede the earlier Normal
movement-clears-selection policy.

Implementation choices for evaluation: W remains an alias of w. Word runs use
the existing Unicode word classification (punctuation is a separate run).
Vertical word selection retains the preferred display column; whitespace chooses
the nearest word on that logical line, ties preferring the preceding word. Empty
lines use the corresponding character position. Selection mode persists through
an empty range until Escape or an operation that collapses selection. Counts on
starters apply to fresh selections and repeats, but not unit switches. Fine-tuned line selections are
characterwise for clipboard operations unless their exact range covers complete
lines. Other navigation keys retain their destinations and extend active ranges.

Continuation v5 stores the unit independently of linewise clipboard treatment.
Versions 1–4 infer Line for linewise selections, Character for other nonempty
ranges and None for empty ranges. All recovered buffers still start in Normal.

## Staged Home and moving line selections — T53, 8 December 2026

Agreed: Normal 0 is equivalent to Home. Successive presses go to the first
non-whitespace character, column 1, then the top of the file. Alt+Left/H undoes
cursor jumps (Matt clarified H; J was a typo). Alt+Up/Down moves line selections
up/down; paragraph/function units will join this operation when implemented.

Delivery choices: Home and 0 share per-view transient stages; coincident targets
still advance the stage. The third stage stays at the editable file start, after
any BOM. Other navigation/edits restart the sequence. Insert Home and Shift+Home
use the same stages; 0 is literal outside Normal, or a count digit after 1–9.
Home's changed destinations enter existing cursor history; Alt+L is the forward
alias alongside Alt+Right. Runtime buffer identities support unnamed targets
without confusing them when buffer indices change; closed unnamed targets fail
without navigating to a different buffer. Stages/identities are not persisted.

MoveSelection is a semantic command, currently supporting complete line ranges.
Without one (T68, Matt, 13 December 2026), Alt+Up/Down moves the caret's line
in Normal and Insert mode, or every line a character selection touches, as one
edit; the caret and selection keep their offsets within the moved lines and the
mode is unchanged. A move rotates the selected block past one or
counted neighbouring lines in a single edit, preserves reversed selection and
the line unit, and does not touch the clipboard. Counts clamp at document edges;
edge no-ops add no history. Internal line endings move with their block, while
the separator between blocks and the final ending stay in their structural
positions, preserving mixed endings and missing final newlines. The terminal
empty line after a final newline is not a movable neighbour. Undo/redo uses the
ordinary caret/history policy; macro persistence includes the new operation.
New structural units remain future work, not part of this implementation.

## Normal bindings — T54, 8 December 2026

Agreed: Normal q replaces Ctrl+Q for snapshot-preserving quit. Ctrl+Q is removed,
including enhanced physical-key reports and legacy byte 17; it does not become
discard-quit. :q! remains explicit. q is ordinary text in Insert and prompts;
modal UI retains ownership. Safe quit still cancels draft recording, preserves
the last completed macro and refuses unsafe exits when checkpointing is unavailable.

v replaces q for line selection, including repetition, counts, unit switching
and Alt+Up/Down movement. y remains copy, x remains cut, p replaces v for paste.
N replaces p for the previous search match; n remains next. These bindings
supersede the earlier key assignments while retaining their semantic operations,
including typed clipboard behaviour and persisted macro compatibility.
