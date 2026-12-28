"""Pack the four linked Blender scenes. Optionally pack an existing set of trial STL files."""
import argparse
import csv
import hashlib
import json
import subprocess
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


def check_guide():
    """Package the player only when its checked motion data still match."""
    path='references/data/engineering/assembly/Guide.json'
    data=read(ROOT/path)
    def normalized(name):
        return hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    required={'manifests/assets.json','configs/mechanisms.json','references/data/engineering/assembly/Travel.csv',
              'references/data/engineering/assembly/Retention.csv','references/data/engineering/assembly/Flexures.csv',
             'references/data/engineering/assembly/FlexTravel.csv','scripts/flex_check.py',
              'references/data/engineering/assembly/Supports.csv','references/data/engineering/assembly/Balance.csv','scripts/guide_table.py','scripts/handoffs.py',
              'references/data/engineering/assembly/Restraints.csv','references/data/engineering/assembly/Withdrawals.csv','references/data/engineering/assembly/Airframe.csv','scripts/restraint_check.py'}
    if not required<=set(data['inputs']) or any(normalized(k)!=v for k,v in data['inputs'].items()):
        raise ValueError('Recompile the installation guide and check its replay')
    packet=read(ROOT/'references/data/engineering/assembly/Preparation.json')
    if (packet['draft'] or packet['inputs'].get(path)!=normalized(path)
            or not {'references/data/engineering/assembly/Access.csv','references/data/engineering/assembly/Preparation.csv'}<=set(packet['inputs'])
            or any(normalized(k)!=v for k,v in packet['inputs'].items())):
        raise ValueError('Rebuild the loose-piece preparations')
    change=read(ROOT/'references/data/engineering/assembly/Changeover.json')
    if (change['draft'] or not {path,'configs/guide_notes.json','references/data/engineering/assembly/Changeover.csv',
            'scripts/changeover.py','scripts/handoffs.py','manifests/assets.json'}<=set(change['inputs'])
            or any(normalized(k)!=v for k,v in change['inputs'].items())):
        raise ValueError('Rebuild the kit conversion routes')
    with (ROOT/'references/data/engineering/assembly/GuideCheck.csv').open(encoding='utf-8-sig',newline='') as stream:
        checks=list(csv.DictReader(stream))
    expected=[(m,s['id'],i+1) for m,book in data['modes'].items()
              for s in book['steps'] for i in range(len(s['actions']))]
    with (ROOT/'references/data/engineering/assembly/Transfers.csv').open(encoding='utf-8-sig',newline='') as stream:
        handoffs=list(csv.DictReader(stream))
    if ({r['mode'] for r in handoffs}!=set(data['modes']) or
            {r['guide_sha256'] for r in handoffs}!={normalized(path)}
            or any(int(r['crossing']) or not 0.<=float(r['rigid_error'])<=2.e-8 for r in handoffs)):
        raise ValueError('Check workbench transfers before packaging')
    from guide_table import action_table
    with (ROOT/'references/data/engineering/assembly/Actions.csv').open(encoding='utf-8-sig',newline='') as stream:
        if list(csv.DictReader(stream))!=[{k:str(v) for k,v in r.items()} for r in action_table(data)]:
            raise ValueError('Rebuild the bilingual action table')
    if ([(r['mode'],r['step'],int(r['shot'])) for r in checks]!=expected
            or {r['guide_sha256'] for r in checks}!={normalized(path)}
            or any(int(r['unresolved']) or int(r['poses'])<17 for r in checks)):
        raise ValueError('Guide replay records are missing or stale')


PITCH_TABLES=('Pitch','PitchCapture','PitchStops','PitchTravel','PitchSupport','PitchBall','PitchShields')


def check_pitch():
    data=read(ROOT/'references/data/engineering/assembly/Pitch.json')
    required={'manifests/assets.json','manifests/Parts.json','configs/mechanisms.json',
              'scripts/neck.py','scripts/neck_mill.py','scripts/neck_rig.py','scripts/neck_check.py',
              *('references/data/engineering/assembly/'+table+'.csv' for table in PITCH_TABLES)}
    inputs=data['inputs']
    if (set(data['modes'])!={'Frame','Combined'} or not required<=set(inputs)
            or any(hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=stamp
                   for name,stamp in inputs.items())):
        raise ValueError('Run scripts/neck_check.py on the current geometry')
    locks=read(ROOT/'references/data/engineering/assembly/PitchLocks.json')
    if (set(locks['modes'])!=set(data['modes'])
            or not {'references/data/engineering/assembly/Pitch.json','scripts/neck_retention.py'}<=set(locks['inputs'])
            or any(hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=stamp
                   for name,stamp in locks['inputs'].items())):
        raise ValueError('Run scripts/neck_retention.py on the current pitch data')


def offline_guide(review=False):
    """Check the real release, including its guide, without accepting a draft."""
    directory='cache/viewer/review' if review else 'release'
    html=(ROOT/directory/'index.html').read_text(encoding='utf8')
    record=html.split('<script type="application/json" id="record">',1)
    if len(record)!=2:
        raise ValueError('Missing viewer snapshot')
    version=json.loads(record[1].split('</script>',1)[0])['version']
    args=['node','viewer/snapshot.mjs',version]
    subprocess.run(args+(['--review'] if review else []),cwd=ROOT,check=True)
    return version


def build(include_trials=False,include_viewer=False,review=False):
    check_guide()
    check_pitch()
    import fit_sheet
    for name,body in fit_sheet.files().items():
        if (ROOT/'references/data/engineering/print'/name).read_bytes().replace(b'\r\n',b'\n')!=body:
            raise ValueError('Rebuild scripts/fit_sheet.py before packaging')
    library = ROOT/'assets/Parts.blend'
    lib = digest(library)
    masters = read(ROOT/'manifests/Parts.json')
    entries = read(ROOT/'manifests/assets.json')
    if lib != masters['sha256'] or {r['scene'] for r in entries} != {'Armor','Frame','Cockpit','Combined'}:
        raise ValueError('Unverified masters or scenes')
    names = ['assets/Parts.blend','manifests/assets.json','manifests/Parts.json',
             'references/data/archive/docs/Parts_Index.png','LICENSE','scripts/guide_blender.py',
             'configs/dimensions.json','configs/manufacturing.json','configs/mechanisms.json',
             'references/data/engineering/assembly/Guide.json','references/data/engineering/assembly/GuideCheck.csv',
             'references/data/engineering/assembly/Preparation.json','references/data/engineering/assembly/Preparation.csv',
             'references/data/engineering/assembly/Access.csv','configs/guide_notes.json',
             'references/data/engineering/assembly/Changeover.csv','references/data/engineering/assembly/Changeover.json',
             'references/data/engineering/assembly/Steps.csv','references/data/engineering/assembly/Interfaces.csv','references/data/engineering/assembly/Transfers.csv',
             'references/data/engineering/assembly/Actions.csv','references/data/engineering/assembly/Balance.csv','references/data/engineering/assembly/Supports.csv',
             'references/data/engineering/assembly/Restraints.csv','references/data/engineering/assembly/Withdrawals.csv','references/data/engineering/assembly/Airframe.csv',
             'references/data/engineering/assembly/Travel.csv','references/data/engineering/assembly/Flexures.csv','references/data/engineering/assembly/FlexTravel.csv',
             'references/data/engineering/assembly/Retention.csv','references/data/engineering/assembly/Mates.json','references/data/engineering/assembly/Sections.json',
             'references/data/engineering/print/Fits.csv','references/data/engineering/print/README.md','references/data/archive/docs/Mechanisms.md','references/data/archive/docs/NeckPitch.md',
             'references/data/engineering/assembly/Pitch.json','references/data/engineering/assembly/PitchLocks.json']
    names.extend('references/data/engineering/assembly/'+t+'.csv' for t in PITCH_TABLES)
    for row in entries:
        mode = row['scene']
        checkpoint = f'checkpoints/{mode}.blend'
        manifest = f'manifests/{mode}.json'
        if (row['parts_sha256'] != lib or row['sha256'] != digest(ROOT/checkpoint)
                or row['geometry']['closed_single_solids'] != row['pieces']
                or len(read(ROOT/manifest)) != row['pieces']):
            raise ValueError(f'{mode}: run verify.py before packaging')
        names.extend([checkpoint, manifest])
    note=''
    if include_viewer or review:
        version=offline_guide(review)
        tour='references/data/archive/docs/Showcase.md'
        if version in ('v0.3.9','v0.3.10'):
            revision='references/data/engineering/revision'+version[1:].replace('.','')+'/'
            tour=revision+'Showcase.md'
            pilot=read(ROOT/revision/'Pilot.json')
            prep=ROOT/'references/data/engineering/assembly/Preparation.json'
            if (pilot['library']!=lib or pilot['preparation_sha256']!=
                    hashlib.sha256(prep.read_bytes().replace(b'\r\n',b'\n')).hexdigest()):
                raise ValueError('Recheck the cockpit preparation sections')
            names.extend(revision+n for n in ('Scope.csv','Usage.csv','Pilot.svg','Pilot.json','Stops.svg'))
            if version=='v0.3.9':
                names.extend(revision+n for n in ('FirstHits.csv','Rear.json'))
            else:
                for stem in ('Gauges','Witness','Roof','CombinedPaths','ArmorPaths','Installed','Cowls','Braces'):
                    doc=read(ROOT/revision/(stem+'.json'))
                    if doc.get('library',doc.get('masters_sha256'))!=lib:
                        raise ValueError('Recheck '+stem+' before packaging')
                    names.append(revision+stem+'.json')
                names.extend(revision+n for n in ('Head.png','Playback.png','Installed.png','Layers.png','PairTests.csv',
                                                   'Sequence.csv','Sweep.csv','Timing.csv','Openings.csv',
                                                   'Openings.svg','Receipts.csv'))
                names.extend(revision+part+'.png' for part in
                             ('A01','A11','A19','A24','A26','C06','C15','F09','F13'))
        if version=='v0.3.11':
            revision='references/data/engineering/revision0311/'
            tour=revision+'README.md'
            fit=read(ROOT/revision/'Fit.json')
            current=fit['current']
            prep=ROOT/'references/data/engineering/assembly/Preparation.json'
            if (current['library']!=lib or current['scenes']!={e['scene']:e['sha256'] for e in entries}
                    or current['preparation']!=hashlib.sha256(prep.read_bytes().replace(b'\r\n',b'\n')).hexdigest()):
                raise ValueError('Recheck the antenna pair against the packaged scenes')
            if not review:
                viewer=read(ROOT/revision/'Viewer.json')
                if viewer['parts_sha256']!=lib or viewer['html_sha256']!=digest(ROOT/'release/index.html'):
                    raise ValueError('Recheck the offline viewer against the packaged scenes')
                names.append(revision+'Viewer.json')
            names.extend(revision+n for n in ('Fit.json','Scope.csv','Compare.png','Review.html',
                                              'front.webp','side.webp','reverse.webp',
                                              'angle.webp','frame.webp','move.webp'))
        names.append(tour)
        names.extend(f'previews/{version}/{mode}.png' for mode in ('Armor','Frame','Cockpit','Combined'))
        note=(f'{version}  ·  打开 release/index.html，点「安装说明」逐步装拆，或直接查看下列工程。\n'
              'Open release/index.html for the offline assembly guide. Select English in the header.\n'
              f'双语演示指南与图集 / Demo guide and plates   {tour}   previews/{version}/\n\n')
    files={name: ROOT/name for name in names}
    target=ROOT/('cache/viewer/review' if review else 'exports')
    if include_viewer or review:
        files['release/index.html']=target/'index.html' if review else ROOT/'release/index.html'
    helmet_demo=''
    if (include_viewer or review) and version in ('v0.3.10','v0.3.11'):
        helmet_demo=('合体头甲完整开合见 M36 第 7 至 24 镜。先展侧甲再展颊板，压回传感器后再合盖。\n'
                     'Use M36 shots 7 to 24 for the fitted helmet. Fold in the cheeks before the shells. Seat the sensor before closing the roof.\n')
    pack(target/'Blender.zip', 'GUNDAM-CAPSULE', files,
         f"""RX-78-2  |  EXCEED MODEL TRINITY  |  Blender 5.3.1

{note}请先完整解压，打开 checkpoints/Combined.blend 查看合体。
独立形态分别为 Armor、Frame、Cockpit。不要单独移动场景文件。
四个场景通过相对路径使用同一份 assets/Parts.blend 母件库。
按编号搜索对象。part_id 标识实例，geometry_id 标识共用的网格。
查看图版请打开 references/data/archive/docs/Parts_Index.png。
内构与合体中选 Neck Pitch，在对象自定义属性拖动 Pitch (deg)，拆卸前回到 0°。
俯仰和四杆联动不需要启用脚本。详见 references/data/archive/docs/NeckPitch.md。
查看静态工程无需执行脚本。若要展开与复位，可核对内置的 assembly.py 后在 Scripting 中运行。

若要操作真实铰链、卡销和滑轨，可在解压目录另启 Blender 空白会话运行下列命令。
先检查 scripts/guide_blender.py。请将 blender 换成本机可执行文件的路径。
blender --factory-startup --disable-autoexec -P scripts/guide_blender.py -- --step M36 --shot 2
按 N 打开侧栏，选择 RX-78-2。可切换装配和步骤，拖动行程条，反向检查拆卸。
若零件尚未连接，先点「散件预装」。也可直接检查侧甲装到活动臂上的过程。
blender --factory-startup --disable-autoexec -P scripts/guide_blender.py -- --step M25 --prepare --shot 4 --pair 1 --cut
试试 M32 的头盔侧甲，C03 的舱盖锁销，以及 M36 的胸门与驾驶舱滑轨。
{helmet_demo}「动作局部」和「全貌」改变取景。左右三角切换配合组，点「只看两件」隔离。
要剖开看头颈双卡销，运行下列命令，点「最大让位」或「对合端」，也可拖动行程观察。
blender --factory-startup --disable-autoexec -P scripts/guide_blender.py -- --step M36 --shot 1 --pair 2 --cut
要看先移近、再推入的完整路径，运行下列命令，依次查看「移近」和「接口动作」。
blender --factory-startup --disable-autoexec -P scripts/guide_blender.py -- --step M26 --shot 3 --approach
用「拆卸顺序」从每册末尾开始。「三套 → 合体」和「合体 → 三套」分别保留可整组转用的零件。
blender --factory-startup --disable-autoexec -P scripts/guide_blender.py -- --merge --step A16 --shot 1 --pair 1 --cut
blender --factory-startup --disable-autoexec -P scripts/guide_blender.py -- --split --step C06
「查看另一侧」翻转剖面。「动作局部」恢复原状。检查用剖面只在临时视图中出现。
这只会在内存中新建演示场景。无需保存或覆盖 checkpoints 下的工程。
旧版机构设计说明见 references/data/archive/docs/Mechanisms.md。当版数字检查见 references/data/engineering/assembly/。
此包供浏览和检查装配，工艺公差、薄壁、保持力与实物反复拆装待验证。

Extract the entire folder before opening a scene. Keep assets and checkpoints together.
In Frame and Combined, select Neck Pitch and edit Pitch (deg) in Object Properties.
Return to zero before removing the head. No auto-execution is needed.
Local mesh coordinates use Blender units. The scene displays millimetres.
For the optional player, inspect the script and run the command above from the unpacked folder.
In the 3D viewport press N, open RX-78-2 and choose English. The inspection scene is temporary.
For loose parts, start with Preassemble or run the M25 command with --prepare above.
Choose Disassemble or add --take to start at the last step of the selected booklet.
Choose To bust or To kits to keep the transferable assemblies together. The same routes are
available with --merge and --split. Select Booklet to return to the corresponding stroke.
Add --approach to M26 shot 3 to inspect the lift before sliding the cheek yoke into the slot.
Use Detail or Full view to frame the shot, Pair to isolate a joint, and Cut to section the two parts.
Use Peak flex and Contact to compare the two positions. Flip side reveals the opposite face.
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
            or assembly['stl_origins_local_BU'] != report['stl_origins_local_BU']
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
    files['Parts_Index.png']=ROOT/'references/data/archive/docs/Parts_Index.png'
    files['Fits.csv']=ROOT/'references/data/engineering/print/Fits.csv'
    files['Retention.csv']=ROOT/'references/data/engineering/assembly/Retention.csv'
    if any(r[key] not in files for r in fit_sheet.rows(files['Fits.csv']) for key in ('file_a','file_b')):
        raise ValueError('Unresolved STL name in the fit table')
    files['LICENSE']=ROOT/'LICENSE'
    pack(ROOT/'exports/TrialParts.zip', 'TrialParts', files,
         """RX-78-2  |  Trial slicing only  |  Millimetres

仅用于几何检查和试切片。请按毫米导入，各件使用局部轴，未设成形方向或支撑。
整套用量见 Inventory.csv 的 quantity 列。只做一种形态时按对应列数量取件。
Fits.csv 将卡销、铰链、导轨、球窝、机首挂钩及横销映射到相应的 STL 和操作步骤。
fragment 和 live_fragment 两列可接在同版网页路径末尾，分别直达对位检查和动态剖切。
retention_records 从 1 开始计数，跳过 Retention.csv 表头。
static_min_gap_mm 取装好后整对零件的最小间距，不能据此直接设置打印补偿。
另有 FitSamples.zip 可先取 11 件试装。
装配模式是同一套散件的不同摆法。instances 列为对应的实物编号。
Assembly.json 记录四套形态中已装零件的编号、文件名和刚体位姿。
将毫米坐标列向量 [x,y,z,1] 左乘各自的 matrix_mm 即可还原该形态。
每个 matrix_mm 按行储存。Z 向上，负 Y 向前。不要再叠加尺寸倍率。
部分试件的文件原点见 stl_origins_local_BU。矩阵已计入此偏移，无需再次移动。
这些位姿供复核装配使用。实际切片时请把零件分开放置，另选打印朝向。
工艺和间隙未标定，未做实物试打或装拆验证。STL 不带材质。
""")
    import fit_samples
    fit_samples.archive(pack,rows,folder)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trials', action='store_true', help='Also pack the nominal STL set and the reusable fit samples')
    parser.add_argument('--viewer', action='store_true', help='Include the checked offline release in Blender.zip')
    parser.add_argument('--review', action='store_true', help='Pack the checked local review in cache/viewer/review')
    args=parser.parse_args()
    if args.review and (args.viewer or args.trials):
        parser.error('--review uses its own viewer and leaves exports alone')
    build(args.trials,args.viewer,args.review)
