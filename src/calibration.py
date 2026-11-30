"""FR-02/FR-04/NFR-02: certify automation bands from development OOF evidence, not validation labels."""
from math import sqrt


def wilson(correct: int, total: int) -> tuple[float, float]:
    if not total:
        return 0.0, 1.0
    z, p = 1.96, correct / total
    divisor = 1 + z*z/total
    centre = (p + z*z/(2*total))/divisor
    radius = z*sqrt(p*(1-p)/total + z*z/(4*total*total))/divisor
    return max(0., centre-radius), min(1., centre+radius)


def certify_bands(rows: list[dict], min_support: int = 30, tolerance: float = .05) -> dict:
    """A point estimate alone is insufficient: the accuracy CI must fit inside the tolerance."""
    bands=[]
    for row in rows:
        n=row['n'];lo,hi=map(float,row['band'].split('-'))
        correct=round(row['observed']*n)
        low,high=wilson(correct,n)
        certified=(n>=min_support and abs(row['gap'])<=tolerance and
                   low>=row['stated']-tolerance and high<=row['stated']+tolerance)
        bands.append({**row,'low':lo,'high':hi,'accuracy_95pct_wilson':[round(low,6),round(high,6)],
                      'status':'certified' if certified else ('insufficient_support' if n<min_support else 'not_certified')})
    return {'source':'development grouped out-of-fold predictions only', 'min_support':min_support,
            'tolerance':tolerance,'bands':bands,'automatic_ranges':[
                {'low':b['low'],'high':b['high']} for b in bands if b['status']=='certified']}


def confidence_certified(value: float, certificate: dict) -> bool:
    return any(b['low'] <= value and (value < b['high'] or b['high']==1 and value<=1)
               for b in certificate.get('automatic_ranges',[]))
