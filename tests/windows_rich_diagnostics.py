"""Check the real Nerd -> Me rich-diagnostic path in Windows ConPTY."""
import argparse
from pathlib import Path
import re
import tempfile
import time
from windows_terminal import Session


def run(binary, source=None):
    with tempfile.TemporaryDirectory(prefix="me-rich-diagnostics-") as folder_name:
        folder = Path(folder_name)
        if source is None:
            source = folder / "main.n"
            source.write_text("main :: fn () {\n    for i in [0 .. 4] {}\n}\n", encoding="utf-8")
        before = source.read_bytes()
        with Session(binary, folder, str(source)) as session:
            deadline = time.monotonic() + 20
            while b"E:1 W:0" not in session.output and time.monotonic() < deadline:
                session.drain(0.1)
            assert b"E:1 W:0" in session.output, bytes(session.output[-3000:])
            start = len(session.output)
            session.send(" dd", 0.5)
            session.send(b"\x1b[F", 0.3)
            session.send(b"\x1b[H", 0.3)
            shown = bytes(session.output[start:])
            # ConPTY compresses runs of unchanged spaces into cursor-forward.
            shown = re.sub(rb"\x1b\[(\d+)C", lambda m: b" " * int(m[1]), shown)
            shown = re.sub(rb"\x1b\[[0-9;?]*[A-Za-z]", b"", shown)
            for expected in (b"Unused local variable", b"This local variable is never read", b"Assigning to a variable", b"prefix the name"):
                assert expected in shown, (expected, shown[-6000:])
            session.send(b"\x1b", 0.2)
            session.quit()
        assert source.read_bytes() == before
    print("Windows ConPTY: complete compiler diagnostic displayed; source unchanged")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    run(args.binary.resolve(), args.source.resolve() if args.source else None)
