"""Regenerate the files served by the repository's existing GitHub Pages site."""
from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(root / 'scripts/build_content.py'), '--static'], check=True, cwd=root)
shutil.copytree(root / 'dist', root, dirs_exist_ok=True)
print('Updated repository-root GitHub Pages files.')
