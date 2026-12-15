"""Backtick terminal panes (T63): a real bash in a pseudo-terminal."""
import time

from language_scenarios import await_text


def await_gone(session, value, timeout=10):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if value not in session.rendered_screen():
            return
        session.drain(.1)
    raise AssertionError((value, session.rendered_screen()))


def run(binary, folder, Session):
    notes = folder / 'notes.txt'
    notes.write_bytes(b'notes\n')
    with Session(binary, folder, '-r', notes.name) as session:
        session.send('`', .5)
        await_text(session, b'*terminal*')
        await_text(session, b'INSERT')
        session.send("PS1='ME$ '; cd \"$PWD\"\r", .3)
        # The input line shows the expression; only the shell prints 42x.
        session.send('echo $((6*7))x\r', .3)
        await_text(session, b'\n' + b' ' * 39 + b'\xe2\x94\x8242x')
        await_text(session, b'ME$ echo $((6*7))x')
        # The shell starts in the editor's folder and sees the pane's size.
        session.send('printf "%s:" "${PWD##*/}"; stty size\r', .3)
        await_text(session, folder.name.encode() + b':22 40')
        # SGR colours reach the screen (palette red is 240;113;120).
        session.send("printf '\\033[31mRED\\033[0m\\n'\r", .4)
        await_text(session, b'RED')
        assert b'38;2;240;113;120mR' in session.output or b'38;2;240;113;120m' in session.output
        # Normal mode navigates and copies the read-only transcript.
        session.send(b'\x1b', .3)
        await_text(session, b'NORMAL')
        session.send('x', .2)
        await_text(session, b'read-only')
        session.send('/42x\r', .3)
        session.send('vy', .2)
        session.send(' h', .3)
        session.send('p', .2)
        session.send(b'\x13', .4)
        assert notes.read_bytes() == b'notes\n42x\n', notes.read_bytes()
        # Backtick focuses the existing terminal instead of opening another.
        session.send('`', .3)
        session.command('m nerd')
        await_text(session, b'Terminals cannot change mode')
        session.normal()
        session.send('i', .2)
        session.send('exit 3\r', .5)
        await_gone(session, b'*terminal*')
        await_text(session, b'Shell exited with status 3')
        shown = session.rendered_screen()
        assert shown.count(b'NORMAL') == 1, shown
        # A second terminal can open after the first has gone; quitting keeps
        # it out of continuation.
        session.send('`', .5)
        await_text(session, b'*terminal*')
        session.normal()
        session.quit()
    with Session(binary, folder) as session:
        await_text(session, b'notes.txt')
        shown = session.rendered_screen()
        assert b'*terminal*' not in shown and shown.count(b'NORMAL') == 1, shown
        session.quit()
    print('PASS backtick terminal runs bash, copies its transcript and closes on exit', flush=True)
