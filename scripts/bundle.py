"""Pack the four linked Blender scenes. Optionally pack an existing set of trial STL files."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack(output, folder, files, instructions):
    """Use an explicit file list. Verify the archived bytes before replacing a generated ZIP."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        temp = Path(tmp)/output.name
        with ZipFile(temp, 'w', compression=ZIP_DEFLATED, compresslevel=5) as bundle:
            bundle.writestr(folder+'/README.txt', instructions.encode('utf-8-sig'))
            for name, path in sorted(files.items()):
                bundle.write(path, folder+'/'+name)
        with ZipFile(temp) as bundle:
            if bundle.testzip() is not None or len(bundle.namelist()) != len(files)+1:
                raise ValueError(f'Invalid archive {output.name}')
            for name, path in files.items():
                if hashlib.sha256(bundle.read(folder+'/'+name)).hexdigest() != digest(path):
                    raise RuntimeError(f'File changed during packaging: {name}')
        temp.replace(output)
    print(output.name, output.stat().st_size, digest(output))


def build(include_trials=False):
    library = ROOT/'assets/Parts.blend'
    lib = digest(library)
    masters = read(ROOT/'manifests/Parts.json')
    entries = read(ROOT/'manifests/assets.json')
    if lib != masters['sha256'] or {r['scene'] for r in entries} != {'Armor','Frame','Cockpit','Combined'}:
        raise ValueError('Unverified masters or scenes')
    names = ['assets/Parts.blend','manifests/assets.json','manifests/Parts.json',
             'references/Parts_Index.png','LICENSE']
    for row in entries:
        mode = row['scene']
        checkpoint = f'checkpoints/{mode}.blend'
        manifest = f'manifests/{mode}.json'
        if (row['parts_sha256'] != lib or row['sha256'] != digest(ROOT/checkpoint)
                or row['geometry']['closed_single_solids'] != row['pieces']
                or len(read(ROOT/manifest)) != row['pieces']):
            raise ValueError(f'{mode}: run verify.py before packaging')
        names.extend([checkpoint, manifest])
    pack(ROOT/'exports/Blender.zip', 'GUNDAM-CAPSULE', {name: ROOT/name for name in names},
         """RX-78-2  |  EXCEED MODEL TRINITY  |  Blender 5.3.1

请先完整解压，打开 checkpoints/Combined.blend 查看合体。
独立形态分别为 Armor、Frame、Cockpit。不要单独移动场景文件。
四个场景通过相对路径使用同一份 assets/Parts.blend 母件库。
按编号搜索对象。part_id 标识实例，geometry_id 标识共用的网格。
查看图版请打开 references/Parts_Index.png。
查看工程无需执行脚本。若要展开与复位，可核对内置的 assembly.py 后在 Scripting 中运行。
此包供浏览和检查装配，工艺公差、薄壁、保持力与实物反复拆装待验证。

Extract the entire folder before opening a scene. Keep assets and checkpoints together.
Local mesh coordinates use Blender units. The scene displays millimetres.
""")
    if not include_trials:
        return
    folder = ROOT/'build/print/original/design/Parts'
    report = read(folder/'Report.json')
    if lib != report['library_sha256'] or digest(folder/'Inventory.csv') != report['inventory_sha256']:
        raise ValueError('Trial files differ from the current masters. Run trial_set.py.')
    assembly = read(folder/'Assembly.json')
    if (digest(folder/'Assembly.json') != report['assembly_sha256']
            or assembly['library_sha256'] != lib or assembly['units'] != 'mm'
            or set(assembly['modes']) != {r['scene'] for r in entries}):
        raise ValueError('Trial placement file does not match the report')
    for row in entries:
        mode = row['scene']
        group = assembly['modes'][mode]
        parts = read(ROOT/'manifests'/(mode+'.json'))
        expected = {p['id']:p['geometry_id'] for p in parts if p['installed']}
        actual = {k:p['geometry_id'] for k,p in group['parts'].items()}
        result = group['geometry']
        if (expected != actual or group['checkpoint_sha256'] != row['sha256']
                or report['assemblies'][mode] != result or result['volume_overlaps']
                or result['surface_crossings'] or result['attachment_groups']!=1
                or result['pairs_checked']!=row['geometry']['pairs_checked']
                or result['required_interfaces']!=row['geometry']['required_interfaces']):
            raise ValueError(f'{mode}: inconsistent trial assembly')
    files = {name:folder/name for name in ('Report.json','Inventory.csv','Assembly.json')}
    with files['Inventory.csv'].open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if ({r['geometry_id'] for r in rows} != set(masters['meshes']) or len(rows) != len(masters['meshes'])
            or not report['all_reopened']):
        raise ValueError('Incomplete trial inventory')
    for row in rows:
        name = row['geometry_id']+'.trial.stl'
        if Path(name).name != name or row['file'] != name or digest(folder/name) != row['sha256']:
            raise ValueError('Invalid trial file '+name)
        files[name]=folder/name
    files['Parts_Index.png']=ROOT/'references/Parts_Index.png'
    files['LICENSE']=ROOT/'LICENSE'
    pack(ROOT/'exports/TrialParts.zip', 'TrialParts', files,
         """RX-78-2  |  Trial slicing only  |  Millimetres

仅用于几何检查和试切片。请按毫米导入，各件使用局部轴，未设成形方向或支撑。
整套用量见 Inventory.csv 的 quantity 列。只做一种形态时按对应列数量取件。
装配模式是同一套散件的不同摆法。instances 列为对应的实物编号。
Assembly.json 记录四套形态中已装零件的编号、文件名和刚体位姿。
将毫米坐标列向量 [x,y,z,1] 左乘各自的 matrix_mm 即可还原该形态。
每个 matrix_mm 按行储存。Z 向上，负 Y 向前。不要再叠加尺寸倍率。
这些位姿供复核装配使用。实际切片时请把零件分开放置，另选打印朝向。
工艺和间隙未标定，未做实物试打或装拆验证。STL 不带材质。
""")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trials', action='store_true', help='Also pack the nominal STL set')
    build(parser.parse_args().trials)
