"""Exercise slow LSP startup/analysis and real server exits through Windows ConPTY.

The temporary nerd.exe is this Python interpreter with its runtime DLLs; it runs
an extensionless `lsp` fixture in the isolated workspace. No installed tools or
global environment are modified. Run with --binary PATH after a release build.
"""
import argparse
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from windows_terminal import Session, await_bytes

SERVER = r'''
import json
from pathlib import Path
import sys
import time


def send(message):
    data = json.dumps(message).encode()
    sys.stdout.buffer.write(b'Content-Length: ' + str(len(data)).encode() + b'\r\n\r\n' + data)
    sys.stdout.buffer.flush()


def gate(name):
    Path(name + '.waiting').touch()
    while not Path(name + '.release').exists():
        time.sleep(0.02)


while True:
    headers = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            sys.exit(0)
        if not line.strip():
            break
        key, value = line.decode().split(':', 1)
        headers[key.lower()] = value.strip()
    message = json.loads(sys.stdin.buffer.read(int(headers['content-length'])))
    method = message.get('method')
    if method == 'initialize':
        if Path('crash').exists():
            Path('crash.observed').touch()
            sys.exit(3)
        gate('startup')
        send({'jsonrpc': '2.0', 'id': message['id'], 'result': {'capabilities': {'positionEncoding': 'utf-16'}}})
    elif method in ('textDocument/didOpen', 'textDocument/didChange'):
        if method == 'textDocument/didOpen':
            gate('analysis')
        send({'jsonrpc': '2.0', 'method': 'textDocument/publishDiagnostics',
              'params': {'uri': message['params']['textDocument']['uri'], 'diagnostics': []}})
    elif method == 'shutdown':
        send({'jsonrpc': '2.0', 'id': message['id'], 'result': None})
    elif method == 'exit':
        sys.exit(0)
    elif 'id' in message:
        send({'jsonrpc': '2.0', 'id': message['id'], 'result': []})
'''


def until(session, predicate, timeout=8):
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        session.drain(0.05)
    assert predicate(), bytes(session.output[-4000:])


def hold_past_old_timeout(session, gate):
    until(session, lambda: gate.exists())
    deadline = time.monotonic() + 11.0
    while time.monotonic() < deadline:
        session.drain(0.05)
        assert b'LSP!' not in session.output, bytes(session.output[-4000:])


def run(binary):
    with tempfile.TemporaryDirectory(prefix='me-slow-lsp-') as temporary:
        root = Path(temporary)
        tools = root / 'tools'
        tools.mkdir()
        shutil.copy2(sys.executable, tools / 'nerd.exe')
        for runtime in Path(sys.base_prefix).glob('python*.dll'):
            shutil.copy2(runtime, tools / runtime.name)
        environment = {'PATH': str(tools) + os.pathsep + os.environ['PATH'],
                       'PYTHONHOME': sys.base_prefix}
        # Establish that the fixture executable itself works before testing Me.
        subprocess.run([str(tools / 'nerd.exe'), '-c', 'import json, pathlib'],
                       env=dict(os.environ, **environment), check=True, timeout=10)
        for scenario in ('slow', 'crash'):
            folder = root / scenario
            folder.mkdir()
            (folder / 'lsp').write_text(SERVER)
            source = folder / 'source.n'
            source.write_bytes(b'value :: 42\n')
            # Python treats a formatter invocation as a script named `format`.
            (folder / 'format').write_text('pass\n')
            if scenario == 'crash':
                (folder / 'crash').touch()
            with Session(binary, folder, str(source), environment_overrides=environment) as session:
                if scenario == 'crash':
                    until(session, lambda: (folder / 'crash.observed').exists())
                    session.command('diagnostics')
                    until(session, lambda: b':lsp-restart retries' in session.output)
                    assert any(word in session.output.lower() for word in (b'exited', b'closed', b'pipe')), bytes(session.output[-4000:])
                    session.quit()
                    continue
                hold_past_old_timeout(session, folder / 'startup.waiting')
                (folder / 'startup.release').touch()
                until(session, lambda: (folder / 'analysis.waiting').exists())
                # Change the snapshot during analysis; the late result must not
                # prevent a subsequent batch from reaching the current revision.
                session.send('i-- edited while waiting\r')
                session.send(b'\x1b')
                hold_past_old_timeout(session, folder / 'analysis.waiting')
                panel_start = len(session.output)
                session.command('diagnostics')
                panel = bytes(session.output[panel_start:]).lower()
                assert b'analysing' in panel and re.search(rb'\(\d+s elapsed\)', panel), panel
                (folder / 'analysis.release').touch()
                session.send(b'\x1b')
                until(session, lambda: b'E:0 W:0' in session.output)
                assert b'LSP!' not in session.output, bytes(session.output[-4000:])
                session.send(b'\x13', 0.3)
                expected = b'-- edited while waiting\nvalue :: 42\n'
                await_bytes(source, expected, session)
                session.quit()
                assert source.read_bytes() == expected
    print('Windows delayed LSP: >10s startup/analysis survive, editing and late results recover, real server exit fails')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', required=True, type=Path)
    run(parser.parse_args().binary.resolve())
