"""Install the built editor using the host's executable suffix."""
from pathlib import Path
import os
import shutil
import sys

source = Path(sys.argv[1])
target = Path.home() / '.local' / 'bin' / ('me.exe' if os.name == 'nt' else 'me')
target.parent.mkdir(parents=True, exist_ok=True)
# Copy beside the target and rename over it, so an editor that is already
# running keeps its old binary instead of making the copy fail as busy.
staging = target.with_name(target.name + '.new')
shutil.copy2(source, staging)
if os.name != 'nt':
    staging.chmod(0o755)
os.replace(staging, target)
print(f'Installed {target}')
