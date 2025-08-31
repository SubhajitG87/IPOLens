
from typing import List, Dict
from ipolens.models import IPO
from collections import defaultdict

def summarize_ipos(ipos: List[IPO]) -> Dict:
    out = {}
    out['count'] = len(ipos)
    by_sector = defaultdict(list)
    for ipo in ipos:
        sector = getattr(ipo, 'sector', None) or 'Unknown'
        by_sector[sector].append(ipo)
    sectors = {}
    for s, items in by_sector.items():
        sectors[s] = {
            'count': len(items),
            'avg_gmp': _avg([float(getattr(i, 'gmp', 0) or 0) for i in items if getattr(i, 'gmp', None)]),
            'sample_companies': [i.name for i in items][:5]
        }
    out['by_sector'] = sectors
    return out

def _avg(lst):
    try:
        return sum(lst)/len(lst) if lst else None
    except Exception:
        return None
