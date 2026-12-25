"""Blender worker for print_build.py. Only write to the new scratch directory."""
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import main as model
import print_scan
from dimensions import resolve


@bpy.app.handlers.persistent
def skip_thumbnail(_):
    # Each model resets factory preferences. Never cache disposable file previews.
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'


def stage(folder):
    request = json.loads((folder / 'request.json').read_text(encoding='utf-8'))
    spec = resolve(**request)
    bpy.app.handlers.load_factory_startup_post.append(skip_thumbnail)
    for mode in model.cfg['modes']:
        model.build(mode, spec=spec, output=folder)
    print_scan.main(checkpoints=folder / 'checkpoints', cache=folder / 'scan')


if __name__ == '__main__':
    stage(Path(sys.argv[sys.argv.index('--') + 1]))
