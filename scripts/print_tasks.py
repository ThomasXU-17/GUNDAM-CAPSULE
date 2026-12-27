"""Index the committed, reviewed audit. Assignment and evidence stay in Issues."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRINT = ROOT / 'references/data/engineering/print'
SEARCH = 'https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def render():
    modes = read(ROOT / 'configs/model.json')['modes']
    ids = {m: read(ROOT / 'manifests' / (m + '.json')) for m in modes}
    parts = table(PRINT / 'Parts.csv')
    rows = {(p['mode'], p['id']): p for p in parts}
    if len(rows) != len(parts) or rows.keys() != {(m, p['id']) for m in modes for p in ids[m]}:
        raise ValueError('Refresh the reviewed print audit before indexing the manifests')
    steps = {}
    for s in table(ROOT / 'references/data/engineering/assembly/Steps.csv'):
        for key in s['parts'].split():
            pair = s['mode'], key
            if pair in steps:
                raise ValueError('Duplicate assembly entry: ' + key)
            steps[pair] = s['step']
    if steps.keys() != {(m, p['id']) for m in modes for p in ids[m] if p['installed']}:
        raise ValueError('Check installed parts against Steps.csv')
    interfaces = read(ROOT / 'configs/manufacturing.json')['interfaces']
    total = sum(len(ids[m]) for m in modes if m != 'Combined')
    lines = [
        f'# 打印任务索引 · {total} 个零件',
        '',
        '点**零件编号**查找已有 Issue，点**步骤**查看装配方向。先与原作者分工，无人认领再'
        '[新建任务](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues/new?template=print-part.md)。'
        '接口任务的标题写全两侧 ID。进度记在 Issue，试验结果按[模板](Trial.md)留档。',
        '',
        '每格按 **独立 / 合体** 排列。数字来自[逐件审计](Parts.csv)，依次为开放边条数、'
        '未计入实体运算的岛数和涉及的体积干涉对数。横线表示该模式未装入，备件仍列几何数据。'
        '零值不代表实物验证通过。步骤是首次引入该件的位置，后续接口见[按步骤查干涉](../assembly/PairsByStep.csv)。',
        '',
        '[打印构建](Build.md) · [装配说明](../../archive/docs/Assembly.md) · [贡献指南](../../../../CONTRIBUTING.md)',
        '',
        '此表由 `python scripts/print_tasks.py` 根据仓库内的审计与步骤表生成。请勿手改认领状态。'
    ]
    for mode in modes:
        if mode == 'Combined':
            continue
        lines += ['', f'## {mode} · {len(ids[mode])} 件', '',
                  '| 编号与 Issue | 步骤 | 开放边 | 排除岛 | 干涉对 | 登记接口 |',
                  '| --- | --- | ---: | ---: | ---: | --- |']
        for part in ids[mode]:
            key = part['id']
            names = [name for name, cfg in interfaces.items() if any(key in p for p in cfg['pairs'])]
            locations, counts = [], [[], [], []]
            for m in (mode, 'Combined'):
                step = steps.get((m, key))
                locations.append(f'[{step}](../assembly/{m}.md#{step})' if step else '—')
                row = rows.get((m, key))
                for field, column in zip(('open_edges', 'excluded_islands', 'interferences'), counts):
                    column.append(row[field] if row and (step or field != 'interferences') else '—')
            columns = [f'[`{key}`]({SEARCH}{key}%22)', ' / '.join(locations),
                       *(' / '.join(c) for c in counts), ', '.join(names) or '—']
            lines.append('| ' + ' | '.join(columns) + ' |')
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    (PRINT / 'Tasks.md').write_bytes(render().encode('utf-8'))
