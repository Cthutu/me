# Language tools and doctor

## sjasmplus Z80/Z80N

Assembly files ending in `.s`, `.asm`, `.z80` or `.inc` automatically use the
combined Z80/Z80N mode, including uppercase extensions. Use `:m z80` for other
filenames or `:m text` to override an assembly-looking filename; `:m auto`
restores automatic recognition. The selection survives editor continuation.

Instructions (including Z80N), directives, macro calls, labels, registers,
condition codes, numeric literals, strings and comments are coloured. Nested
`/* ... */` comments are tracked across lines; embedded `LUA` blocks remain
opaque until `ENDLUA`. Highlighting does not validate assembler syntax.

Tab inserts spaces to column 17 for mnemonics, then 25 for operands, then
continues at eight-column stops. Enter after a column-one label starts at
column 17; existing instruction indentation is preserved. Lua uses ordinary
eight-column stops. F5/F7 continue using the project's `just run` / `just build`
recipes. No Z80 formatter or language server is launched, and saves preserve
source bytes and line endings apart from your edits.

JSON (`.json`), YAML (`.yaml`/`.yml`) and C# (`.cs`/`.csx`) have incremental
lexical highlighting. JSON/YAML default to two-space indentation, C# to four.
JSON/C# use paired-brace indentation and string/comment-aware brace matching;
YAML continues mapping indentation and sequence markers. Validation comes from
the language server. C# interpolated strings include their expressions in the
string colour. JSONC is not claimed.

XML mode (T87) covers `.xml` and the MSBuild/.NET XML formats `.csproj`,
`.vcxproj`, `.props`, `.targets`, `.resx`, `.xaml`, `.config` and `.nuspec`,
matched case-insensitively; `:m xml` selects it for any other file. Tag names,
attribute names, attribute values, `&...;` references, comments, CDATA and
`<?...?>`/`<!...>` declarations are highlighted, including comments, values and
tags that span lines. Indentation defaults to two spaces. Enter after a start
tag indents one level (not after `/>`, an end tag or a comment), and Enter
between `<a>` and `</a>` puts the end tag on its own line. Typing `/` straight
after `<` completes the innermost open element, `</name>`; when the `<` begins
the line, the line also takes that element's indentation. Nothing is inserted
as you type a start tag. There is no XML language server, so no validation.

XML formatting runs prettier with `@prettier/plugin-xml`. Prettier 3 finds
plugins by name only in the working folder, so ME passes the plugin's entry file
when it finds a global install beside a PATH folder (the npm prefix on Windows,
`prefix/lib/node_modules` on Linux, or `node_modules/.bin`), and the package name
otherwise, which suits a plugin installed in the project. ME asks for
`--xml-whitespace-sensitivity=preserve`, which re-indents tags but keeps text
content exactly (the plugin's default, `strict`, never re-indents);
`--config-precedence=prefer-file` lets a project's `.prettierrc` override it.

| Language | Language server | Formatter |
| --- | --- | --- |
| JSON | vscode-json-language-server | prettier |
| YAML | yaml-language-server | prettier |
| C# | csharp-ls | csharpier |
| XML | — | prettier with @prettier/plugin-xml |

These optional executable tools are not libraries linked into ME. Install Node.js
and a suitable .NET SDK, then install the tools:

```text
npm install -g vscode-langservers-extracted yaml-language-server prettier
npm install -g @prettier/plugin-xml
dotnet tool install -g csharp-ls
dotnet tool install -g csharpier
```

Put the npm global executable prefix and .NET global tool directory on PATH.
ME searches its inherited PATH in order. Windows accepts native executable shims
(including mise) and launches known npm command scripts through Node, supporting
both global prefixes and node_modules/.bin directories. Linux uses executable
commands on PATH. No separate mise configuration lookup is performed. Launch ME
from an environment containing the tools or shims; restart after changing PATH.
On the validation machine csharp-ls 0.29.0 failed installation
(missing DotnetToolSettings.xml);
0.28.0 installed with `--version 0.28.0`. This is an upstream package issue.

Servers provide diagnostics and advertised completion, hover, signature and
definition features. Existing controls apply: Z hover, Tab completion, F12
definition, `:diagnostics` and `:lsp-restart`. C# uses the existing checked rename
flow. Start ME in the project/solution folder for C# project discovery; a lone
`.csx` file need not have project semantic information. Versioned stale diagnostic
publications are rejected; servers omitting versions cannot offer that guarantee.

Large source files use bounded full-content LSP snapshots: up to 16 MiB of
encoded JSON per message and a 32 MiB outgoing queue. JSON escaping counts
against the message limit. Oversized documents and documents beyond the
32-document provider limit report a local exclusion; the provider continues
serving supported documents. Shrinking an excluded document retries it.
Oversized incoming messages are drained and reported without stopping the
server. Queue pressure defers document snapshots until output drains.
`:diagnostics` and `:lsp-log` show limit notices; see [design.md](design.md) for
parser, diagnostic-storage and other presentation bounds.

Formatting on save uses the destination filename for configuration lookup, feeds
unsaved text to the formatter and retains revision/conflict checks and the
undoable format edit. Missing or failed formatters leave the file unsaved.
Empty output for non-empty input also stops the save: CSharpier can return empty
output for an ignored path. ME never interprets that as permission to erase text.

## Doctor

`:doctor` checks language tools and runtimes, resolves executable paths, and runs
`nerd doctor` in the background with a 60-second limit. It opens or refreshes
the reusable `*doctor*` buffer in Doctor mode. FOUND means located; PASS means
the Nerd probe succeeded.
Missing optional tools and failed probes have distinct colours. Both output
streams are captured and terminal escape sequences are stripped. Search and copy
the report with ordinary commands; existing source buffers are preserved.
Reports are read-only and cannot be saved, including forced saves. Space b k and
`:kill` close them immediately without an unsaved-work prompt; save-all skips them.
Doctor never installs tools or changes configuration. Report text participates
in snapshots; Doctor presentation and read-only/non-savable restrictions survive
recovery. Snapshot version 6 retains compatibility with versions 1–5.

References: [JSON server](https://github.com/hrsh7th/vscode-langservers-extracted),
[YAML server](https://github.com/redhat-developer/yaml-language-server),
[C# server](https://github.com/razzmatazz/csharp-language-server),
[CSharpier CLI](https://csharpier.com/docs/CLI).
