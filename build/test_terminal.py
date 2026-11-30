"""Select the native terminal integration suite."""
import os
import subprocess
import sys

script = 'tests/windows_terminal.py' if os.name == 'nt' else 'tests/terminal.py'
raise SystemExit(subprocess.call([sys.executable, script, *sys.argv[1:]]))
