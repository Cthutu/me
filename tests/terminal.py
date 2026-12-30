#!/usr/bin/env python3
"""Linux PTY integration checks. Core unit tests remain native Nerd tests."""
import argparse
import fcntl
import os
from pathlib import Path
import pty
import re
import select
import shutil
import signal
import struct
import subprocess
import tempfile
import termios
import time


class Session:
    def __init__(self, binary, folder, *arguments, environment=None):
        self.master, slave = pty.openpty()
        self.original_attributes = termios.tcgetattr(self.master)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        home = folder / "home"
        home.mkdir(exist_ok=True)
        self.output = bytearray()
        # A suite run from ME's own shell must not talk to that ME.
        inherited = {name: value for name, value in os.environ.items() if name not in ("ME_SOCKET", "GIT_EDITOR")}
        self.process = subprocess.Popen(
            [str(binary), *arguments], cwd=folder, stdin=slave, stdout=slave,
            stderr=slave, start_new_session=True,
            env={**inherited, "HOME": str(home), "TERM": "xterm-256color", **(environment or {})},
        )
        os.close(slave)
        self.drain(0.25)

    def rendered_screen(self):
        return screen(self)

    def drain(self, seconds=0.12):
        finish = time.monotonic() + seconds
        start = len(self.output)
        while time.monotonic() < finish:
            if select.select([self.master], [], [], 0.015)[0]:
                try:
                    chunk = os.read(self.master, 65536)
                except OSError:
                    break
                if not chunk:
                    break
                self.output.extend(chunk)
        return bytes(self.output[start:])

    def send(self, text, seconds=0.12):
        os.write(self.master, text.encode() if isinstance(text, str) else text)
        return self.drain(seconds)

    def normal(self):
        # Escape precedence is prompt, message, Insert, then selection/count.
        for _ in range(3):
            # Linux std.term currently rounds its 25 ms escape timeout to a
            # 100 ms termios tick. Do not accidentally send an Alt sequence.
            self.send(b"\x1b", 0.15)

    def command(self, command):
        self.normal()
        return self.send(":" + command + "\r", 0.18)

    def quit(self, command="q"):
        self.command(command)
        self.wait()

    def wait(self):
        finish = time.monotonic() + 4
        while self.process.poll() is None and time.monotonic() < finish:
            self.drain(0.04)
        assert self.process.poll() == 0, (self.process.poll(), bytes(self.output[-2000:]))
        self.drain(0.04)
        assert b"\x1b[?1049l" in self.output, "alternate screen was not restored"
        assert termios.tcgetattr(self.master) == self.original_attributes, "raw terminal attributes leaked"
        self.close()

    def close(self):
        if self.process.poll() is None:
            self.process.kill()
            self.process.wait()
        if self.master >= 0:
            os.close(self.master)
            self.master = -1

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def startup_modes(binary, folder):
    first = folder / "one.txt"
    second = folder / "two.txt"
    third = folder / "three.txt"
    for path in [first, second, third]:
        path.write_text(path.name)
    with Session(binary, folder) as session:
        session.send('iold unnamed work')
        session.quit()
    snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
    assert b"old unnamed work" in snapshot.read_bytes()
    with Session(binary, folder, first.name, second.name) as session:
        session.send(",")
        shown = screen(session)
        assert b"2/2" in shown and b"[unnamed]" not in shown, shown
        session.send(b"\x1b", 0.15)
        session.quit()
    assert b"old unnamed work" not in snapshot.read_bytes()
    with Session(binary, folder) as session:
        session.send(",")
        assert b"2/2" in screen(session), "bare me did not restore continuation"
        session.send(b"\x1b", 0.15)
        session.quit()
    with Session(binary, folder, "+" + third.name, "+" + first.name) as session:
        session.send("iT")
        session.send(b"\x13")
        assert third.read_bytes() == b"Tthree.txt", "+files did not display the first added path"
        session.send(",")
        assert b"3/3" in screen(session), "+files dropped recovered buffers or duplicated paths"
        session.send(b"\x1b", 0.15)
        session.quit()
    previous = snapshot.read_bytes()
    for arguments in [[first.name, "+" + second.name], ["-r", "+" + first.name], ["+"]]:
        result = subprocess.run([str(binary), *arguments], cwd=folder, capture_output=True)
        assert result.returncode == 2, (arguments, result.stderr)
        assert snapshot.read_bytes() == previous, "invalid CLI arguments erased continuation"
    (folder / "+literal").write_bytes(b"LITERAL")
    with Session(binary, folder, "++literal") as session:
        session.send("iL")
        session.send(b"\x13")
        assert (folder / "+literal").read_bytes() == b"LLITERAL"
        session.quit()
    # Failed +opens retain the recovered workspace; plain failed opens erase it.
    with Session(binary, folder, "+.", "+home") as session:
        assert session.process.poll() is None
        session.normal()
        session.send(",")
        assert b"4/4" in screen(session)
        session.send(b"\x1b", 0.15)
        session.quit()
    with Session(binary, folder, ".", "home") as session:
        assert session.process.wait(timeout=3) == 2
    assert not snapshot.exists(), "plain filenames did not erase the old snapshot"
    # Never continue silently when the owned snapshot cannot be erased.
    snapshot.mkdir()
    with Session(binary, folder, first.name, second.name) as session:
        assert session.process.wait(timeout=3) == 2
        assert b"Cannot erase" in session.output
        assert termios.tcgetattr(session.master) == session.original_attributes
    snapshot.rmdir()


def cli_files(binary, folder):
    first = folder / "first.txt"
    second = folder / "second file.txt"
    new = folder / "new.txt"
    first.write_bytes(b"FIRST")
    second.write_bytes(b"SECOND")
    (folder / "alias").symlink_to(first.name)
    with Session(binary, folder, "-r", first.name, second.name, "alias", first.name, new.name) as session:
        session.send("iA")
        session.send(b"\x13")
        assert first.read_bytes() == b"AFIRST", "CLI did not display the first argument"
        assert second.read_bytes() == b"SECOND" and not new.exists()
        session.send(",")
        assert b"3/3" in screen(session), "CLI aliases created duplicate buffers"
        session.send("second\r")
        session.send("iB")
        session.send(b"\x13")
        assert second.read_bytes() == b"BSECOND", "second CLI file was not loaded"
        session.send(",new\r")
        session.send("iN")
        session.send(b"\x13")
        assert new.read_bytes() == b"N", "missing CLI file was not a named buffer"
        session.quit()
    snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
    with Session(binary, folder, "+" + second.name, "+" + first.name) as session:
        session.send(b"\x1b[H")
        session.send("iR")
        session.send(b"\x13")
        assert second.read_bytes() == b"RBSECOND", "restored buffers overrode first CLI argument"
        session.send(",")
        assert b"3/3" in screen(session), "CLI dropped recovered buffers or duplicated paths"
        session.send(b"\x1b", 0.15)
        session.quit()
    (folder / "invalid.bin").write_bytes(b"\xff")
    with Session(binary, folder, "-r", "invalid.bin", ".") as session:
        assert session.process.wait(timeout=3) == 2, bytes(session.output)
        assert b"not valid UTF-8" in session.output and b"non-regular" in session.output
        assert termios.tcgetattr(session.master) == session.original_attributes
    assert not snapshot.exists(), "explicit reset did not erase recovery"
    # Try every argument despite failures, including when the first one fails.
    with Session(binary, folder, "-r", ".", first.name, "invalid.bin", second.name) as session:
        assert b"non-regular" in session.output and b"not valid UTF-8" in session.output
        session.send(b"\x1b[H")
        session.send("iS")
        session.send(b"\x13")
        assert first.read_bytes() == b"SAFIRST", "first successful CLI path was not displayed"
        session.send(",")
        assert b"2/2" in screen(session), "a failed argument stopped later files opening"
        session.send(b"\x1b", 0.15)
        session.quit()
    home_file = folder / "home/home file.txt"
    home_file.write_bytes(b"HOME")
    raw = b"raw\xff.txt"
    with open(os.fsencode(folder) + b"/" + raw, "wb") as stream:
        stream.write(b"RAW")
    with Session(binary, folder, "-r", "~/home file.txt", raw) as session:
        session.send("iH")
        session.send(b"\x13")
        assert home_file.read_bytes() == b"HHOME"
        session.send(",raw\riR")
        session.send(b"\x13")
        with open(os.fsencode(folder) + b"/" + raw, "rb") as stream:
            assert stream.read() == b"RRAW", "CLI changed raw filename bytes"
        session.quit()
    rejected = subprocess.run([str(binary), first.name, "--unknown", second.name],
                              cwd=folder, capture_output=True)
    assert rejected.returncode == 2 and b"[filename ...]" in rejected.stderr


def normal_quit(binary, folder):
    path = folder / "unsaved.txt"
    with Session(binary, folder, "-r", path.name) as session:
        session.send("iunsaved")
        session.send(b"\x11")
        assert session.process.poll() is None
        session.normal()
        session.send("q")
        session.wait()
    assert not path.exists(), "Normal q saved the backing file"
    with Session(binary, folder) as session:
        assert b"unsaved" in screen(session), "Normal q did not checkpoint unsaved edits"
        session.send(b"\x1b[113;5:3u")
        assert session.process.poll() is None, "Ctrl+Q release quit the editor"
        session.send(b"\x1b[H[iA")
        session.normal()
        session.send("]")
        session.send("[iB")
        session.send(b"\x1b[113;5;17u\x1b[113;5:3u")
        assert session.process.poll() is None
        session.normal()
        session.send("q")
        session.wait()
    with Session(binary, folder) as session:
        assert b"ABunsaved" in screen(session), screen(session)
        session.send(",")
        session.send(b"\x11")
        assert session.process.poll() is None
        session.normal()
        session.send("q")
        session.wait()
    with Session(binary, folder) as session:
        assert b"ABunsaved" in screen(session)
        session.send(":e unfinished")
        session.send(b"\x11")
        assert session.process.poll() is None
        session.normal()
        session.send("q")
        session.wait()
    assert not path.exists() and not (folder / "unfinished").exists()


def recovery(binary, folder):
    path = folder / "note.txt"
    with Session(binary, folder, "-r", "note.txt") as session:
        session.send('ione')
        session.quit()
    assert not path.exists(), "quit must not write an unsaved backing file"
    with Session(binary, folder) as session:
        assert b"NORMAL" in session.output
        session.send(b"\x1a")  # undo one character, not the Insert session
        session.send(b"\x13")
        assert path.read_bytes() == b"on"
        session.send(b"\x12")  # redo survives a successful save
        session.quit("q!")
    assert path.read_bytes() == b"on", "q! must never undo a disk write"
    with Session(binary, folder, "+note.txt") as session:
        session.send(b"\x12")
        session.send(b"\x13")
        assert path.read_bytes() == b"on", "discarded buffer history reappeared"
        session.quit()


def unnamed_discard(binary, folder):
    with Session(binary, folder, "-r") as session:
        session.send('irecovered')
        session.quit()
    with Session(binary, folder) as session:
        session.quit("q!")
    snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
    assert b"recovered" not in snapshot.read_bytes(), "q! retained recovered unsaved work"
    with Session(binary, folder, "-r") as session:
        session.send('idiscard-me')
        session.quit("q!")
    snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
    assert b"discard-me" not in snapshot.read_bytes()
    with Session(binary, folder) as session:
        session.send('ifresh')
        session.send(b"\x13")
        session.send("fresh.txt\r")
        assert (folder / "fresh.txt").read_bytes() == b"fresh"
        session.quit()


def buffer_kill(binary, folder):
    path = folder / "saved.txt"
    path.write_bytes(b"saved")
    with Session(binary, folder, "-r", "saved.txt") as session:
        session.command("kill")
        assert path.read_bytes() == b"saved"
        session.send('irecovered')
        session.quit()
    with Session(binary, folder) as session:
        session.command("kill")
        await_screen(session, b"Discard unsaved changes")
        session.send("n")
        assert session.process.poll() is None
        session.send(b"\x13")
        session.send("retained.txt\r")
        assert (folder / "retained.txt").read_bytes() == b"recovered", "refused kill changed content"
        session.send("i!")
        session.command("kill!")
        session.send(b"\x1a")
        session.send("ifresh")
        session.send(b"\x13")
        session.send("fresh.txt\r")
        assert (folder / "fresh.txt").read_bytes() == b"fresh", "text undo resurrected a killed buffer"
        assert (folder / "retained.txt").read_bytes() == b"recovered"
        session.command("kill")
        session.quit()
    with Session(binary, folder) as session:
        assert b"NORMAL" in session.output
        session.send('inew')
        session.send(b"\x13")
        session.send("new.txt\r")
        assert (folder / "new.txt").read_bytes() == b"new", "killed buffer reappeared from continuation"
        session.quit()


def fidelity(binary, folder):
    path = folder / "mixed.txt"
    content = b"\xef\xbb\xbf\talpha\r\nbeta\nlast"
    path.write_bytes(content)
    path.chmod(0o640)
    before = path.stat()
    with Session(binary, folder, "-r", "mixed.txt") as session:
        session.command("w")
        after = path.stat()
        assert path.read_bytes() == content
        assert (after.st_ino, after.st_mtime_ns) == (before.st_ino, before.st_mtime_ns), "unchanged :w wrote the file"
        session.command("ww")
        assert path.read_bytes() == content
        assert path.stat().st_ino != before.st_ino
        session.send("iX")
        session.send(b"\x13")
        assert path.read_bytes() == b"\xef\xbb\xbfX\talpha\r\nbeta\nlast", "BOM, tabs or mixed endings changed"
        assert path.stat().st_mode & 0o777 == 0o640
        session.quit()
    invalid = folder / "invalid.txt"
    invalid.write_bytes(b"\xff\xfe\x00")
    with Session(binary, folder, "-r", "invalid.txt") as session:
        assert session.process.wait(timeout=3) == 2
        assert b"UTF-8" in session.output
    assert invalid.read_bytes() == b"\xff\xfe\x00"
    # Explicit reset erases old continuation even if opening the file fails.
    with Session(binary, folder) as session:
        assert b"mixed.txt" not in screen(session)
        assert b"[unnamed]" in screen(session)
        session.quit()


def external_files(binary, folder):
    path = folder / "external.txt"
    path.write_bytes(b"old")
    with Session(binary, folder, "-r", "external.txt") as session:
        replacement = folder / "replacement"
        replacement.write_bytes(b"new\ntext")
        replacement.replace(path)
        session.drain(0.95)
        session.send(b"\x1a")
        session.send(b"\x13")
        assert path.read_bytes() == b"old", "external reload was not one undoable edit"
        session.quit()
    path.write_bytes(b"disk")
    with Session(binary, folder, "-r", "external.txt") as session:
        session.send("iuser")
        path.write_bytes(b"outside")
        session.drain(0.9)
        assert b"!conflict" in session.output
        session.send(b"\x13")
        assert path.read_bytes() == b"outside", "ordinary save overwrote an external conflict"
        session.command("ww")
        assert path.read_bytes() == b"outside", ":ww bypassed conflict protection"
        session.command("w!")
        assert path.read_bytes() == b"userdisk"
        session.quit()
    path.write_bytes(b"retained")
    with Session(binary, folder, "-r", "external.txt") as session:
        path.unlink()
        session.drain(0.75)
        session.quit()
    assert not path.exists(), "quit recreated an externally deleted file"
    with Session(binary, folder) as session:
        session.send(b"\x13")
        assert path.read_bytes() == b"retained"
        session.quit()
    with Session(binary, folder, "-r", "external.txt") as session:
        path.unlink()
        session.drain(0.6)
        path.write_bytes(b"reappeared")
        session.drain(0.9)
        session.send(b"\x1a")
        session.send(b"\x13")
        assert path.read_bytes() == b"retained", "reappearance did not use reload/history policy"
        session.quit()


def save_as_confirmation(binary, folder):
    home = folder / "home"
    home.mkdir()
    source = folder / "source.txt"
    targets = (("target.txt", folder / "target.txt"),
               ("~/target.txt", home / "target.txt"),
               (str(folder / "absolute name.txt"), folder / "absolute name.txt"))
    for argument, target in targets:
        source.write_bytes(b"SOURCE")
        target.write_bytes(b"OLD")
        with Session(binary, folder, "-r", source.name) as session:
            session.send("iNEW")
            session.command("w " + argument)
            shown = screen(session)
            assert b"exists - save?" in shown, shown
            assert target.read_bytes() == b"OLD" and source.read_bytes() == b"SOURCE"
            session.send(b"x\r\x0e\x1b[121;5;121u")  # Other/modified keys cannot approve or edit.
            assert target.read_bytes() == b"OLD"
            session.send("n")
            assert b"Save cancelled" in screen(session)
            session.send(b"\x13")
            assert source.read_bytes() == b"NEWSOURCE", "N changed buffer association"
            session.command("w " + argument)
            session.send(b"\x1b[121;1:3u")  # A release alone cannot approve.
            assert target.read_bytes() == b"OLD"
            session.send(b"\x1b[121;1;121u\x1b[121;1:3u")
            assert target.read_bytes() == b"NEWSOURCE"
            session.normal()
            session.send("iZ")
            session.send(b"\x13")
            assert b"Z" in target.read_bytes() and source.read_bytes() == b"NEWSOURCE"
            session.quit()
    # A cancelled unnamed save stays unnamed; Tab completion also reaches the prompt.
    target = home / "existing.txt"
    target.write_bytes(b"OLD")
    with Session(binary, folder, "-r") as session:
        session.send('iUNNAMED')
        session.command("w ~/exis\t")
        assert b"exists - save?" in screen(session), screen(session)
        session.send(b"\x1b", 0.15)
        session.send(b"\x13")
        assert b":w " in screen(session), "Escape associated an unnamed buffer"
        session.send("new.txt\r")
        assert (folder / "new.txt").read_bytes() == b"UNNAMED"
        assert target.read_bytes() == b"OLD"
        session.command("ww ~/existing.txt")
        assert b"exists - save?" in screen(session)
        session.send("Y")
        assert target.read_bytes() == b"UNNAMED"
        session.command("w ~/existing.txt")  # Same backing file needs no confirmation.
        assert b"exists - save?" not in screen(session)
        session.quit()


def save_as_changed_target(binary, folder):
    source = folder / "source.txt"
    source.write_bytes(b"SOURCE")
    target = folder / "target.txt"
    target.write_bytes(b"OLD")
    with Session(binary, folder, "-r", source.name) as session:
        for change in ("edit", "replace", "remove"):
            target.write_bytes(b"OLD")
            session.command("w target.txt")
            assert b"exists - save?" in screen(session)
            if change == "edit":
                target.write_bytes(b"EXTERNAL")
            elif change == "replace":
                replacement = folder / "replacement.txt"
                replacement.write_bytes(b"OLD")
                replacement.replace(target)
            else:
                target.unlink()
            session.send("y")
            assert b"since confirmation" in screen(session), screen(session)
            assert (not target.exists()) if change == "remove" else target.read_bytes() == (b"EXTERNAL" if change == "edit" else b"OLD")
            assert source.read_bytes() == b"SOURCE"
        first = folder / "first.txt"
        second = folder / "second.txt"
        first.write_bytes(b"FIRST")
        second.write_bytes(b"SECOND")
        link = folder / "link.txt"
        link.symlink_to(first.name)
        session.command("w link.txt")
        link.unlink()
        link.symlink_to(second.name)
        session.send("Y")
        assert b"since confirmation" in screen(session)
        assert first.read_bytes() == b"FIRST" and second.read_bytes() == b"SECOND"
        session.command("w link.txt")
        session.send("y")
        assert link.is_symlink() and second.read_bytes() == b"SOURCE"
        alias = folder / "alias.txt"
        alias.symlink_to(link.name)
        session.command("w alias.txt")
        assert b"exists - save?" not in screen(session), "same inode prompted"
        session.quit()


def save_as_changed_source(binary, folder):
    source = folder / "source.txt"
    target = folder / "target.txt"
    source.write_bytes(b"SOURCE")
    target.write_bytes(b"OLD")
    with Session(binary, folder, "-r", source.name) as session:
        session.command("w target.txt")
        source.write_bytes(b"EXTERNAL")
        session.drain(1.2)
        assert b"exists - save?" in screen(session), "external reload hid confirmation"
        session.send("Y")
        assert b"Buffer changed since confirmation" in screen(session), screen(session)
        assert target.read_bytes() == b"OLD"
        session.quit()


def save_as_quit(binary, folder):
    target = folder / "existing.txt"
    target.write_bytes(b"OLD")
    with Session(binary, folder, "-r") as session:
        session.send('iNEW')
        session.command("wq")
        session.send("existing.txt\r")
        assert b"exists - save?" in screen(session)
        session.send("N")
        assert session.process.poll() is None and target.read_bytes() == b"OLD"
        session.command("wq")
        session.send("existing.txt\r")
        session.send("Y")
        session.wait()
        assert target.read_bytes() == b"NEW"


def symlinks_and_save_as(binary, folder):
    target = folder / "target.txt"
    target.write_bytes(b"target")
    target.chmod(0o660)
    os.setxattr(target, "user.me-test", b"attribute bytes\x00unchanged")
    identity = (target.stat().st_uid, target.stat().st_gid)
    acl = struct.pack("<I", 2) + b"".join(
        struct.pack("<HHI", tag, permissions, identifier)
        for tag, permissions, identifier in [(1, 6, 0xffffffff), (2, 4, 65534),
                                              (4, 6, 0xffffffff), (16, 6, 0xffffffff),
                                              (32, 0, 0xffffffff)]
    )
    os.setxattr(target, "system.posix_acl_access", acl)
    long_name = folder / ("a" * 250)
    long_name.write_bytes(b"long")
    link = folder / "link.txt"
    link.symlink_to("target.txt")
    other = folder / "other.txt"
    other.write_bytes(b"unrelated")
    with Session(binary, folder, "-r", "link.txt") as session:
        session.send("iedit")
        session.send(b"\x13")
        assert link.is_symlink() and target.read_bytes() == b"edittarget"
        assert target.stat().st_mode & 0o777 == 0o660
        assert (target.stat().st_uid, target.stat().st_gid) == identity
        assert os.getxattr(target, "user.me-test") == b"attribute bytes\x00unchanged"
        assert os.getxattr(target, "system.posix_acl_access") == acl
        session.command("w other.txt")
        assert other.read_bytes() == b"unrelated"
        session.command("w! other.txt")
        assert other.read_bytes() == b"edittarget"
        session.normal()
        session.send("iZ")
        session.send(b"\x13")
        assert other.read_bytes() == b"editZtarget"
        assert target.read_bytes() == b"edittarget", "save-as failed to reassociate"
        session.command("w missing-directory/file")
        session.send(b"\x13")
        assert other.read_bytes() == b"editZtarget"
        session.quit()
    with Session(binary, folder, "-r", long_name.name) as session:
        session.send("iX")
        session.send(b"\x13")
        assert long_name.read_bytes() == b"Xlong", "valid long filenames must not overflow temporary names"
        session.quit()
    (folder / "outside/nested").mkdir(parents=True)
    (folder / "jump").symlink_to("outside/nested", target_is_directory=True)
    chosen = folder / "outside/chosen.txt"
    chosen.write_bytes(b"right")
    wrong = folder / "chosen.txt"
    wrong.write_bytes(b"wrong")
    with Session(binary, folder, "-r", "jump/../chosen.txt") as session:
        session.send("iX")
        session.send(b"\x13")
        assert chosen.read_bytes() == b"Xright", "lexical dot removal ignored symlink resolution"
        assert wrong.read_bytes() == b"wrong"
        session.quit()
    with Session(binary, folder, "+outside/chosen.txt") as session:
        session.command("buffers")
        response = session.command("buffer 2")
        # Dirty-cell output can omit unchanged spaces between these words.
        assert b"buffer;" in response, "CLI alias duplicated a recovered buffer"
        session.quit()


def search_origins(binary, folder):
    path = folder / "origins.txt"
    original = b"term term"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send(b"\x1b[C" * 5)
        session.send("//term\r")
        session.send("iX")
        session.send(b"\x13")
        assert path.read_bytes() == b"Xterm term", "//term did not search from the beginning"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original
        session.normal()
        session.send(b"\x1b[C" * 5)
        session.send("/term\r")
        session.send("iY")
        session.send(b"\x13")
        assert path.read_bytes() == b"term Yterm", "/term lost current-caret search origin"
        session.send(b"\x1a\x13")
        session.normal()
        session.send("//term/X\r")
        session.send(b"\x13")
        assert path.read_bytes() == b"X X"
        session.send(b"\x1a\x13")
        session.normal()
        session.send("//term/Y/c\r")
        session.send("nA")
        session.send(b"\x13")
        assert path.read_bytes() == b"term Y"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original
        session.quit()
    path = folder / "escaped-origin.txt"
    path.write_bytes(b"src/old src/old")
    with Session(binary, folder, "-r", path.name) as session:
        session.send(b"\x1b[C" * 8)
        session.send("//src\\/old\r")
        session.send("iP")
        session.send(b"\x13")
        assert path.read_bytes() == b"Psrc/old src/old"
        session.quit()


def slash_replacement(binary, folder):
    path = folder / "confirm.txt"
    original = b"one one one one\nsrc/old\n"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        changed = session.send("/one/XX/c\r")
        assert b"Replace" in changed
        session.send("i\r")  # unrelated keys cannot edit or accept an answer
        session.send("n")
        session.send("y")
        session.send(b"\x13")  # saving is blocked until confirmation stops
        assert path.read_bytes() == original
        session.send("Y")
        session.send(b"\x1b", 0.15)
        session.send(b"\x13")
        partial = b"one XX XX one\nsrc/old\n"
        assert path.read_bytes() == partial
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original, "partial confirmation was not one undo unit"
        session.send(b"\x12\x13")
        assert path.read_bytes() == partial
        session.normal()
        session.send("/one/Z/c\r")
        session.send("A")
        session.send(b"\x13")
        changed_all = b"Z XX XX Z\nsrc/old\n"
        assert path.read_bytes() == changed_all
        session.normal()
        session.send("/src\\/old\r")
        session.send(b"\x13")
        assert path.read_bytes() == changed_all, "escaped slash search became replacement"
        session.normal()
        session.send("/src\\/old/new\r")
        session.send(b"\x13")
        assert path.read_bytes() == b"Z XX XX Z\nnew\n"
        session.normal()
        session.send("/XX/wrong/g\r")
        session.normal()
        session.send(b"\x13")
        assert path.read_bytes() == b"Z XX XX Z\nnew\n", "obsolete g flag was accepted"
        session.quit()
    unicode_path = folder / "unicode.txt"
    original_unicode = "\ufeffé-é-é\r\n".encode()
    unicode_path.write_bytes(original_unicode)
    with Session(binary, folder, "-r", unicode_path.name) as session:
        session.send("/é/長/c\r")
        session.send("nYa")
        session.send(b"\x13")
        assert unicode_path.read_bytes() == "\ufeffé-長-長\r\n".encode()
        session.send(b"\x1a\x13")
        assert unicode_path.read_bytes() == original_unicode
        session.quit()


def confirmation_recovery(binary, folder):
    path = folder / "recover-confirm.txt"
    original = b"a a a a"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send("/a/XX/c\r")
        session.send("yy")
        os.kill(session.process.pid, signal.SIGTERM)
        session.wait()
    assert path.read_bytes() == original
    with Session(binary, folder) as session:
        session.send(b"\x13")
        assert path.read_bytes() == b"XX XX a a"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original, "partial grouped checkpoint did not undo as one operation"
        session.send(b"\x12\x13")
        assert path.read_bytes() == b"XX XX a a"
        session.quit()


def search_replace_and_buffers(binary, folder):
    path = folder / "words.txt"
    path.write_bytes(b"one two ONE\r\nthree one")
    with Session(binary, folder, "-r", "words.txt") as session:
        session.send("/three")
        session.send(b"\x1b", 0.15)
        session.send("iX")
        session.send(b"\x13")
        original = b"Xone two ONE\r\nthree one"
        assert path.read_bytes() == original, f"cancelled search failed to restore the caret: {path.read_bytes()!r}"
        session.normal()
        session.send("/one/word\r")
        session.send(b"\x13")
        assert path.read_bytes() == b"Xword two ONE\r\nthree word"
        session.send(b"\x1a")
        session.send(b"\x13")
        assert path.read_bytes() == original, "replace-all was not a single undo operation"
        session.normal()
        session.send("/one/\r")
        session.send(b"\x13")
        assert path.read_bytes() == b"X two ONE\r\nthree "
        session.quit()
    with Session(binary, folder, "-r") as session:
        session.send('ialpha')
        session.quit()
    with Session(binary, folder, "+missing/beta.txt") as session:
        session.send('ibeta')
        session.command("wq")
        assert session.process.poll() is None
        session.send("alpha.txt\r")
        assert (folder / "alpha.txt").read_bytes() == b"alpha"
        assert session.process.poll() is None, "wq quit despite a later save failure"
        session.command("buffers")
        session.command("buffer 2")
        session.command("w beta.txt")
        assert (folder / "beta.txt").read_bytes() == b"beta"
        session.quit("wq")
    with Session(binary, folder, "+alpha.txt") as session:
        session.command("buffer 2")
        session.send("i!")
        session.send(b"\x13")
        assert (folder / "beta.txt").read_bytes() == b"beta!"
        assert (folder / "alpha.txt").read_bytes() == b"alpha"
        session.quit()


def byte_paths_and_checkpoint_failures(binary, folder):
    filename = b"raw_\xff.txt"
    raw_path = os.fsencode(folder) + b"/" + filename
    descriptor = os.open(raw_path, os.O_WRONLY | os.O_CREAT, 0o640)
    os.write(descriptor, b"raw")
    os.close(descriptor)
    with Session(binary, folder, "-r", filename) as session:
        session.send("iX")
        session.send(b"\x13")
        with open(raw_path, "rb") as source:
            assert source.read() == b"Xraw", "byte filenames must not hang presentation or change backing paths"
        session.quit()
    with Session(binary, folder, "-r") as session:
        session.send('iprecious')
        storage = next((folder / "home/.config/me").glob("*/lock")).parent
        held = storage.with_name(storage.name + ".held")
        storage.rename(held)
        storage.write_bytes(b"not a directory")
        session.drain(1.3)
        assert b"!C" in session.output, "checkpoint failure did not remain indicated"
        session.command("q")
        assert session.process.poll() is None, "checkpoint failure allowed unsafe normal quit"
        storage.unlink()
        held.rename(storage)
        session.drain(1.3)
        session.quit()
    with Session(binary, folder) as session:
        session.send(b"\x13")
        session.send("precious.txt\r")
        assert (folder / "precious.txt").read_bytes() == b"precious"
        session.quit()
    snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
    damaged = bytearray(snapshot.read_bytes())
    damaged[len(damaged) // 2] ^= 1
    snapshot.write_bytes(damaged)
    with Session(binary, folder) as session:
        session.send('inew')
        session.command("q")
        assert session.process.poll() is None
        session.quit("q!")
    assert snapshot.read_bytes() == damaged, "failed recovery overwrote the damaged original snapshot"


def second_instance(binary, folder):
    with Session(binary, folder, "-r") as owner:
        owner.send('iowner')
        owner.drain(1.25)
        with Session(binary, folder) as second:
            assert b"Another ME owns" in second.output
            second.send('iother')
            second.command("q")
            assert second.process.poll() is None, "non-persisting instance discarded unsaved work"
            assert b"Cannot quit safely" in second.output
            second.quit("q!")
        snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
        data = snapshot.read_bytes()
        assert b"owner" in data and b"other" not in data
        owner.quit()
    with Session(binary, folder) as session:
        session.send(b"\x13")
        session.send("owner.txt\r")
        assert (folder / "owner.txt").read_bytes() == b"owner"
        session.quit()


def crash_and_signals(binary, folder):
    with Session(binary, folder, "-r") as session:
        session.send('icrash')
        session.drain(1.4)
        session.process.kill()
        session.process.wait()
    with Session(binary, folder) as session:
        assert b"NORMAL" in session.output, "non-empty recovery must start in Normal"
        session.send(b"\x1a")
        session.send(b"\x13")
        session.send("crash.txt\r")
        assert (folder / "crash.txt").read_bytes() == b"cras"
        session.quit()
    with Session(binary, folder, "-r") as session:
        session.send('isignal')
        session.process.send_signal(signal.SIGTERM)
        session.wait()
    with Session(binary, folder) as session:
        session.send(b"\x13")
        session.send("signal.txt\r")
        assert (folder / "signal.txt").read_bytes() == b"signal"
        session.quit()


def undo_caret(binary, folder):
    path = folder / "caret.txt"
    path.write_bytes(b"abcd")
    with Session(binary, folder, "-r", "caret.txt") as session:
        session.send(b"\x1b[F")
        session.send(b"\x7f")
        session.quit()
    # Caret hints must survive continuation, not merely an in-memory undo.
    with Session(binary, folder) as session:
        session.send(b"\x1a")
        session.send("iX")
        session.send(b"\x13")
        assert path.read_bytes() == b"abcdX", "undo did not restore the pre-Backspace caret"
        session.send(b"\x1a")
        session.send(b"\x12")
        session.send("iY")
        session.send(b"\x13")
        assert path.read_bytes() == b"abcdXY", "redo did not restore the post-insertion caret"
        session.quit()

    # Convert a real checkpoint to the previous envelope/history format.
    # The new binary must recover it, then write v4 on its next checkpoint.
    snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
    data = snapshot.read_bytes()
    offset = 0
    def number():
        nonlocal offset
        value, = struct.unpack_from("<Q", data, offset)
        offset += 8
        return value
    def text():
        nonlocal offset
        count = number()
        value = data[offset:offset + count]
        offset += count
        return value
    def encoded(value):
        return struct.pack("<Q", len(value)) + value
    assert text() == b"ME/MS1/7"
    old = bytearray(encoded(b"ME/MS1/1") + encoded(text()))
    documents = number()
    old.extend(struct.pack("<Q", documents))
    report_flags = []
    for _ in range(documents):
        old.extend(encoded(text()) + encoded(text()))
        old.extend(struct.pack("<QQ", number(), number()))
        report_flags.append(offset)
        assert number() == 0  # v6 special-report flag
        assert number() == 0  # v7 mode override (automatic)
        old.extend(encoded(text()))
        applied, count = number(), number()
        old.extend(struct.pack("<QQ", applied, count))
        for _ in range(count):
            old.extend(struct.pack("<Q", number()) + encoded(text()) + encoded(text()))
            number()
            number()
    view_start = offset
    legacy_prefix = bytearray()
    cursor = 16
    for flag in report_flags:
        legacy_prefix.extend(data[cursor:flag])
        # Skip the v6 report flag and v7 mode override, which v2-v5 lack.
        cursor = flag + 16
    legacy_prefix.extend(data[cursor:view_start])
    views = number()
    legacy_views = bytearray(struct.pack("<Q", views))
    for _ in range(views):
        legacy_views.extend(struct.pack("<8Q", *(number() for _ in range(8))))
        number()  # v5 selection unit
    legacy_views.extend(struct.pack("<Q", number()))  # active view
    access_start = offset
    old.extend(legacy_views)
    checksum = 14695981039346656037
    for byte in old:
        checksum = ((checksum ^ byte) * 1099511628211) & ((1 << 64) - 1)
    snapshot.write_bytes(old + struct.pack("<Q", checksum))
    with Session(binary, folder) as session:
        assert b"version or folder mismatch" not in session.output
        session.send(b"\x1a")
        session.send(b"\x13")
        assert path.read_bytes() == b"abcdX", "legacy history failed to recover"
        session.quit()
    assert snapshot.read_bytes()[8:16] == b"ME/MS1/7", "legacy continuation was not upgraded"
    # V2 already has caret hints, but no access-order tail.
    old2 = encoded(b"ME/MS1/2") + legacy_prefix + legacy_views
    checksum = 14695981039346656037
    for byte in old2:
        checksum = ((checksum ^ byte) * 1099511628211) & ((1 << 64) - 1)
    snapshot.write_bytes(old2 + struct.pack("<Q", checksum))
    with Session(binary, folder) as session:
        assert b"version or folder mismatch" not in session.output
        session.quit()
    assert snapshot.read_bytes()[8:16] == b"ME/MS1/7", "v2 continuation was not upgraded"

    # V3 contains MRU access order but no pane tree.
    old3 = encoded(b"ME/MS1/3") + legacy_prefix + legacy_views + data[access_start:-24]
    checksum = 14695981039346656037
    for byte in old3:
        checksum = ((checksum ^ byte) * 1099511628211) & ((1 << 64) - 1)
    snapshot.write_bytes(old3 + struct.pack("<Q", checksum))
    with Session(binary, folder) as session:
        assert b"version or folder mismatch" not in session.output
        session.quit()
    assert snapshot.read_bytes()[8:16] == b"ME/MS1/7", "v3 continuation was not upgraded"


def backspace_modes(binary, folder):
    path = folder / "modes.txt"
    reports = (b"\x7f", b"\x08", b"\x1b[127;1;127u\x1b[127;1:3u",
               b"\x1b[8;1;8u\x1b[8;1:3u", b"\x1b[127;5u", b"\x1b[8;5u")
    for report in reports:
        path.write_bytes(b"ab cd")
        with Session(binary, folder, "-r", path.name) as session:
            session.send(b"\x1b[F")
            session.send(report)
            assert b"NORMAL" in screen(session), (report, screen(session))
            session.send(b"\x13")
            assert path.read_bytes() == b"ab cd", (report, path.read_bytes())
            session.send(b"\x1b[1;2D")  # Select the final character in Normal.
            session.send(report)
            session.send(b"\x13")
            assert path.read_bytes() == b"ab c", (report, path.read_bytes())
            session.send(b"\x1a")  # Restore the selected character.
            session.send(b"\x1b[F\x1b[1;2D")
            session.send("i")  # i retains the selection while entering Insert.
            session.send(report)
            assert b"INSERT" in screen(session), (report, screen(session))
            session.send("X")
            session.send(b"\x13")
            assert path.read_bytes() == b"ab cX", (report, path.read_bytes())
            session.quit()


def backspace_insert(binary, folder):
    path = folder / "backspace.txt"
    reports = (
        (b"\x7f", b"ab c"),
        (b"\x08", b"ab c"),
        (b"\x1b[127;1;127u\x1b[127;1:3u", b"ab c"),
        (b"\x1b[8;1;8u\x1b[8;1:3u", b"ab c"),
        (b"\x1b[127;5;127u\x1b[127;5:3u", b"ab "),
        (b"\x1b[8;5;8u\x1b[8;5:3u", b"ab "),
    )
    for report, remaining in reports:
        for initial in (b"ab cd", b""):
            path.write_bytes(initial)
            with Session(binary, folder, "-r", path.name) as session:
                if initial:
                    session.send(b"\x1b[F")
                session.send("i")
                session.send(report)
                assert b"INSERT" in screen(session), (report, screen(session))
                session.send("X")
                session.send(b"\x13")
                expected = (remaining if initial else b"") + b"X"
                assert path.read_bytes() == expected, (report, path.read_bytes())
                session.quit()
    # With only whitespace before the caret, Backspace returns to the logical
    # indent (the previous text line's) in one step, then steps by one Tab.
    path.write_bytes(b"  a\n        ")
    with Session(binary, folder, "-r", path.name) as session:
        session.send("i")
        session.send(b"\x1b[B\x1b[F")
        session.send(b"\x7f")
        session.send("X")
        session.send(b"\x13")
        assert path.read_bytes() == b"  a\n  X", path.read_bytes()
        session.quit()
    # After a multi-line call, Backspace returns to the statement's indent
    # rather than the argument alignment.
    path.write_bytes(b"    w := make(d,\n              r)\n              ")
    with Session(binary, folder, "-r", path.name) as session:
        session.send("i")
        session.send(b"\x1b[B\x1b[B\x1b[F")
        session.send(b"\x7f")
        session.send("X")
        session.send(b"\x13")
        assert path.read_bytes() == b"    w := make(d,\n              r)\n    X", path.read_bytes()
        session.quit()
    # Recorded deletion retains Insert for the following text on playback too.
    with Session(binary, folder, "-r") as session:
        session.normal()
        session.send("[iAB")
        session.send(b"\x08")
        assert b"INSERT" in screen(session)
        session.send("C")
        session.normal()
        session.send("]")
        session.send(b"\x0e")
        session.normal()
        session.send(".")
        session.send(b"\x13")
        session.send("replayed.txt\r")
        assert (folder / "replayed.txt").read_bytes() == b"AC"
        session.send(b"\x1a\x13")
        assert (folder / "replayed.txt").read_bytes() == b""
        session.quit()


def word_delete(binary, folder):
    path = folder / "words.txt"
    path.write_bytes(b"alpha beta")
    # Kitty forms, including WezTerm's with alternate keys and text.
    # The last one is the Ctrl press, key and releases WezTerm reports.
    for control_backspace in (b"\x1b[127;5u", b"\x1b[8;5u", b"\x1b[127:8;5;8u",
                              b"\x1b[57442;1u\x1b[127:8;5;8u\x1b[127:8;5:3u\x1b[57442;5:3u"):
        path.write_bytes(b"alpha beta")
        with Session(binary, folder, "-r", "words.txt") as session:
            session.send(b"\x1b[F")
            session.send("i")
            session.send(control_backspace)
            session.send(b"\x13")
            assert path.read_bytes() == b"alpha ", "Ctrl+Backspace did not delete the previous word"
            session.send(b"\x1a")
            session.send(b"\x13")
            assert path.read_bytes() == b"alpha beta", "word deletion was not one undo operation"
            session.send(b"\x1b[H")
            session.send(b"\x1b[1;6C")
            session.send(control_backspace)
            session.send(b"\x13")
            assert path.read_bytes() == b"beta", "Ctrl+Backspace did not delete the active selection"
            session.quit()
    # Crossing the line start joins the lines, deleting only the previous
    # line's trailing whitespace.
    path.write_bytes(b"one  \n  two")
    with Session(binary, folder, "-r", "words.txt") as session:
        session.send("i")
        session.send(b"\x1b[B\x1b[F\x1b[D\x1b[D\x1b[D")
        session.send(b"\x1b[127;5u")
        session.send(b"\x13")
        assert path.read_bytes() == b"onetwo", path.read_bytes()
        session.quit()
    # Ctrl+Delete deletes the next word, and at a line end joins the lines.
    path.write_bytes(b"alpha beta  \n  gamma")
    with Session(binary, folder, "-r", "words.txt") as session:
        session.send("i")
        session.send(b"\x1b[3;5~")
        session.send(b"\x13")
        assert path.read_bytes() == b"beta  \n  gamma", path.read_bytes()
        # Saving returns to Normal, where Ctrl+Delete needs a selection.
        session.send(b"\x1b[F")
        session.send(b"\x1b[3;5~")
        session.send(b"\x13")
        assert path.read_bytes() == b"beta  \n  gamma", path.read_bytes()
        session.send("i")
        session.send(b"\x1b[3;5~")
        session.send(b"\x13")
        assert path.read_bytes() == b"beta  gamma", path.read_bytes()
        session.send(b"\x1a")
        session.send(b"\x13")
        assert path.read_bytes() == b"beta  \n  gamma", "Ctrl+Delete was not one undo operation"
        session.quit()


def buffer_picker(binary, folder):
    alpha = folder / "alpha.txt"
    beta = folder / "BetaTest.n"
    gamma = folder / "gamma.txt"
    for path, content in [(alpha, b"alpha"), (beta, b"beta"), (gamma, b"gamma")]:
        path.write_bytes(content)
    with Session(binary, folder, "-r", alpha.name) as session:
        session.command("e BetaTest.n")
        session.command("e gamma.txt")
        session.send(",")
        shown = screen(session)
        assert shown.index(b"gamma.txt") < shown.index(b"BetaTest.n") < shown.index(b"alpha.txt")
        assert b"Buffers" in shown and b"3/3" in shown
        session.send("\r")  # second row is the most recently used other buffer
        session.send("iB")
        session.send(b"\x13")
        assert beta.read_bytes() == b"Bbeta\n", (beta.read_bytes(), gamma.read_bytes(), screen(session))
        session.send(",\r")
        session.send("iC")
        session.send(b"\x13")
        assert gamma.read_bytes() == b"Cgamma"
        session.command("buffer 1")
        session.send("iQ")
        session.normal()
        session.send(",ignored")
        session.send(b"\x1b", 0.15)
        session.send("iR")
        session.send(b"\x13")
        assert alpha.read_bytes() == b"QRalpha", "cancel changed caret or leaked query"
        session.send(",btt\r")
        session.send("iF")
        session.send(b"\x13")
        assert beta.read_bytes() == b"BFbeta\n", "case-insensitive subsequence did not select BetaTest"
        session.send(",zzzzhjklq,")
        assert b"No matches" in screen(session)
        session.send("\r")
        assert b"No matches" in screen(session), "Enter dismissed an empty picker"
        session.send(b"\x7f" * 10)
        assert b"3/3" in screen(session), screen(session)
        # A release must not move the initial selection a second time.
        session.send(b"\x1b", 0.15)
        session.send(",")
        session.send(b"\x1b[1;1:1B\x1b[1;1:3B")  # row 1 -> row 2, not wrapped
        session.send(b"\x1b[1;1:1A\x1b[1;1:3A")
        session.send("\r")
        session.send("iS")
        session.send(b"\x13")
        assert alpha.read_bytes() == b"QRSalpha", "picker cursor actions selected the wrong row"
        session.send(",")
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 8, 20, 0, 0))
        session.drain(0.15)
        session.send(b"\x1b[6~\x1b[5~")
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        session.drain(0.15)
        session.send(b"\x1b", 0.15)
        session.send("iD")
        session.normal()
        session.send(",")
        session.send(b"\x1b[A")  # current buffer is first in access order
        changed = session.send(b"\x17")
        assert b"unsaved" in screen(session), "Ctrl W discarded unsaved work"
        assert alpha.read_bytes() == b"QRSalpha"
        session.send(b"\x1b", 0.15)
        session.send(b"\x1a\x13")
        assert alpha.read_bytes() == b"QRSalpha"
        # Associated control text must not close the fallback buffer as well.
        session.send(",")
        session.send(b"\x1b[A")
        session.send(b"\x1b[119;5;23u\x1b[119;5:3u")
        assert b"2/2" in screen(session)
        session.send(b"\x1b", 0.15)
        session.send(",")
        session.send(b"\x1b[A\x17\x1b", 0.15)  # close current Beta in picker
        session.send("iG")
        session.send(b"\x13")
        assert gamma.read_bytes() == b"CGgamma"
        session.send(",\x17\x1b", 0.15)  # last clean buffer -> fresh empty buffer
        session.send(",\r")
        assert b"[unnamed]" in screen(session)
        session.quit()


def await_file_picker(session, *, timeout=8):
    finish = time.monotonic() + timeout
    while time.monotonic() < finish:
        shown = screen(session)
        if b"Files" in shown and b"scanning" not in shown and b"filtering" not in shown:
            return shown
        session.drain(0.05)
    raise AssertionError(("file discovery did not finish", screen(session)))


def file_picker_ranking(binary, folder):
    paths = ["m/a/i/n.c/other.txt", "src/m_a_i_n.c", "src/old_main.c", "src/main.cpp", "b/main.c", "a/main.c", "main.c"]
    for name in paths:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
    with Session(binary, folder, "-r", "main.c") as session:
        session.send("  main.c")
        shown = await_file_picker(session)
        lines = shown.splitlines()
        query_row = next(index for index, row in enumerate(lines) if b"> main.c" in row)
        rows = [row for row in lines[query_row + 1:] if any(name.encode() in row for name in paths)]
        assert b"main.c" in rows[0] and b"/main.c" not in rows[0], rows
        assert b"a/main.c" in rows[1] and b"b/main.c" in rows[2], rows
        session.send("\r")
        assert b"1/1" in screen(session), "Enter did not open the top-ranked existing buffer"
        session.send("  src/main.c")
        shown = await_file_picker(session)
        lines = shown.splitlines()
        query_row = next(index for index, row in enumerate(lines) if b"> src/main.c" in row)
        rows = [row for row in lines[query_row + 1:] if b"main" in row]
        assert b"src/main.cpp" in rows[0], rows
        session.send("\r")
        assert b"src/main.cpp" in screen(session)
        session.quit()


def project_folder(binary, folder):
    # Starting below a `.git` folder roots Space Space and status paths there.
    project = folder / "repo"
    start = project / "src" / "sub"
    (project / ".git").mkdir(parents=True)
    start.mkdir(parents=True)
    (project / "top.txt").write_bytes(b"TOP_FILE")
    (start / "here.txt").write_bytes(b"HERE_FILE")
    with Session(binary, start, "-r", "here.txt") as session:
        assert b"src/sub/here.txt" in screen(session), screen(session)
        session.send("  top.txt")
        shown = await_file_picker(session)
        assert b"top.txt" in shown and b"src/sub/here.txt" in shown, shown
        session.send("\r")
        shown = screen(session)
        assert b"TOP_FILE" in shown, shown
        assert re.search(rb"\btop\.txt", shown) and b"/top.txt" not in shown, shown
        session.quit()
    # A host-provided ancestor marker can also cover temporary test folders.
    # Without one, the startup folder stays the project folder.
    loose = folder / "loose"
    loose.mkdir()
    (loose / "alone.txt").write_bytes(b"ALONE_FILE")
    with Session(binary, loose, "-r", "alone.txt") as session:
        shown = screen(session)
        assert b"alone.txt" in shown, shown
        ancestor_marker = any((parent / ".git").exists() for parent in loose.parents)
        assert (b"loose/alone.txt" in shown) == ancestor_marker, shown
        session.quit()


def project_picker_lock_modifiers(binary, folder):
    """Git-root discovery stays accessible with Caps Lock and Num Lock reports."""
    project = folder / "repo"
    (project / ".git").mkdir(parents=True)
    (project / "src").mkdir()
    (project / "top.txt").write_text("TOP_FILE")
    (project / "src/main.txt").write_text("MAIN_FILE")
    for modifiers in [1, 65, 129, 193]:
        for associated_text in [False, True]:
            with Session(binary, project, "-r") as session:
                suffix = ";32" if associated_text else ""
                press = f"\x1b[32;{modifiers}{suffix}u"
                session.send(press)
                session.send(f"\x1b[32;{modifiers}:3u\x1b[32;{modifiers}:2{suffix}u")
                assert b"Files" not in screen(session), screen(session)
                session.send(press)
                shown = await_file_picker(session)
                assert b"top.txt" in shown and b"src/main.txt" in shown, shown
                session.send("top.txt")
                await_file_picker(session)
                session.send("\r")
                assert b"TOP_FILE" in screen(session) and b"Files" not in screen(session), screen(session)
                session.quit()


def file_picker(binary, folder):
    with tempfile.TemporaryDirectory(prefix="me-linked-") as linked_name:
        (folder / "src").mkdir()
        (folder / "src" / "AlphaBeta.n").write_bytes(b"ALPHA_FILE")
        (folder / "src" / "Straße.n").write_bytes(b"UNICODE_FILE")
        (folder / "src" / "drop.tmp").write_bytes(b"IGNORED_FILE")
        (folder / "src" / "keep.tmp").write_bytes(b"KEPT_FILE")
        (folder / "src" / ".gitignore").write_text("!keep.tmp\n")
        (folder / "build").mkdir()
        (folder / "build" / "output.n").write_bytes(b"BUILD_FILE")
        (folder / ".hidden.n").write_bytes(b"HIDDEN_FILE")
        (folder / ".gitignore").write_text("*.tmp\nbuild/\n")
        (folder / "alias.n").symlink_to("src/AlphaBeta.n")
        (folder / "cycle").symlink_to(".", target_is_directory=True)
        linked = Path(linked_name)
        (linked / "external.n").write_bytes(b"EXTERNAL_FILE")
        (linked / "back").symlink_to(folder, target_is_directory=True)
        (folder / "linked").symlink_to(linked, target_is_directory=True)
        (folder / "broken").symlink_to("absent")
        os.mkfifo(folder / "special")
        raw = os.fsencode(folder) + b"/raw-\xff\x1b.n"
        with open(raw, "wb") as stream:
            stream.write(b"RAW_FILE")
        base = folder / "base.txt"
        base.write_bytes(b"base")
        with Session(binary, folder, base.name) as session:
            session.send("iUNSAVED")
            session.normal()
            session.send(" ")
            session.drain(0.2)
            assert b"Space menu" not in screen(session)
            session.drain(1.1)
            assert b"Space menu" in screen(session) and b"Open file" in screen(session)
            session.send(" ")
            shown = await_file_picker(session)
            assert b"Files" in shown and b"AlphaBeta.n" in shown and b"keep.tmp" in shown, shown
            for included in [b".hidden.n", b".gitignore"]:
                assert included in shown, (included, shown)
            # T78: .gitignore'd files stay hidden until Ctrl+G shows them.
            for excluded in [b"drop.tmp", b"output.n", b"cycle/", b"broken", b"special"]:
                assert excluded not in shown, (excluded, shown)
            session.send(b"\x07")
            session.drain(0.1)
            shown = await_file_picker(session)
            assert b"Files + ignored" in shown, shown
            for included in [b"drop.tmp", b"build/output.n", b"keep.tmp", b".hidden.n", b".gitignore"]:
                assert included in shown, (included, shown)
            for excluded in [b"cycle/", b"broken", b"special"]:
                assert excluded not in shown, (excluded, shown)
            session.send(b"\x07")
            session.drain(0.1)
            shown = await_file_picker(session)
            assert b"Files + ignored" not in shown and b"drop.tmp" not in shown, shown
            fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 8, 20, 0, 0))
            session.drain(0.1)
            fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
            session.drain(0.1)
            session.send("src/abn")
            session.drain(0.2)
            assert b"1/" in screen(session), screen(session)
            session.send(b"\x1b", 0.15)
            session.send("iX")  # cancellation preserved the originating caret
            session.send(b"\x13")
            assert base.read_bytes() == b"UNSAVEDXbase"
            session.command("files")
            await_file_picker(session)
            session.send("strasse")
            session.drain(0.2)
            session.send("\r")
            assert b"Files" not in screen(session)
            session.send("iY")
            session.send(b"\x13")
            assert (folder / "src" / "Straße.n").read_bytes() == b"YUNICODE_FILE\n"
            session.send(b"\x1b[32u\x1b[32;1:3u\x1b[32u\x1b[32;1:3u")
            await_file_picker(session)
            session.send("alias.n")
            session.drain(0.2)
            session.send("\r")
            session.send("iZ")
            session.send(b"\x13")
            assert (folder / "src" / "AlphaBeta.n").read_bytes() == b"ZALPHA_FILE\n"
            session.command("files")
            await_file_picker(session)
            session.send("src/alphabeta")
            session.drain(0.2)
            session.send("\r")
            session.send(",")
            assert b"3/3" in screen(session), "file picker duplicated an already-open inode alias"
            session.send(b"\x1b", 0.15)
            session.send(" ")
            session.send(b"\x1b", 0.15)
            assert b"Space menu" not in screen(session)
            session.send("  ")
            await_file_picker(session)
            session.send("linked/external")
            session.drain(0.2)
            assert b"1/" in screen(session), screen(session)
            session.send("\r")
            session.send("iE")
            session.send(b"\x13")
            assert (linked / "external.n").read_bytes() == b"EEXTERNAL_FILE\n"
            session.command("files")
            await_file_picker(session)
            session.send("raw-")
            session.drain(0.2)
            session.send("\r")
            session.send("iB")
            session.send(b"\x13")
            with open(raw, "rb") as stream:
                assert stream.read() == b"BRAW_FILE\n"
            session.quit()


def file_picker_stale_and_cancel(binary, folder):
    base = folder / "base.txt"
    base.write_bytes(b"base")
    gone = folder / "vanished.n"
    gone.write_bytes(b"gone")
    with Session(binary, folder, base.name) as session:
        session.command("files")
        await_file_picker(session)
        session.send("vanished")
        session.drain(0.15)
        gone.unlink()
        session.send("\r")
        shown = screen(session)
        assert b"Files" in shown and b"no longer exists" in shown, shown
        assert not gone.exists()
        os.mkfifo(gone)
        session.send("\r")
        assert b"no longer a regular file" in screen(session)
        session.send(b"\x17")  # file candidates must never be treated as buffer IDs
        assert b"Files" in screen(session)
        session.send(b"\x1b", 0.15)
        session.send("iX")
        session.send(b"\x13")
        assert base.read_bytes() == b"Xbase"
        session.quit()
    unreadable = folder / "unreadable"
    unreadable.mkdir(mode=0)
    try:
        with Session(binary, folder, base.name) as session:
            session.send("  ")
            shown = await_file_picker(session)
            assert b"incomplete" in shown and b"Cannot read" in shown, shown
            session.send(b"\x1b", 0.15)
            session.quit()
    finally:
        unreadable.chmod(0o755)
    (folder / "large").mkdir()
    for index in range(5000):
        (folder / "large" / f"candidate-{index:05}.n").touch()
    with Session(binary, folder, base.name) as session:
        before = len(list(Path(f"/proc/{session.process.pid}/fd").iterdir()))
        for _ in range(3):
            session.send("  ", 0.04)
            children_path = Path(f"/proc/{session.process.pid}/task/{session.process.pid}/children")
            children = [int(value) for value in children_path.read_text().split()]
            assert children, "discovery did not start a cancellable worker"
            for child in children:
                os.kill(child, signal.SIGSTOP)
            start = time.monotonic()
            session.send("quick-query", 0.05)
            assert b"quick-query" in screen(session), "typing blocked on discovery"
            session.send(b"\x1b", 0.15)
            assert b"Files" not in screen(session), "Escape failed to dismiss discovery"
            session.drain(0.15)
            assert time.monotonic() - start < 1.5
            assert not children_path.read_text().strip(), "cancelled worker was not reaped"
        after = len(list(Path(f"/proc/{session.process.pid}/fd").iterdir()))
        assert before == after, ("discovery descriptor leak", before, after)
        session.send("iR")
        session.send(b"\x13")
        assert base.read_bytes() == b"RXbase"
        session.quit()


def buffer_picker_close_selected(binary, folder):
    for name in ["alpha.txt", "beta.txt", "gamma.txt"]:
        (folder / name).write_bytes(name.encode())
    with Session(binary, folder, "alpha.txt", "beta.txt", "gamma.txt") as session:
        session.command("buffer 3")
        session.send("iX")
        session.normal()
        session.send(",")
        session.send(b"\x1b[119;5;23u\x1b[119;5:3u")
        shown = screen(session)
        assert b"Buffers" in shown and b"2/2" in shown and b"alpha.txt" not in shown, shown
        session.send("gamma")
        session.send(b"\x17")
        shown = screen(session)
        assert b"Discard unsaved changes" in shown and b"Buffers" not in shown, shown
        session.send("n")
        session.send(",gamma")
        session.send(b"\x7f" * 5)
        session.send("no-match")
        session.send(b"\x17")
        assert b"No matches" in screen(session), "empty picker closed a buffer"
        session.send(b"\x7f" * 8)
        session.send("beta")
        session.send(b"\x17")
        shown = screen(session)
        assert b"Buffers" in shown and b"No matches" in shown, "close lost the query or popup"
        session.send(b"\x7f" * 4)
        assert b"1/1" in screen(session) and b"gamma.txt" in screen(session)
        session.send(b"\x1b", 0.15)
        session.send(b"\x13")
        assert (folder / "gamma.txt").read_bytes() == b"Xgamma.txt"
        session.send(",\x17")
        shown = screen(session)
        assert b"Buffers" in shown and b"[unnamed]" in shown and b"gamma.txt" not in shown
        session.send(b"\x1b", 0.15)
        session.quit()


def buffer_picker_preview(binary, folder):
    first = folder / "alpha.txt"
    second = folder / "beta.txt"
    first.write_bytes(b"ALPHA_ONLY\nfirst line two")
    second.write_bytes(b"BETA_ONLY\nsecond line two")
    with Session(binary, folder, first.name, second.name) as session:
        def preview():
            return "\n".join(line[34:74] for line in screen(session).decode().splitlines()[4:21])
        session.send(",")
        assert "Preview (read-only)" in preview() and "BETA_ONLY" in preview(), preview()
        assert "ALPHA_ONLY" not in preview()
        session.send(b"\x1b[A")
        assert "ALPHA_ONLY" in preview() and "BETA_ONLY" not in preview(), preview()
        session.send(b"\x1b", 0.15)
        session.send("iX")
        session.send(b"\x13")
        assert first.read_bytes().startswith(b"XALPHA_ONLY"), "preview switched the active buffer"
        session.send(",beta\r")
        session.send("iUNSAVED_")
        session.normal()
        session.send(",beta")
        assert "UNSAVED_BETA_ONLY" in preview(), "preview read disk instead of unsaved text"
        assert second.read_bytes().startswith(b"BETA_ONLY")
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 8, 40, 0, 0))
        session.drain(0.15)
        assert b"Preview (read-only)" not in screen(session, 40, 8)
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        session.drain(0.15)
        assert "UNSAVED_BETA_ONLY" in preview()
        session.send("zzzz")
        assert "No selection" in preview() and "BETA_ONLY" not in preview(), preview()
        session.send(b"\x1b", 0.15)
        session.quit("q!")
    assert second.read_bytes() == b"BETA_ONLY\nsecond line two"


def buffer_picker_recovery(binary, folder):
    for name in ["alpha.txt", "beta.txt", "gamma.txt"]:
        (folder / name).write_text(name)
    with Session(binary, folder, "-r", "alpha.txt") as session:
        session.command("e beta.txt")
        session.command("e gamma.txt")
        session.send(",ap\r")  # alpha, gamma, beta
        session.quit()
    with Session(binary, folder) as session:
        session.send(",")
        shown = screen(session)
        assert shown.index(b"alpha.txt") < shown.index(b"gamma.txt") < shown.index(b"beta.txt")
        session.send("\r")
        session.send("iR")
        session.send(b"\x13")
        assert (folder / "gamma.txt").read_bytes() == b"Rgamma.txt"
        session.quit()


def buffer_picker_unicode_bytes(binary, folder):
    unicode_file = folder / "Straße_Σ.txt"
    unicode_file.write_bytes(b"unicode")
    raw = os.fsencode(folder) + b"/odd\xff\x1b[31m.txt"
    with open(raw, "wb") as stream:
        stream.write(b"raw")
    with Session(binary, folder, "-r", unicode_file.name) as session:
        session.normal()
        session.send(":e odd\t\r")
        session.send(",STRASSEσ\r")
        session.send("iU")
        session.send(b"\x13")
        assert unicode_file.read_bytes() == b"Uunicode"
        session.send(",odd")
        assert b"\x1b[31m" not in session.output, "filename control escaped popup sanitisation"
        session.send("\r")
        session.send("iR")
        session.send(b"\x13")
        with open(raw, "rb") as stream:
            assert stream.read() == b"Rraw"
        session.quit()


def enhanced_key_actions(binary, folder):
    target = folder / "arrows.txt"
    target.write_bytes(b"abcd\nEFGH\nijkl\nMNOP\n")
    prompt_target = folder / "promp-t"
    prompt_target.write_bytes(b"prompt")
    with Session(binary, folder, "-r", "arrows.txt") as session:
        session.send("i")
        session.send(b"\x1b[1;1:1C\x1b[1;1:3C")
        session.send("X")
        session.send(b"\x13")
        assert target.read_bytes() == b"aXbcd\nEFGH\nijkl\nMNOP\n", target.read_bytes()

        session.send(b"\x1b[1;5:1H\x1b[1;5:3H")
        session.send("i")
        session.send(b"\x1b[1;1:1B\x1b[1;1:3B")
        session.send("D")
        session.send(b"\x13")
        assert target.read_bytes() == b"aXbcd\nDEFGH\nijkl\nMNOP\n"

        session.send(b"\x1b[1;5:1H\x1b[1;5:3H")
        session.send("i")
        session.send(b"\x1b[1;1:1B\x1b[1;1:2B\x1b[1;1:3B")
        session.send("R")
        session.send(b"\x13")
        assert target.read_bytes() == b"aXbcd\nDEFGH\nRijkl\nMNOP\n"

        session.send(b"\x1b[1;5:1F\x1b[1;5:3F")
        session.send("i")
        session.send(b"\x1b[1;1:1A\x1b[1;1:3A")
        session.send("U")
        session.send(b"\x13")
        assert target.read_bytes() == b"aXbcd\nDEFGH\nRijkl\nUMNOP\n"

        session.send(b"\x1b[1;5:1H\x1b[1;5:3H")
        session.send("i")
        session.send(b"\x1b[1;1:1F\x1b[1;1:3F\x1b[1;1:1D\x1b[1;1:3D")
        session.send("L")
        session.send(b"\x13")
        expected = b"aXbcLd\nDEFGH\nRijkl\nUMNOP\n"
        assert target.read_bytes() == expected

        session.send(b"\x1b[1;5:1H\x1b[1;5:3H")
        session.send(b"\x1b[1;2:1C\x1b[1;2:3C")  # Shift+Right selects the caret's character and the next (T93)
        session.send(b"\x1b[127;5:1u\x1b[127;5:3u")
        session.send(b"\x13")
        assert target.read_bytes() == expected[2:]
        session.send(b"\x1a\x13")
        assert target.read_bytes() == expected

        session.send(b"\x1b[1;5:1H\x1b[1;5:3H")
        session.send("i")
        session.send(b"\x1b[3;1:1~\x1b[3;1:3~")
        session.send(b"\x13")
        assert target.read_bytes() == expected[1:]

        session.send(":e prompt")
        session.send(b"\x1b[1;1:1D\x1b[1;1:3D")
        session.send("-\r")
        session.send("iT")
        session.send(b"\x13")
        assert prompt_target.read_bytes() == b"Tprompt"
        assert not (folder / "prom-pt").exists()
        session.quit()


def screen(session, width=80, height=24):
    # Reconstruct the ASCII diagnostic area; retained rendering may only
    # write changed cells, not complete phrases or their separating spaces.
    cells = [[" "] * width for _ in range(height)]
    row = column = 0
    for part in re.split(r"(\x1b\[[0-?]*[ -/]*[@-~])", session.output.decode("utf-8", "replace")):
        if part.startswith("\x1b["):
            if part[-1] in "Hf":
                values = part[2:-1].split(";")
                row = int(values[0] or "1") - 1
                column = int(values[1] or "1") - 1 if len(values) > 1 else 0
            continue
        for character in part:
            if character == "\n":
                row, column = row + 1, 0
            elif character == "\r":
                column = 0
            elif ord(character) >= 32:
                if 0 <= row < height and 0 <= column < width:
                    cells[row][column] = character
                column += 1
    return "\n".join("".join(line) for line in cells).encode()


def keyboard_diagnostics(binary, folder):
    path = folder / "keys.txt"
    original = b"unchanged"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        assert b"\x1b[>31u\x1b[?u\x1b[c" in session.output, "keyboard/DA probes missing"
        session.command("keys")
        assert b"probe pending" in screen(session)
        session.send(b"\x1b[?1;2c")
        assert b"probe complete" in screen(session)
        assert b"Text codepoint=49" not in screen(session), "DA parameters leaked into text events"
        session.send(b"\x1b[?0u")
        assert b"Kitty reply flags=0" in screen(session), "zero reply was confused with no reply"
        session.send(b"\x1b[?7u")
        assert b"Kitty reply flags=7" in screen(session)
        assert b"physical=no releases=no modifiers=yes" in screen(session), "partial flags overclaimed held keys"
        session.send(b"\x1b[?31u")
        assert b"physical=yes releases=yes modifiers=yes" in screen(session)
        session.send(b"\x1b[104;5u")
        assert b"Key H press mods=4 Ctrl=yes" in screen(session)
        session.send(b"\x1b[127;5u")
        assert b"Key Backspace press mods=4 Ctrl=yes" in screen(session)
        session.send(b"\x1b[104;5:3u")
        assert b"Key H release" in screen(session)
        session.send(b"\x13")
        session.send("iqhjklx")
        assert path.read_bytes() == original, "diagnostic keys edited or saved the buffer"
        session.send(b"\x08")
        assert b"legacy 0x08" in screen(session), "legacy Ctrl+H ambiguity was hidden"
        session.send(b"\x1b[1;1:1C\x1b[1;1:2C\x1b[1;1:3C")
        assert b"Right release" in screen(session), "cursor release was not diagnosed"
        assert b"Right repeat" in screen(session), "cursor repeat was not diagnosed"
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 8, 20, 0, 0))
        session.drain(0.15)
        session.send(b"\x1b[6;3~\x1b[5;3~")  # Alt+Page Down/Up scroll the diagnostic.
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        session.drain(0.15)
        session.send(b"\x1b", 0.15)
        session.send("iZ")
        session.send(b"\x13")
        assert path.read_bytes() == b"Z" + original, "diagnostic exit swallowed the next key"
        session.quit()
        assert b"\x1b[<u" in session.output, "keyboard mode was not restored"


def hjkl_and_line_selection(binary, folder):
    path = folder / "hjkl.txt"
    original = "a👩‍💻bc\nx\na👩‍💻bc"
    path.write_text(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send("2ljjkkhliX")
        session.send(b"\x13")
        assert path.read_text() == "a👩‍💻Xbc\nx\na👩‍💻bc", "hjkl lost grapheme/preferred-column motion"
        session.send(b"\x1a\x13")
        assert path.read_text() == original
        session.send(b"\x1b[1;5H")
        session.send("2vx")
        session.send(b"\x13")
        assert path.read_text() == "a👩‍💻bc", "2v did not select two complete lines"
        session.send(b"\x1a\x13")
        session.send(b"\x1b[1;5H")
        session.send("vjx")
        session.send(b"\x13")
        assert path.read_text() == "a👩‍💻bc", "line motion did not extend the line selection"
        session.send(b"\x1a\x13")
        session.send(b"\x1b[1;5H")
        session.send("iqhjkl")
        session.send(b"\x13")
        assert path.read_text() == "qhjkl" + original, "Normal bindings leaked into Insert"
        session.normal()
        session.send("/qhjkl\r")
        session.send("iZ")
        session.send(b"\x13")
        assert path.read_text() == "Zqhjkl" + original, "search prompt did not retain literal qhjkl"
        session.quit()


def leader_overlay(binary, folder):
    path = folder / "leader-overlay.txt"
    original = b"".join(f"visible-row-{index:02}\n".encode() for index in range(70))
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        before = screen(session)
        session.send(" ")
        session.drain(0.15)
        assert b"Space menu" not in screen(session)
        session.drain(1.1)
        shown = screen(session)
        assert b"Space menu" in shown and b"[ SPC ]" in shown and b"Open file" in shown, shown
        # Ten top-level entries (including Space a and Space g) fit below row 13.
        assert shown.splitlines()[:13] == before.splitlines()[:13], "menu resized or scrolled the document"
        assert all(b"visible-row-" not in row for row in shown.splitlines()[14:]), "document leaked through menu"
        assert b"Code actions" in shown, shown
        # Both press repeats and releases must leave the delayed menu open.
        session.send(b"\x1b[32;1:2;32u\x1b[32;1:3u")
        assert b"Space menu" in screen(session) and b"Files" not in screen(session)
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 4, 12, 0, 0))
        session.drain(0.15)
        assert session.process.poll() is None
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        session.drain(0.15)
        assert b"Space menu" in screen(session)
        session.send(b"\x1b", 0.15)
        assert screen(session) == before, "cancelling the overlay did not restore the editor"
        session.send("  ")
        await_file_picker(session)
        session.send(b"\x1b", 0.15)
        session.send(" z")  # an unassigned key still reports an unknown sequence
        assert b"Unknown Space sequence" in screen(session)
        session.normal()
        session.send("iX")
        session.send(b"\x13")
        assert path.read_bytes() == b"X" + original
        session.quit()


def control_hjkl(binary, folder):
    path = folder / "control-hjkl.txt"
    tail = b"".join(f"line-{index:03}\n".encode() for index in range(1, 71))
    path.write_bytes(b"one two three\n" + tail)
    with Session(binary, folder, "-r", path.name) as session:
        session.send("2")
        session.send(b"\x1b[108;5;12u\x1b[108;5:3u")
        session.send("iX")
        session.send(b"\x1b[104;5;8u\x1b[104;5:3u")
        session.send("Y")  # Ctrl+H preserves Insert and does not delete a word
        session.send(b"\x13")
        assert path.read_bytes() == b"one two YXthree\n" + tail
        session.send(b"\x1b[1;5H")
        session.send(b"\x1b[108;6;12u\x1b[108;6:3u")
        session.send("iR")
        session.send(b"\x13")
        assert path.read_bytes() == b"Rtwo YXthree\n" + tail, "Ctrl+Shift+L did not extend selection"
        session.send(b"\x1b[1;5H")
        session.send("3")
        session.send(b"\x1b[106;5;10u\x1b[106;5:2;10u\x1b[106;5:3u")
        shown = screen(session)
        assert b"line-004" in shown.splitlines()[0], shown
        session.send(b"\x1b[107;5;11u\x1b[107;5:3u")
        assert b"line-003" in screen(session).splitlines()[0]
        session.send("iQ")  # scrolling left the caret on the first line
        session.send(b"\x13")
        assert path.read_bytes() == b"QRtwo YXthree\n" + tail, "scrolling moved the caret or inserted a control character"
        other = folder / "other.txt"
        other.write_bytes(b"other")
        session.command("e other.txt")
        session.send(",")
        session.send(b"\x1b[107;5;11u\x1b[107;5:3u")
        session.send("\r")
        session.send("iB")
        session.send(b"\x13")
        assert other.read_bytes() == b"Bother", "Ctrl+K did not select the previous popup row"
        session.send(",")
        session.send(b"\x1b[107;5u\x1b[106;5;10u\x1b[106;5:3u")
        session.send("\r")
        session.send("iS")
        session.send(b"\x13")
        assert path.read_bytes() == b"QSRtwo YXthree\n" + tail, ("Ctrl+J did not select the next popup row", path.read_bytes()[:35], other.read_bytes(), screen(session))
        session.quit()


def duplicate_selection(binary, folder):
    path = folder / "duplicate.txt"
    block = b"one\r\ntwo\n"
    path.write_bytes(block + b"three")
    with Session(binary, folder, "-r", "duplicate.txt") as session:
        session.send("2v")
        session.send(b"\x04")
        session.send(b"\x04")
        session.send(b"\x13")
        assert path.read_bytes() == block * 3 + b"three", "Ctrl+D did not repeat the selected line block"
        session.send(b"\x1a")
        session.send(b"\x13")
        assert path.read_bytes() == block * 2 + b"three", "block duplication was not one undo operation"
        session.send(b"\x1b[A")
        session.send(b"\x1b[1;2C")
        session.send(b"\x04")
        session.send("iX")
        session.send(b"\x13")
        assert path.read_bytes() == block * 2 + b"tXwo\nthree", "character selection was not cleared when duplicating the caret line"
        session.quit()


def command_completion(binary, folder):
    (folder / "base.txt").write_bytes(b"base")
    (folder / "alpha.txt").write_bytes(b"alpha")
    (folder / "alpine.txt").write_bytes(b"alpine")
    with Session(binary, folder, "-r", "base.txt") as session:
        changed = session.send(":ww\t")
        assert b"ww" in changed and b"\x1b[24;" in changed
        session.normal()
        session.send(":\t")
        changed = session.send("e")
        assert b"\x1b[24;" in changed, "command-entry line moved away from the bottom"
        session.send("z")  # zero matches must not execute or dismiss the list
        session.send("\r")
        assert session.process.poll() is None
        session.send(b"\x7f")
        session.send("\r")  # accept e; Escape cancels the still-open prompt
        session.send(b"\x1b", 0.15)
        session.normal()
        session.send(":buf\t")
        session.send("s")
        session.send("\r")
        session.send("\r")  # execute buffers only after accepting its name
        session.normal()
        session.send(":e\t")  # exact command, not filename completion yet
        session.send(" al\t")
        changed = session.send("ha")  # 'alp' -> 'alpha', keeping the one-match list open
        assert b"\x1b[24;" in changed
        session.send("\r")
        session.send("\r")
        session.send("iC")
        session.send(b"\x13")
        assert (folder / "alpha.txt").read_bytes() == b"Calpha"
        assert not (folder / "alpha").exists()
        session.quit()


def live_completion_filter(binary, folder):
    for name in ["base", "alpha", "alpine", "another"]:
        (folder / (name + ".txt")).write_text(name)
    (folder / "nested").mkdir()
    (folder / "nested/deep.txt").write_bytes(b"deep")
    with Session(binary, folder, "-r", "base.txt") as session:
        session.send(":e al\t")
        session.send("z")
        session.send("\r")
        session.send(b"\x1b[B\t")  # navigation with no matches must be harmless
        assert not (folder / "alpz").exists()
        assert session.process.poll() is None
        session.send(b"\x7f\x7f\x7f")  # widen all the way back to 'a'
        session.send("lpi")
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 2, 8, 0, 0))
        session.drain(0.15)
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        changed = session.drain(0.15)
        assert b"\x1b[24;" in changed
        session.send("\r")
        session.send("\r")
        session.send("iL")
        session.send(b"\x13")
        assert (folder / "alpine.txt").read_bytes() == b"Lalpine"
        assert not (folder / "alpi").exists()
        session.normal()
        session.send(":e \t")
        session.send("nested/")  # entering a folder refreshes the candidate snapshot
        session.send("dee")
        session.send("\r")
        session.send("\r")
        session.send("iN")
        session.send(b"\x13")
        assert (folder / "nested/deep.txt").read_bytes() == b"Ndeep"
        session.quit()


def file_completion_tab(binary, folder):
    (folder / "base.txt").write_bytes(b"base")
    tree = folder / "tree"
    (tree / "bramble").mkdir(parents=True)
    (tree / "branch").mkdir()
    for name in ("alpha.txt", "alpine.txt"):
        (tree / "branch" / name).write_text(name)
    (folder / "unique/only").mkdir(parents=True)
    (folder / "unique/only/final.txt").write_bytes(b"final")
    with Session(binary, folder, "-r", "base.txt") as session:
        session.send(":e tree/br\t")
        session.send(b"\x1b[B\t")
        assert b":e tree/branch/alp" in screen(session), "Tab did not accept the directory and complete its children"
        session.send("ha\t")
        assert b":e tree/branch/alpha.txt" in screen(session), "Tab did not accept the filtered filename"
        assert b"1/1" in screen(session), "Tab executed :e"
        session.send("\r")
        session.send("iX")
        session.send(b"\x13")
        assert (tree / "branch/alpha.txt").read_bytes() == b"Xalpha.txt"
        session.normal()
        session.send(":e unique/\t\t\t")
        assert b":e unique/only/final.txt" in screen(session), "successive Tabs did not complete path components"
        session.send("\r")
        session.send("iY")
        session.send(b"\x13")
        assert (folder / "unique/only/final.txt").read_bytes() == b"Yfinal"
        session.quit()


def change_line(binary, folder):
    for keys in ("cc", "vc"):
        case = folder / keys
        case.mkdir()
        path = case / "source.txt"
        source = b"before\r\n\t  old text\r\nafter\r\n"
        path.write_bytes(source)
        with Session(binary, case, "-r", path.name) as session:
            session.command("2")
            if keys == "cc":
                session.send("c")
                assert b"NORMAL" in screen(session), "first c entered Insert before cc"
                session.send(b"\x1b", 0.15)
                assert path.read_bytes() == source
            session.send(keys)
            assert b"INSERT" in screen(session), (keys, screen(session))
            session.send("N")
            session.send(b"\x13")
            assert path.read_bytes() == b"before\r\n\t  N\r\nafter\r\n", (keys, path.read_bytes())
            session.send(b"\x1a\x13")
            session.send(b"\x1a\x13")
            assert path.read_bytes() == source, "line change was not undoable"
            session.quit()


def replace_character(binary, folder):
    case = folder / "replace-character"
    case.mkdir()
    path = case / "replace.txt"
    # CR LF endings check that r Enter uses the buffer's line ending.
    source = "e\u0301bcd\r\nwxyz\r\n".encode()
    path.write_bytes(source)
    with Session(binary, case, path.name) as session:
        # The pending r and its count show in the status line; Escape cancels.
        session.send("2r")
        assert b" 2r" in screen(session), screen(session)
        session.send(b"\x1b", 0.15)
        assert b" 2r" not in screen(session), screen(session)
        # "e" + combining acute is one character.
        session.send("2rZ")
        session.send(b"\x13")
        assert path.read_bytes() == b"ZZcd\r\nwxyz\r\n", path.read_bytes()
        # One undo restores both characters.
        session.send(b"\x1a\x13")
        assert path.read_bytes() == source, path.read_bytes()
        # Enter replaces the counted characters with one line break.
        session.send("ll2r")
        session.send(b"\r")
        session.send(b"\x13")
        assert path.read_bytes() == "e\u0301b\r\n\r\nwxyz\r\n".encode(), path.read_bytes()
        assert b"NORMAL" in screen(session), screen(session)
        session.send(b"\x1a\x13")
        # A recorded r replays with . on the next line.
        session.send("j0[2r-]")
        session.send("k0.")
        session.send(b"\x13")
        assert path.read_bytes() == b"--cd\r\n--yz\r\n", path.read_bytes()
        session.quit()


def bracketed_paste(binary, folder):
    case = folder / "bracketed-paste"
    case.mkdir()
    # Plain text keeps the saved bytes free of formatter changes; native tests
    # cover language-mode indentation and pairing.
    path = case / "paste.txt"
    source = b"main :: fn () {\n}\n"
    path.write_bytes(source)
    with Session(binary, case, path.name) as session:
        assert b"\x1b[?2004h" in session.output, "bracketed paste was not enabled"
        # Normal mode: pasted command keys, Escape and newlines stay literal,
        # with no auto-indent after the brace and no bracket pairing.
        session.send(b"\x1b[200~fn f() {\r\tdd\x1b\r:q\r(\x1b[201~", 0.3)
        assert session.process.poll() is None, "pasted :q was executed"
        assert b"NORMAL" in screen(session), screen(session)
        session.send(b"\x13")
        assert path.read_bytes() == b"fn f() {\n\tdd\x1b\n:q\n(" + source, path.read_bytes()
        # The whole paste is one undo step.
        session.send(b"\x1a\x13")
        assert path.read_bytes() == source, path.read_bytes()
        # Insert mode receives the same literal text and stays in Insert.
        session.send("A")
        session.send(b"\x1b[200~x\r\ty\x1b[201~", 0.3)
        assert b"INSERT" in screen(session), screen(session)
        session.send(b"\x13")
        assert path.read_bytes() == b"main :: fn () {x\n\ty\n}\n", path.read_bytes()
        # Prompts take a paste as one line and are not submitted.
        session.normal()
        session.send(":")
        session.send(b"\x1b[200~w\rq\x1b[201~", 0.3)
        assert session.process.poll() is None, "pasted prompt text was submitted"
        assert b":w q" in screen(session), screen(session)
        session.send(b"\x1b", 0.15)
        session.quit()
    assert session.output.rindex(b"\x1b[?2004l") > session.output.index(b"\x1b[?2004h"), \
        "bracketed paste was not disabled on exit"


def file_completion(binary, folder):
    first = folder / "first.txt"
    first.write_bytes(b"first")
    (folder / "alias.txt").symlink_to("first.txt")
    files = folder / "files"
    files.mkdir()
    for name, data in [("alpha.txt", b"alpha"), ("alpine.txt", b"alpine"),
                       ("unique name.txt", b"unique"), (".secret", b"hidden")]:
        (files / name).write_bytes(data)
    (files / "nested").mkdir()
    deep = files / "nested/deep.txt"
    deep.write_bytes(b"deep")
    (files / "invalid.txt").write_bytes(b"\xff")
    with Session(binary, folder, "-r", "first.txt") as session:
        session.send("idirty")
        session.normal()
        changed = session.send(":e files/uni\t")
        assert b"unique" in changed and b"name.txt" in changed
        session.send("\r")
        session.send("iU")
        session.send(b"\x13")
        assert (files / "unique name.txt").read_bytes() == b"Uunique"
        session.normal()
        changed = session.send(":e files/al\t")
        assert b"alpha.txt" in changed and b"alpine.txt" in changed
        session.send(b"\x1b[B")
        session.send("\r")  # choose, without executing :e yet
        session.send("\r")
        session.send("iP")
        session.send(b"\x13")
        assert (files / "alpine.txt").read_bytes() == b"Palpine"
        session.normal()
        session.send(":e files/al\t")
        session.send(b"\x1b", 0.15)  # dismiss only the list, retaining 'files/alp'
        session.send("ha.txt\r")
        session.send("iA")
        session.send(b"\x13")
        assert (files / "alpha.txt").read_bytes() == b"Aalpha"
        session.normal()
        changed = session.send(":e files/ne\t")
        assert b"nested/" in changed
        session.send("deep\t\r")
        session.send("iD")
        session.send(b"\x13")
        assert deep.read_bytes() == b"Ddeep"
        session.normal()
        changed = session.send(":e files/nope\t")
        assert all(word in changed for word in [b"No", b"filename", b"match"])
        assert not (files / "nope").exists()
        session.command("e created.txt")
        session.send('inew')  # explicitly enter Insert for the new buffer
        session.send(b"\x13")
        assert (folder / "created.txt").read_bytes() == b"new"
        changed = session.command("e files/")
        assert b"non-regular" in changed and b"file" in changed
        changed = session.command("e files/invalid.txt")
        assert b"UTF-8" in changed
        session.send(b"\x13")
        assert (folder / "created.txt").read_bytes() == b"new"
        session.command("e alias.txt")  # inode reuse must retain first.txt's unsaved work
        session.send(b"\x13")
        assert first.read_bytes() == b"dirtyfirst"
        assert (folder / "alias.txt").is_symlink()
        session.quit()


def home_paths(binary, folder):
    work = folder / "working directory"
    work.mkdir()
    home = work / "home"
    home.mkdir()
    config = home / ".wezterm.lua"
    config.write_bytes(b"config")
    (work / "first.txt").write_bytes(b"first")
    literal = work / "~"
    literal.mkdir()
    (literal / "literal.txt").write_bytes(b"literal")
    (work / "~someone").write_bytes(b"named")
    nested = home / "config dir"
    nested.mkdir()
    (nested / "deep.txt").write_bytes(b"deep")
    real = folder / "real"
    real.mkdir()
    (real / "sub").mkdir()
    (real / "dot.txt").write_bytes(b"right")
    (home / "jump").symlink_to(real / "sub")
    (home / "dot.txt").write_bytes(b"wrong")
    with Session(binary, work, "-r", "first.txt") as session:
        session.normal()
        session.command("e ~/.wezterm.lua")
        session.send("iD")
        session.send(b"\x13")
        assert config.read_bytes() == b"Dconfig"
        session.normal()
        session.send(":e ~/.we\t\r")
        session.send(b"\x1a")  # same expanded document: opening again retains history
        session.send(b"\x13")
        assert config.read_bytes() == b"config"

        (home / ".well.txt").write_bytes(b"well")
        session.normal()
        session.send(":e ~/.w\t")
        session.send("z")  # common .we prefix -> .wez, with live-filtered list retained
        session.send("\r\r")
        session.send("iF")
        session.send(b"\x13")
        assert config.read_bytes() == b"Fconfig"

        session.normal()
        session.send(":e ~/conf\t")
        session.send("dee\t\r")
        session.send("iN")
        session.send(b"\x13")
        assert (nested / "deep.txt").read_bytes() == b"Ndeep"
        session.normal()
        session.command("w ~/saved name.txt")
        assert (home / "saved name.txt").read_bytes() == b"Ndeep"
        (home / "existing.txt").write_bytes(b"old")
        session.command("w! ~/existing.txt")
        assert (home / "existing.txt").read_bytes() == b"Ndeep"
        session.command("ww ~/ '$HOME' ")
        assert (home / " '$HOME' ").read_bytes() == b"Ndeep"
        session.send("iT")
        session.send(b"\x13")
        session.send(":w! ~/saved n\t\r")
        assert (home / "saved name.txt").read_bytes() == b"NTdeep"

        session.send(":e ~\t")  # bare ~ completes to ~/ before listing children
        session.send("conf\tdee\t\r")
        session.send("iB")
        session.send(b"\x13")
        assert (nested / "deep.txt").read_bytes() == b"BNdeep"
        session.normal()
        session.send(":e ./~/lit\t\r")
        session.send("iL")
        session.send(b"\x13")
        assert (literal / "literal.txt").read_bytes() == b"Lliteral"
        session.normal()
        session.command("e ~someone")
        session.send("iU")
        session.send(b"\x13")
        assert (work / "~someone").read_bytes() == b"Unamed"
        session.normal()
        session.command("e ~/jump/../dot.txt")
        session.send("iR")
        session.send(b"\x13")
        assert (real / "dot.txt").read_bytes() == b"Rright"
        assert (home / "dot.txt").read_bytes() == b"wrong"
        assert not (literal / ".wezterm.lua").exists()
        session.quit()


def completion_byte_paths(binary, folder):
    odd = folder / "odd"
    odd.mkdir()
    raw = os.fsencode(odd) + b"/ \xff\t\n\x1b[2J "
    with open(raw, "wb") as stream:
        stream.write(b"odd")
    (folder / "base.txt").write_bytes(b"base")
    (folder / "output").mkdir()
    real = folder / "real"
    (real / "inner").mkdir(parents=True)
    (real / "target.txt").write_bytes(b"right")
    (folder / "target.txt").write_bytes(b"wrong")
    (folder / "jump").symlink_to("real/inner")
    with Session(binary, folder, "-r", "base.txt") as session:
        session.send(":e odd/\t")
        assert b"\xff" not in session.output, "raw invalid filename byte leaked to the terminal"
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 2, 8, 0, 0))
        session.drain(0.15)
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        session.drain(0.15)
        session.send("\r")
        session.send("iB")
        session.send(b"\x13")
        with open(raw, "rb") as stream:
            assert stream.read() == b"Bodd"
        session.normal()
        session.send(":w out\t")
        session.send("copy new \r")
        assert (folder / "output/copy new ").read_bytes() == b"Bodd"
        session.normal()
        session.send(":e jump/../tar\t\r")
        session.send("iR")
        session.send(b"\x13")
        assert (real / "target.txt").read_bytes() == b"Rright"
        assert (folder / "target.txt").read_bytes() == b"wrong"
        bytes(session.output).decode("utf-8")
        session.quit()


def mode_presentation(binary, folder):
    path = folder / "readable.txt"
    emoji = "👩‍💻".encode()
    original = b"a" + emoji + b"b"
    path.write_bytes(original)
    # Normal is red ("stop typing"); Insert is green ("go and type").
    normal = b"48;2;240;113;120m"
    insert = b"48;2;123;216;143m"
    with Session(binary, folder, "-r", "readable.txt") as session:
        assert normal in session.output
        assert b"48;2;96;45;53m" in session.output
        assert "◆".encode() in session.output and "│".encode() in session.output
        assert b"NORMAL" in session.output
        changed = session.send(b"\x1b[C")
        assert b"\x1b[" + normal + emoji in changed, "composite cursor did not use the Normal palette"
        changed = session.send("i")
        assert b"\x1b[" + insert + emoji in changed, "composite cursor did not use the Insert palette"
        assert insert in changed and b"48;2;33;76;56m" in changed
        assert "✎".encode() in changed and b"INSERT" in changed
        changed = session.send("x")
        assert "●".encode() in changed, "UTF-8 modified marker did not appear"
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 2, 8, 0, 0))
        session.drain(0.2)
        session.normal()
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        changed = session.drain(0.25)
        assert normal in changed and b"NORMAL" in changed, "mode colours did not survive resize"
        session.quit("q!")
    assert path.read_bytes() == original


def gutter_highlight(binary, folder):
    (folder / "lines.txt").write_bytes(b"a\nb\nc")
    gold = rb"\x1b\[38;2;214;179;90m(?:\x1b\[[0-9;]*m)* *"
    with Session(binary, folder, "-r", "lines.txt") as session:
        assert re.search(gold + b"1", session.output), "current absolute line number was not highlighted"
        moved = session.send(b"\x1b[B")
        assert re.search(gold + b"2", moved), "gutter highlight did not follow caret movement"
        assert b"38;2;115;130;153m" in moved, "former current line did not return to muted numbering"
        inserted = session.send("i")
        # Numbering becomes absolute, but the current line keeps its emphasis.
        assert b"INSERT" in inserted
        session.send(b"\x1b[B")
        assert re.search(gold + b"3", session.output), "Insert-state current line lost its highlight"
        session.quit()


def graphemes_and_resize(binary, folder):
    with Session(binary, folder, "-r") as session:
        session.send("iaé👩‍💻b")
        session.drain(0.15)
        assert "e\u0301".encode() in session.output, "combining grapheme was not presented"
        assert "👩\u200d💻".encode() in session.output, "emoji cluster was not presented"
        session.send(b"\x1b[D")
        session.send(b"\x7f")
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 6, 24, 0, 0))
        session.drain(0.15)
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        session.drain(0.15)
        session.send(b"\x13")
        session.send("unicode.txt\r")
        assert (folder / "unicode.txt").read_text() == "ae\u0301b", "Backspace split a grapheme cluster"
        # With no changes, the retained framebuffer should emit no full repaint.
        session.drain(0.1)
        idle = session.drain(0.25)
        assert len(idle) < 100, f"idle terminal output was not retained ({len(idle)} bytes)"
        session.quit()



def pane_controls(binary, folder):
    path = folder / "shared.txt"
    path.write_bytes(b"alpha\nbeta\ngamma\n")
    with Session(binary, folder, "-r", path.name) as session:
        session.send("l wh")
        shown = screen(session)
        assert shown.splitlines()[0].count(b"alpha") == 2, shown
        session.send("liX")
        session.normal()
        session.send(" h")
        # The left caret adjusts with shared edits but keeps its own position.
        session.send("iL")
        session.normal()
        session.send(b"\x13")
        assert path.read_bytes() == b"aLlXpha\nbeta\ngamma\n", path.read_bytes()
        session.send(" l")
        session.send(b"\x1a")  # shared undo history: undo the left pane's edit
        session.send(b"\x13")
        assert path.read_bytes() == b"alXpha\nbeta\ngamma\n"
        session.normal()
        session.send(" wv")
        session.send(" k")
        session.send("iU")
        session.normal()
        session.send(b"\x13")
        assert b"U" in path.read_bytes()
        session.send(" ")
        session.send(b"\x1b[B")  # root leader arrow focuses the lower pane
        session.send("iD")
        session.normal()
        session.send(b"\x13")
        assert b"D" in path.read_bytes()
        session.quit()
    snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
    assert snapshot.read_bytes()[8:16] == b"ME/MS1/7"
    with Session(binary, folder) as session:
        shown = screen(session)
        assert shown.count(path.read_bytes().splitlines()[0]) >= 3, shown
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 4, 12, 0, 0))
        session.drain(0.15)
        assert session.process.poll() is None
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        session.drain(0.15)
        assert screen(session).count(path.read_bytes().splitlines()[0]) >= 3
        # Collapse three restored panes to one. Closing the final pane now
        # intentionally mounts an empty buffer (T34), rather than doing nothing.
        for _ in range(2):
            session.send(" wc")
        assert session.process.poll() is None
        assert screen(session).count(path.read_bytes().splitlines()[0]) == 1, screen(session)
        session.send("iUNSAVED")
        session.normal()
        session.send(" wh wc")
        session.send(",")
        assert b"1/1" in screen(session), "closing a pane killed its buffer"
        session.send(b"\x1b", 0.15)
        session.quit()


def pane_ctrl_w(binary, folder):
    # Ctrl+W closes the focused pane; its buffer, unsaved work included, stays
    # open. In the final pane it closes the buffer instead (T97), showing the
    # previous buffer, and only the session's last buffer leaves a fresh
    # unnamed one.
    (folder / "alpha.txt").write_bytes(b"ALPHA")
    (folder / "beta.txt").write_bytes(b"BETA")
    with Session(binary, folder, "-r", "alpha.txt") as session:
        session.command("e beta.txt")
        session.send(" wh")
        assert screen(session).splitlines()[0].count(b"BETA") == 2, screen(session)
        session.send("iUNSAVED")
        session.send(b"\x17")
        shown = screen(session)
        assert shown.splitlines()[0].count(b"BETA") == 1, shown
        assert b"UNSAVEDBETA" in shown and b"Discard unsaved changes" not in shown, shown
        # Associated control text must not answer the final pane's question.
        session.send(b"\x1b[119;5;23u\x1b[119;5:3u")
        shown = screen(session)
        assert b"UNSAVEDBETA" in shown and b"Discard unsaved changes" in shown, shown
        session.send("y")
        shown = screen(session)
        assert b"ALPHA" in shown and b"[unnamed]" not in shown, shown
        session.send(",")
        assert b"1/1" in screen(session), screen(session)
        session.send(b"\x1b", 0.15)
        session.send(b"\x17")  # the session's last buffer: fresh unnamed
        shown = screen(session)
        assert b"ALPHA" not in shown and b"[unnamed]" in shown, shown
        session.send(b"\x17")  # fresh empty unnamed final pane: nothing to do
        session.send(",")
        assert b"1/1" in screen(session), screen(session)
        session.send(b"\x1b", 0.15)
        session.quit()
    assert (folder / "alpha.txt").read_bytes() == b"ALPHA"
    assert (folder / "beta.txt").read_bytes() == b"BETA"


def delete_lines(binary, folder):
    path = folder / "lines.txt"
    original = "one\r\n👩‍💻 two\r\nthree\r\nfour\r\nfive".encode()
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send("d", 0.4)
        shown = screen(session)
        assert b"one" in shown.splitlines()[0] and b"1:1 d" in shown, shown
        session.send(b"\x1b[100;1:3u")  # a release must not complete the prefix
        assert b"one" in screen(session).splitlines()[0]
        session.send(b"\x1b", 0.15)
        session.send("di")  # invalid continuation cancels without entering Insert
        assert b"Expected d" in screen(session)
        session.normal()
        session.send("W2dd")  # an explicit count also works with an existing selection
        session.send(b"\x13")
        assert path.read_bytes() == b"three\r\nfour\r\nfive"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original, "counted dd was not one undo unit"
        session.send(" wh")
        session.send("[2dd].")
        session.send(b"\x13")
        assert path.read_bytes() == b"five", "counted dd did not record and replay"
        assert screen(session).splitlines()[0].count(b"five") == 2, "shared pane did not adjust"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == b"three\r\nfour\r\nfive"
        session.send(b"\x12\x13")
        assert path.read_bytes() == b"five"
        session.send("999dd")
        session.send(b"\x13")
        assert path.read_bytes() == b"", "line count did not clamp at EOF"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == b"five"
        session.send("idd")
        session.send(b"\x13")
        assert path.read_bytes() == b"ddfive", "Insert dd was not literal"
        session.send(b"\x1b[HWd")  # select from the word start, then delete immediately
        session.send(b"\x13")
        assert path.read_bytes() == b""
        session.quit()


def selection_units(binary, folder):
    from selection_scenarios import run
    run(binary, folder, Session)


def home_line_movement(binary, folder):
    from home_line_scenarios import run
    run(binary, folder, Session)


def normal_bindings(binary, folder):
    from binding_scenarios import run
    run(binary, folder, Session)


def word_motions(binary, folder):
    path = folder / "words.txt"
    original = b"one two, three\nfour five\n"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send("e")
        assert b"1:4" in screen(session), screen(session)
        session.send("b")
        assert b"1:1" in screen(session), screen(session)
        for recipe, expected in [
            ("Wd", b" two, three\nfour five\n"),
            ("wld", b", three\nfour five\n"),
            ("2Wd", b", three\nfour five\n"),
            ("lWd", b" two, three\nfour five\n"),
            ("ewd", b"one , three\nfour five\n"),
        ]:
            session.send(b"\x1b[H" + recipe.encode() + b"\x13")
            assert path.read_bytes() == expected, (recipe, path.read_bytes(), screen(session))
            session.send(b"\x1a\x13")
            assert path.read_bytes() == original
        session.send(b"\x1b[HEB")
        assert b"1:1" in screen(session) and b"Unknown Normal command" in screen(session), screen(session)
        session.send("WEd\x13")
        assert path.read_bytes() == b" two, three\nfour five\n", "removed E changed the W selection"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original
        session.send(b"\x1b[HiwWeEbB\x13")
        assert path.read_bytes() == b"wWeEbB" + original, "word keys were not literal in Insert"
        session.send(b"\x1a" * 6 + b"\x13")
        assert path.read_bytes() == original
        session.send(b"\x1b[H[Wd].\x13")
        assert path.read_bytes() == b" , three\nfour five\n", "whole-word selection failed in macro playback"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == b" two, three\nfour five\n", "macro replay did not undo as one edit"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original
        session.send(b"\x1b[H\x1b[87;2;87u\x1b[87;2:3ud\x13")
        assert path.read_bytes() == b" two, three\nfour five\n", ("enhanced Shift+W/release", path.read_bytes(), screen(session))
        session.quit()


def normal_delete(binary, folder):
    path = folder / "delete.txt"
    path.write_text("👩‍💻abc\nz")
    with Session(binary, folder, "-r", path.name) as session:
        # Shift+Right selects the caret's grapheme and the next (T93).
        session.send(b"\x1b[1;2C")
        session.send("d")
        session.send(b"\x13")
        assert path.read_bytes() == b"bc\nz", "d split a Unicode grapheme"
        session.send("Wd")
        session.send(b"\x13")
        assert path.read_bytes() == b"\nz", "d did not delete the selected word"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == b"bc\nz"
        session.send(b"\x1b[H")
        session.send("[")
        # Shift+Right then Shift+Left selects exactly the caret's grapheme.
        session.send(b"\x1b[1;2C\x1b[1;2D")
        session.send("d].")
        session.send(b"\x13")
        assert path.read_bytes() == b"\nz", "d did not record and replay"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == b"c\nz"
        session.send(b"\x12\x13")
        assert path.read_bytes() == b"\nz"
        session.send("id")
        session.send(b"\x13")
        assert path.read_bytes() == b"d\nz", "Insert d was not literal"
        session.send(b"\x1b[1;5F")
        session.send("d")
        session.send(b"\x1b", 0.15)  # pending d at EOF is cancellable
        session.send(b"\x13")
        assert path.read_bytes() == b"d\nz", "pending d at EOF changed text"
        session.send("3di")
        assert b"Expected d" in screen(session)
        session.quit()


def macro_persistence_commands(binary, folder):
    first = folder / "first.txt"
    other = folder / "other file.txt"
    first.write_bytes(b"one\ntwo\n")
    other.write_bytes(b"")
    with Session(binary, folder, "-r", first.name) as session:
        session.send("[")
        session.command("e first.txt")
        session.command("2")
        session.send("iX")
        session.normal()
        session.command("e other file.txt")
        session.send("iA")
        session.normal()
        session.command("w")
        session.send("]")
        await_screen(session, b"Recording ready")
        assert other.read_bytes() == b"A"
        session.quit()
    with Session(binary, folder) as session:
        session.send(".")
        await_screen(session, b"Saved")
        assert other.read_bytes() == b"AA", other.read_bytes()
        session.quit("wq")
    assert first.read_bytes() == b"one\nXXtwo\n"
    with Session(binary, folder) as session:
        session.send("[iDRAFT")
        session.quit()  # Cancels the draft, retaining the previous recipe.
    with Session(binary, folder) as session:
        session.send(".")
        await_screen(session, b"Saved")
        assert b"DRAFT" in other.read_bytes(), other.read_bytes()
        assert other.read_bytes().count(b"A") == 4  # Draft plus one replayed A.
        session.send("[]")
        await_screen(session, b"Recording cleared")
        session.quit()
    with Session(binary, folder, "-r", first.name) as session:
        session.send(".")
        await_screen(session, b"No recorded sequence")
        session.quit()
    recipe = next((folder / "home/.config/me").glob("*/snapshot.repeat"))
    corrupted = bytearray(recipe.read_bytes())
    corrupted[-1] ^= 1
    recipe.write_bytes(corrupted)
    with Session(binary, folder) as session:
        await_screen(session, b"Recording checksum failed")
        session.send(".")
        await_screen(session, b"No recorded sequence")
        session.quit()
    assert recipe.read_bytes() == corrupted, "corrupt recording was silently overwritten"


def macro_unnamed_save(binary, folder):
    path = folder / "saved.txt"
    with Session(binary, folder, "-r") as session:
        session.send("[iBODY")
        session.normal()
        session.command("w")
        await_screen(session, b":w ")
        session.send("saved.txt\r")
        assert path.read_bytes() == b"BODY"
        session.send("]")
        session.quit()
    with Session(binary, folder) as session:
        session.send(".")
        await_screen(session, b"Saved")
        assert path.read_bytes() == b"BODYBODY"
        assert b" PLAY" not in screen(session)
        session.quit()


def macro_async_commands(binary, folder):
    environment = fake_nerd(folder)
    script = folder / "tools/nerd"
    source = script.read_text().replace(
        'sys.exit(0)  # LSP/indentation scenarios deliberately leave source bytes alone.',
        'time.sleep(0.6)\n    sys.exit(0)')
    script.write_text(source)
    path = folder / "saved.n"
    original = b"value:=42"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        session.send("[")
        session.command("1")
        session.command("w")
        await_screen(session, b"Saved")
        session.send("iMARK")
        session.normal()
        session.send("]")
        session.send(b"\x1a" * 4)
        assert b"MARKvalue" not in screen(session), screen(session)
        session.send(".")
        await_screen(session, b" PLAY")
        assert path.read_bytes() == original
        session.drain(1.2)
        assert b"MARKvalue" in screen(session), screen(session)
        assert b" PLAY" not in screen(session), screen(session)
        assert path.read_bytes() == original, "replay did not wait before its later edit"
        session.send(b"\x1a")
        assert b"MARKvalue" not in screen(session), screen(session)
        # Cancellation while awaiting format must prevent the following edit.
        session.send(".")
        await_screen(session, b" PLAY")
        session.send(b"\x07")
        session.drain(1.2)
        assert b"MARKvalue" not in screen(session), screen(session)
        # Failed asynchronous saves stop, rather than running the later edit.
        script.write_text(source.replace('time.sleep(0.6)\n    sys.exit(0)', 'time.sleep(0.3)\n    sys.exit(1)'))
        session.send(".")
        await_screen(session, b"Nerd format failed")
        session.drain(.3)
        assert b"MARKvalue" not in screen(session), screen(session)
        assert b" PLAY" not in screen(session), screen(session)
        session.quit()


def macro_overwrite_commands(binary, folder):
    path = folder / "source.txt"
    target = folder / "target.txt"
    path.write_bytes(b"source")
    with Session(binary, folder, "-r", path.name) as session:
        session.send("[")
        session.command("w target.txt")
        session.send("iAFTER")
        session.normal()
        session.send("]")
        session.send(b"\x1a")
        session.command("e source.txt")
        session.send(".")
        await_screen(session, b"exists - save?")
        assert target.read_bytes() == b"source"
        session.send("n")
        session.drain(.2)
        assert b"AFTERsource" not in screen(session), screen(session)
        assert b" PLAY" not in screen(session), screen(session)
        session.send(".")
        await_screen(session, b"exists - save?")
        session.send("y")
        await_screen(session, b"AFTERsource")
        assert target.read_bytes() == b"source"
        session.quit()


def recording_cancel(binary, folder):
    source = folder / "source.txt"
    source.write_bytes(b"BASE")
    with Session(binary, folder, "-r", source.name) as session:
        session.send("[iA")
        session.normal()
        session.send("]")
        session.send("[iB")
        session.send(b"\x1b[103;5:3u")  # Release cannot cancel.
        assert b" REC" in screen(session)
        session.send(b"\x1b[103;5;7u\x1b[103;5:3u")
        shown = screen(session)
        assert b" REC" not in shown and b"INSERT" in shown, shown
        assert b"Recording cancelled" in shown, shown
        session.send("C")
        session.normal()
        session.send(".")
        session.send(b"\x13")
        assert source.read_bytes() == b"ABCA" + b"BASE"
        session.send("[d")  # Cancel a draft with a pending delete prefix.
        session.send(b"\x07")
        assert b" REC" not in screen(session)
        session.send(".")
        session.send(b"\x13")
        assert source.read_bytes() == b"ABCAA" + b"BASE"
        session.send("[]")
        assert b"Recording cleared" in screen(session)
        session.send(".")
        assert b"No recorded sequence" in screen(session)
        session.quit()
    for command in ("q", "q!", "wq"):
        with Session(binary, folder, "-r", source.name) as session:
            session.send("[iDRAFT")
            session.quit(command)
    with Session(binary, folder, "-r", source.name) as session:
        session.send("[iSIGNAL")
        os.kill(session.process.pid, signal.SIGTERM)
        session.wait()


def repeat_recording(binary, folder):
    path = folder / "original.txt"
    path.write_bytes(b"BASE\n")
    with Session(binary, folder, "-r", path.name) as session:
        session.send("1[")
        assert b"does not accept a count" in screen(session) and b" REC" not in screen(session)
        session.normal()
        session.send("[")
        assert b" REC" in screen(session), screen(session)
        session.send("iAB")
        session.send(b"\x1b[122;5;26u\x1b[122;5:3u")  # undo B once
        session.send("iC")
        session.normal()
        session.send("1]")
        assert b"does not accept a count" in screen(session) and b" REC" in screen(session)
        session.normal()
        session.send("]")
        assert b" REC" not in screen(session), screen(session)
        session.send("1.")
        assert b"does not accept a count" in screen(session)
        session.normal()
        session.send(" wh")
        session.send(b"\x0e")
        session.normal()
        session.send(".")
        session.send(b"\x13")
        session.send("replayed.txt\r")
        replayed = folder / "replayed.txt"
        assert replayed.read_bytes() == b"AC", replayed.read_bytes()
        session.send(b"\x1a")
        session.send(b"\x13")
        assert replayed.read_bytes() == b"", "replay was not one undo unit"
        session.send(b"\x12\x13")
        assert replayed.read_bytes() == b"AC", "redo lost replay grouping"
        session.send(".")
        session.send(b"\x13")
        assert replayed.read_bytes() == b"ACAC"
        session.send(b"\x1a\x13")
        assert replayed.read_bytes() == b"AC"
        assert b"ACBASE" in screen(session), "replay changed another pane's buffer"
        assert path.read_bytes() == b"BASE\n"
        session.quit()
    with Session(binary, folder) as session:
        session.send(".")
        session.send(b"\x13")
        assert replayed.read_bytes() == b"ACAC", "completed recording did not survive restart"
        session.send(b"\x1a\x13")
        assert replayed.read_bytes() == b"AC", "recovered replay was not one undo unit"
        session.send(b"\x1a\x13")
        assert replayed.read_bytes() == b"", "recovered history lost grouping"
        session.send(b"\x12\x13")
        assert replayed.read_bytes() == b"AC"
        session.quit()


def repeat_failure(binary, folder):
    (folder / "source.txt").write_bytes(b"abc")
    with Session(binary, folder, "-r", "source.txt") as session:
        session.send("[iX")
        session.normal()
        session.send("Wy]")  # selection/copy succeeds in this buffer
        session.send(b"\x0e")
        session.normal()
        session.send(".")  # after inserting X, W at EOF leaves no selection for y
        shown = screen(session)
        assert b"Replay stopped at step" in shown and b"No selection" in shown, shown
        session.send(b"\x13")
        session.send("partial.txt\r")
        partial = folder / "partial.txt"
        assert partial.read_bytes() == b"X", "failed replay rolled back completed work"
        session.send(b"\x1a\x13")
        assert partial.read_bytes() == b"", "partial result did not undo as one unit"
        session.send(b"\x12\x13")
        assert partial.read_bytes() == b"X"
        session.quit()


def new_buffer(binary, folder):
    path = folder / "original.txt"
    path.write_bytes(b"ORIGINAL")
    with Session(binary, folder, "-r", path.name) as session:
        session.send("iUNSAVED")
        session.normal()
        session.send(" wh")
        session.send(b"\x0e")
        shown = screen(session)
        assert shown.count(b"UNSAVEDORIGINAL") == 1, shown
        assert b"[unnamed]" in shown and b"NORMAL" in shown, shown
        session.send('iFIRST')
        # Enhanced key + associated text + release must create exactly one buffer.
        session.send(b"\x1b[110;5;14u\x1b[110;5:3u")
        session.send('iSECOND')
        session.normal()
        session.send(",")
        assert b"3/3" in screen(session), screen(session)
        session.send(b"\x1b", 0.15)
        session.send(b"\x13")
        session.send("second.txt\r")
        assert (folder / "second.txt").read_bytes() == b"SECOND"
        assert path.read_bytes() == b"ORIGINAL", "Ctrl N wrote or discarded previous work"
        session.quit()
    with Session(binary, folder) as session:
        assert b"SECOND" in screen(session) and b"UNSAVEDORIGINAL" in screen(session)
        session.send(",")
        session.send("\r")  # previous unnamed buffer is selected initially
        assert b"FIRST" in screen(session), screen(session)
        session.quit()


def pane_file_picker(binary, folder):
    (folder / "first.txt").write_bytes(b"FIRST")
    (folder / "second.txt").write_bytes(b"SECOND")
    with Session(binary, folder, "-r", "first.txt") as session:
        before = screen(session)
        session.send(" ww")
        await_file_picker(session)
        session.send(b"\x1b", 0.15)
        assert screen(session) == before, "cancelled split picker changed the layout"
        session.send(" ww")
        await_file_picker(session)
        session.send("second.txt")
        session.drain(0.2)
        (folder / "second.txt").unlink()
        session.send("\r")
        assert b"Selected file no longer exists" in screen(session)
        session.send(b"\x1b", 0.15)
        session.normal()
        assert screen(session).count(b"FIRST") == 1
        (folder / "second.txt").write_bytes(b"SECOND")
        session.send(" ww")
        await_file_picker(session)
        session.send("second.txt")
        session.drain(0.2)
        session.send("\r")
        shown = screen(session)
        assert b"FIRST" in shown and b"SECOND" in shown, shown
        session.send("iX")
        session.send(b"\x13")
        assert (folder / "second.txt").read_bytes() == b"XSECOND"
        assert (folder / "first.txt").read_bytes() == b"FIRST"
        session.normal()
        session.send(" wc,")
        assert b"2/2" in screen(session), "pane close removed the picked buffer"
        session.send(b"\x1b", 0.15)
        session.quit()


def exit_input_cleanup(binary, folder):
    reports = b"\x1b[13;1:3u\x1b[<0;10;5m\x1b[?31u\x1b[?1;2c"
    home = folder / "home"
    home.mkdir(exist_ok=True)
    for kind in ("q", "q!", "signal"):
        master, slave = pty.openpty()
        original = termios.tcgetattr(slave)
        process = None
        output = bytearray()
        sent = False
        late = kind != "signal"
        try:
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
            process = subprocess.Popen([str(binary), "-r"], cwd=folder,
                                       stdin=slave, stdout=slave, stderr=slave,
                                       start_new_session=True,
                                       env={**os.environ, "HOME": str(home), "TERM": "xterm-256color"})
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                if select.select([master], [], [], 0.01)[0]:
                    output.extend(os.read(master, 65536))
                if not sent and b"\x1b[?1006h" in output:
                    if kind == "signal":
                        os.killpg(process.pid, signal.SIGTERM)
                    else:
                        os.write(master, b"\x1b")
                        time.sleep(0.15)
                        os.write(master, (":" + kind + "\r").encode() + reports * 8)
                    sent = True
                if not late and b"\x1b[<u" in output:
                    time.sleep(0.01)
                    os.write(master, reports)
                    late = True
                if process.poll() is not None:
                    break
            assert sent and late and process.wait(timeout=1) == 0, bytes(output[-2000:])
            assert termios.tcgetattr(slave) == original, "exit leaked terminal attributes"
            assert b"\x1b[?1049l" in output and b"\x1b[<u" in output
            os.write(master, b"shell-input\n")
            assert select.select([slave], [], [], 1)[0]
            leftover = os.read(slave, 4096)
            assert leftover == b"shell-input\n", (kind, "reports leaked into shell", leftover)
        finally:
            if process is not None and process.poll() is None:
                process.kill()
                process.wait()
            os.close(master)
            os.close(slave)

def markdown_incremental(binary, folder):
    path = folder / "incremental.md"
    original = b"Title\n===\n\nplain\n# Tail\n"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send(" wv")
        assert screen(session).count(b"Markdown LF") == 2
        response = session.send("i```\r")
        assert b"38;2;169;205;145" in response, "fence did not recolour the suffix"
        session.send(b"\x13")
        assert path.read_bytes() == b"```\n" + original, path.read_bytes()
        response = session.send(b"\x1a" * 4)
        assert b"38;2;130;185;240" in response, "undo did not restore headings"
        session.send(b"\x13")
        assert path.read_bytes() == original
        session.normal()
        response = session.send("jdd")
        assert b"38;2;216;222;233" in response, "removing underline did not repaint preceding text"
        session.send(b"\x13")
        assert path.read_bytes() == b"Title\n\nplain\n# Tail\n"
        response = session.send(b"\x1a")
        assert b"38;2;130;185;240" in response, "undo did not restore setext styling"
        session.send(b"\x13")
        assert path.read_bytes() == original
        session.quit()


def markdown_source(binary, folder):
    path = folder / "notes.MARKDOWN"
    original = "# Héading\r\n*emphasis* and [link](target)\n```nerd\n# code\n```\n".encode()
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        shown = screen(session)
        assert b"Markdown MIXED" in shown, shown
        assert "# Héading".encode() in shown and b"*emphasis*" in shown
        assert b"38;2;130;185;240" in session.output, "heading colour missing"
        assert b"38;2;169;205;145" in session.output, "code colour missing"
        session.send(" wv")  # Two row panes share the same Markdown buffer.
        assert screen(session).count(b"Markdown MIXED") == 2
        session.send("iX")
        session.send(b"\x13")
        assert path.read_bytes() == b"X" + original
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original
        session.quit()
    # Mode and ending analysis are derived again after snapshot restoration.
    with Session(binary, folder) as session:
        assert b"Markdown MIXED" in screen(session)
        session.quit()
    assert path.read_bytes() == original


def markdown_save_as(binary, folder):
    source = folder / "notes.txt"
    source.write_bytes(b"# title\n")
    target = folder / "existing.txt"
    target.write_bytes(b"ORIGINAL")
    with Session(binary, folder, "-r", source.name) as session:
        assert b"Plain Text LF" in screen(session)
        session.command("w notes.md")
        assert b"Markdown LF" in screen(session)
        assert (folder / "notes.md").read_bytes() == source.read_bytes()
        session.command("w missing/new.txt")
        assert b"Markdown LF" in screen(session), "failed save changed mode"
        session.command("w existing.txt")
        session.send("n")
        assert b"Markdown LF" in screen(session), "cancelled save changed mode"
        assert target.read_bytes() == b"ORIGINAL"
        session.command("w existing.txt")
        session.send("y")
        assert b"Plain Text LF" in screen(session)
        assert target.read_bytes() == b"# title\n"
        session.quit()


def markdown_indentation(binary, folder):
    for name, data, label, width in (
        ("empty.md", b"", b"Markdown LF", 2),
        ("plain.txt", b"", b"Plain Text LF", 4),
        ("windows.md", b"one\r\ntwo\r\n", b"Markdown CRLF", 2),
        ("detected.md", b"    one\n    two\n", b"Markdown LF", 4),
    ):
        path = folder / name
        path.write_bytes(data)
        with Session(binary, folder, "-r", name) as session:
            assert label in screen(session), screen(session)
            session.normal()
            session.send("i\tX")
            session.send(b"\x13")
            assert path.read_bytes() == b" " * width + b"X" + data, (name, path.read_bytes())
            session.send(b"\x1a\x13")  # Undo X; the inserted Tab remains separate.
            assert path.read_bytes() == b" " * width + data
            session.quit()


def fake_nerd(folder, mode="normal"):
    """Exercise the actual child transport without relying on diagnostic wording."""
    import json
    tools = folder / "tools"
    tools.mkdir(exist_ok=True)
    script = tools / "nerd"
    script.write_text("#!/usr/bin/env python3\n" + r'''
import json, os, sys, time
from pathlib import Path
root = Path(__file__).parent.parent
mode = MODE
if sys.argv[1:2] == ["format"]:
    sys.exit(0)  # LSP/indentation scenarios deliberately leave source bytes alone.
(root / "lsp.pid").write_text(str(os.getpid()))
documents = {}
def gate(name):
    (root / (name + ".waiting")).touch()
    while not (root / (name + ".release")).exists():
        time.sleep(0.02)
def send(message):
    body = json.dumps(message).encode()
    framed = f"Content-Length: {len(body)}\r\n\r\n".encode() + body
    if mode == "fragment":
        for offset in range(0, len(framed), 7):
            sys.stdout.buffer.write(framed[offset:offset + 7])
            sys.stdout.buffer.flush()
            time.sleep(0.001)
    else:
        sys.stdout.buffer.write(framed)
        sys.stdout.buffer.flush()
while True:
    headers = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            sys.exit(0)
        if line == b"\r\n":
            break
        key, value = line.decode().split(":", 1)
        headers[key.lower()] = value.strip()
    message = json.loads(sys.stdin.buffer.read(int(headers["content-length"])))
    with (root / "lsp.log").open("a") as log:
        log.write(json.dumps(message) + "\n")
    method = message.get("method")
    params = message.get("params")
    if method == "initialize":
        if mode == "gated":
            gate("startup")
        capabilities = {"positionEncoding": "utf-16", "textDocumentSync": 2}
        if mode == "completion":
            capabilities["completionProvider"] = {"triggerCharacters": ["."]}
        if (root / "actions.json").exists():
            capabilities["codeActionProvider"] = {"resolveProvider": True}
        send({"jsonrpc": "2.0", "id": message["id"], "result": {"capabilities": capabilities}})
    elif method == "textDocument/didOpen":
        document = params["textDocument"]
        documents[document["uri"]] = document["text"]
        if mode == "malformed":
            sys.stdout.buffer.write(b"Content-Length: broken\r\n\r\n")
            sys.stdout.buffer.flush()
        if mode == "death":
            sys.stderr.write("[lsp] fake server giving up é\n" + "x" * 5000 + "\n")
            sys.stderr.flush()
            sys.exit(3)
    elif method == "textDocument/didChange":
        documents[params["textDocument"]["uri"]] = params["contentChanges"][0]["text"]
    elif method == "textDocument/didClose":
        documents.pop(params["textDocument"]["uri"], None)
    elif method == "textDocument/definition" and params.get("position", {}).get("line") == 2147483647:
        if mode == "gated" and not (root / "analysis.release").exists():
            gate("analysis")
        if mode == "slow":
            time.sleep(0.6)
        for uri, text in documents.items():
            diagnostics = []
            if "BROKEN" in text:
                diagnostics = [{"range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 6}}, "severity": 1, "message": "Unknown BROKEN"}]
            if mode == "issues":
                diagnostics = [{"range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 6}}, "severity": 1, "message": f"Issue {index:02d} BROKEN"} for index in range(30)]
            if mode == "navigation":
                points = [(1, 0)] if uri.endswith("z.n") else [(2, 0), (0, 2)]
                diagnostics = [{"range": {"start": {"line": row, "character": col}, "end": {"line": row, "character": col}}, "severity": 1, "message": "Navigation issue", "data": {"nerdRendered": f"\x1b[31m{uri}:{row + 1}:{col + 1}\x1b[0m\nNavigation issue\nNote: detail for {row + 1}\nHelp: try a correction"}} for row, col in points]
            send({"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics", "params": {"uri": uri, "diagnostics": diagnostics}})
        send({"jsonrpc": "2.0", "id": message["id"], "result": []})
    elif method == "textDocument/completion" and mode == "completion":
        configuration = json.loads((root / "completion.json").read_text())
        if configuration.get("gated"):
            gate("completion")
        send({"jsonrpc": "2.0", "id": message["id"], "result": configuration["result"]})
        (root / "completion.replied").write_text(str(message["id"]))
    elif method == "textDocument/definition":
        if mode == "definition-slow":
            time.sleep(0.65)
        configuration = json.loads((root / "definition.json").read_text())
        send({"jsonrpc": "2.0", "id": message["id"], **configuration})
    elif method == "textDocument/rename":
        if mode == "rename-slow":
            time.sleep(0.65)
        fixture = root / "rename.json"
        configuration = json.loads(fixture.read_text()) if fixture.exists() else {"result": {"changes": {}}}
        # Same-name requests discover ranges without applying an edit.
        result = configuration.get("result", {})
        for edits in result.get("changes", {}).values():
            for edit in edits:
                edit["newText"] = params["newName"]
        for document in result.get("documentChanges", []):
            for edit in document.get("edits", []):
                edit["newText"] = params["newName"]
        send({"jsonrpc": "2.0", "id": message["id"], **configuration})
    elif method == "textDocument/codeAction":
        send({"jsonrpc": "2.0", "id": message["id"], "result": json.loads((root / "actions.json").read_text())})
    elif method == "codeAction/resolve":
        resolved = dict(params)
        resolved["edit"] = json.loads((root / "resolved.json").read_text())
        send({"jsonrpc": "2.0", "id": message["id"], "result": resolved})
    elif method == "workspace/executeCommand":
        # Like Ruff's commands: ask the client to apply an edit, wait for the
        # answer (recorded in the log by the read loop), then finish.
        uri = params["arguments"][0]
        send({"jsonrpc": "2.0", "id": "apply-1", "method": "workspace/applyEdit", "params": {"edit": {"changes": {uri: [{"range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 0}}, "newText": "-- organised\n"}]}}}})
        pending_command = message["id"]
    elif "method" not in message and message.get("id") == "apply-1":
        send({"jsonrpc": "2.0", "id": pending_command, "result": None})
    elif method == "shutdown":
        send({"jsonrpc": "2.0", "id": message["id"], "result": None})
    elif method == "exit":
        sys.exit(0)
'''.replace("MODE", repr(mode)))
    script.chmod(0o755)
    return {"PATH": str(tools) + os.pathsep + os.environ["PATH"]}


def code_actions_transport(binary, folder):
    """Space a lists actions with context, resolves, runs commands and applies server edits."""
    import json
    case = folder / "code-actions"
    case.mkdir()
    path = case / "fix.n"
    path.write_bytes(b"main : fn () {}\nBROKEN\n")
    uri = "file://" + str(path)
    (case / "actions.json").write_text(json.dumps([
        {"title": "Insert note", "kind": "refactor", "edit": {"changes": {uri: [{"range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 0}}, "newText": "-- note\n"}]}}},
        {"title": "Change colon", "kind": "quickfix", "isPreferred": True, "edit": {"changes": {uri: [{"range": {"start": {"line": 0, "character": 5}, "end": {"line": 0, "character": 6}}, "newText": "::"}]}}},
        {"title": "Lazy rename", "kind": "refactor.rewrite", "data": 1},
        {"title": "Organise", "command": "fake.organise", "arguments": [uri]},
    ]))
    (case / "resolved.json").write_text(json.dumps({"changes": {uri: [{"range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 4}}, "newText": "start"}]}}))
    environment = fake_nerd(case)
    with Session(binary, case, "-r", path.name, environment=environment) as session:
        await_screen(session, b"E:1")
        session.send(" a")
        await_screen(session, b"Code actions")
        shown = screen(session)
        assert b"Enter apply" in shown, shown
        # The preferred quick fix is listed first and marked.
        rows = [row for row in shown.splitlines() if b"Change colon" in row or b"Insert note" in row]
        assert b"Change colon" in rows[0] and "★".encode() in rows[0], rows
        log = [json.loads(line) for line in (case / "lsp.log").read_text().splitlines()]
        request = [entry for entry in log if entry.get("method") == "textDocument/codeAction"][-1]
        assert request["params"]["range"]["start"] == {"line": 0, "character": 0}, request
        assert [item["message"] for item in request["params"]["context"]["diagnostics"]] == ["Unknown BROKEN"], request
        session.send(b"\x1b", 0.2)
        assert b"Code actions" not in screen(session)
        # Ctrl+. (Kitty form) opens them in Insert and Normal without typing.
        session.send("i", 0.2)
        session.send(b"\x1b[46;5u")
        await_screen(session, b"Code actions")
        session.send(b"\x1b", 0.2)
        assert b"Code actions" not in screen(session)
        session.send(b"\x1b", 0.2)
        session.send(b"\x1b[46;5u")
        await_screen(session, b"Code actions")
        session.send(b"\x1b", 0.2)
        assert b"Code actions" not in screen(session)
        session.send(b"\x13", 0.3)
        assert path.read_bytes() == b"main : fn () {}\nBROKEN\n", path.read_bytes()
        # Pick the fix on line one by filtering the picker.
        session.send(" a")
        await_screen(session, b"Code actions")
        session.send("colon\r", 0.3)
        session.send(b"\x13", 0.3)
        assert path.read_bytes() == b"main :: fn () {}\nBROKEN\n", path.read_bytes()
        assert b"Applied Change colon" in screen(session) or b"Saved" in screen(session), screen(session)
        # A lazily computed action is resolved before it applies.
        time.sleep(0.4)
        session.send(" a")
        await_screen(session, b"Code actions")
        session.send("lazy\r", 0.5)
        session.send(b"\x13", 0.3)
        assert path.read_bytes() == b"start :: fn () {}\nBROKEN\n", path.read_bytes()
        # A command runs on the server, which calls back with an edit.
        time.sleep(0.4)
        session.send(" a")
        await_screen(session, b"Code actions")
        session.send("organise\r")
        await_screen(session, b"Ran Organise")
        session.send(b"\x13", 0.3)
        assert path.read_bytes() == b"-- organised\nstart :: fn () {}\nBROKEN\n", path.read_bytes()
        log = [json.loads(line) for line in (case / "lsp.log").read_text().splitlines()]
        answer = [entry for entry in log if entry.get("id") == "apply-1"]
        assert answer and answer[0]["result"] == {"applied": True}, answer
        # Undo reverts the server's edit like any other.
        session.send(b"\x1a\x13", 0.3)
        assert path.read_bytes() == b"start :: fn () {}\nBROKEN\n", path.read_bytes()
        session.quit()


def code_actions_real(binary, folder):
    """Nerd's own server and Ruff supply working quick fixes through Space a."""
    case = folder / "code-actions-real"
    case.mkdir()
    path = case / "colon.n"
    path.write_bytes(b"main : fn () {\n}\n")
    with Session(binary, case, "-r", path.name) as session:
        await_screen(session, b"E:1", seconds=25)
        # Nerd offers its fix with the caret on the single colon.
        session.send("5l a")
        await_screen(session, b"Change", seconds=25)
        session.send(b"\r", 0.3)
        session.send(b"\x13", 0.5)
        assert path.read_bytes() == b"main :: fn () {\n}\n", path.read_bytes()
        session.quit()
    python = case / "unused.py"
    python.write_bytes(b"import os\nprint(1)\n")
    with Session(binary, case, "-r", python.name) as session:
        await_screen(session, b"W:1", seconds=10)
        session.send(" a")
        await_screen(session, b"Remove unused import", seconds=10)
        session.send("remove unused\r", 0.5)
        session.send(b"\x13", 0.5)
        assert python.read_bytes() == b"print(1)\n", python.read_bytes()
        session.quit()


def await_screen(session, expected, seconds=5):
    finish = time.monotonic() + seconds
    while time.monotonic() < finish:
        if expected in screen(session):
            return
        session.drain(0.05)
    raise AssertionError((expected, screen(session), bytes(session.output[-2000:])))


def assert_lsp_gone(folder):
    pid_file = folder / "lsp.pid"
    assert pid_file.exists(), "language server never started"
    pid = int(pid_file.read_text())
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return
    raise AssertionError(f"language server {pid} was not reaped")


def c_highlighting(binary, folder):
    source = b'{\n/* } */\nchar *s = "}";\n// continued \\\n} comment\n}\n'
    path = folder / "main.c"
    path.write_bytes(source)
    with Session(binary, folder, "-r", path.name) as session:
        assert b"C LF" in screen(session), screen(session)
        assert b"38;2;130;185;240" in session.output, "type colour missing"
        assert b"38;2;169;205;145" in session.output, "string colour missing"
        assert b"38;2;115;130;153" in session.output, "comment colour missing"
        session.send("%")
        assert b"6:1" in screen(session), screen(session)
        session.send("%")
        assert b"1:1" in screen(session), screen(session)
        session.send(" wv")
        assert screen(session).count(b"C LF") == 2
        session.command("w api.h")
        assert b"C LF" in screen(session), screen(session)
        assert (folder / "api.h").read_bytes() == source
        session.command("w plain.txt")
        assert b"Plain Text LF" in screen(session), screen(session)
        session.quit()
    assert path.read_bytes() == source


def python_mode(binary, folder):
    path = folder / "demo with spaces.py"
    original = b"import os\nprint( 'PYTHON-RUN' )\n"
    path.write_bytes(original)
    (folder / "ruff.toml").write_text("[format]\nquote-style = 'single'\n")
    expected = subprocess.run(["ruff", "format", "--stdin-filename", str(path), "-"], input=original, capture_output=True, check=True).stdout
    with Session(binary, folder, "-r", path.name) as session:
        await_screen(session, b"Python")
        await_screen(session, b"W:1", seconds=10)
        session.send(b"\x1b[19~")
        await_screen(session, b"[F401]")
        assert b"any key dismisses" in screen(session), screen(session)
        session.send(b"\x1b", 0.2)
        session.send(b"\x13", 0.3)
        finish = time.monotonic() + 5
        while path.read_bytes() != expected and time.monotonic() < finish:
            session.drain(0.1)
        assert path.read_bytes() == expected, (path.read_bytes(), screen(session))
        session.send(b"\x1a")
        session.command("w original.txt")
        assert (folder / "original.txt").read_bytes() == original, "Python formatting was not undoable"
        session.command("e " + path.name)
        session.send(b"\x1b[15~")  # F5
        await_screen(session, b"Output")
        await_screen(session, b"PYTHON-RUN", seconds=15)
        await_screen(session, b"Exit 0", seconds=15)
        assert b"uv run" in screen(session), screen(session)
        session.send(b"\x1b", 0.2)
        session.send(b"\x1b[18~")  # F7 -> Ruff check
        await_screen(session, b"ruff check")
        await_screen(session, b"Exit 1", seconds=10)
        assert b"F401" in screen(session), screen(session)
        session.send(b"\x1b", 0.2)
        session.command("e indent.py")
        session.send("idef f():\rreturn 1")
        session.send(b"\x13", 0.3)
        indentation = folder / "indent.py"
        finish = time.monotonic() + 5
        while (not indentation.exists() or indentation.read_bytes() != b"def f():\n    return 1\n") and time.monotonic() < finish:
            session.drain(0.1)
        assert indentation.read_bytes() == b"def f():\n    return 1\n", (indentation.read_bytes(), screen(session))
        session.quit()
    assert path.read_bytes() == expected


def mode_commands(binary, folder):
    path = folder / "run with spaces.n"
    source = b'use std.io\nmain :: fn () { prn("NERD-RUN") }\n'
    path.write_bytes(source)
    with Session(binary, folder, "-r", path.name) as session:
        session.send(b"\x1b[15~")
        await_screen(session, b"NERD-RUN", seconds=30)
        await_screen(session, b"Exit 0", seconds=30)
        assert b"nerd run" in screen(session), screen(session)
        session.send(b"\x1b", 0.2)
        session.send(b"\x1b[18~")
        await_screen(session, b"nerd build")
        await_screen(session, b"Exit 0", seconds=30)
        session.send(b"\x1b", 0.2)
        session.send("iCHANGED")
        session.send(b"\x1b[15~")
        await_screen(session, b"Save the current file")
        session.normal()
        session.send(b"\x1a")
        session.quit()
    assert path.read_bytes() == source


def language_assistance(binary, folder):
    path = folder / "assist.n"
    path.write_text("Point :: plex { value i32 }\nmain :: fn () {\n    point: Point\n    point\n}\n")
    with Session(binary, folder, "-r", path.name) as session:
        await_screen(session, b"E:", seconds=25)
        session.send("jjjA.")
        await_screen(session, b"Completion", seconds=25)
        session.send(b"\t")
        session.send(b"\x1b", .2)
        session.send("hZ")
        await_screen(session, b"Hover", seconds=25)
        shown = screen(session)
        assert b"```" not in shown, shown
        session.send(b"\x1b", .2)
        session.send(b"\x13")
        deadline = time.monotonic() + 15
        while b"point.value" not in path.read_bytes() and time.monotonic() < deadline:
            session.drain(.1)
        assert b"point.value" in path.read_bytes(), path.read_bytes()
        session.quit()
    path.write_text("add :: fn (a: i32, b: i32) -> i32 { return a + b }\nmain :: fn () {\n    add\n}\n")
    with Session(binary, folder, "-r", path.name) as session:
        await_screen(session, b"E:", seconds=25)
        session.send("jjA(")
        await_screen(session, b"b: i32", seconds=25)
        assert b"Argument" not in screen(session) and b"Signature" not in screen(session)
        session.send("1,")
        await_screen(session, b"b: i32", seconds=25)
        session.normal()
        session.quit("q!")


def completion_escape(binary, folder):
    """Empty/pending completion cannot consume the Escape that leaves Insert."""
    import json
    path = folder / "main.n"
    source = b"obj.na\n"
    path.write_bytes(source)
    environment = fake_nerd(folder, "completion")
    configuration = folder / "completion.json"
    replied = folder / "completion.replied"

    def configure(result, gated=False):
        replied.unlink(missing_ok=True)
        configuration.write_text(json.dumps({"result": result, "gated": gated}))

    def wait_file(session, file):
        deadline = time.monotonic() + 10
        while not file.exists() and time.monotonic() < deadline:
            session.drain(.1)
        assert file.exists(), (file, screen(session))
        session.drain(.2)

    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        await_screen(session, b"E:0")
        configure([])
        session.send("A")
        session.send(b"\x1b[32;5u")
        wait_file(session, replied)
        session.send(b"\x1b", .2)
        assert b"NORMAL" in screen(session) and b"Completion" not in screen(session), screen(session)

        candidates = [{"label": "name"}, {"label": "nature"}]
        configure(candidates)
        session.send("i")
        session.send(b"\x1b[32;5u")
        await_screen(session, b"Completion")
        session.send(b"\x1b", .2)
        assert b"INSERT" in screen(session) and b"Completion" not in screen(session), screen(session)
        session.send(b"\x1b", .2)
        assert b"NORMAL" in screen(session), screen(session)

        configure(candidates, gated=True)
        session.send("i")
        session.send(b"\x1b[32;5u")
        wait_file(session, folder / "completion.waiting")
        session.send(b"\x1b", .2)
        assert b"NORMAL" in screen(session) and b"Completion" not in screen(session), screen(session)
        (folder / "completion.release").touch()
        wait_file(session, replied)
        assert b"NORMAL" in screen(session) and b"Completion" not in screen(session), screen(session)
        session.quit("q!")
    assert path.read_bytes() == source
    assert_lsp_gone(folder)


def large_lsp_documents(binary, folder):
    from large_lsp_scenarios import run
    return run(binary, folder, Session, screen)


def mouse_short_file(binary, folder):
    path = folder / "short.txt"
    original = b"first\nsecond\nthird\nfourth"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        assert b"\x1b[?1003h" in session.output
        assert b"\x1b[?1006h" in session.output
        session.send(b"\x1b[<65;5;5M")
        shown = screen(session)
        assert b"fourth" in shown.splitlines()[0], shown
        assert b"1:1" in shown, "wheel moved the caret"
        session.send(b"\x1b[<65;5;5M")
        assert b"fourth" in screen(session).splitlines()[0], "scrolled past the last line"
        session.send(b"\x1b[<64;5;5M")
        assert b"first" in screen(session).splitlines()[0]
        session.send("i")
        session.send(b"\x1b[<0;6;2M\x1b[<0;6;2m")
        shown = screen(session)
        assert b"NORMAL" in shown and b"2:3" in shown, shown
        session.send("iX\x13")
        assert path.read_bytes() == b"first\nseXcond\nthird\nfourth"
        session.quit()


def mouse_after_run(binary, folder):
    (folder / ".git").mkdir()
    (folder / "Justfile").write_text("run:\n    @echo short.txt:1:1: MOUSE-RUN\n")
    path = folder / "short.txt"
    # Both Escape and visiting an Output location must release panel input.
    for close in (b"\x1b", b"\x1bOS", b"\t\r"):
        path.write_bytes(b"first\nsecond\nthird\nfourth")
        with Session(binary, folder, "-r", path.name) as session:
            session.send(b"\x1b[15~")
            await_screen(session, b"MOUSE-RUN", seconds=15)
            await_screen(session, b"Exit 0", seconds=15)
            session.send(close, 0.2)
            session.send(b"\x1b[<65;5;5M")
            shown = screen(session)
            assert b"fourth" in shown.splitlines()[0], (close, shown)
            assert b"1:1" in shown, "wheel moved the caret"
            session.send(b"\x1b[<64;5;5M")
            session.send(b"\x1b[<0;6;2M\x1b[<0;6;2m")
            shown = screen(session)
            assert b"2:3" in shown, (close, shown)
            session.send("iX\x13")
            assert path.read_bytes() == b"first\nseXcond\nthird\nfourth"
            session.quit()


def viewport_controls(binary, folder):
    path = folder / "wheel.txt"
    original = "".join(f"ROW-{index:03} " + "x" * 30 + "\n" for index in range(80))
    path.write_text(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send("5j")
        session.send(b"\x1b[<65;5;5M", .3)
        assert b"ROW-003" in screen(session).splitlines()[0], screen(session)
        session.send(b"\x1b[<64;5;5M", .3)
        assert b"ROW-000" in screen(session).splitlines()[0], screen(session)
        session.send("30jzz")
        shown = screen(session).splitlines()
        assert any(b"ROW-035" in row for row in shown[8:15]), shown
        session.send("zt")
        assert b"ROW-035" in screen(session).splitlines()[1], screen(session)
        session.send("zb")
        shown = screen(session).splitlines()
        assert any(b"ROW-035" in row for row in shown[-5:-1]), shown
        session.send("iMARK")
        session.send(b"\x13")
        assert path.read_text() == original.replace("ROW-035", "MARKROW-035")
        session.quit()


def justfile_commands(binary, folder):
    # A Justfile in the project folder overrides the mode's own F5/F7 hooks,
    # even when starting in a subfolder and editing a mode with no hook.
    if shutil.which("just") is None:
        return False
    (folder / ".git").mkdir()
    (folder / "Justfile").write_text("run:\n    @echo JUST-RUN-$(basename $PWD)\n\nbuild:\n    @echo JUST-BUILD\n")
    start = folder / "docs"
    start.mkdir()
    path = start / "notes.md"
    path.write_bytes(b"# Notes\n")
    with Session(binary, start, "-r", path.name) as session:
        session.send(b"\x1b[15~")  # F5
        await_screen(session, b"JUST-RUN-" + folder.name.encode(), seconds=15)
        await_screen(session, b"Exit 0", seconds=15)
        assert b"just run" in screen(session), screen(session)
        session.send(b"\x1b", 0.2)
        session.send(b"\x1b[18~")  # F7
        await_screen(session, b"JUST-BUILD", seconds=15)
        assert b"just build" in screen(session), screen(session)
        session.send(b"\x1b", 0.2)
        session.send("iCHANGED")
        session.send(b"\x1b[15~")
        await_screen(session, b"Save the current file")
        session.normal()
        session.send(b"\x1a")

        session.send(b"\x1b[15;5~")  # Ctrl+F5
        await_screen(session, b"Markdown has no Run hook")

        source = start / "run with spaces.n"
        source.write_text('use std.io\nmain :: fn () { prn("FILE-RUN") }\n')
        session.command("e " + source.name)
        session.send("i")
        session.send(b"\x1b[15;5~")  # Ctrl+F5 in Insert
        await_screen(session, b"nerd run")
        await_screen(session, b"FILE-RUN", seconds=30)
        await_screen(session, b"Exit 0", seconds=30)
        session.send(b"\x1b[18;5~")  # Ctrl+F7 from Output
        await_screen(session, b"nerd build")
        await_screen(session, b"Exit 0", seconds=30)
        session.normal()
        session.quit()
    assert path.read_bytes() == b"# Notes\n"


def mode_command_cancel(binary, folder):
    path = folder / "slow.py"
    path.write_text("import time\nprint('STARTED', flush=True)\ntime.sleep(60)\n")
    with Session(binary, folder, "-r", path.name) as session:
        session.send(b"\x1b[15~")
        await_screen(session, b"STARTED", seconds=15)
        session.send(b"\x1b", 0.2)
        assert b"Ctrl+G stops" not in screen(session), screen(session)
        session.send("l")
        session.command("output")
        await_screen(session, b"Running")
        session.send(b"\x07")
        await_screen(session, b"Exit 130")
        session.send(b"\x1b", 0.2)
        session.quit()


def diagnostic_navigation(binary, folder):
    primary = folder / "a space #é.n"
    helper = folder / "z.n"
    original = "😀one\nsecond\nthird\n".encode()
    primary.write_bytes(original)
    helper.write_bytes(b"helper\nsecond\n")
    environment = fake_nerd(folder, "navigation")
    with Session(binary, folder, "-r", primary.name, helper.name, environment=environment) as session:
        await_screen(session, b"E:2 W:0")
        session.send(" d", 0.3)
        assert b"Esc close" not in screen(session), screen(session)
        session.send("d", 0.3)
        await_screen(session, b"Diagnostics")
        assert b"file:///" not in screen(session), screen(session)
        assert b"%20" not in screen(session), screen(session)
        assert primary.name.encode() in screen(session), screen(session)
        session.send(b"\x1b", 0.2)
        session.send(" dn")
        await_screen(session, b"1:3")
        assert b"any key dismisses" in screen(session), screen(session)
        assert b"Note: detail for 1" in screen(session), screen(session)
        assert b"Help: try a correction" in screen(session), screen(session)
        session.send(b"\x1b[C")
        assert b"any key dismisses" not in screen(session), screen(session)
        await_screen(session, b"1:4")
        session.send(b"\x1b[19~")  # F8 aliases next diagnostic
        await_screen(session, b"3:1")
        assert b"Note: detail for 3" in screen(session), screen(session)
        session.send(" dn")
        await_screen(session, b"2:1")
        assert b"z.n" in screen(session), screen(session)
        session.send(b"\x1b[19~")
        await_screen(session, b"1:3")
        assert primary.name.encode() in screen(session), screen(session)
        session.send(" dp")
        await_screen(session, b"2:1")
        assert b"z.n" in screen(session), screen(session)
        assert b"Note: detail for 2" in screen(session), screen(session)
        session.send(b"\x1b[1;3D")
        await_screen(session, b"1:3")
        assert b"any key dismisses" not in screen(session), screen(session)
        session.quit()
    assert primary.read_bytes() == original
    assert helper.read_bytes() == b"helper\nsecond\n"
    assert_lsp_gone(folder)


def lsp_issues(binary, folder):
    path = folder / "main.n"
    path.write_bytes(b"BROKEN\n")
    environment = fake_nerd(folder, "issues")
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        await_screen(session, b"E:30 W:0")
        session.send(" dd", 0.3)
        await_screen(session, b"Diagnostics")
        assert b"Issue 00" in screen(session), screen(session)
        session.send(b"\x1b[F")  # End
        assert b"Issue 29" in screen(session), screen(session)
        session.send("iMUST_NOT_INSERT")
        session.send(b"\x1b[H")  # Home
        assert b"Issue 00" in screen(session), screen(session)
        session.send(b"\x1b[6~\x1b[5~")  # PageDown / PageUp
        session.send(b"\x1b", 0.2)
        assert b"Diagnostics" not in screen(session), screen(session)
        session.command("diagnostics")
        await_screen(session, b"Diagnostics")
        session.send(b"\x1b", 0.2)
        session.send(b"\x13")
        assert path.read_bytes() == b"BROKEN\n", path.read_bytes()
        session.quit()
    assert_lsp_gone(folder)


def lsp_slow_pending(binary, folder):
    path = folder / "main.n"
    path.write_bytes(b"value :: 42\n")
    environment = fake_nerd(folder, "gated")

    def wait_file(session, name):
        deadline = time.monotonic() + 8
        while not (folder / name).exists() and time.monotonic() < deadline:
            session.drain(0.05)
        assert (folder / name).exists(), (name, screen(session))

    def hold(session, name):
        wait_file(session, name + ".waiting")
        deadline = time.monotonic() + 11
        while time.monotonic() < deadline:
            session.drain(0.05)
            assert session.process.poll() is None
            assert b"LSP!" not in screen(session), screen(session)
        session.command("diagnostics")
        expected = b"starting" if name == "startup" else b"analysing"
        assert expected in screen(session) and b"elapsed" in screen(session), screen(session)
        session.send(b"\x1b", 0.2)

    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        hold(session, "startup")
        (folder / "startup.release").touch()
        wait_file(session, "analysis.waiting")
        session.send("i-- edited while waiting\r")
        session.send(b"\x1b", 0.2)
        hold(session, "analysis")
        (folder / "analysis.release").touch()
        await_screen(session, b"E:0 W:0", seconds=8)
        session.send(b"\x13")
        assert path.read_bytes() == b"-- edited while waiting\nvalue :: 42\n", path.read_bytes()
        session.quit()
    assert_lsp_gone(folder)


def nerd_highlighting(binary, folder):
    source = b'main :: fn() {\n value := "-- literal"\n -- comment\n}\n'
    path = folder / "main.n"
    path.write_bytes(source)
    environment = fake_nerd(folder, "fragment")
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        await_screen(session, b"Nerd LF LSP E:0 W:0")
        assert b"38;2;199;146;234" in session.output, "keyword colour missing"
        assert b"38;2;169;205;145" in session.output, "string colour missing"
        assert b"38;2;115;130;153" in session.output, "comment colour missing"
        session.send(" wv")
        assert screen(session).count(b"Nerd LF") == 2
        session.send('i"""')
        session.send(b"\x13")
        assert path.read_bytes() == b'"""' + source
        session.send(b"\x1a" * 3 + b"\x13")
        assert path.read_bytes() == source
        session.command("w copy.md")
        assert b"Markdown LF" in screen(session)
        session.quit()
    assert_lsp_gone(folder)
    with Session(binary, folder) as session:
        assert b"Markdown LF" in screen(session)
        session.quit()


def nerd_diagnostics(binary, folder):
    import json
    path = folder / "space #é.n"
    path.write_bytes(b"BROKEN\n")
    environment = fake_nerd(folder, "slow")
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        # Edit during the first delayed analysis. Its error must never become current.
        session.send("dd")
        session.drain(0.8)
        assert b"E:1" not in screen(session)
        await_screen(session, b"E:0 W:0")
        session.send("iBROKEN")
        await_screen(session, b"E:1 W:0")
        session.command("diagnostics")
        assert b"Unknown BROKEN" in screen(session)
        assert b"Diagnostics" in screen(session)
        assert b"columns use UTF-16" not in screen(session)
        assert b"Nerd diagnostics" not in screen(session)
        session.normal()
        session.send(b"\x1a" * 6)
        await_screen(session, b"E:0 W:0")
        session.quit()
    assert_lsp_gone(folder)
    events = [json.loads(line) for line in (folder / "lsp.log").read_text().splitlines()]
    methods = [event["method"] for event in events]
    assert "textDocument/didOpen" in methods and "textDocument/didChange" in methods
    assert "shutdown" in methods and "exit" in methods, methods
    opened = next(event for event in events if event["method"] == "textDocument/didOpen")
    assert "%20%23%C3%A9.n" in opened["params"]["textDocument"]["uri"]
    assert path.read_bytes() == b"BROKEN\n", "diagnostics wrote the source file"


def nerd_lsp_failures(binary, folder):
    for mode in ("death", "malformed"):
        case = folder / mode
        case.mkdir()
        path = case / "main.n"
        path.write_bytes(b"main :: fn() {}\n")
        environment = fake_nerd(case, mode)
        with Session(binary, case, "-r", path.name, environment=environment) as session:
            await_screen(session, b"LSP!")
            await_screen(session, b"LSP failed")
            log = (case / "home" / ".config" / "me" / "lsp.log").read_text()
            assert "· Nerd LSP · ME process" in log and "main.n (version 1)" in log, log
            if mode == "death":
                assert "Failed: Nerd LSP exited" in log, log
                assert "exited with status 3" in log, log
                assert "  [lsp] fake server giving up é\n" in log, log
                assert "x" * 300 + "…\n" in log and "x" * 500 not in log, log
            else:
                assert "Failed: Invalid Nerd LSP content length" in log, log
                assert "still running; ME stopped it" in log, log
            session.command("lsp-log")
            await_screen(session, b"lsp.log")
            assert b"Failed:" in screen(session), screen(session)
            session.command("buffer 1")
            session.command("diagnostics")
            assert b":lsp-log shows details" in screen(session), screen(session)
            session.normal()
            session.send("iX")
            session.send(b"\x13")
            assert path.read_bytes().startswith(b"X"), "server failure blocked editing"
            assert_lsp_gone(case)
            fake_nerd(case)
            session.command("lsp-restart")
            await_screen(session, b"E:0 W:0")
            log = (case / "home" / ".config" / "me" / "lsp.log").read_text()
            assert "Restarted with :lsp-restart" in log, log
            pid = int((case / "lsp.pid").read_text())
            os.kill(pid, signal.SIGSTOP)
            started = time.monotonic()
            session.quit()
            assert time.monotonic() - started < 2, "stopped server blocked quitting"
        assert_lsp_gone(case)


def nerd_lsp_real(binary, folder):
    path = folder / "real.n"
    path.write_bytes(b"main :: fn() {}\n")
    with Session(binary, folder, "-r", path.name) as session:
        await_screen(session, b"Nerd LF LSP E:0 W:0", seconds=10)
        session.send("ddimain :: fn() { no_such_symbol() }")
        await_screen(session, b"E:1", seconds=10)
        session.command("diagnostics")
        assert b"no_such_symbol" in screen(session)
        assert b"file:///" not in screen(session), screen(session)
        session.quit()
    assert path.read_bytes() == b"main :: fn() {}\n"


def nerd_definition_real(binary, folder):
    main = folder / "main.n"
    helper = folder / "helper.n"
    main.write_text("use helper\nmain :: fn() {\n    _ := destination()\n}\n")
    helper.write_text("pub destination :: fn() -> i32 { return 7 }\n")
    with Session(binary, folder, "-r", main.name) as session:
        await_screen(session, b"E:0", seconds=10)
        session.send("jj9lgd")
        await_screen(session, b"helper.n", seconds=10)
        assert b"2/2" in screen(session), screen(session)
        session.send(b"\x1b[1;3D")  # Alt+Left: exact call-site position.
        await_screen(session, b"3:10")
        assert b"1/2" in screen(session), screen(session)
        session.send(b"\x1b[1;3C")
        assert b"2/2" in screen(session), screen(session)
        session.send(b"\x1b[1;3D")
        session.send(b"\x1b[24~")  # F12 shares gd lookup and cursor history.
        await_screen(session, b"2/2")  # Reuse helper; never a third buffer.
        session.send(b"\x1b[1;3D")
        session.send("g")
        session.send(b"\x1b", 0.15)
        session.send("l")  # Cancelled prefix leaves ordinary movement intact.
        assert b"3:11" in screen(session), screen(session)
        session.quit()

    # Real UTF-16 request and response conversion, including a non-BMP scalar.
    unicode = folder / "unicode.n"
    source = 'take :: fn(_text: string, _value: i32) {}\nvalue :: 1\nmain :: fn() { take("é😀", value) }\n'
    unicode.write_text(source)
    prefix = source.splitlines()[2].split("value")[0]
    with Session(binary, folder, "-r", unicode.name) as session:
        await_screen(session, b"E:0", seconds=10)
        session.send(f"jj{len(prefix)}lgd")
        await_screen(session, b"2:1", seconds=10)
        session.send(b"\x1b[1;3D")
        assert f"3:{len(prefix) + 2}".encode() in screen(session), screen(session)
        session.quit()


def nerd_definition_transport(binary, folder):
    import json
    main = folder / "main.n"
    target = folder / "target space.n"
    main.write_text("source\nnext\n")
    target.write_text("first\na😀éZ\n")
    environment = fake_nerd(folder, "definition-slow")
    response = folder / "definition.json"
    location = {"uri": target.as_uri(), "range": {"start": {"line": 1, "character": 5}, "end": {"line": 1, "character": 6}}}
    def result(value):
        response.write_text(json.dumps({"result": value}))
    result([location])
    with Session(binary, folder, "-r", main.name, environment=environment) as session:
        await_screen(session, b"E:0")
        session.send("lgd", 0.05)
        session.send("l", 0.8)  # Late response must not steal a moved cursor.
        assert b"1/1" in screen(session) and b"1:3" in screen(session), screen(session)
        session.send("gd", 0.05)
        session.send(b"\x1b", 0.15)
        session.drain(0.75)
        assert b"1/1" in screen(session) and b"1:3" in screen(session), screen(session)
        session.send("gd", 0.05)
        session.send("[", 0.8)
        assert b"1/1" in screen(session) and b"REC" in screen(session), screen(session)
        session.send(b"\x07")
        session.send("gd", 0.8)
        await_screen(session, b"2/2")
        assert b"2:5" in screen(session), screen(session)  # Grapheme/display column.
        session.send("l")
        session.send(b"\x1b[1;3D")
        assert b"1:3" in screen(session), screen(session)
        session.send(b"\x1b[1;3C")
        assert b"2:6" in screen(session), screen(session)  # Return to where we left.
        session.send(b"\x1b[1;3D")
        result(None)
        session.send("gd", 0.8)
        await_screen(session, b"No definition found")
        session.send(b"\x1b[1;3C")  # Failed requests keep the forward branch.
        assert b"2/2" in screen(session), screen(session)
        session.send(b"\x1b[1;3D")
        result({"uri": (folder / "missing.n").as_uri(), "range": location["range"]})
        session.send("gd", 0.8)
        await_screen(session, b"Navigation target no longer exists")
        assert b"1/2" in screen(session) and not (folder / "missing.n").exists()
        result([location])
        session.send("gd", 0.05)
        session.send("iX", 0.8)  # Editing also invalidates the response.
        assert b"1/2" in screen(session) and b"INSERT" in screen(session), screen(session)
        session.normal()
        await_screen(session, b"E:0")
        session.send("gd", 0.8)
        await_screen(session, b"2/2")
        # New jump after going back drops the old forward branch.
        session.send(b"\x1b[1;3C")
        await_screen(session, b"No further cursor position")
        session.quit()
    messages = [json.loads(line) for line in (folder / "lsp.log").read_text().splitlines()]
    definitions = [message for message in messages if message["method"] == "textDocument/definition" and message["params"]["position"]["line"] != 2147483647]
    assert definitions[0]["params"]["position"] == {"line": 0, "character": 1}
    assert definitions[0]["params"]["textDocument"]["uri"] == main.as_uri()
    assert main.read_text() == "source\nnext\n" and target.read_text() == "first\na😀éZ\n"
    assert_lsp_gone(folder)


def git_mode(binary, folder):
    """Space g g opens *git*; s stages, Tab shows a diff, c commits, l shows the log, q closes."""
    import shutil
    import subprocess
    if shutil.which("git") is None:
        return False
    def git(*arguments):
        return subprocess.run(["git", "-C", str(folder), *arguments], check=True, capture_output=True, text=True).stdout
    git("init", "-q", "-b", "main")
    git("config", "user.email", "me@example.invalid")
    git("config", "user.name", "ME tests")
    git("config", "commit.gpgsign", "false")
    (folder / "a.txt").write_text("one\ntwo\nthree\n")
    git("add", "a.txt")
    git("commit", "-q", "-m", "First")
    (folder / "a.txt").write_text("one\nTWO\nthree\n")
    (folder / "b.txt").write_text("untracked\n")
    with Session(binary, folder, "-r", "a.txt") as session:
        session.send(" gg")
        await_screen(session, b"Unstaged changes (1)")
        session.send("?")
        await_screen(session, b"Git mode keys")
        assert b"Discard changes" in screen(session), screen(session)
        session.send(b"\x1b", 0.15)
        assert b"Git mode keys" not in screen(session) and b"*git*" in screen(session), screen(session)
        shown = screen(session)
        assert b"*git*" in shown and b"Head: main" in shown and b"b.txt" in shown, shown
        session.send("9j")  # Two help lines, root, head, upstream, blank, Staged, blank, Unstaged.
        session.send("s")
        await_screen(session, b"Staged changes (1)")
        # The caret stays on the (now empty) Unstaged heading; the staged
        # a.txt line is two lines up.
        session.send("kk")
        session.send("\t")
        await_screen(session, b"+TWO")
        session.send("c")
        await_screen(session, b"*commit*")
        assert b"INSERT" in screen(session), screen(session)
        session.send("From the PTY")
        session.send(b"\x13")
        await_screen(session, b"Committed")
        assert git("log", "--format=%s") == "From the PTY\nFirst\n"
        await_screen(session, b"Staged changes (0)")
        session.send("l")
        await_screen(session, b"*git-log*")
        assert b"From the PTY" in screen(session), screen(session)
        session.send("q")
        await_screen(session, b"*git*")
        session.quit()


def nerd_definition_split(binary, folder):
    """`Gd` and Shift+F12 open the definition in a new automatic split, keeping the origin pane."""
    import json
    main = folder / "main.n"
    target = folder / "target.n"
    main.write_text("source\nnext\n")
    target.write_text("first\nTARGET\n")
    environment = fake_nerd(folder, "definition-slow")
    response = folder / "definition.json"
    location = {"uri": target.as_uri(), "range": {"start": {"line": 1, "character": 2}, "end": {"line": 1, "character": 3}}}
    def result(value):
        response.write_text(json.dumps({"result": value}))
    # A failed lookup must not leave an empty-handed split behind.
    result({"uri": (folder / "missing.n").as_uri(), "range": location["range"]})
    with Session(binary, folder, "-r", main.name, environment=environment) as session:
        await_screen(session, b"E:0")
        session.send("lGd", 0.8)
        await_screen(session, b"Navigation target no longer exists")
        assert b"TARGET" not in screen(session) and screen(session).count(b"source") == 1, screen(session)
        result([location])
        session.send("Gd", 0.8)
        await_screen(session, b"TARGET")
        shown = screen(session)
        assert b"source" in shown and b"2:3" in shown, shown  # Both panes; focus on target.
        session.send(b"\x1b[1;3D")  # Alt+Left returns to the call site.
        assert b"1:2" in screen(session), screen(session)
        session.send(" wc")
        assert b"TARGET" not in screen(session), screen(session)
        session.send(b"\x1b[24;2~", 0.8)  # Shift+F12 is the key alias of `Gd`.
        await_screen(session, b"TARGET")
        shown = screen(session)
        assert b"source" in shown and b"2:3" in shown, shown
        session.send(" wc")
        assert b"TARGET" not in screen(session), screen(session)
        session.send("G")
        session.send(b"\x1b", 0.15)
        session.send("l")  # Cancelled `G` leaves ordinary movement intact.
        assert b"1:3" in screen(session), screen(session)
        session.quit()
    assert main.read_text() == "source\nnext\n" and target.read_text() == "first\nTARGET\n"
    assert_lsp_gone(folder)


def normal_start_and_cut(binary, folder):
    for name, content in (("empty.txt", b""), ("bom.txt", b"\xef\xbb\xbf"), ("missing.txt", None)):
        path = folder / name
        if content is not None:
            path.write_bytes(content)
        with Session(binary, folder, "-r", name) as session:
            assert b"NORMAL" in screen(session) and b"INSERT" not in screen(session)
            session.send("x")  # Empty/EOF cut is harmless.
            session.send(b"\x0e")
            assert b"NORMAL" in screen(session)
            session.quit()
        with Session(binary, folder) as session:
            assert b"NORMAL" in screen(session)
            session.quit()
    path = folder / "cut.txt"
    path.write_bytes("👩‍💻Z\r\n".encode())
    with Session(binary, folder, "-r", path.name) as session:
        session.send("xp")
        session.send(b"\x13")
        assert path.read_bytes() == "👩‍💻Z\r\n".encode()
        session.send("x")  # Cut Z, keeping the emoji and CRLF intact.
        session.send(b"\x13")
        assert path.read_bytes() == "👩‍💻\r\n".encode()
        session.send(b"\x1a\x13")
        assert path.read_bytes() == "👩‍💻Z\r\n".encode()
        session.quit()


def intelligent_indentation(binary, folder):
    nerd = folder / "main.n"
    nerd.write_bytes(b"")
    environment = fake_nerd(folder)
    with Session(binary, folder, "-r", nerd.name, environment=environment) as session:
        session.send("imain :: fn() {\r")
        session.send(b"\x13")
        assert nerd.read_bytes() == b"main :: fn() {\n    \n}", nerd.read_bytes()
        session.send("ianswer := 42\r}")
        session.send(b"\x13")
        expected = b"main :: fn() {\n    answer := 42\n}"
        assert nerd.read_bytes() == expected, nerd.read_bytes()
        session.send(b"\x1a\x13")
        assert nerd.read_bytes() == b"main :: fn() {\n    answer := 42\n    \n}"
        session.send(b"\x12\x13")
        assert nerd.read_bytes() == expected
        # Revisit the existing scope: Enter must not generate another closer.
        session.command("1")
        session.send("A\r")
        session.send(b"\x13")
        assert nerd.read_bytes() == b"main :: fn() {\n    \n    answer := 42\n}", nerd.read_bytes()
        session.quit()
    # An unmatched opener loaded from disk must not be treated as just typed.
    nerd.write_bytes(b"main :: fn() {")
    with Session(binary, folder, "-r", nerd.name, environment=environment) as session:
        session.send("A\r")
        session.send(b"\x13")
        assert nerd.read_bytes() == b"main :: fn() {\n    ", nerd.read_bytes()
        session.quit()
    for opener, closer in [("[", "]"), ("(", ")")]:
        nerd.write_bytes(b"")
        with Session(binary, folder, "-r", nerd.name, environment=environment) as session:
            session.send("i" + opener + "\r")
            session.send(b"\x13")
            assert nerd.read_text() == opener + "\n    \n" + closer
            # Move to the generated closer, then type it: no duplicate.
            session.send("j0i" + closer)
            session.send(b"\x13")
            assert nerd.read_text() == opener + "\n    \n" + closer
            session.quit()
    nerd.write_bytes(b"{}")
    with Session(binary, folder, "-r", nerd.name, environment=environment) as session:
        session.send("li\rX")
        session.send(b"\x13")
        assert nerd.read_bytes() == b"{\n    X\n}", nerd.read_bytes()
        session.quit()
    # Enter after a multi-line call returns to the statement's indent rather
    # than the argument alignment.
    nerd.write_bytes(b"main :: fn() {\n    w := make(d,\n              f(d))\n}")
    with Session(binary, folder, "-r", nerd.name, environment=environment) as session:
        session.send("jjA\rX")
        session.send(b"\x13")
        assert nerd.read_bytes() == b"main :: fn() {\n    w := make(d,\n              f(d))\n    X\n}", nerd.read_bytes()
        session.quit()
    markdown = folder / "notes.md"
    markdown.write_bytes(b"- [x] done")
    with Session(binary, folder, "-r", markdown.name) as session:
        session.send("A\rnext\r\r")
        session.send(b"\x13")
        assert markdown.read_bytes() == b"- [x] done\n- [ ] next\n", markdown.read_bytes()
        session.quit()
    plain = folder / "plain.txt"
    plain.write_bytes(b"\ttext\r\n")
    with Session(binary, folder, "-r", plain.name) as session:
        session.send("A\rX")
        session.send(b"\x13")
        assert plain.read_bytes() == b"\ttext\r\n\tX\r\n", plain.read_bytes()
        session.quit()


def nested_delimiters(binary, folder):
    """Closing a newly typed inner pair preserves the original enclosing closer."""
    path = folder / "main.n"
    environment = fake_nerd(folder)
    for opener, closer in [("(", ")"), ("[", "]"), ("{", "}")]:
        for body in ["", "value"]:
            path.write_text(opener + closer)
            with Session(binary, folder, "-r", path.name, environment=environment) as session:
                session.send("li" + opener + body + closer)
                session.send(b"\x13")
                expected = opener * 2 + body + closer * 2
                assert path.read_text() == expected, path.read_text()
                # The original outer closer is still reusable once the inner pair closes.
                session.send("i" + closer)
                session.send(b"\x13")
                assert path.read_text() == expected, path.read_text()
                session.quit()

    for opener, closer in [("(", ")"), ("[", "]"), ("{", "}")]:
        path.write_text(opener + "\n    \n" + closer)
        with Session(binary, folder, "-r", path.name, environment=environment) as session:
            session.send("jI" + opener + "\r")
            session.send(b"\x13")
            expected = opener + "\n    " + opener + "\n        \n    " + closer + "\n" + closer
            assert path.read_text() == expected, path.read_text()
            session.quit()


def nerd_format_save(binary, folder):
    path = folder / "source with spaces.n"
    original = b"value:=42"
    expected_file = folder / "expected.n"
    expected_file.write_bytes(original)
    subprocess.run(["nerd", "format", str(expected_file)], check=True, capture_output=True)
    expected = expected_file.read_bytes()
    assert expected != original
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send(b"\x13", 0.3)  # Even a clean Nerd buffer is formatted.
        assert path.read_bytes() == expected, path.read_bytes()
        session.send(b"\x1a")
        session.command("w unformatted.txt")
        assert (folder / "unformatted.txt").read_bytes() == original, "formatting was not undoable"
        session.command("w renamed.n")  # Save-as selects the target's mode.
        assert (folder / "renamed.n").read_bytes() == expected
        session.quit("wq")
        assert not list(Path("/tmp").glob(f"me-format-{session.process.pid}-*"))


def nerd_format_history(binary, folder):
    path = folder / "history.n"
    states = [b"value:=1", b"value:=12", b"value:=123", b"value := 123\n", b"value := 1234\n"]
    path.write_bytes(states[0])

    def assert_checkpoint(applied):
        snapshot = next((folder / "home/.config/me").glob("*/snapshot"))
        data = snapshot.read_bytes()
        offset = 0
        def number():
            nonlocal offset
            value, = struct.unpack_from("<Q", data, offset)
            offset += 8
            return value
        def text():
            nonlocal offset
            count = number()
            value = data[offset:offset + count]
            offset += count
            return value
        assert text() == b"ME/MS1/7"
        assert text() == os.fsencode(folder)
        assert number() == 1
        assert text() == os.fsencode(path)
        assert text() == states[3], "undo/redo changed the saved baseline"
        assert number() == 1 and number() == 0  # Existing, present backing file.
        assert number() == 0  # Ordinary document, not a Doctor report.
        assert number() == 0  # v7 mode override: automatic (Nerd by extension).
        assert text() == states[applied], "formatting undo restored different bytes"
        assert number() == applied and number() == 4, "history was cleared or regrouped"
        assert path.read_bytes() == states[3], "undo/redo rewrote the backing file"

    with Session(binary, folder, "-r", path.name) as session:
        session.send("A23")  # Separate ordinary edits at offsets changed by formatting.
        session.send(b"\x13")
        await_screen(session, b"Saved")
        assert path.read_bytes() == states[3]
        session.normal()
        session.send("kA4")  # Formatting added a newline; edit the preceding code line.
        session.send(b"\x1a" * 4)
        assert screen(session).splitlines()[0].rstrip().endswith(b" value:=1")
        session.send(b"\x12" * 4)
        assert screen(session).splitlines()[0].rstrip().endswith(b" value := 1234")
        session.quit()
    assert_checkpoint(4)
    # Restart at every undo/redo position; retain both sides of the history cursor.
    for applied, key in [(3, b"\x1a"), (2, b"\x1a"), (1, b"\x1a"), (0, b"\x1a"),
                         (1, b"\x12"), (2, b"\x12"), (3, b"\x12"), (4, b"\x12")]:
        with Session(binary, folder) as session:
            session.send(key)
            session.quit()
        assert_checkpoint(applied)


def nerd_format_failures(binary, folder):
    path = folder / "main.n"
    original = b"value:=42"
    path.write_bytes(original)
    environment = fake_nerd(folder)
    script = folder / "tools/nerd"
    source = script.read_text()
    source = source.replace('sys.exit(0)  # LSP/indentation scenarios deliberately leave source bytes alone.',
                            'Path(sys.argv[2]).write_bytes(b"damaged temporary")\n    print("FORMATTER OUTPUT MUST STAY OFF TERMINAL")\n    sys.exit(3)')
    script.write_text(source)
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        session.send("A ")
        session.send(b"\x13")
        await_screen(session, b"Nerd format failed")
        assert path.read_bytes() == original
        assert b"FORMATTER OUTPUT MUST STAY OFF TERMINAL" not in session.output
        session.command("w retained.txt")
        assert (folder / "retained.txt").read_bytes() == original + b" "
        session.quit()
        assert not list(Path("/tmp").glob(f"me-format-{session.process.pid}-*"))
    # A stopped formatter is killed/reaped within the save deadline.
    script.write_text(source.replace('Path(sys.argv[2]).write_bytes(b"damaged temporary")',
                                    '(root / "formatter.pid").write_text(str(os.getpid()))\n    time.sleep(60)'))
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        session.send(b"\x13")
        await_screen(session, b"Nerd format timed out", seconds=35)
        assert path.read_bytes() == original
        formatter_pid = int((folder / "formatter.pid").read_text())
        assert not Path(f"/proc/{formatter_pid}").exists(), "formatter was not reaped"
        session.quit()
        assert not list(Path("/tmp").glob(f"me-format-{session.process.pid}-*"))


def nerd_format_confirmation(binary, folder):
    environment = fake_nerd(folder)
    script = folder / "tools/nerd"
    source = script.read_text().replace(
        'sys.exit(0)  # LSP/indentation scenarios deliberately leave source bytes alone.',
        '(root / "format.called").write_text(sys.argv[2])\n    Path(sys.argv[2]).write_bytes(b"value := 42\\n")\n    sys.exit(0)')
    script.write_text(source)
    target = folder / "exists.n"
    target.write_bytes(b"previous contents")
    called = folder / "format.called"
    with Session(binary, folder, "-r", environment=environment) as session:
        session.send("ivalue:=42")
        session.command("w " + str(target))
        await_screen(session, b"exists - save?")
        assert not called.exists(), "formatter ran before overwrite approval"
        session.send("n")
        assert target.read_bytes() == b"previous contents" and not called.exists()
        session.command("w " + str(target))
        session.send("y")
        assert target.read_bytes() == b"value := 42\n"
        assert called.exists()
        session.quit()
    # Changing the target while the formatter runs invalidates the save.
    target.write_bytes(b"value:=42")
    script.write_text(source.replace('(root / "format.called").write_text(sys.argv[2])',
                                     '(root / "exists.n").write_bytes(b"external change")'))
    with Session(binary, folder, "-r", target.name, environment=environment) as session:
        session.send("A ")
        session.send(b"\x13")
        await_screen(session, b"Save target changed")
        assert target.read_bytes() == b"external change"
        session.command("w retained.txt")
        assert (folder / "retained.txt").read_bytes() == b"value:=42 "
        session.quit()
    # Missing installed Nerd reports a save error without modifying source.
    empty_tools = folder / "empty-tools"
    empty_tools.mkdir()
    target.write_bytes(b"value:=42")
    with Session(binary, folder, "-r", target.name, environment={"PATH": str(empty_tools)}) as session:
        session.send(b"\x13")
        await_screen(session, b"Cannot find installed nerd")
        assert target.read_bytes() == b"value:=42"
        session.quit()


def nerd_format_async(binary, folder):
    environment = fake_nerd(folder)
    script = folder / "tools/nerd"
    source = script.read_text().replace(
        'sys.exit(0)  # LSP/indentation scenarios deliberately leave source bytes alone.',
        '(root / "formatter.pid").write_text(str(os.getpid()))\n    time.sleep(1)\n    Path(sys.argv[2]).write_bytes(b"value := 42\\n")\n    sys.exit(0)')
    script.write_text(source)
    path = folder / "main.n"
    path.write_bytes(b"value:=42")
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        session.send(b"\x13", 0.1)
        await_screen(session, b"Formatting Nerd file")
        session.send("iX")
        await_screen(session, b"buffer changed during formatting", seconds=0.8)
        assert path.read_bytes() == b"value:=42", "stale formatting overwrote disk"
        pid = int((folder / "formatter.pid").read_text())
        assert not Path(f"/proc/{pid}").exists()
        session.command("w retained.txt")
        assert (folder / "retained.txt").read_bytes() == b"Xvalue:=42"
        session.quit()
    # Quitting cancels the worker promptly and retains original bytes in recovery.
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        session.send(b"\x13", 0.1)
        await_screen(session, b"Formatting Nerd file")
        session.quit()
        assert path.read_bytes() == b"value:=42"
        pid = int((folder / "formatter.pid").read_text())
        assert not Path(f"/proc/{pid}").exists()
        assert not list(Path("/tmp").glob(f"me-format-{session.process.pid}-*"))
    # Save-and-quit waits for all named Nerd buffers, including clean hidden ones.
    second = folder / "second.n"
    second.write_bytes(b"value:=42")
    with Session(binary, folder, "-r", path.name, second.name, environment=environment) as session:
        session.quit("wq")
        assert path.read_bytes() == second.read_bytes() == b"value := 42\n"
    path.write_bytes(b"value:=42")
    other = folder / "other.txt"
    other.write_bytes(b"unchanged")
    with Session(binary, folder, "-r", path.name, other.name, environment=environment) as session:
        session.command("wq")
        session.send(":buffer 2\r", 0.08)
        session.send("iX")
        await_screen(session, b"buffer changed during formatting", seconds=0.8)
        assert session.process.poll() is None, "save-and-quit ignored concurrent edits"
        assert path.read_bytes() == b"value:=42" and other.read_bytes() == b"unchanged"
        session.quit()


def word_instances(binary, folder):
    path = folder / "words.txt"
    original = b"cat cats bob_cat Cat cat\ncat\n"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        for command, position in [("*", b"1:22"), ("*", b"2:1"), ("*", b"1:1"), ("2*", b"2:1")]:
            session.send(command)
            assert position in screen(session), (command, screen(session))
        session.send(b"\x1b[1;3D")
        assert b"1:1" in screen(session)
        session.send(b"\x1b[H\x1b[1;2C*x\x13")
        assert path.read_bytes() == b"cat cats bob_cat Cat at\ncat\n", "word jump retained selection or matched part of a word"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == original
        session.send(b"\x1b[H[*].")
        assert b"2:1" in screen(session), "word jump was not a semantic macro command"
        session.quit()


def brace_navigation(binary, folder):
    plain = folder / "braces.txt"
    plain.write_bytes(b"({[]})")
    with Session(binary, folder, "-r", plain.name) as session:
        for command, position in [("%", b"1:6"), ("%", b"1:1"), ("l%", b"1:5"), ("%", b"1:2")]:
            session.send(command)
            assert position in screen(session), (command, screen(session))
        session.quit()
    nerd = folder / "braces.n"
    nerd.write_bytes(b'main :: fn () {\n    text := "}"\n    -- }\n}\n')
    with Session(binary, folder, "-r", nerd.name) as session:
        session.send("14l%")
        assert b"4:1" in screen(session), screen(session)
        session.send("%")
        assert b"1:15" in screen(session), screen(session)
        session.quit()
    markdown = folder / "braces.md"
    markdown.write_bytes(b"{ `}`\n```\n}\n```\n}\n")
    with Session(binary, folder, "-r", markdown.name) as session:
        session.send("%")
        assert b"5:1" in screen(session), screen(session)
        session.send("%")
        assert b"1:1" in screen(session)
        session.quit()


def labelled_find_modifiers(binary, folder):
    path = folder / "uppercase.txt"
    original = b"s S s S\n"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        for shift in (57441, 57447):
            session.send(b"\x1b[Hf")
            session.send(f"\x1b[{shift};2:1u\x1b[{shift};2:2u")
            assert b"Find character" in screen(session), "pressing Shift cancelled pending find"
            session.send(b"\x1b[115:83;2:1;83u\x1b[115:83;2:3u")
            session.send(f"\x1b[{shift};1:3u")
            assert b"choose a highlighted label" in screen(session), screen(session)
            assert b"s a s s" in screen(session).splitlines()[0], "uppercase find included lowercase matches"
            # Modifier presses also leave label selection intact.
            session.send(f"\x1b[{shift};2:1u\x1b[{shift};1:3u")
            assert b"choose a highlighted label" in screen(session)
            session.send("s")
            assert b"1:7" in screen(session), screen(session)
        session.send(b"\x1b[Hf\x1b[57441;2:1u\x1b[57441;1:3u\x1b", 0.2)
        assert b"Find cancelled" in screen(session), "Escape no longer cancels find"
        session.send("f")
        session.send(b"\x1b[D")
        assert b"Find cancelled" in screen(session), "navigation no longer cancels find"
        assert path.read_bytes() == original
        session.quit()


def labelled_find(binary, folder):
    path = folder / "find.txt"
    original = b"one s two s three s\n"
    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        session.send("fs")
        assert b"choose a highlighted label" in screen(session), screen(session)
        assert b"one a two s three d" in screen(session), screen(session)
        session.send("d")
        assert b"1:19" in screen(session), screen(session)
        assert path.read_bytes() == original
        session.send(b"\x1b[Hfs\x1b", 0.2)
        assert b"Find cancelled" in screen(session) and b"1:1" in screen(session)
        session.send("[f")
        assert b"unavailable while recording" in screen(session)
        session.send(b"\x07")
        session.quit()
    dense = folder / "dense.txt"
    dense.write_bytes(b"s" * 70 + b"\n")
    with Session(binary, folder, "-r", dense.name) as session:
        session.send("fs")
        assert b"choose a group" in screen(session), screen(session)
        session.send("de")
        assert b"1:64" in screen(session), screen(session)
        assert dense.read_bytes() == b"s" * 70 + b"\n"
        session.send(b"\x1b[Hfs")
        dense.write_bytes(b"changed\n")
        await_screen(session, b"Find cancelled", seconds=3)
        session.quit()


def rename_transport(binary, folder):
    import json
    def edit(start, end, text="renamed"):
        return {"range": {"start": {"line": 0, "character": start}, "end": {"line": 0, "character": end}}, "newText": text}
    path, other = folder / "source.n", folder / "other.n"
    source = b"target target\n"
    path.write_bytes(source)
    other.write_bytes(b"target\n")
    configuration = {"result": {"changes": {path.as_uri(): [edit(0, 6), edit(7, 13)], other.as_uri(): [edit(0, 6)]}}}
    (folder / "rename.json").write_text(json.dumps(configuration))
    environment = fake_nerd(folder)
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        await_screen(session, b"E:0")
        # Terminals use SS3, CSI (with or without parameters), or tilde F2.
        # Enhanced release reports must not open the prompt a second time.
        for encoded in (b"\x1bOQ", b"\x1b[Q", b"\x1b[1;1Q", b"\x1b[12~",
                        b"\x1b[1;1:1Q\x1b[1;1:3Q", b"\x1b[12;1:1~\x1b[12;1:3~"):
            session.normal()
            session.send(encoded)
            assert b"> target" in screen(session), (encoded, screen(session))
            # Escape cancels the field and read-only request without changing source.
            session.send(b"\x1b", 0.15)
            assert b"> target" not in screen(session), (encoded, screen(session))
            assert path.read_bytes() == source
        session.send(b"\x1b[1;1Q")
        session.send("renamed\r")
        await_screen(session, b"Renamed 3 occurrences")
        assert b"Enter/Y Apply" not in screen(session), "Nerd rename still needs preview confirmation"
        assert b"1/2" in screen(session), "rename changed pane focus"
        assert path.read_bytes() == source and other.read_bytes() == b"target\n", "rename saved backing files"
        session.send(b"\x13")
        assert path.read_bytes() == b"renamed renamed\n"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == source, "rename was not one undo unit"
        session.command("buffer 2")
        session.send(b"\x13")
        assert other.read_bytes() == b"renamed\n"
        session.send(b"\x1a\x13")
        assert other.read_bytes() == b"target\n"
        session.quit()
    assert_lsp_gone(folder)
    for action in ["move", "escape"]:
        case = folder / action
        case.mkdir()
        path, other = case / "source.n", case / "other.n"
        path.write_bytes(source)
        other.write_bytes(b"target\n")
        (case / "rename.json").write_text(json.dumps({"result": {"changes": {path.as_uri(): [edit(0, 6)], other.as_uri(): [edit(0, 6)]}}}))
        environment = fake_nerd(case, "rename-slow")
        with Session(binary, case, "-r", path.name, environment=environment) as session:
            await_screen(session, b"E:0")
            session.command("rename renamed")
            session.send("l" if action == "move" else b"\x1b", 0.15)
            await_screen(session, b"Rename cancelled")
            session.drain(0.8)
            assert b"Renamed 2 occurrences" not in screen(session), screen(session)
            assert path.read_bytes() == source and other.read_bytes() == b"target\n"
            assert b"1/1" in screen(session), "cancelled rename mounted a target"
            assert b"target target" in screen(session).splitlines()[0], "late reply changed the source"
            session.quit()
    for version in [1, 99]:
        case = folder / f"version-{version}"
        case.mkdir()
        path = case / "source.n"
        path.write_bytes(source)
        configuration = {"result": {"documentChanges": [{"textDocument": {"uri": path.as_uri(), "version": version}, "edits": [edit(0, 6)]}]}}
        (case / "rename.json").write_text(json.dumps(configuration))
        environment = fake_nerd(case)
        with Session(binary, case, "-r", path.name, environment=environment) as session:
            await_screen(session, b"E:0")
            session.command("rename renamed")
            if version == 1:
                await_screen(session, b"Renamed 1 occurrence")
                assert path.read_bytes() == source
            else:
                await_screen(session, b"Rename document version changed")
                assert b"> renamed" in screen(session), "validation error lost the entered name"
                assert b"1/1" in screen(session) and path.read_bytes() == source
            session.quit()




def rename_highlights(binary, folder):
    import json
    path = folder / "source.n"
    source = b"target target target\n"
    path.write_bytes(source)
    edits = [{"range": {"start": {"line": 0, "character": start}, "end": {"line": 0, "character": start + 6}}, "newText": "renamed"} for start in (0, 7)]
    (folder / "rename.json").write_text(json.dumps({"result": {"changes": {path.as_uri(): edits}}}))
    environment = fake_nerd(folder, "rename-slow")
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        await_screen(session, b"E:0")
        session.send(b"\x1b[Q")
        session.send(b"\x1b", 0.15)
        session.drain(0.8)
        assert b"> target" not in screen(session), "Escape left the pending highlight field open"
        assert b"target target target" in screen(session).splitlines()[0]
        start = len(session.output)
        session.send(b"\x1b[Q")
        session.send("renamed")
        finish = time.monotonic() + 5
        while b"48;2;91;80;48m" not in session.output[start:] and time.monotonic() < finish:
            session.drain(0.05)
        assert b"48;2;91;80;48m" in session.output[start:], "delayed semantic ranges were not highlighted"
        assert b"> renamed" in screen(session), "read-only reply replaced typed input"
        assert b"target target target" in screen(session).splitlines()[0]
        session.send(b"\x1b", 0.15)
        assert b"> renamed" not in screen(session)
        # Confirm before discovery replies: the old reply must never apply.
        session.send(b"\x1b[Q")
        session.send("renamed\r")
        await_screen(session, b"Renamed 2 occurrences")
        assert b"renamed renamed target" in screen(session).splitlines()[0]
        assert path.read_bytes() == source
        session.send(b"\x13")
        assert path.read_bytes() == b"renamed renamed target\n"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == source
        session.quit()
    assert_lsp_gone(folder)


def rename_popup(binary, folder):
    path = folder / "source.n"
    lines = ["line"] * 21
    lines[10] = lines[20] = " " * 60 + "target"
    source = ("\n".join(lines) + "\n").encode()
    path.write_bytes(source)
    environment = fake_nerd(folder)
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        await_screen(session, b"E:0")
        for line, below in ((11, True), (21, False)):
            session.command(str(line))
            session.send(b"\x1b[Q")
            shown = screen(session).splitlines()
            title = next(row for row, text in enumerate(shown) if b"Rename target" in text)
            field = next(row for row, text in enumerate(shown) if b"> target" in text)
            origin = line - 1
            assert (title > origin) == below, (line, title, shown)
            assert field == title + 1
            assert shown[origin][64:70] == b"target", "opening the field moved the source"
            assert b"Rename" not in shown[-1], "rename field remains on the bottom command line"
            session.send(b"\x1b", 0.15)
        session.send(" wh")
        session.send(b"\x1b[Q")
        shown = screen(session).splitlines()
        title = next(text for text in shown if b"Rename target" in text)
        assert title.index(b"Rename target") >= 40, "popup escaped the focused right pane"
        session.send("replacement")
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 8, 20, 0, 0))
        session.drain(0.2)
        assert b"replacement" in screen(session, 20, 8)
        fcntl.ioctl(session.master, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        session.drain(0.2)
        assert b"> replacement" in screen(session)
        session.send(b"\x1b", 0.15)
        assert b"> replacement" not in screen(session)
        assert path.read_bytes() == source
        session.quit()
    assert_lsp_gone(folder)

def rename_ux(binary, folder):
    import json
    path = folder / "source.n"
    source = b"target target target\n"
    path.write_bytes(source)
    edits = [{"range": {"start": {"line": 0, "character": start}, "end": {"line": 0, "character": start + 6}}, "newText": "renamed"} for start in (0, 7)]
    (folder / "rename.json").write_text(json.dumps({"result": {"changes": {path.as_uri(): edits}}}))
    environment = fake_nerd(folder)
    with Session(binary, folder, "-r", path.name, environment=environment) as session:
        await_screen(session, b"E:0")
        session.send(b"\x1b[Q")
        assert b"> target" in screen(session)
        assert b"48;2;56;106;145m" in session.output, "prefilled name was not selected"
        finish = time.monotonic() + 5
        while b"48;2;91;80;48m" not in session.output and time.monotonic() < finish:
            session.drain(0.05)
        assert b"48;2;91;80;48m" in session.output, "rename field did not highlight semantic occurrences"
        assert b"target target target" in screen(session).splitlines()[0], "highlight discovery changed source"
        assert b"> target" in screen(session), "highlight discovery closed the field"
        assert path.read_bytes() == source
        session.send("\r")
        await_screen(session, b"Choose a different symbol name")
        session.send("bad-name\r")
        await_screen(session, b"Enter a valid identifier")
        assert b"> bad-name" in screen(session)
        session.send(b"\x1b", 0.15)
        session.command("rename bad-name")
        assert b"> bad-name" in screen(session)
        session.send(b"\x1b", 0.15)
        session.send(b"\x1b[Q")
        session.send(b"\x1b[D")
        session.send("new")
        assert b"> newtarget" in screen(session), "Left did not collapse the selected name"
        session.send(b"\x1b", 0.15)
        session.send(b"\x1b[Q")
        # The enhanced Enter press confirms the field; release cannot apply twice.
        session.send("renamed")
        session.send(b"\x1b[13;1:1u\x1b[13;1:3u")
        await_screen(session, b"Renamed 2 occurrences in 1 buffer")
        shown = screen(session)
        assert b"renamed renamed target" in shown.splitlines()[0], "rename did not update the source immediately"
        assert b"Enter/Y Apply" not in shown and b"REVIEW CHANGES" not in shown
        assert b"changes are unsaved" in screen(session)
        assert path.read_bytes() == source
        session.send(b"\x13")
        assert path.read_bytes() == b"renamed renamed target\n"
        session.send(b"\x1a\x13")
        assert path.read_bytes() == source
        session.quit()
    assert_lsp_gone(folder)

def rename_real(binary, folder):
    path = folder / "real.n"
    path.write_text('take :: fn (_text: string, _value: i32) {}\nvalue :: 7\nmain :: fn () { take("😀", value) }\n')
    subprocess.run(["nerd", "format", str(path)], check=True)
    original = path.read_bytes()
    line = next(index for index, text in enumerate(original.decode().splitlines()) if "value ::" in text)
    expected = re.sub(rb"\bvalue\b", b"renamed", original)
    with Session(binary, folder, "-r", path.name) as session:
        await_screen(session, b"E:0", seconds=10)
        session.command(str(line + 1))
        session.send(b"\x1b[1;1Q")
        assert b"> value" in screen(session), screen(session)
        finish = time.monotonic() + 10
        while b"48;2;91;80;48m" not in session.output and time.monotonic() < finish:
            session.drain(0.05)
        assert b"48;2;91;80;48m" in session.output, "real Nerd did not supply rename highlights"
        assert b"> value" in screen(session), "same-name discovery applied instead of highlighting"
        session.send("renamed\r")
        await_screen(session, b"Renamed 2 occurrences", seconds=10)
        assert path.read_bytes() == original
        session.send(b"\x13", 0.6)
        assert path.read_bytes() == expected, path.read_bytes()
        session.send(b"\x1a\x13", 0.6)
        assert path.read_bytes() == original
        session.send(b"\x12\x13", 0.6)
        assert path.read_bytes() == expected
        session.quit()
    cross = folder / "cross"
    cross.mkdir()
    path, helper = cross / "main.n", cross / "helper.n"
    path.write_text("use helper\nmain :: fn () { _ := destination() }\n")
    helper.write_text("pub destination :: fn () -> i32 { return 7 }\n")
    for file in [path, helper]:
        subprocess.run(["nerd", "format", str(file)], check=True)
    original, original_helper = path.read_bytes(), helper.read_bytes()
    lines = original.decode().splitlines()
    line = next(index for index, text in enumerate(lines) if "destination()" in text)
    prefix = lines[line].index("destination")
    with Session(binary, cross, "-r", path.name) as session:
        await_screen(session, b"E:0", seconds=10)
        session.command(str(line + 1))
        # :line starts at the first non-whitespace; use Home for byte-exact count.
        session.send(b"\x1b[H")
        session.send(f"{prefix}l")
        session.command("rename renamed")
        await_screen(session, b"Renamed 2 occurrences", seconds=10)
        assert b"1/2" in screen(session)
        assert path.read_bytes() == original and helper.read_bytes() == original_helper
        session.send(b"\x13", 0.6)
        assert b"renamed()" in path.read_bytes()
        session.command("buffer 2")
        session.send(b"\x13", 0.6)
        assert b"pub renamed" in helper.read_bytes()
        session.send(b"\x1a\x13", 0.6)
        assert helper.read_bytes() == original_helper
        session.quit()


def language_tools_and_doctor(binary, folder):
    import shutil
    required = (
        "nerd", "ruff", "prettier", "vscode-json-language-server",
        "yaml-language-server", "csharp-ls", "csharpier",
    )
    missing = [tool for tool in required if not shutil.which(tool)]
    if missing:
        print("SKIP real JSON/YAML/C# tooling: missing " + ", ".join(missing), flush=True)
        return False
    from language_scenarios import run
    run(binary, folder, Session)


def buffer_commands(binary, folder):
    from buffer_scenarios import run
    run(binary, folder, Session)


def terminal_panes(binary, folder):
    from terminal_scenarios import run
    run(binary, folder, Session)


def shell_open_files(binary, folder):
    from remote_scenarios import run
    run(binary, folder, Session)


def explicit_mode_selection(binary, folder):
    from mode_scenarios import run
    run(binary, folder, Session)


def whole_line_yank(binary, folder):
    import base64
    path = folder / "yanks.txt"
    original = b"one\r\ntwo\r\nthree"
    for keys, copied, pasted in (
        ("yy", b"one\r\n", b"one\r\none\r\ntwo\r\nthree"),
        ("2yy", b"one\r\ntwo\r\n", b"one\r\ntwo\r\none\r\ntwo\r\nthree"),
        ("999yy", original, original + b"\r\n" + original),
        ("vy", b"one\r\n", b"one\r\none\r\ntwo\r\nthree"),
    ):
        path.write_bytes(original)
        with Session(binary, folder, "-r", path.name) as session:
            await_screen(session, b"NORMAL")
            session.send(keys)
            packets = re.findall(rb"\x1b\]52;c;([A-Za-z0-9+/=]*)\x1b\\", bytes(session.output))
            assert [base64.b64decode(packet, validate=True) for packet in packets] == [copied], keys
            assert path.read_bytes() == original
            session.send("p\x13")
            assert path.read_bytes() == pasted, (keys, path.read_bytes())
            session.send(b"\x1a\x13")
            assert path.read_bytes() == original
            session.quit()
    with Session(binary, folder, "-r", path.name) as session:
        await_screen(session, b"NORMAL")
        session.send("y")
        session.send(b"\x1b", .2)
        session.send("yj")
        assert b"\x1b]52;c;" not in session.output
        session.send("yy")
        await_screen(session, b"Yanked")
        session.quit()
    assert path.read_bytes() == original


def normal_shell_interrupt(binary, folder):
    from terminal_scenarios import await_gone
    path = folder / "notes.txt"
    original = b"notes\n"
    path.write_bytes(original)
    for key in (b"\x03", b"\x1b[99;5u"):
        with Session(binary, folder, "-r", path.name) as session:
            await_screen(session, b"NORMAL")
            session.send("`", .5)
            await_screen(session, b"*terminal*")
            session.send("printf 'READY-%sx\\n' $((6*7)); sleep 30\r")
            await_screen(session, b"READY-42x")
            session.send(b"\x1b", .2)
            session.send(key, .3)
            shown = screen(session)
            assert b"NORMAL" in shown and b"INSERT" not in shown, shown
            # Inspect bash's exit status after interrupting from Normal. If
            # Ctrl+C failed to arrive, this cannot finish before sleep's 30s.
            session.send("i")
            session.send("printf 'INTERRUPT-%s-DONE\\n' \"$?\"\r")
            await_screen(session, b"INTERRUPT-130-DONE", seconds=8)
            assert b"*terminal*" in screen(session)
            session.send(b"\x1b", .2)
            session.send(b"\x04", .4)
            await_gone(session, b"*terminal*")
            session.send(key)  # Text-buffer Ctrl+C retains its old behaviour.
            session.send(b"\x13")
            assert path.read_bytes() == original
            session.quit()


def normal_shell_eof(binary, folder):
    from terminal_scenarios import await_gone
    path = folder / "notes.txt"
    original = b"notes\n"
    path.write_bytes(original)
    for key in (b"\x04", b"\x1b[100;5u"):
        with Session(binary, folder, "-r", path.name) as session:
            await_screen(session, b"NORMAL")
            session.send("`", .5)
            await_screen(session, b"*terminal*")
            # read receives EOT and leaves the shell alive, proving that the
            # Normal view stays Normal before a subsequent EOF exits bash.
            session.send("read -r value; printf 'EOF-%s-DONE\\n' \"$?\"\r", .2)
            session.send(b"\x1b", .2)
            session.send(":")
            session.send(key, .2)
            assert b"*terminal*" in screen(session) and b"EOF-1-DONE" not in screen(session)
            session.normal()
            session.send(key, .3)
            await_screen(session, b"EOF-1-DONE")
            assert b"NORMAL" in screen(session) and b"INSERT" not in screen(session)
            session.command("m")  # Prompts retain their ordinary ownership.
            session.send(key, .5)
            await_gone(session, b"*terminal*")
            assert path.read_bytes() == original
            # Ordinary text Ctrl+D still duplicates the current line.
            session.send(key)
            session.send(b"\x13")
            assert path.read_bytes() == original + original
            session.send(b"\x1a\x13")
            assert path.read_bytes() == original
            session.quit()


def system_clipboard_yank(binary, folder):
    import base64

    def exports(session):
        packets = re.findall(rb"\x1b\]52;c;([A-Za-z0-9+/=]*)\x1b\\", bytes(session.output))
        return [base64.b64decode(packet, validate=True) for packet in packets]

    path = folder / "clipboard.txt"
    original = "é😀\r\n".encode() + b"A" * 6141 + b"literal\x1b]52;c;?\x07\r\n"

    def saved(session, expected):
        deadline = time.monotonic() + 5
        while path.read_bytes() != expected and time.monotonic() < deadline:
            session.drain(.05)
        assert path.read_bytes() == expected, (len(path.read_bytes()), len(expected), screen(session))

    path.write_bytes(original)
    with Session(binary, folder, "-r", path.name) as session:
        await_screen(session, b"NORMAL")
        session.send("2vy")
        await_screen(session, b"Yanked")
        assert exports(session) == [original], exports(session)
        saved(session, original)
        session.send("p\x13")
        saved(session, original + original)
        assert exports(session) == [original], "paste must not export again"
        session.send(b"\x1a\x13")
        saved(session, original)
        session.send(b"\x1b[1;5H")
        session.send("2vx\x13")
        saved(session, b"")
        assert exports(session) == [original, original]
        session.send("x")  # Cutting EOF must not clear the host clipboard.
        session.send("y")  # A pending yy must not export an empty command.
        assert exports(session) == [original, original]
        session.send(b"\x1b", .2)
        session.send(b"\x1a\x13")
        saved(session, original)
        session.send(b"\x1b[1;5H")
        session.send("x\x13")  # A characterwise cut also exports.
        saved(session, original[len("é".encode()):])
        assert exports(session) == [original, original, "é".encode()]
        session.send("p\x13")
        saved(session, original)
        session.quit()

    # Exact encoder chunk boundaries, including both possible final paddings.
    for length in (3071, 3072, 3073):
        content = b"B" * length
        path.write_bytes(content)
        with Session(binary, folder, "-r", path.name) as session:
            await_screen(session, b"NORMAL")
            session.send("vy")
            await_screen(session, b"Yanked")
            assert exports(session) == [content], length
            session.quit()
        assert path.read_bytes() == content


def z80_mode(binary, folder):
    # Auto recognition includes assembly includes, without invoking a formatter.
    original = b"entry:\r\n                NEXTREG $07,A ; Z80N\r\n"
    for name in ("sample.s", "sample.asm", "sample.z80", "sample.inc", "UPPER.INC"):
        path = folder / name
        path.write_bytes(original)
        with Session(binary, folder, "-r", name) as session:
            await_screen(session, b"Z80")
            session.send(b"\x13")
            session.quit()
        assert path.read_bytes() == original

    path = folder / "columns.inc"
    path.write_bytes(b"")
    with Session(binary, folder, "-r", path.name) as session:
        session.send("istart:\rld\ta,$07\r")
        session.send(b"\x13")
        expected = b"start:\n" + b" " * 16 + b"ld" + b" " * 6 + b"a,$07\n" + b" " * 16
        assert path.read_bytes() == expected, (path.read_bytes(), screen(session))
        session.command("m text")
        await_screen(session, b"Mode: Plain Text")
        session.command("m z80")
        await_screen(session, b"Mode: Z80")
        session.quit()
    with Session(binary, folder) as session:
        session.command("m")
        await_screen(session, b"Z80 (selected with :m)")
        session.command("m auto")
        await_screen(session, b"Mode: Z80")
        session.quit()

    (folder / ".git").mkdir()
    (folder / "Justfile").write_text("run:\n    @echo Z80-JUST-RUN\n\nbuild:\n    @echo Z80-JUST-BUILD\n")
    with Session(binary, folder, "-r", path.name) as session:
        for key, text in ((b"\x1b[15~", b"Z80-JUST-RUN"), (b"\x1b[18~", b"Z80-JUST-BUILD")):
            session.send(key)
            await_screen(session, text, seconds=15)
            await_screen(session, b"Exit 0", seconds=15)
            session.send(b"\x1b", .2)
        session.quit()
    assert path.read_bytes() == expected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--filter", default="")
    args = parser.parse_args()
    binary = args.binary.resolve()
    linked = subprocess.run(["ldd", str(binary)], capture_output=True, text=True)
    dependencies = linked.stdout + linked.stderr
    static = "not a dynamic executable" in dependencies or "statically linked" in dependencies
    assert linked.returncode == 0 or static, dependencies
    names = set() if static else {line.split()[0] for line in dependencies.splitlines() if line.strip()}
    allowed = {"libc.so.6", "libm.so.6", "libgcc_s.so.1", "linux-vdso.so.1"}
    unexpected = {name for name in names if name not in allowed and not Path(name).name.startswith("ld-linux-")}
    assert not unexpected, f"Unexpected runtime libraries: {unexpected}\\n{dependencies}"
    checks = [normal_shell_interrupt, normal_shell_eof, whole_line_yank, system_clipboard_yank, z80_mode, git_mode, terminal_panes, shell_open_files, code_actions_transport, code_actions_real, replace_character, bracketed_paste, buffer_commands, explicit_mode_selection, language_tools_and_doctor, normal_bindings, home_line_movement, selection_units, macro_persistence_commands, macro_unnamed_save, macro_async_commands, macro_overwrite_commands, language_assistance, completion_escape, large_lsp_documents, mouse_short_file, mouse_after_run, viewport_controls, python_mode, mode_commands, justfile_commands, mode_command_cancel, diagnostic_navigation, lsp_issues, lsp_slow_pending, c_highlighting, file_picker_ranking, file_completion_tab, change_line, rename_highlights, rename_popup, rename_ux, word_instances, brace_navigation, labelled_find_modifiers, labelled_find, rename_transport, rename_real, normal_quit, word_motions, nerd_definition_real, nerd_definition_transport, nerd_definition_split, nerd_format_history, nerd_format_async, nerd_format_save, nerd_format_failures, nerd_format_confirmation, normal_start_and_cut, intelligent_indentation, nested_delimiters, nerd_highlighting, nerd_diagnostics, nerd_lsp_failures, nerd_lsp_real, markdown_incremental, markdown_source, markdown_save_as, markdown_indentation, save_as_confirmation, save_as_changed_target, save_as_changed_source, save_as_quit, backspace_modes, backspace_insert, recording_cancel, delete_lines, normal_delete, repeat_recording, repeat_failure, new_buffer, exit_input_cleanup, pane_controls, pane_ctrl_w, pane_file_picker, project_folder, project_picker_lock_modifiers, file_picker, file_picker_stale_and_cancel, cli_files, startup_modes, recovery, unnamed_discard, buffer_kill, fidelity, external_files, symlinks_and_save_as,
              search_replace_and_buffers, search_origins, slash_replacement, confirmation_recovery, byte_paths_and_checkpoint_failures,
              second_instance, crash_and_signals, undo_caret, word_delete, buffer_picker, buffer_picker_close_selected, buffer_picker_preview, buffer_picker_recovery, buffer_picker_unicode_bytes, enhanced_key_actions, keyboard_diagnostics, hjkl_and_line_selection, leader_overlay, control_hjkl, duplicate_selection, command_completion, live_completion_filter, file_completion, home_paths, completion_byte_paths, mode_presentation, gutter_highlight, graphemes_and_resize]
    selected = [check for check in checks if args.filter in check.__name__]
    if not selected:
        parser.error(f"No PTY checks match {args.filter!r}")
    passed = skipped = 0
    for check in selected:
        with tempfile.TemporaryDirectory(prefix=f"me-{check.__name__}-") as directory:
            result = check(binary, Path(directory))
        if result is False:
            skipped += 1
            continue
        passed += 1
        print(f"PASS {check.__name__}", flush=True)
    print(f"PTY integration checks passed: {passed} passed, {skipped} skipped", flush=True)


if __name__ == "__main__":
    main()
