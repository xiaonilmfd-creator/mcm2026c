"""Independent checks of artifacts, official worked examples and rank impossibility."""
from pathlib import Path
import json,itertools,hashlib
import numpy as np
import pandas as pd
from scipy.stats import rankdata
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=pd.read_csv(ROOT/'results/panel_estimated.csv'); raw=pd.read_csv(ROOT/'data/raw/2026_MCM_Problem_C_Data.csv'); draws=np.load(ROOT/'results/posterior_draws.npz')
    checks={}; audit=[]; maxviolation=0.; rankfails=0; sums=[]
    # Official appendix examples use hypothetical votes, solely as unit checks.
    j=np.array([25,20,21,26]); v=np.array([1.1,3.7,3.2,2.])
    checks['official_rank_example']=bool(np.argmax(rankdata(-j)+rankdata(-v))==0)
    j=np.array([29,28,30,30]); v=np.array([1.1,3.7,3.2,2.])
    checks['official_percent_example']=bool(np.argmin(j/j.sum()+v/v.sum())==0)
    for (s,w),g in p.groupby(['season','week'],sort=True):
        d=draws[f's{s}_w{w}']; sums.append(float(np.max(np.abs(d.sum(axis=1)-1)))); assert np.min(d)>-1e-8
        j=g.judge_total.to_numpy(); E=np.where(g.eliminated)[0]; final=bool(g.final.iloc[0]); full=final and g.results.str.contains('Place').all()
        if g.era.iloc[0]=='percent':
            q=d+j/j.sum()
            if full:
                ix=np.argsort(g.placement.to_numpy()); violation=np.max(q[:,ix[1:]]-q[:,ix[:-1]])
            elif len(E):
                safe=[i for i in range(len(j)) if i not in E]; violation=max(float(np.max(q[:,e,None]-q[:,safe])) for e in E)
            else: violation=0.
            maxviolation=max(maxviolation,float(violation))
        elif full or len(E):
            # Independent pandas rank/lexicographic check of every retained draw.
            jr=rankdata(-j); fr=rankdata(-d,axis=1,method='ordinal'); bad=jr+fr
            for r in range(len(d)):
                order=sorted(range(len(j)),key=lambda k:(-bad[r,k],d[r,k]))
                if full: ok=order==np.argsort(g.placement.to_numpy())[::-1].tolist()
                else:
                    k=2 if g.era.iloc[0]=='rank_save' and len(E)==1 else len(E); ok=set(E).issubset(order[:k])
                rankfails+=not ok
        if not final:
            nxt=p[(p.season==s)&(p.week==w+1)]; disappeared=set(g.entry_id)-set(nxt.entry_id)
            labelled=set(g.loc[g.eliminated|g.withdrawn|g.ambiguous_departure,'entry_id'])
            if disappeared!=labelled: audit.append(dict(season=int(s),week=int(w),unexplained_disappearances=sorted(disappeared-labelled),labelled_but_returning=sorted(labelled-disappeared)))
    checks.update(max_simplex_sum_error=max(sums),max_percent_inequality_violation=maxviolation,rank_constraint_failures=rankfails,panel_unique=not p.duplicated(['entry_id','season','week']).any(),complete_entries=int(p.entry_id.nunique())==len(raw),unexplained_roster_transitions=len(audit))
    # Exhaustively enumerate fan rankings in S27 final, independent of Monte Carlo.
    g=p[(p.season==27)&p.final]; n=len(g); jr=rankdata(-g.judge_total.to_numpy()); winner=np.where(g.placement.to_numpy()==1)[0][0]; possible=[]
    for perm in itertools.permutations(range(1,n+1)):
        rank=np.array(perm); combined=jr+rank; best=min(range(n),key=lambda k:(combined[k],rank[k]))
        if best==winner: possible.append(list(perm))
    checks['s27_final_rank_permutations_examined']=int(np.math.factorial(n)) if hasattr(np,'math') else len(list(itertools.permutations(range(n))))
    checks['s27_final_rank_champion_feasible_permutations']=len(possible)
    checks['s27_final_judge_totals']=dict(zip(g.celebrity_name,map(float,g.judge_total)))
    checks['all_numeric_finite']=bool(np.isfinite(p[['fan_share','posterior_mean','ci_low','ci_high']]).all().all())
    assert checks['official_rank_example'] and checks['official_percent_example']
    assert max(sums)<1e-7 and maxviolation<1e-7 and rankfails==0
    assert checks['panel_unique'] and checks['complete_entries'] and checks['all_numeric_finite']
    (ROOT/'results/validation.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf-8')
    (ROOT/'results/roster_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print(json.dumps(checks,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
