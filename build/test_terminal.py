"""Select the native terminal integration suite."""
import os
import subprocess
import sys

script = 'tests/windows_terminal.py' if os.name == 'nt' else 'tests/terminal.py'
result = subprocess.call([sys.executable, script, *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_wheel.py', *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_selection.py', *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_home_lines.py', *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_bindings.py', *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_languages.py', *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_buffers.py', *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_tool_paths.py', *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_signature.py', *sys.argv[1:]])
if result == 0 and os.name == 'nt':
    result = subprocess.call([sys.executable, 'tests/windows_modes.py', *sys.argv[1:]])
raise SystemExit(result)
