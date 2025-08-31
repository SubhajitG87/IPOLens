from typing import List
from ipolens.models import IPO

def analyze_ipos(ipos: List[IPO]) -> List[IPO]:
    for ipo in ipos:
        # Set default values
        ipo.sector = ipo.sector or 'General'
        ipo.gmp = getattr(ipo, 'gmp', None)
        
        # Recommendation logic
        if ipo.issue_size and "Cr" in ipo.issue_size:
            ipo.recommendation = "Consider applying - large issue size"
        elif ipo.price_band and "-" in ipo.price_band:
            ipo.recommendation = "Neutral - check fundamentals"
        else:
            ipo.recommendation = "Avoid"
    return ipos
