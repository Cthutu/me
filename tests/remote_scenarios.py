"""`me` run inside ME's shell opens files in that ME (T99)."""
import os
import subprocess
import time

from language_scenarios import await_text


def await_file(session, path, timeout=10):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.exists() and path.read_text().endswith('\n'):
            return path.read_text()
        session.drain(.05)
    raise AssertionError((path.name, session.rendered_screen()))


def run(binary, folder, Session):
    (folder / 'notes.txt').write_bytes(b'notes\n')
    nested = folder / 'nested'
    nested.mkdir()
    (nested / 'a b.txt').write_bytes(b'inner\n')
    tools = folder / 'tools'
    tools.mkdir()
    (tools / 'me').symlink_to(binary)
    runtime = folder / 'runtime'
    runtime.mkdir(0o700)
    environment = {
        'PATH': f"{tools}:{os.environ['PATH']}", 'XDG_RUNTIME_DIR': str(runtime),
        'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_NOSYSTEM': '1',
        # ME replaces an editor that would return before the file is written.
        'GIT_EDITOR': 'me',
    }
    for name in ('GIT_AUTHOR', 'GIT_COMMITTER'):
        environment |= {f'{name}_NAME': 'Test', f'{name}_EMAIL': 'test@example.invalid'}
    result = folder / 'result'
    with Session(binary, folder, '-r', 'notes.txt', environment=environment) as session:
        session.send('`', .5)
        await_text(session, b'*terminal*')
        sockets = list(runtime.glob('me-*.sock'))
        assert len(sockets) == 1 and sockets[0].stat().st_mode & 0o777 == 0o600, sockets
        # Relative to the shell's folder, not the editor's.
        session.send("PS1='ME$ '; cd nested; me 'a b.txt'; echo $? > ../result\r", .3)
        assert await_file(session, result) == '0\n'
        await_text(session, b'a b.txt')
        shown = session.rendered_screen()
        assert b'*terminal*' in shown and b'Opened in ME' in shown, shown
        # The file has focus: typing edits it, not the shell.
        session.send('iX', .2)
        session.send(b'\x13', .4)
        assert (nested / 'a b.txt').read_bytes() == b'Xinner\n'
        session.normal()
        # A bare me is refused; git waits for its message to be closed.
        result.unlink()
        session.send('`', .3)
        session.send('cd ..; me; echo $? > result\r', .3)
        assert await_file(session, result) == '2\n'
        result.unlink()
        session.send('clear; git init -q repo; cd repo; git commit -q --allow-empty; echo $? > ../result\r', .5)
        await_text(session, b'repo/.git/COMM')
        await_text(session, b'The shell is waiting')
        assert not result.exists(), 'git did not wait for its message'
        session.send('iSubject', .3)
        session.send(b'\x13', .4)
        session.command('kill')
        assert await_file(session, result) == '0\n'
        subject = subprocess.run(['git', '-C', str(folder / 'repo'), 'log', '-1', '--format=%s'], capture_output=True, text=True)
        assert subject.stdout == 'Subject\n', subject
        session.normal()
        session.quit()
    assert not list(runtime.iterdir()), 'the socket outlived ME'
    # A shell that outlives its ME gets an ordinary editor.
    with Session(binary, folder, 'notes.txt', environment={'ME_SOCKET': str(runtime / 'gone.sock')}) as session:
        await_text(session, b'notes')
        session.quit()
    print("PASS me in ME's shell opens files in the running ME", flush=True)
