"""Real Nerd signature help stays concise and updates its highlighted argument."""
import argparse
from pathlib import Path
import re
import tempfile
import time
from windows_terminal import Session
from language_scenarios import await_text


def await_popup(session, start):
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        text = re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]', b'', bytes(session.output[start:]))
        if b'b: i32' in text:
            assert b'Argument' not in text and b'Signature' not in text
            return
        session.drain(.1)
    raise AssertionError(bytes(session.output[start:]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='me-signature-') as temporary:
        folder = Path(temporary)
        source = folder / 'signature.n'
        source.write_text('add :: fn (a: i32, b: i32) -> i32 { return a + b }\nmain :: fn () {\n    add\n}\n', encoding='utf-8')
        with Session(args.binary.resolve(), folder, str(source)) as session:
            await_text(session, b'LSP')
            start = len(session.output)
            session.send('jjA(')
            await_popup(session, start)
            start = len(session.output)
            session.send('1,')
            await_popup(session, start)
            session.command('q!')
    print('PASS real concise Nerd signature and argument update', flush=True)
