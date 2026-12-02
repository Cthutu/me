"""Exercise real ConPTY mouse negotiation and viewport-only wheel scrolling."""
import argparse
from pathlib import Path
import re
import tempfile
from windows_terminal import Session, await_bytes


def run(binary):
    with tempfile.TemporaryDirectory(prefix='me-wheel-') as temporary:
        folder = Path(temporary)
        path = folder / 'wheel.txt'
        original = ''.join(chr(33 + index) * 50 + '\n' for index in range(80))
        path.write_bytes(original.encode())
        with Session(binary, folder, str(path)) as session:
            modes = re.findall(rb'\x1b\[\?([0-9;]+)h', bytes(session.output))
            enabled = {int(mode) for group in modes for mode in group.split(b';')}
            assert 1003 in enabled and 1006 in enabled, ('mouse reporting not enabled', modes)
            session.send('jjjjj')
            start = len(session.output)
            session.send(b'\x1b[<65;5;5M', 0.5)
            output = bytes(session.output[start:])
            assert b'$' * 50 in output, ('wheel did not scroll viewport', output)
            start = len(session.output)
            session.send(b'\x1b[<64;5;5M', 0.5)
            assert b'!' * 50 in bytes(session.output[start:]), 'up wheel did not restore top'
            session.send('iMARK')
            session.send(b'\x13', 0.5)
            expected = original.replace('&' * 50, 'MARK' + '&' * 50).encode()
            await_bytes(path, expected, session)
            session.quit()
    print('Windows mouse reporting, bidirectional viewport scrolling and stationary caret passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    run(parser.parse_args().binary.resolve())
