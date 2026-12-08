"""Exercise selection units through Windows console keyboard input."""
import argparse
from pathlib import Path
import tempfile
from windows_terminal import Session
from selection_scenarios import run


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='me-selection-') as temporary:
        run(args.binary.resolve(), Path(temporary), Session)
    print('Windows selection units, fine-tuning, continuation and macro replay passed')
