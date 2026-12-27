"""Launch the external Python with native geometry wheels, outside Blender."""
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def run(script, *args):
    interpreter=os.getenv('GUNDAM_PYTHON') or shutil.which('python')
    if not interpreter:
        raise RuntimeError('Set GUNDAM_PYTHON to a CPython executable. See references/data/engineering/print/Build.md.')
    env=os.environ.copy()
    env.pop('PYTHONHOME',None)
    env.pop('PYTHONPATH',None)
    env.update(PYTHONUTF8='1', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    subprocess.run([interpreter, '-u', str(ROOT/'scripts'/script), *map(str,args)],
                   env=env, check=True, cwd=ROOT)
