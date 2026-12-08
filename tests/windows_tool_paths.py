"""PATH resolution regressions for native shims and npm command directories."""
import argparse
from pathlib import Path
import shutil
import tempfile

from windows_terminal import Session
from language_scenarios import await_text


def run(binary, folder):
    node = shutil.which('node')
    assert node, 'Node.js is required for the npm launch regression'
    native = folder / 'native shims'
    prefix = folder / 'global prefix'
    local = folder / 'local/node_modules/.bin'
    hidden = folder / 'unexposed package'
    for directory in (native, prefix, local, hidden):
        directory.mkdir(parents=True)
    shutil.copyfile(node, native / 'prettier.exe')
    script = 'process.stdout.write(JSON.stringify(JSON.parse(require("fs").readFileSync(0,"utf8")), null, 2)+"\\n")'
    for directory, entry in ((prefix, prefix / 'node_modules/prettier/bin/prettier.cjs'),
                             (local, local.parent / 'prettier/bin/prettier.cjs'),
                             (hidden, hidden / 'node_modules/prettier/bin/prettier.cjs')):
        entry.parent.mkdir(parents=True)
        entry.write_text(script, encoding='utf-8')
        if directory != hidden:
            (directory / 'prettier.cmd').write_text('@node placeholder', encoding='utf-8')

    for name, directories, expected, format_file in (
        ('native-first', [native, prefix], str(native) + '/prettier.exe', False),
        ('npm-first', [prefix, native], str(prefix) + '/node_modules/prettier/bin/prettier.cjs', True),
        ('local-bin', [local], str(local) + '/../prettier/bin/prettier.cjs', True),
        ('not-on-path', [hidden], None, False),
    ):
        working = folder / name
        working.mkdir()
        source = working / 'source.json'
        source.write_bytes(b'{"answer":42}')
        path = ';'.join('"' + str(p) + '"' for p in directories) + ';' + str(Path(node).parent)
        with Session(binary, working, str(source), environment_overrides={'PATH': path}) as session:
            if format_file:
                session.command('w')
                from windows_terminal import await_bytes
                await_bytes(source, b'{\n  "answer": 42\n}\n', session)
            session.command('doctor')
            await_text(session, b'ME tooling report')
            session.quit()
        report = next((working / 'home').rglob('snapshot')).read_bytes()
        if expected is None:
            assert b'[MISSING] prettier:' in report
        else:
            line = report.split(b'[FOUND] prettier: ', 1)[1].split(b'\n', 1)[0]
            assert expected.encode() in line, (expected, line)
        print('PASS PATH ' + name, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='me-tool-paths-') as temporary:
        run(args.binary.resolve(), Path(temporary))
