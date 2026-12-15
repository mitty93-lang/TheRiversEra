"""Qualify a preselected threshold on separate simulated signals before text replay."""
import argparse,json,runpy
from fractions import Fraction as F
from pathlib import Path
here=Path(__file__).parent
old=runpy.run_path(str(here/'_switchreview.py'))
stat=runpy.run_path(str(here/'paulishot.py'))
prob=stat['inv']['prob']

def solve(x):
    if not isinstance(x,dict) or set(x)!={'replay','evaluations','confidence','max_false_accept','min_intended_accept'}:
        raise ValueError('expected replay, evaluations, confidence and acceptance limits')
    replay=x['replay']; scenarios=x['evaluations']
    if not isinstance(replay,dict) or 'calibration' not in replay:raise ValueError('expected SwitchReview replay')
    if not isinstance(scenarios,list) or not 1<=len(scenarios)<=8:raise ValueError('expected 1–8 named evaluation sets')
    c,fa,ia=map(prob,[x['confidence'],x['max_false_accept'],x['min_intended_accept']])
    if not 0<c<1:raise ValueError('confidence must be between zero and one')
    learned=old['train'](replay['calibration'])
    # Globally simultaneous for two bounds, two frozen thresholds, per scenario.
    a=(1-c)/(4*len(scenarios))
    result=[];seen=set()
    for record in scenarios:
        if not isinstance(record,dict) or set(record)!={'name','noise','intended'}:raise ValueError('expected named evaluation groups')
        name=record['name']
        if not isinstance(name,str) or not name or len(name)>64 or name in seen:raise ValueError('expected distinct evaluation names')
        seen.add(name)
        groups=[record['noise'],record['intended']]
        for v in groups:
            if not isinstance(v,list) or not 1<=len(v)<=120:raise ValueError('expected 1–120 samples per held-out class')
            for s in v:old['checkint'](s,0,100)
        def evaluate(t):
            n,k=[sum(s>=t for s in v) for v in groups]
            upper=1-stat['lower'](len(groups[0])-n,len(groups[0]),a)
            lower=stat['lower'](k,len(groups[1]),a)
            return dict(noise_accepted=n,noise_samples=len(groups[0]),intended_accepted=k,intended_samples=len(groups[1]),
                        false_accept_upper=str(upper),intended_accept_lower=str(lower),qualified=upper<=fa and lower>=ia)
        result.append(dict(name=name,calibrated=evaluate(learned),fixed=evaluate(50)))
    allow=all(r['calibrated']['qualified'] for r in result)
    return dict(qualified=allow,calibrated_threshold=learned,fixed_threshold=50,confidence=str(c),
                tail_budget=str(a),evaluations=result,replay=old['run'](replay) if allow else None)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError('input exceeds 64 KiB')
        r=solve(json.loads(raw))
    except (OSError,ValueError,RecursionError) as e:p.exit(2,f'switchholdout: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
