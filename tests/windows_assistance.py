"""Real Nerd LSP UI checks in Windows ConPTY."""
import argparse
from pathlib import Path
import tempfile
import time
from windows_terminal import Session


def await_text(session, value, start=0, timeout=25):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if value in session.output[start:]:
            return
        session.drain(.1)
    raise AssertionError((value, bytes(session.output[-6000:])))


def run(binary):
    with tempfile.TemporaryDirectory(prefix='me-assistance-') as temporary:
        folder = Path(temporary)
        source = folder / 'assist.n'
        source.write_text('Point :: plex { value i32 }\nmain :: fn () {\n    point: Point\n    point\n}\n', encoding='utf-8')
        with Session(binary, folder, str(source)) as session:
            await_text(session, b'LSP')
            session.drain(2)
            start = len(session.output)
            session.send('jjjA.')
            await_text(session, b'Completion', start)
            session.send(b'\t')
            session.send(b'\x1b')
            start = len(session.output)
            session.send('hK')
            await_text(session, b'Hover', start)
            session.send(b'\x1b')
            session.send(b'\x13')
            deadline = time.monotonic() + 15
            while b'point.value' not in source.read_bytes() and time.monotonic() < deadline:
                session.drain(.1)
            assert b'point.value' in source.read_bytes(), source.read_bytes()
            session.quit()
        source.write_text('add :: fn (a: i32, b: i32) -> i32 { return a + b }\nmain :: fn () {\n    add\n}\n', encoding='utf-8')
        with Session(binary, folder, str(source)) as session:
            await_text(session, b'LSP')
            session.drain(2)
            start = len(session.output)
            session.send('jjA(')
            await_text(session, b'Signature', start)
            await_text(session, b'Argument', start)
            session.send('1,')
            session.drain(2)
            session.send(b'\x1b')
            session.command('q!')
    print('Windows LSP assistance: member completion acceptance, hover, signature and retrigger passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    run(parser.parse_args().binary.resolve())
