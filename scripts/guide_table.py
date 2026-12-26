"""Derive human-readable actions from the guide using only the standard library.

Keep the packaging check usable on machines without the audit dependencies.
"""
from dimensions import resolve


def action_table(data):
    """One row per UI action, keeping simultaneous movements in one row."""
    scale=resolve().mm_per_bu
    for mode,chapter in data['modes'].items():
        for s in chapter['steps']:
            for n,a in enumerate(s['actions'],1):
                names=[r['path'] for r in a['runs']]
                joint=' | '.join(a.get('locks',[]))
                strokes=[]
                for r in a['runs']:
                    if r['unit']=='deg':
                        bias,factor=r.get('reading',(0,1))
                        unit='deg'
                    else:
                        bias,factor,unit=0,scale,'mm'
                    start=bias+factor*r['start']
                    stop=bias+factor*r['stop']
                    strokes.append(f'{start:.3f} -> {stop:.3f} {unit}')
                yield dict(mode=mode,step=s['id'],shot=n,pages=s['pages'],
                           title=s['title'][0],forward=a['label'][0],reverse=a['reverse'][0],
                           parts=' '.join(k for r in a['runs'] for k in r['moving']),
                           setup=a.get('bench',False),trial=a.get('demo',False),
                           travel=' | '.join(strokes),springs=joint,paths=' | '.join(names),
                           forward_en=a['label'][1],reverse_en=a['reverse'][1])
