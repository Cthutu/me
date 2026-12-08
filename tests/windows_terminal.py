"""Windows ConPTY integration checks; uses only the Python standard library."""
import argparse
import ctypes as c
from ctypes import wintypes as w
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import time

k = c.WinDLL('kernel32', use_last_error=True)
class Coord(c.Structure):
    _fields_ = [('X', c.c_short), ('Y', c.c_short)]
class Startup(c.Structure):
    _fields_ = [('cb', w.DWORD), ('reserved', w.LPWSTR), ('desktop', w.LPWSTR),
                ('title', w.LPWSTR), ('x', w.DWORD), ('y', w.DWORD),
                ('width', w.DWORD), ('height', w.DWORD), ('chars_x', w.DWORD),
                ('chars_y', w.DWORD), ('fill', w.DWORD), ('flags', w.DWORD),
                ('show', w.WORD), ('reserved_size', w.WORD), ('reserved_bytes', c.c_void_p),
                ('stdin', w.HANDLE), ('stdout', w.HANDLE), ('stderr', w.HANDLE)]
class StartupEx(c.Structure):
    _fields_ = [('startup', Startup), ('attributes', c.c_void_p)]
class Process(c.Structure):
    _fields_ = [('process', w.HANDLE), ('thread', w.HANDLE), ('pid', w.DWORD), ('tid', w.DWORD)]
def signature(name, restype, *args):
    fn = getattr(k, name)
    fn.restype, fn.argtypes = restype, args
    return fn
get_standard = signature('GetStdHandle', w.HANDLE, w.DWORD)
set_standard = signature('SetStdHandle', w.BOOL, w.DWORD, w.HANDLE)
close = signature('CloseHandle', w.BOOL, w.HANDLE)
pipe = signature('CreatePipe', w.BOOL, c.POINTER(w.HANDLE), c.POINTER(w.HANDLE), c.c_void_p, w.DWORD)
read = signature('ReadFile', w.BOOL, w.HANDLE, c.c_void_p, w.DWORD, c.POINTER(w.DWORD), c.c_void_p)
write = signature('WriteFile', w.BOOL, w.HANDLE, c.c_void_p, w.DWORD, c.POINTER(w.DWORD), c.c_void_p)
create_console = signature('CreatePseudoConsole', c.c_long, Coord, w.HANDLE, w.HANDLE, w.DWORD, c.POINTER(w.HANDLE))
close_console = signature('ClosePseudoConsole', None, w.HANDLE)
init_attributes = signature('InitializeProcThreadAttributeList', w.BOOL, c.c_void_p, w.DWORD, w.DWORD, c.POINTER(c.c_size_t))
update_attribute = signature('UpdateProcThreadAttribute', w.BOOL, c.c_void_p, w.DWORD, c.c_size_t, c.c_void_p, c.c_size_t, c.c_void_p, c.c_void_p)
delete_attributes = signature('DeleteProcThreadAttributeList', None, c.c_void_p)
create_process = signature('CreateProcessW', w.BOOL, w.LPCWSTR, w.LPWSTR, c.c_void_p, c.c_void_p, w.BOOL, w.DWORD, c.c_void_p, w.LPCWSTR, c.POINTER(StartupEx), c.POINTER(Process))
wait = signature('WaitForSingleObject', w.DWORD, w.HANDLE, w.DWORD)
exit_code = signature('GetExitCodeProcess', w.BOOL, w.HANDLE, c.POINTER(w.DWORD))
terminate = signature('TerminateProcess', w.BOOL, w.HANDLE, w.UINT)
def checked(result):
    if not result:
        raise c.WinError(c.get_last_error())

class Session:
    def __init__(self, binary, folder, *arguments, environment_overrides=None):
        self.output = bytearray()
        self.process = Process()
        self.console = w.HANDLE()
        self.reader, self.writer = w.HANDLE(), w.HANDLE()
        child_in, child_out = w.HANDLE(), w.HANDLE()
        checked(pipe(c.byref(child_in), c.byref(self.writer), None, 0))
        checked(pipe(c.byref(self.reader), c.byref(child_out), None, 0))
        result = create_console(Coord(100, 30), child_in, child_out, 0, c.byref(self.console))
        close(child_in)
        close(child_out)
        if result < 0:
            raise OSError(f'CreatePseudoConsole failed: {result:#x}')
        size = c.c_size_t()
        init_attributes(None, 1, 0, c.byref(size))
        attributes = c.create_string_buffer(size.value)
        checked(init_attributes(attributes, 1, 0, c.byref(size)))
        checked(update_attribute(attributes, 0, 0x20016, self.console, c.sizeof(w.HANDLE), None, None))
        startup = StartupEx()
        startup.startup.cb = c.sizeof(StartupEx)
        startup.attributes = c.cast(attributes, c.c_void_p)
        home = folder / 'home'
        home.mkdir(exist_ok=True)
        environment = dict(os.environ, HOME=str(home), TERM='xterm-256color')
        if environment_overrides:
            environment.update(environment_overrides)
        block = c.create_unicode_buffer('\0'.join(f'{key}={value}' for key, value in sorted(environment.items(), key=lambda item: item[0].upper())) + '\0\0')
        command = c.create_unicode_buffer(subprocess.list2cmdline([str(binary), *arguments]))
        # Avoid copying this test runner's redirected standard handles into
        # the child; its new pseudoconsole must supply the console handles.
        standard = [(kind, get_standard(kind)) for kind in (-10, -11, -12)]
        try:
            for kind, _handle in standard:
                checked(set_standard(kind, None))
            checked(create_process(str(binary), command, None, None, False, 0x80000 | 0x400, block, str(folder), c.byref(startup), c.byref(self.process)))
        finally:
            for kind, handle in standard:
                checked(set_standard(kind, handle))
            delete_attributes(attributes)
        close(self.process.thread)
        self.thread = threading.Thread(target=self._read, daemon=True)
        self.thread.start()
        self.drain(0.6)
    def _read(self):
        buffer, count = c.create_string_buffer(65536), w.DWORD()
        while read(self.reader, buffer, len(buffer), c.byref(count), None) and count.value:
            data = buffer.raw[:count.value]
            self.output.extend(data)
            # ConPTY asks for a cursor position during startup.
            if b'\x1b[6n' in data:
                self.send(b'\x1b[1;1R', 0)
    def drain(self, seconds=0.15):
        start = len(self.output)
        time.sleep(seconds)
        return bytes(self.output[start:])
    def send(self, data, seconds=0.15):
        data = data.encode() if isinstance(data, str) else data
        count = w.DWORD()
        checked(write(self.writer, data, len(data), c.byref(count), None))
        assert count.value == len(data)
        return self.drain(seconds)
    def command(self, command):
        for _ in range(3):
            self.send(b'\x1b')
        return self.send(':' + command + '\r', 0.3)
    def quit(self):
        self.command('q')
        self.wait()
    def wait(self):
        assert wait(self.process.process, 5000) == 0, bytes(self.output[-3000:])
        code = w.DWORD()
        checked(exit_code(self.process.process, c.byref(code)))
        assert code.value == 0, (code.value, bytes(self.output[-3000:]))
    def close(self):
        if self.process.process:
            if wait(self.process.process, 0) == 258:
                terminate(self.process.process, 1)
                wait(self.process.process, 5000)
            close(self.process.process)
            self.process.process = None
        if self.console:
            close_console(self.console)
            self.console = w.HANDLE()
        if self.writer:
            close(self.writer)
            self.writer = w.HANDLE()
        self.thread.join(timeout=2)
        if self.reader:
            close(self.reader)
            self.reader = w.HANDLE()
    def __enter__(self):
        return self
    def __exit__(self, *_):
        self.close()

def await_bytes(path, expected, session, timeout=8):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.read_bytes() == expected:
            return
        session.drain(0.1)
    raise AssertionError((path.read_bytes(), bytes(session.output[-3000:])))


def run(binary):
    with tempfile.TemporaryDirectory(prefix='me-conpty-') as temporary:
        folder = Path(temporary)
        path = folder / 'café 文.txt'
        path.write_bytes(b'original\r\n')
        with Session(binary, folder, str(path)) as session:
            session.send('icafé 文 😀 ')
            session.send(b'\x13', 0.5)
            await_bytes(path, 'café 文 😀 original\r\n'.encode(), session)
            session.send('iunsaved ')
            session.quit()
        with Session(binary, folder) as session:
            session.send(b'\x13', 0.5)
            await_bytes(path, 'café 文 😀 unsaved original\r\n'.encode(), session)
            session.quit()
        fresh = folder / 'new.txt'
        with Session(binary, folder, 'new.txt') as session:
            session.drain(2)
            assert b'?missing' not in session.output, 'unsaved new files are not missing backing files'
            assert b'NONE' not in session.output and b'LF' in session.output
            session.send('ifirst\rsecond')
            session.send(b'\x13', 0.5)
            await_bytes(fresh, b'first\nsecond', session)
            fresh.unlink()
            session.drain(2)
            assert b'?missing' in session.output, 'deleting a saved file must still be reported'
            session.quit()
        source = folder / 'source with spaces.n'
        source.write_bytes(b'value::42\nanswer::value')
        expected = folder / 'expected.n'
        expected.write_bytes(source.read_bytes())
        subprocess.run(['nerd', 'format', str(expected)], check=True, capture_output=True)
        with Session(binary, folder, str(source)) as session:
            session.send(b'\x13', 0.3)
            await_bytes(source, expected.read_bytes(), session)
            deadline = time.monotonic() + 15
            while b'E:0 W:0' not in session.output and time.monotonic() < deadline:
                session.drain(0.1)
            assert b'E:0 W:0' in session.output, bytes(session.output[-3000:])
            assert b'LSP' in session.output, bytes(session.output[-3000:])
            # Select the reference on line two, then use the real F12 key.
            session.send(b'\x1b[B\x1b[F\x1b[D')
            session.send(b'\x1b[24~', 0.5)
            session.send('i-- F12\r')
            session.send(b'\x13', 0.3)
            expected.write_bytes(b'-- F12\n' + expected.read_bytes())
            subprocess.run(['nerd', 'format', str(expected)], check=True, capture_output=True)
            await_bytes(source, expected.read_bytes(), session)
            panel_start = len(session.output)
            session.send(' dd', 0.4)
            assert b'Diagnostics' in session.output[panel_start:], bytes(session.output[-3000:])
            session.send('iTHIS MUST NOT EDIT')
            session.send(b'\x1b[6~\x1b[5~\x1b[B\x1b[A\x1b[F\x1b[H')
            session.send(b'\x1b', 0.2)
            session.command('diagnostics')
            session.send(b'\x1b', 0.2)
            session.send(b'\x13', 0.3)
            await_bytes(source, expected.read_bytes(), session)
            session.quit()
            assert source.read_bytes() == expected.read_bytes()
        result = subprocess.run([str(binary), '--internal-discover', str(folder)], capture_output=True, timeout=10)
        assert result.returncode == 0, result.stderr
        assert path.name.encode() in result.stdout and b'D\0' in result.stdout, result.stdout
    print('Windows ConPTY: Unicode open/save, CRLF preservation, continuation, discovery, formatter, LSP status, F12 definition and issues panel passed')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', required=True, type=Path)
    run(parser.parse_args().binary.resolve())
