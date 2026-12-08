"""Exercise agreed Normal bindings in Windows ConPTY."""
import argparse
from pathlib import Path
import tempfile
from windows_terminal import Session
from binding_scenarios import run


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='me-bindings-') as temporary:
        run(args.binary.resolve(), Path(temporary), Session)
    print('Windows q snapshot quit, unbound Ctrl+Q, v/y/x/p and n/N checks passed')
