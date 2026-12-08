"""Real language tools and doctor in Windows ConPTY."""
import argparse
from pathlib import Path
import tempfile
from windows_terminal import Session
from language_scenarios import run

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='me-languages-') as temporary:
        run(args.binary.resolve(), Path(temporary), Session)
