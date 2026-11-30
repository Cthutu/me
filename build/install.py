"""Install the built editor using the host's executable suffix."""
from pathlib import Path
import os
import shutil
import sys

source = Path(sys.argv[1])
target = Path.home() / '.local' / 'bin' / ('me.exe' if os.name == 'nt' else 'me')
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(source, target)
if os.name != 'nt':
    target.chmod(0o755)
print(f'Installed {target}')
