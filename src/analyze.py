"""Reproducible partial-identification and fixed-roster policy analysis.
No inferred vote is a measured vote; conditioning on outcomes is calibration.
"""
from pathlib import Path
import json, re, warnings, itertools
import numpy as np
import pandas as pd
from scipy.optimize import linprog, minimize
from scipy.stats import rankdata, norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'; FIG=ROOT/'figures'
OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
RNG=np.random.default_rng(20260201)
NS=512

def era(s, transition=28):
    return 'rank' if s<=2 else ('rank_save' if s>=transition else 'percent')

def orders(j,s,method):
    """Worst first. Ties on combined score go against fewer fan votes."""
    s=np.atleast_2d(s)
    if method=='rank':
        fr=np.argsort(np.argsort(-s,axis=1),axis=1)+1
        quality=-(rankdata(-j,method='average')[None,:]+fr)
    else: quality=j[None,:]/j.sum()+s
    return np.lexsort((s,quality),axis=1)

def constraints(j,E,final_order=None):
    n=len(j); q=j/j.sum(); A=[]; b=[]
    pairs=[]
    if final_order is not None:
        pairs=[(int(final_order[k+1]),int(final_order[k])) for k in range(n-1)]
    else: pairs=[(e,k) for e in E for k in range(n) if k not in E]
    for e,k in pairs:
        a=np.zeros(n); a[e]=1; a[k]=-1
        A.append(a); b.append(q[k]-q[e])
    return np.array(A).reshape(-1,n),np.array(b)

def lp_and_sample(j,E,final_order):
    n=len(j); A,b=constraints(j,E,final_order)
    if len(b)==0:
        return RNG.dirichlet(np.ones(n),NS),np.zeros(n),np.ones(n),1.,np.nan
    # Chebyshev center in the affine simplex (a positive margin is diagnostic).
    centerA=np.r_[A,-np.eye(n)]; centerb=np.r_[b,np.zeros(n)]
    res=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[centerA,np.ones(len(centerA))],b_ub=centerb,
                A_eq=np.array([np.r_[np.ones(n),0]]),b_eq=[1],bounds=[(0,None)]*n+[(None,None)],method='highs')
    if not res.success or res.x[-1]<-1e-8: raise RuntimeError('Percent polytope infeasible')
    lo=[]; hi=[]
    for k in range(n):
        c=np.eye(n)[k]
        opts=dict(A_ub=A,b_ub=b,A_eq=np.ones((1,n)),b_eq=[1],bounds=[(0,1)]*n,method='highs')
        lo.append(linprog(c,**opts).fun); hi.append(-linprog(-c,**opts).fun)
    # Direct rejection is fast for this dataset and produces independent uniform
    # conditional draws, avoiding hit-and-run mixing error altogether.
    accepted=[]; count=0; total=0
    while count<NS and total<5000000:
        candidate=RNG.dirichlet(np.ones(n),8192)
        good=candidate[np.all(candidate@A.T<=b[None,:]+1e-12,axis=1)]
        accepted.append(good); count+=len(good); total+=len(candidate)
    if count<NS: raise RuntimeError('Percent rejection budget exhausted')
    draws=np.vstack(accepted)[:NS]; vals=draws.reshape(2,NS//2,n)
    W=vals.var(axis=1,ddof=1).mean(axis=0); B=vals.shape[1]*vals.mean(axis=1).var(axis=0,ddof=1)
    rhat=np.sqrt(((vals.shape[1]-1)/vals.shape[1]*W+B/vals.shape[1])/np.maximum(W,1e-20))
    return draws,np.array(lo),np.array(hi),count/total,float(np.max(rhat))

def rank_sample(j,E,save,final_order=None,target=NS):
    n=len(j); accepted=[]; total=0; count=0
    if final_order is not None and n<=8:
        jr=rankdata(-j,method='average'); feasible=False
        for perm in itertools.permutations(range(1,n+1)):
            r=np.array(perm); worst=sorted(range(n),key=lambda i:(-(jr[i]+r[i]),-r[i]))
            if worst==np.asarray(final_order)[::-1].tolist(): feasible=True; break
        if not feasible: raise RuntimeError('infeasible full final order by exact fan-rank enumeration')
    while count<target and total<1500000:
        s=RNG.dirichlet(np.ones(n),8192); order=orders(j,s,'rank')
        if final_order is not None:
            mask=np.all(order==np.asarray(final_order)[::-1],axis=1)
        elif len(E):
            k=2 if save and len(E)==1 else len(E)
            mask=np.all(np.isin(order[:,:k],E).sum(axis=1)[:,None]>=len(E),axis=1)
        else: mask=np.ones(len(s),dtype=bool)
        good=s[mask]; accepted.append(good); count+=len(good); total+=len(s)
    if count<target: raise RuntimeError(f'Insufficient rank draws: {count}, E={E}')
    return np.vstack(accepted)[:target],count/total

def build_panel(raw):
    panel=[]; events=[]
    for season,g in raw.groupby('season',sort=True):
        aired=[]
        for w in range(1,12):
            scores=g[[f'week{w}_judge{k}_score' for k in range(1,5)]].apply(pd.to_numeric,errors='coerce')
            if scores.gt(0).any().any(): aired.append(w)
        for w in aired:
            cols=[f'week{w}_judge{k}_score' for k in range(1,5)]
            js=g[cols].apply(pd.to_numeric,errors='coerce').sum(axis=1,min_count=1)
            alive=g.loc[js>0].copy(); alive['judge_total']=js[js>0]
            E=alive.results.eq(f'Eliminated Week {w}')
            source=pd.Series('none',index=alive.index)
            source.loc[E]='explicit_label'
            WD=alive.results.eq('Withdrew')
            # Withdrawal is assigned only to the last positive-score week.
            if w<max(aired):
                nex=g[[f'week{w+1}_judge{k}_score' for k in range(1,5)]].sum(axis=1)
                WD=WD & (nex.reindex(alive.index).fillna(0)<=0)
                disappeared=nex.reindex(alive.index).fillna(0)<=0
                inferred=disappeared & alive.results.str.contains('Place')
                E=E|inferred; source.loc[inferred]='scored_roster_departure_place_label'
                ambiguous=disappeared & ~E & ~WD
                source.loc[ambiguous]='timing_conflict_excluded'
            else: ambiguous=pd.Series(False,index=alive.index)
            final=w==max(aired)
            fullfinal=final and alive.results.str.contains('Place').all()
            ids=[]
            for idx,row in alive.iterrows():
                ids.append(int(idx))
                rec=row[['celebrity_name','ballroom_partner','celebrity_industry','celebrity_homestate','celebrity_homecountry/region','celebrity_age_during_season','placement','results']].to_dict()
                rec.update(entry_id=int(idx),season=int(season),week=w,judge_total=float(row.judge_total),eliminated=bool(E.loc[idx]),withdrawn=bool(WD.loc[idx]),departure_source=source.loc[idx],ambiguous_departure=bool(ambiguous.loc[idx]),era=era(season),final=final,n_alive=len(alive),season_weeks=max(aired))
                panel.append(rec)
            e=np.where(E.to_numpy())[0].tolist(); wd=np.where(WD.to_numpy())[0].tolist()
            events.append(dict(season=int(season),week=w,ids=ids,j=alive.judge_total.to_numpy(float),E=e,WD=wd,era=era(season),final=final,final_order=np.argsort(alive.placement.to_numpy()) if fullfinal else None))
    p=pd.DataFrame(panel); p.to_csv(OUT/'panel.csv',index=False)
    p.loc[p.departure_source.isin(['scored_roster_departure_place_label','timing_conflict_excluded'])].to_csv(OUT/'data_anomalies.csv',index=False)
    return p,events

def infer(p,events):
    estimates=[]; diagnostics=[]; samples={}; previous={}; predictive=[]
    for m,ev in enumerate(events):
        j=ev['j']; n=len(j); E=ev['E']; method=ev['era']; ids=ev['ids']; fo=ev['final_order']; s=ev['season']; w=ev['week']
        if method=='percent':
            draws,lo,hi,accept,rhat=lp_and_sample(j,E,fo)
            point=draws.mean(axis=0)
        else:
            draws,accept=rank_sample(j,E,method=='rank_save',fo)
            lo=np.full(n,np.nan); hi=lo.copy(); rhat=np.nan
            center=draws.mean(axis=0); point=draws[np.argmin(((draws-center)**2).sum(axis=1))]
        samples[(s,w)]=draws; ev['draws']=draws; ev['point']=point
        oo=orders(j,point,'percent' if method=='percent' else 'rank')[0]
        k=2 if method=='rank_save' and len(E)==1 else len(E)
        consistent=bool(set(E).issubset(set(oo[:k]))) if E else True
        if fo is not None: consistent=bool(np.array_equal(oo,fo[::-1]))
        q=j/j.sum(); combined=q+point
        margin=float(np.min(combined[[i for i in range(n) if i not in E]])-np.max(combined[E])) if E and len(E)<n and method=='percent' else np.nan
        diagnostics.append(dict(season=s,week=w,era=method,n_alive=n,n_eliminated=len(E),n_withdrawn=len(ev['WD']),final=ev['final'],full_final_order=fo is not None,constrained=bool(E or fo is not None),feasible=True,point_consistent=consistent,rank_acceptance=accept,split_rhat_max=rhat,percent_margin=margin,multi_elim_abstraction=bool(method=='rank_save' and len(E)>1)))
        quant=np.quantile(draws,[.025,.5,.975],axis=0)
        for i,idx in enumerate(ids):
            estimates.append(dict(entry_id=idx,season=s,week=w,fan_share=point[i],posterior_mean=draws[:,i].mean(),posterior_median=quant[1,i],ci_low=quant[0,i],ci_high=quant[2,i],ci_width=quant[2,i]-quant[0,i],identified_low=lo[i],identified_high=hi[i],interval_type='exact LP support + uniform conditional reference interval' if method=='percent' else 'conditional Dirichlet reference interval; support not enumerated'))
        # No current-week elimination is used for this forecast.
        if E and not ev['final'] and s in previous:
            prev=previous[s]; pred=np.array([prev.get(idx,1/n) for idx in ids]); pred/=pred.sum()
            direct=orders(j,pred,'percent' if method=='percent' else 'rank')[0]
            chosen=list(direct[:len(E)])
            if method=='rank_save' and len(E)==1: chosen=[int(direct[:2][np.argmin(j[direct[:2]])])]
            base=np.argsort(j)[:len(E)]
            predictive.append(dict(season=s,week=w,era=method,n_eliminated=len(E),hit=float(set(chosen)==set(E)),judge_only_hit=float(set(base)==set(E)),predicted=';'.join(str(ids[i]) for i in chosen),actual=';'.join(str(ids[i]) for i in E)))
        previous[s]={idx:point[i] for i,idx in enumerate(ids)}
        if m%50==0: print(f'inversion {m}/{len(events)}',flush=True)
    est=pd.DataFrame(estimates); diag=pd.DataFrame(diagnostics); pred=pd.DataFrame(predictive)
    est.to_csv(OUT/'fan_estimates.csv',index=False); diag.to_csv(OUT/'week_diagnostics.csv',index=False); pred.to_csv(OUT/'prequential_validation.csv',index=False)
    np.savez_compressed(OUT/'posterior_draws.npz',**{f's{s}_w{w}':a for (s,w),a in samples.items()})
    p=p.merge(est,on=['entry_id','season','week'],validate='one_to_one'); p.to_csv(OUT/'panel_estimated.csv',index=False)
    return p,diag,pred

def policy_elims(ev,rule='percent',w0=.5,w1=.5,cap=np.inf,save=False):
    j=ev['j']; d=ev['draws']; n=len(j); k=len(ev['E'])
    if rule=='rank': order=orders(j,d,'rank'); quality=None
    else:
        f=np.minimum(d,cap/n); f=f/f.sum(axis=1,keepdims=True)
        w=w0+(w1-w0)*(ev['week']-1)/max(ev['T']-1,1)
        quality=w*j[None,:]/j.sum()+(1-w)*f
        order=np.lexsort((d,quality),axis=1)
    chosen=order[:,:k].copy()
    if save and k==1:
        bottom=order[:,:2]; chosen=bottom[np.arange(len(d)),np.argmin(j[bottom],axis=1)][:,None]
    return chosen,quality,order

def compare(events):
    rows=[]; cases=[]; finals=[]; transitions=[]; thresholds=[]
    names={2:'Jerry Rice',4:'Billy Ray Cyrus',11:'Bristol Palin',27:'Bobby Bones'}
    raw=pd.read_csv(ROOT/'data/raw/2026_MCM_Problem_C_Data.csv')
    for ev in events:
        s=ev['season']; w=ev['week']; ev['T']=max(x['week'] for x in events if x['season']==s)
        j=ev['j']; n=len(j); d=ev['draws']; ids=ev['ids']; k=len(ev['E']);
        if ev['final_order'] is not None:
            for rule in ['percent','rank']:
                order=orders(j,d,rule); win=order[:,-1]; truewin=int(ev['final_order'][0])
                finals.append(dict(season=s,rule=rule,actual_champion_probability=float(np.mean(win==truewin)),modal_champion=raw.loc[ids[int(np.bincount(win,minlength=n).argmax())],'celebrity_name']))
        if k and not ev['final']:
            a,_,_=policy_elims(ev,'percent'); b,_,_=policy_elims(ev,'rank')
            fanrank=(np.argsort(np.argsort(d,axis=1),axis=1))/(n-1)
            jr=(rankdata(j)-1)/(n-1)
            row=dict(season=s,week=w,era=ev['era'],n_eliminated=k,disagreement=float(np.mean(np.any(np.sort(a,axis=1)!=np.sort(b,axis=1),axis=1))))
            for name,ix in [('percent',a),('rank',b)]:
                row[name+'_fan_loss']=float(np.take_along_axis(fanrank,ix,axis=1).mean())
                row[name+'_technical_loss']=float(jr[ix].mean()); row[name+'_upset']=float(np.mean(jr[ix]>.5))
            rows.append(row)
        if s in names and names[s] in raw.loc[ids,'celebrity_name'].tolist():
            c=raw.loc[ids,'celebrity_name'].tolist().index(names[s]);
            if k and not ev['final']:
                rec=dict(season=s,week=w,celebrity=names[s],historically_eliminated=c in ev['E'])
                for rule in ['percent','rank']:
                    el,_,order=policy_elims(ev,rule); rec[rule+'_elim_probability']=float(np.mean(np.any(el==c,axis=1)))
                    el,_,_=policy_elims(ev,rule,save=True); rec[rule+'_technical_save_elim_probability']=float(np.mean(np.any(el==c,axis=1)))
                    if k==1:
                        bot=order[:,:2]; inbot=np.any(bot==c,axis=1)
                        other=np.where(bot[:,0]==c,bot[:,1],bot[:,0]); gap=(j[c]-j[other])/max(j.std(),1.)
                        rec[rule+'_logit_save_elim_probability']=float(np.mean(inbot/(1+np.exp(gap))))
                        rec[rule+'_random_save_elim_probability']=float(np.mean(inbot)*.5)
                cases.append(rec)
                # Individual-share threshold: preserve opponents' relative shares.
                opp=np.array([i for i in range(n) if i!=c]); rel=d[:,opp]/d[:,opp].sum(axis=1,keepdims=True); q=j/j.sum()
                grid=np.linspace(0,1,501); probs=[]
                # k=1 has an analytic survival threshold; k>1 excluded.
                if k==1:
                    th=np.clip(np.min((q[opp][None,:]-q[c]+rel)/(1+rel),axis=1),0,1)
                    thresholds.append(dict(season=s,week=w,celebrity=names[s],threshold_median=float(np.median(th)),threshold_low=float(np.quantile(th,.025)),threshold_high=float(np.quantile(th,.975))))
        if s in [27,28]:
            for boundary in [27,28,29]:
                typ=era(s,boundary)
                if typ==ev['era']: dd=d
                elif typ=='percent': dd,*_=lp_and_sample(j,ev['E'],ev['final_order'])
                else:
                    try: dd,_=rank_sample(j,ev['E'],True,ev['final_order'])
                    except RuntimeError as err:
                        transitions.append(dict(season=s,week=w,transition=boundary,era=typ,mean_ci_width=np.nan,status=str(err)))
                        continue
                transitions.append(dict(season=s,week=w,transition=boundary,era=typ,mean_ci_width=float(np.diff(np.quantile(dd,[.025,.975],axis=0),axis=0).mean()),status='feasible'))
    for filename,data in [('rule_comparison',rows),('controversy_cases',cases),('finals_scenarios',finals),('transition_sensitivity',transitions),('survival_thresholds',thresholds)]: pd.DataFrame(data).to_csv(OUT/(filename+'.csv'),index=False)
    frame=pd.DataFrame(rows); frame.groupby('season').mean(numeric_only=True).to_csv(OUT/'season_comparison.csv')
    return frame

def design_matrix(p):
    age=(p.celebrity_age_during_season.to_numpy()-40)/10
    industry=p.celebrity_industry.str.lower(); counts=industry.value_counts(); industry=industry.where(industry.map(counts)>=12,'other')
    cats=sorted(industry.unique()); baseline='actor/actress'; cats.remove(baseline)
    X=np.column_stack([np.ones(len(p)),age,age**2,(p.season.to_numpy()-17.5)/10,(p['celebrity_homecountry/region']=='United States').astype(float)]+[(industry==c).astype(float).to_numpy() for c in cats])
    return X,['Intercept','Age per 10 years (at age 40)','Age squared','Season per 10','US origin']+['Industry: '+c for c in cats]

def mixed_fit(X,y,groups):
    _,g=np.unique(groups,return_inverse=True); counts=np.bincount(g); G=len(counts); n,p=X.shape
    def solve(theta,ret=False):
        v,tau=np.exp(theta); factor=tau/(v+tau*counts)
        def vinv(a):
            mat=np.atleast_2d(a).T if a.ndim==1 else a
            sums=np.zeros((G,mat.shape[1])); np.add.at(sums,g,mat)
            out=(mat-factor[g,None]*sums[g])/v
            return out[:,0] if a.ndim==1 else out
        vx=vinv(X); info=X.T@vx
        beta=np.linalg.solve(info,X.T@vinv(y)); resid=y-X@beta
        logdet=(n-G)*np.log(v)+np.log(v+tau*counts).sum()
        val=.5*(logdet+np.linalg.slogdet(info)[1]+resid@vinv(resid)+(n-p)*np.log(2*np.pi))
        if ret:
            sums=np.bincount(g,weights=resid); u=factor*sums
            return beta,np.linalg.inv(info),tau/(tau+v),u,v,tau
        return val
    fit=minimize(solve,np.log([max(np.var(y),.01),max(np.var(y)*.1,.001)]),bounds=[(-12,8),(-12,8)],method='L-BFGS-B')
    if not fit.success: warnings.warn(str(fit.message))
    return (*solve(fit.x,True),bool(fit.success))

def factors(p,events):
    p=p.copy(); p['judge_z']=p.groupby(['season','week']).judge_total.transform(lambda x:(x-x.mean())/(x.std(ddof=0) or 1))
    p['fan_clr']=np.log(p.posterior_mean.clip(lower=1e-10)); p['fan_clr']-=p.groupby(['season','week']).fan_clr.transform('mean')
    # First scored week only: all entries receive equal weight; no extra survivor rows.
    first=p.sort_values('week').groupby('entry_id',as_index=False).first(); X,labels=design_matrix(first)
    coefs=[]; partners=[]; stats={}
    for outcome in ['judge_z','fan_clr']:
        beta,cov,icc,u,v,tau,ok=mixed_fit(X,first[outcome].to_numpy(),first.ballroom_partner.to_numpy())
        se=np.sqrt(np.diag(cov)); stats[outcome]=dict(icc=float(icc),residual_variance=float(v),partner_variance=float(tau),converged=ok)
        for name,b,sd in zip(labels,beta,se): coefs.append(dict(outcome=outcome,term=name,estimate=b,se=sd,lower=b-1.96*sd,upper=b+1.96*sd,pvalue=2*norm.sf(abs(b/sd))))
        for name,effect in zip(np.unique(first.ballroom_partner),u): partners.append(dict(outcome=outcome,partner=name,blup=effect,n_entries=int(first.ballroom_partner.eq(name).sum())))
    # Posterior propagation: re-fit fan regression across 32 completed data draws.
    uncertainty=[]
    idxmap={int(e):k for k,e in enumerate(first.entry_id)}; XX=np.linalg.pinv(X)
    for rep in range(32):
        yy=np.zeros(len(first))
        for ev in events:
            z=ev['draws'][(rep*13)%NS]; clr=np.log(z); clr-=clr.mean()
            for k,idx in enumerate(ev['ids']):
                row=idxmap[idx]
                if int(first.iloc[row].week)==ev['week']: yy[row]=clr[k]
        beta=XX@yy
        for term,b in zip(labels,beta): uncertainty.append(dict(draw=rep,term=term,estimate=b))
    # Discrete time hazard, descriptive only; withdrawals/finals are censored.
    h=p.loc[~p.final & ~p.withdrawn].copy(); H,hn=design_matrix(h)
    H=np.c_[H,h.week.to_numpy()/10,h.judge_z.to_numpy(),h.fan_clr.to_numpy()]; hn+=['Week per 10','Current judge z','Current inferred fan CLR']
    y=h.eliminated.astype(float).to_numpy(); penalty=np.r_[0,np.ones(H.shape[1]-1)*.1]
    def loss(b):
        z=H@b; return np.logaddexp(0,z).sum()-y@z+.5*np.sum(penalty*b*b)
    fit=minimize(loss,np.zeros(H.shape[1]),jac=lambda b:H.T@(1/(1+np.exp(-H@b))-y)+penalty*b,method='BFGS')
    prob=1/(1+np.exp(-H@fit.x)); bread=np.linalg.pinv(H.T@((prob*(1-prob))[:,None]*H)+np.diag(penalty)); meat=np.zeros_like(bread)
    for _,g in h.assign(_r=y-prob).groupby('entry_id'):
        ix=h.index.get_indexer(g.index); score=H[ix].T@g._r.to_numpy(); meat+=np.outer(score,score)
    se=np.sqrt(np.diag(bread@meat@bread))
    hazard=pd.DataFrame(dict(term=hn,estimate=fit.x,se=se,odds_ratio=np.exp(fit.x),lower=np.exp(fit.x-1.96*se),upper=np.exp(fit.x+1.96*se)))
    hazard.to_csv(OUT/'descriptive_hazard.csv',index=False)
    pd.DataFrame(coefs).to_csv(OUT/'factor_coefficients.csv',index=False); pd.DataFrame(partners).to_csv(OUT/'partner_effects.csv',index=False); pd.DataFrame(uncertainty).to_csv(OUT/'factor_posterior_sensitivity.csv',index=False)
    first.to_csv(OUT/'first_week_analysis.csv',index=False)
    vif=[]
    for k in range(1,X.shape[1]):
        zz=np.delete(X,k,axis=1); res=X[:,k]-zz@np.linalg.lstsq(zz,X[:,k],rcond=None)[0]
        vif.append(dict(term=labels[k],vif=float(np.sum((X[:,k]-X[:,k].mean())**2)/max(res@res,1e-10))))
    pd.DataFrame(vif).to_csv(OUT/'vif.csv',index=False)
    # CI width associations are descriptive and include unconstrained weeks.
    D=np.c_[np.ones(len(p)),p.n_alive,(p.era=='rank').astype(float),(p.era=='rank_save').astype(float),p.eliminated.astype(float)]
    b=np.linalg.lstsq(D,p.ci_width,rcond=None)[0]; stats['width_regression']=dict(zip(['intercept','n_alive','rank','rank_save','eliminated'],map(float,b)))
    return stats

def search_policy(events):
    train=[ev for ev in events if ev['E'] and not ev['final'] and not ev['WD'] and ev['season']<=24]
    test=[ev for ev in events if ev['E'] and not ev['final'] and not ev['WD'] and ev['season']>=25]
    # Every candidate uses exactly the same posterior draws for paired comparison.
    def evaluate(evs,a,b,cap,save):
        vals=[]
        for ev in evs:
            chosen,quality,_=policy_elims(ev,w0=a,w1=b,cap=cap,save=save); n=len(ev['j']); jr=(rankdata(ev['j'])-1)/(n-1)
            fr=np.argsort(np.argsort(ev['draws'],axis=1),axis=1)/(n-1)
            tech=jr[chosen].mean(); fan=np.take_along_axis(fr,chosen,axis=1).mean(); upset=(jr[chosen]>.5).mean()
            sortedq=np.sort(quality,axis=1); margin=np.mean((sortedq[:,1]-sortedq[:,0])*n)
            vals.append((tech,fan,upset,margin))
        return np.mean(vals,axis=0)
    rows=[]
    for a in [.3,.4,.5,.6,.7]:
        for b in [.3,.4,.5,.6,.7]:
            for cap in [2.,3.,np.inf]:
                for save in [False,True]:
                    tr=evaluate(train,a,b,cap,save); te=evaluate(test,a,b,cap,save)
                    row=dict(w0=a,w1=b,cap=cap,save=save)
                    for split,x in [('train',tr),('test',te)]:
                        row.update({split+'_'+name:float(v) for name,v in zip(['technical_loss','fan_loss','upset','scaled_margin'],x)})
                    rows.append(row)
    df=pd.DataFrame(rows); A=df[['train_technical_loss','train_fan_loss']].to_numpy(); pareto=[]
    for v in A: pareto.append(not np.any(np.all(A<=v+1e-12,axis=1)&np.any(A<v-1e-12,axis=1)))
    df['pareto']=pareto
    scale=np.maximum(np.ptp(A,axis=0),1e-6); df['selection_distance']=np.sqrt((((A-A.min(axis=0))/scale)**2).sum(axis=1))
    candidates=df.loc[df.pareto].copy(); best=candidates.sort_values(['selection_distance','save','w0','w1']).iloc[0]
    baseline_train=evaluate(train,.5,.5,np.inf,False); baseline_test=evaluate(test,.5,.5,np.inf,False)
    bestdict={k:(None if k=='cap' and not np.isfinite(v) else bool(v) if k in ['save','pareto'] else float(v)) for k,v in best.to_dict().items()}
    # Paired season bootstrap for held-out policy changes.
    selected=[]; base=[]
    for ev in test:
        selected.append([ev['season'],*evaluate([ev],best.w0,best.w1,best.cap,bool(best.save))])
        base.append([ev['season'],*evaluate([ev],.5,.5,np.inf,False)])
    changes=np.array(selected)-np.array(base); seasons=np.array(selected)[:,0]; unique=np.unique(seasons); deltas=[]
    for r in range(1000):
        sample=RNG.choice(unique,len(unique),replace=True); ix=np.concatenate([np.where(seasons==s)[0] for s in sample]); deltas.append(changes[ix,1:].mean(axis=0))
    C=np.array(deltas); interval=np.quantile(C,[.025,.975],axis=0)
    df.to_csv(OUT/'policy_grid.csv',index=False)
    return dict(recommended=bestdict,baseline_train=baseline_train.tolist(),baseline_test=baseline_test.tolist(),test_change_ci=interval.tolist(),n_train_weeks=len(train),n_test_weeks=len(test),candidate_count=len(df))

def prior_sensitivity(events,policy=None):
    rows=[]
    for ev in events:
        if not ev['E'] or ev['final']: continue
        original=ev['draws']; n=original.shape[1]
        for alpha in [.5,1.,2.]:
            if alpha==1.: d=original
            else:
                chunks=[]; count=0; total=0
                while count<NS and total<5000000:
                    candidate=RNG.dirichlet(np.full(n,alpha),8192)
                    if ev['era']=='percent':
                        A,b=constraints(ev['j'],ev['E']); mask=np.all(candidate@A.T<=b[None,:]+1e-12,axis=1)
                    else:
                        oo=orders(ev['j'],candidate,'rank'); k=2 if ev['era']=='rank_save' and len(ev['E'])==1 else len(ev['E'])
                        mask=np.isin(oo[:,:k],ev['E']).sum(axis=1)>=len(ev['E'])
                    good=candidate[mask]; chunks.append(good); count+=len(good); total+=len(candidate)
                if count<NS: raise RuntimeError('Alternative-prior rejection budget exhausted')
                d=np.vstack(chunks)[:NS]
            fan=(np.argsort(np.argsort(d,axis=1),axis=1))/(n-1)
            a=orders(ev['j'],d,'percent')[:,:len(ev['E'])]; b=orders(ev['j'],d,'rank')[:,:len(ev['E'])]
            diff=np.any(np.sort(a,axis=1)!=np.sort(b,axis=1),axis=1)
            delta=np.take_along_axis(fan,a,axis=1).mean(axis=1)-np.take_along_axis(fan,b,axis=1).mean(axis=1)
            row=dict(season=ev['season'],week=ev['week'],alpha=alpha,effective_draws=len(d),disagreement=float(diff.mean()),percent_minus_rank_fan_loss=float(delta.mean()))
            if policy is not None:
                ev['draws']=d; pol=policy['recommended']; cap=np.inf if pol['cap'] is None else pol['cap']
                selected,_,_=policy_elims(ev,w0=pol['w0'],w1=pol['w1'],cap=cap,save=pol['save'])
                baseline,_,_=policy_elims(ev); jr=(rankdata(ev['j'])-1)/(n-1)
                row['selected_minus_baseline_technical_loss']=float(jr[selected].mean()-jr[baseline].mean())
                row['selected_minus_baseline_fan_loss']=float(np.take_along_axis(fan,selected,axis=1).mean()-np.take_along_axis(fan,baseline,axis=1).mean())
                ev['draws']=original
            rows.append(row)
    frame=pd.DataFrame(rows); frame.to_csv(OUT/'prior_sensitivity.csv',index=False)
    return frame

def figures(p,diag,comp,policy):
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
    fig,ax=plt.subplots(figsize=(9,4.4)); case=p[(p.season==27)&(p.celebrity_name=='Bobby Bones')]
    ax.errorbar(case.week,case.posterior_mean,yerr=[case.posterior_mean-case.ci_low,case.ci_high-case.posterior_mean],fmt='o-',capsize=4,label='Conditional mean and 95% reference interval')
    ax.plot(case.week,1/case.n_alive,'--',label='Equal-share reference'); ax.set(xlabel='Week, season 27',ylabel='Fan vote share',title='Q1 | Many vote shares explain the same outcomes'); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(FIG/'q1_intervals.png'); plt.close(fig)
    c=comp.groupby('season').disagreement.mean(); fig,ax=plt.subplots(figsize=(9,3.6)); ax.bar(c.index,c.values,color='#177e89'); ax.set(xlabel='Season',ylabel='Posterior disagreement probability',title='Q2 | Same roster and votes, different aggregation rules',ylim=(0,1)); fig.tight_layout(); fig.savefig(FIG/'q2_disagreement.png'); plt.close(fig)
    cf=pd.read_csv(OUT/'factor_coefficients.csv'); terms=['Age per 10 years (at age 40)','US origin','Industry: athlete','Industry: singer/rapper','Industry: tv personality']; fig,axes=plt.subplots(1,2,figsize=(10,4.4),sharey=True)
    for ax,outcome,title in zip(axes,['judge_z','fan_clr'],['Judges (within-week z)','Fans (inferred CLR)']):
        f=cf.set_index('term').loc[terms]; f=f[f.outcome==outcome] if False else cf[cf.outcome==outcome].set_index('term').loc[terms]
        ax.errorbar(f.estimate,np.arange(len(terms)),xerr=1.96*f.se,fmt='o',capsize=4); ax.axvline(0,color='gray',lw=1); ax.set(yticks=np.arange(len(terms)),yticklabels=terms,title=title,xlabel='Coefficient and model-based 95% interval')
    fig.suptitle('Q3 | First scored week: associations, not causal effects'); fig.tight_layout(); fig.savefig(FIG/'q3_coefficients.png'); plt.close(fig)
    grid=pd.read_csv(OUT/'policy_grid.csv'); fig,ax=plt.subplots(figsize=(7.8,4.8)); ax.scatter(grid.train_fan_loss,grid.train_technical_loss,c=grid.save.astype(int),cmap='coolwarm',s=14,alpha=.55); front=grid[grid.pareto].sort_values('train_fan_loss'); ax.plot(front.train_fan_loss,front.train_technical_loss,'k-',lw=1,label='Training Pareto frontier'); b=policy['recommended']; ax.scatter(b['train_fan_loss'],b['train_technical_loss'],marker='*',s=200,color='#e9a23b',edgecolor='black',label='Selected compromise'); ax.set(xlabel='Fan loss: eliminated fan-rank percentile (lower is better)',ylabel='Technical loss: eliminated judge-rank percentile',title='Q4 | Trade-off measured on seasons 1-24'); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(FIG/'q4_pareto.png'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4)); groups=[p.loc[p.era==x,'ci_width'] for x in ['percent','rank','rank_save']]; ax.boxplot(groups,tick_labels=['Percent','Rank (S1-2)','Rank + bottom two']); ax.set(ylabel='95% reference interval width',title='Uncertainty depends on era, roster and outcome constraints'); fig.tight_layout(); fig.savefig(FIG/'uncertainty_by_era.png'); plt.close(fig)
    th=pd.read_csv(OUT/'survival_thresholds.csv'); fig,ax=plt.subplots(figsize=(8.5,4.2))
    for name,g in th.groupby('celebrity'): ax.plot(g.week,g.threshold_median,'o-',label=name)
    ax.set(xlabel='Week',ylabel='Median survival threshold (share)',title='Percent-rule threshold, opponents proportional to their draws'); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(FIG/'survival_thresholds.png'); plt.close(fig)

def main():
    global RNG
    raw=pd.read_csv(ROOT/'data/raw/2026_MCM_Problem_C_Data.csv'); p,events=build_panel(raw); p,diag,pred=infer(p,events)
    RNG=np.random.default_rng(20260202); comp=compare(events)
    factor=factors(p,events)
    RNG=np.random.default_rng(20260203); policy=search_policy(events); prior=prior_sensitivity(events,policy)
    constrained=diag[diag.constrained]; val=pred[['hit','judge_only_hit']].mean().to_dict()
    summary=dict(seed=20260201,draws_per_week=NS,entries=len(raw),seasons=int(raw.season.nunique()),weeks=len(events),contestant_weeks=len(p),elimination_weeks=int(diag.n_eliminated.gt(0).sum()),constrained_weeks=len(constrained),no_outcome_weeks=int((~diag.constrained).sum()),withdrawal_entries=int(raw.results.eq('Withdrew').sum()),feasibility_rate=float(constrained.feasible.mean()),calibration_rate=float(constrained.point_consistent.mean()),prequential_n=len(pred),prequential=val,comparison=comp[['disagreement','percent_fan_loss','rank_fan_loss','percent_technical_loss','rank_technical_loss','percent_upset','rank_upset']].mean().to_dict(),uncertainty=p.groupby('era').ci_width.agg(['mean','median']).to_dict(),sampling=dict(max_split_rhat=float(diag.split_rhat_max.max()),weeks_rhat_over_1_1=int(diag.split_rhat_max.gt(1.1).sum()),min_rank_acceptance=float(diag.loc[diag.era!='percent','rank_acceptance'].min()),low_importance_ess=int(prior.effective_draws.lt(100).sum())),factors=factor,policy=policy)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
    figures(p,diag,comp,policy)
    print(json.dumps(summary,indent=2,ensure_ascii=False),flush=True)
if __name__=='__main__': main()
