"""Real tool checks shared by Windows ConPTY and Linux PTY runners."""
import time
import re
import os


def await_text(session, value, timeout=40):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        shown = re.sub(rb"\[(\d+)C", lambda match: b" " * int(match[1]), bytes(session.output))
        shown = re.sub(rb"\[[0-9;?]*[A-Za-z]", b"", shown)
        # Linux retained rendering positions fragments separately; stripping
        # cursor movements loses the spaces between words. Prefer its screen.
        if hasattr(session, 'rendered_screen'):
            shown = session.rendered_screen()
        if value.lower() in shown.lower():
            return
        session.drain(.1)
    raise AssertionError((value, bytes(session.output[-5000:])))


def run(binary, folder, Session):
    for suffix, source, expected in [
        ('json', '{"answer":42}', b'{ "answer": 42 }'),
        ('yaml', 'answer:   42\n', b'answer: 42'),
        ('cs', 'public class C{public int Value{get;set;}}', b'public class C\n{'),
    ]:
        working = folder / suffix
        working.mkdir()
        path = working / ('source.' + suffix)
        path.write_text(source, encoding='utf-8')
        if suffix == 'cs':
            (working / 'test.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup></Project>', encoding='utf-8')
        with Session(binary, working, str(path)) as session:
            session.drain(3)
            session.command('w')
            deadline = time.monotonic() + 35
            while time.monotonic() < deadline and expected not in path.read_bytes().replace(b'\r\n', b'\n'):
                session.drain(.1)
            assert expected in path.read_bytes().replace(b'\r\n', b'\n'), (suffix, path.read_bytes(), bytes(session.output[-3000:]))
            session.command('q!')
        print('PASS real formatter ' + suffix, flush=True)
    for suffix, source in [('json', '{"answer": }'), ('yaml', 'value: [one\n'), ('cs', 'public class C { public int X = "wrong"; }')]:
        working = folder / ('diagnostic-' + suffix)
        working.mkdir()
        path = working / ('source.' + suffix)
        path.write_text(source, encoding='utf-8')
        if suffix == 'cs':
            (working / 'test.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup></Project>', encoding='utf-8')
        with Session(binary, working, str(path)) as session:
            session.drain(4)
            session.command('diagnostics')
            await_text(session, {'json': b'Value expected', 'yaml': b'flow sequence', 'cs': b'Cannot implicitly convert'}[suffix], timeout=60)
            session.command('q!')
        print('PASS real diagnostics ' + suffix, flush=True)
    run_ignored_formatter(binary, folder, Session)
    run_semantics_and_doctor(binary, folder, Session)


def run_semantics_and_doctor(binary, folder, Session):
    working = folder / 'csharp-navigation'
    working.mkdir()
    source = working / 'C.cs'
    source.write_text('public class C\n{\n    public int Value;\n    public int Get() => Value;\n}\n', encoding='utf-8')
    (working / 'test.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup></Project>', encoding='utf-8')
    with Session(binary, working, str(source)) as session:
        session.drain(8)
        session.command('4')
        session.send('20lZ')
        await_text(session, b'Hover')
        session.send(b'\x1b')
        session.command('3')
        session.send('15l')
        session.command('rename Renamed')
        await_text(session, b'Renamed', timeout=30)
        session.command('w')
        deadline = time.monotonic() + 15
        while source.read_text(encoding='utf-8').count('Renamed') != 2 and time.monotonic() < deadline:
            session.drain(.1)
        assert source.read_text(encoding='utf-8').count('Renamed') == 2, (source.read_text(encoding='utf-8'), bytes(session.output[-4000:]))
        session.command('q!')
    print('PASS real CSharp hover and rename', flush=True)
    run_doctor(binary, folder, Session)


def run_doctor(binary, folder, Session):
    working = folder / 'doctor'
    working.mkdir()
    source = working / 'keep.txt'
    source.write_text('original content', encoding='utf-8')
    with Session(binary, working, str(source)) as session:
        session.command('doctor')
        await_text(session, b'ME tooling report', timeout=70)
        session.send('i')
        await_text(session, b'read-only')
        session.command('w report.txt')
        await_text(session, b'cannot be saved')
        assert not (working / 'report.txt').exists()
        session.quit()
    snapshot = next((working / 'home').rglob('snapshot'))
    text = snapshot.read_bytes()
    assert b'[PASS] nerd doctor exited with code 0' in text
    for tool in ('nerd', 'ruff', 'vscode-json-language-server', 'yaml-language-server', 'csharp-ls', 'prettier', 'csharpier'):
        assert ('[FOUND] ' + tool + ':').encode() in text
    with Session(binary, working) as session:
        await_text(session, b'ME tooling report')
        session.send('i')
        await_text(session, b'read-only')
        session.command('w! forbidden.txt')
        await_text(session, b'cannot be saved')
        assert not (working / 'forbidden.txt').exists()
        session.send(b'\x17')
        session.command('buffers')
        await_text(session, b'keep.txt')
        assert source.read_text(encoding='utf-8') == 'original content'
        session.quit()
    assert b'ME tooling report' not in snapshot.read_bytes()
    print('PASS real doctor report and original buffer preservation', flush=True)

    working = folder / 'doctor-missing'
    working.mkdir()
    environment = {'PATH': ''}
    options = {'environment_overrides': environment} if os.name == 'nt' else {'environment': environment}
    with Session(binary, working, **options) as session:
        session.command('doctor')
        await_text(session, b'ME tooling report')
        session.quit()
    text = next((working / 'home').rglob('snapshot')).read_bytes()
    assert b'[MISSING] nerd:' in text and b'[FAIL] nerd doctor could not start:' in text
    assert b'[PASS]' not in text
    print('PASS missing tools produce an actionable doctor failure report', flush=True)


def run_ignored_formatter(binary, folder, Session):
    working = folder / 'ignored-format'
    working.mkdir()
    source = working / 'Ignored.cs'
    original = b'public class C{}'
    source.write_bytes(original)
    (working / '.csharpierignore').write_text('Ignored.cs\n', encoding='utf-8')
    with Session(binary, working, str(source)) as session:
        session.command('w')
        await_text(session, b'returned empty output')
        assert source.read_bytes() == original
        session.command('q!')
    print('PASS ignored formatter output cannot erase source', flush=True)
