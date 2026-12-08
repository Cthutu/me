"""Exercise Home history and moving line selections using Windows ConPTY."""
import argparse
from pathlib import Path
import tempfile
from windows_terminal import Session
from home_line_scenarios import run


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='me-home-lines-') as temporary:
        run(args.binary.resolve(), Path(temporary), Session)
    print('Windows staged Home, jump history and line movement/undo/macro checks passed')
