"""ConPTY clipboard regression; preserve text-only clipboard, skip other formats."""
import argparse
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
import tempfile
from windows_terminal import Session, await_bytes

u = c.WinDLL("user32", use_last_error=True)
k = c.WinDLL("kernel32", use_last_error=True)
def api(lib, name, result, *args):
    f = getattr(lib, name); f.restype = result; f.argtypes = args
    return f
open_clip = api(u, "OpenClipboard", w.BOOL, w.HWND)
close_clip = api(u, "CloseClipboard", w.BOOL)
empty = api(u, "EmptyClipboard", w.BOOL)
get = api(u, "GetClipboardData", w.HANDLE, w.UINT)
put = api(u, "SetClipboardData", w.HANDLE, w.UINT, w.HANDLE)
enum = api(u, "EnumClipboardFormats", w.UINT, w.UINT)
alloc = api(k, "GlobalAlloc", w.HANDLE, w.UINT, c.c_size_t)
lock = api(k, "GlobalLock", c.c_void_p, w.HANDLE)
unlock = api(k, "GlobalUnlock", w.BOOL, w.HANDLE)
free = api(k, "GlobalFree", w.HANDLE, w.HANDLE)
create = api(u, "CreateWindowExW", w.HWND, w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD,
             c.c_int, c.c_int, c.c_int, c.c_int, w.HWND, w.HMENU, w.HINSTANCE, c.c_void_p)
destroy = api(u, "DestroyWindow", w.BOOL, w.HWND)
owner = None

def read():
    assert open_clip(owner), "Clipboard busy"
    try:
        h = get(13)
        if not h: return None
        ptr = lock(h)
        assert ptr
        try: return c.wstring_at(ptr)
        finally: unlock(h)
    finally: close_clip()

def write(text):
    assert open_clip(owner), "Clipboard busy"
    try:
        assert empty()
        if text is None: return
        raw = (text + "\0").encode("utf-16-le")
        h = alloc(2, len(raw)); assert h
        ptr = lock(h); assert ptr
        c.memmove(ptr, raw, len(raw)); unlock(h)
        if not put(13, h):
            free(h)
            raise AssertionError("SetClipboardData failed")
    finally: close_clip()

def run(binary):
    global owner
    owner = create(0, "STATIC", "ME clipboard test", 0, 0, 0, 0, 0, None, None, None, None)
    assert owner
    try:
        assert open_clip(owner)
        formats = []
        try:
            f = enum(0)
            while f:
                formats.append(f); f = enum(f)
        finally: close_clip()
        if any(f not in (1, 7, 13, 16) for f in formats):
            raise SystemExit("Skipped: clipboard contains non-text formats; preserved unchanged")
        original = read()
        try:
            with tempfile.TemporaryDirectory(prefix="me-clipboard-") as d:
                folder = Path(d); path = folder / "sample.txt"
                path.write_bytes(b"alpha beta\n")
                with Session(binary, folder, "sample.txt") as s:
                    s.drain(1)
                    assert b"?missing" not in s.output
                    s.send("qy", 0.5)
                    assert read() == "alpha beta\n", "ME copy did not export the selected line"
                    write("outside \u2603")
                    s.send("v", 0.5)
                    s.send(b"\x13", 0.5)
                    await_bytes(path, "outside \u2603".encode(), s)
                    assert b"NONE" not in s.output and b"LF" in s.output
                    s.quit()
                fresh = folder / "new.txt"
                with Session(binary, folder, "new.txt") as s:
                    s.drain(1)
                    assert b"NONE" not in s.output and b"LF" in s.output
                    s.send("ifirst\rsecond")
                    s.send(b"\x13", 0.5)
                    await_bytes(fresh, b"first\nsecond", s)
                    s.quit()
        finally:
            # Do not overwrite a new clipboard selection made by the user.
            if read() in ("outside \u2603", "alpha beta\n", original): write(original)
    finally: destroy(owner)
    print("Windows clipboard Unicode copy/paste, relative open and LF-default tests passed")

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--binary", type=Path, required=True)
    run(p.parse_args().binary.resolve())
