"""Aggregate reanalysis of ONE harmonised IPD publication, not a new IPD study.
All clinical thresholds and analyses are post hoc. Paths are repository-relative.
"""
from pathlib import Path
import csv, hashlib, json, platform
import numpy as np
import scipy
from scipy.optimize import minimize_scalar, brentq
from scipy.special import logsumexp
from scipy.stats import norm, t
ROOT=Path(__file__).resolve().parents[1]
Z=norm.ppf(.975)

def validate_effects(y,v,min_studies=1):
    y,v=np.asarray(y,float),np.asarray(v,float)
    if y.ndim!=1 or v.ndim!=1 or len(y)!=len(v) or len(y)<min_studies:
        raise ValueError('Need matching one-dimensional effect and variance arrays')
    if not np.all(np.isfinite(y)) or not np.all(np.isfinite(v)) or np.any(v<=0):
        raise ValueError('Effects and positive variances must be finite')
    return y,v

def load_data():
    with (ROOT/'data/trials.csv').open() as f: rows=list(csv.DictReader(f))
    for r in rows:
        for k in ['n_tx','n_control','events_tx','events_control']: r[k]=int(r[k])
        for k in ['hr','ci_low','ci_high']: r[k]=float(r[k])
        if not (r['n_tx']>0 and r['n_control']>0 and 0<=r['events_tx']<=r['n_tx'] and 0<=r['events_control']<=r['n_control']): raise ValueError('Invalid counts')
        if not (0<r['ci_low']<r['hr']<r['ci_high']): raise ValueError('Invalid HR/CI')
    if len({r['trial'] for r in rows})!=len(rows): raise ValueError('Duplicate trial')
    if len({(r['endpoint'],r['population']) for r in rows})!=1: raise ValueError('Mixed estimands')
    return rows

def effects(rows,measure='HR'):
    if measure=='HR':
        y=np.log([r['hr'] for r in rows]); v=((np.log([r['ci_high'] for r in rows])-np.log([r['ci_low'] for r in rows]))/(2*Z))**2
    elif measure=='RR':
        a,c=np.array([r['events_tx'] for r in rows],float),np.array([r['events_control'] for r in rows],float)
        n1,n0=np.array([r['n_tx'] for r in rows],float),np.array([r['n_control'] for r in rows],float)
        if np.any((a==0)&(c==0)): raise ValueError('Double-zero trial')
        cc=(a==0)|(c==0); a+=.5*cc; c+=.5*cc; n1+=cc; n0+=cc
        y=np.log((a/n1)/(c/n0)); v=1/a-1/n1+1/c-1/n0
    else: raise ValueError('Unknown measure')
    if not np.all(np.isfinite(y)) or not np.all(v>0): raise ValueError('Invalid effects')
    return y,v

def reml_objective(tau2,y,v):
    w=1/(v+tau2); mu=np.sum(w*y)/w.sum()
    return .5*(np.log(v+tau2).sum()+np.log(w.sum())+np.sum(w*(y-mu)**2))

def frequentist(y,v,method='REML-mKH'):
    y,v=validate_effects(y,v,2)
    if method=='common': tau2=0.
    elif method in ['REML-z','REML-HKSJ','REML-mKH']:
        upper=max(1.,4*float(np.var(y)))
        opt=minimize_scalar(reml_objective,bounds=(0,upper),args=(y,v),method='bounded',options={'xatol':1e-13})
        if not opt.success or opt.x>.99*upper: raise RuntimeError('REML optimum unresolved')
        tau2=0. if reml_objective(0,y,v)<=opt.fun else float(opt.x)
    else: raise ValueError('Unknown model')
    w=1/(v+tau2); mu=np.sum(w*y)/w.sum(); df=len(y)-1; q=np.sum(w*(y-mu)**2)/df
    factor=max(1.,q) if method=='REML-mKH' else q if method=='REML-HKSJ' else 1.
    use_t=method in ['REML-HKSJ','REML-mKH']
    se=np.sqrt(factor/w.sum()); critical=t.ppf(.975,df) if use_t else Z
    critical90=t.ppf(.95,df) if use_t else norm.ppf(.95)
    p=2*(t.sf(abs(mu/se),df) if use_t else norm.sf(abs(mu/se)))
    wf=1/v; mf=np.sum(wf*y)/wf.sum(); Q=np.sum(wf*(y-mf)**2)
    out={'model':method,'k':len(y),'mu':float(mu),'se':float(se),'estimate':float(np.exp(mu)),
         'low':float(np.exp(mu-critical*se)),'high':float(np.exp(mu+critical*se)),'p':float(p),
         'tau2':tau2,'q':float(q),'Q':float(Q),'I2':float(max(0,(Q-df)/Q)) if Q else 0.,
         'low90':float(np.exp(mu-critical90*se)),'high90':float(np.exp(mu+critical90*se))}
    out['equivalence']={str(d):bool(out['low90']>1-d and out['high90']<1+d) for d in [.05,.10,.20]}
    out['minimum_symmetric_tost_margin']=float(max(1-out['low90'],out['high90']-1))
    return out

class BayesianMixture:
    """NNHM: mu~N(0,mu_sd^2), tau~half-normal(scale). Analytic mu, Simpson tau.
    Prediction concerns a new study's TRUE effect, not its noisy observed estimate.
    """
    def __init__(self,y,v,scale=.2,mu_sd=1.,points=4001,upper=None):
        y,v=validate_effects(y,v)
        if not (np.isfinite(scale) and np.isfinite(mu_sd) and scale>0 and mu_sd>0 and isinstance(points,int) and points>=3 and points%2==1): raise ValueError('Invalid prior/grid')
        if upper is not None and (not np.isfinite(upper) or upper<=0): raise ValueError('Invalid integration bound')
        self.scale,self.mu_sd=scale,mu_sd; self.tau=np.linspace(0,upper or max(2.,8*scale),points)
        w=1/(v[:,None]+self.tau**2); precision=w.sum(axis=0)+1/mu_sd**2
        self.m=np.sum(w*y[:,None],axis=0)/precision; self.sd=np.sqrt(1/precision)
        logp=-.5*(np.log(v[:,None]+self.tau**2).sum(axis=0)+np.log(precision)+np.sum(w*y[:,None]**2,axis=0)-precision*self.m**2)-.5*(self.tau/scale)**2
        quad=np.ones(points); quad[1:-1:2]=4; quad[2:-1:2]=2
        self.mass=np.exp(logp+np.log(quad)-logsumexp(logp+np.log(quad)))
    def cdf(self,x,predictive=False):
        sd=np.sqrt(self.sd**2+self.tau**2) if predictive else self.sd
        return float(self.mass@norm.cdf((x-self.m)/sd))
    def quantile(self,p,predictive=False):
        if not 0<p<1: raise ValueError('Quantile probability must be between zero and one')
        return float(brentq(lambda x:self.cdf(x,predictive)-p,-20,20,xtol=1e-12))
    def minimum_symmetric_margin(self,probability=.95,predictive=False):
        if not 0<probability<1: raise ValueError('Invalid target probability')
        def f(delta): return self.cdf(np.log1p(delta),predictive)-self.cdf(np.log1p(-delta),predictive)-probability
        if f(.999999)<0: return None
        return float(brentq(f,1e-9,.999999,xtol=1e-12))
    def summary(self):
        out={'tau_prior_scale':self.scale,'mu_prior_sd':self.mu_sd,'median':float(np.exp(self.quantile(.5))),
             'low':float(np.exp(self.quantile(.025))),'high':float(np.exp(self.quantile(.975))),
             'predictive_low':float(np.exp(self.quantile(.025,True))),'predictive_high':float(np.exp(self.quantile(.975,True))),
             'p_any_benefit':self.cdf(0),'tau_mean':float(self.mass@self.tau),
             'minimum_95pct_symmetric_margin':self.minimum_symmetric_margin(),
             'minimum_95pct_predictive_symmetric_margin':self.minimum_symmetric_margin(predictive=True),'thresholds':{}}
        for d in [.05,.10,.20]:
            lo,hi=np.log([1-d,1+d]); out['thresholds'][str(d)]={'benefit':self.cdf(lo),'within':self.cdf(hi)-self.cdf(lo),'harm':1-self.cdf(hi),'predictive_within':self.cdf(hi,True)-self.cdf(lo,True)}
        return out

def count_tipping(rows,limit=1000):
    """One-trial, one-arm non-event->event reclassification; n fixed, refit RR.
    Descriptive common-effect Wald 95% tipping analysis, NOT survival fragility.
    """
    results=[]
    for j,r in enumerate(rows):
        for arm,direction in [('events_tx','harm'),('events_control','benefit')]:
            cap=min(limit,r['n_tx' if arm=='events_tx' else 'n_control']-r[arm]); hit=None
            for delta in range(cap+1):
                changed=[dict(r) for r in rows]; changed[j][arm]+=delta
                y,v=effects(changed,'RR'); w=1/v; mu=np.sum(w*y)/w.sum(); se=np.sqrt(1/w.sum())
                crossed=(mu-Z*se>0) if direction=='harm' else (mu+Z*se<0)
                if crossed: hit=delta; break
            results.append({'trial':r['trial'],'arm':arm,'direction':direction,'events_to_cross':hit,'search_limit':cap})
    return results

def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows)

def rounding_certificate(rows,pooled_low=.88,pooled_high=1.07,reported_tau2=.005):
    """Analytic bound, conditional on a conventional IV normal CI and common tau².

    All printed trial CI endpoints may vary anywhere within nearest-.01 rounding
    intervals. If tau² rounds to .005 at three decimals, it is at least .0045.
    This is a model-compatibility statement, not proof of a source-paper error.
    """
    lo=np.array([r['ci_low'] for r in rows]);hi=np.array([r['ci_high'] for r in rows])
    vmin=((np.log(hi-.005)-np.log(lo+.005))/(2*Z))**2
    tau2_floor=reported_tau2-.0005
    minimum_se=float(np.sqrt(1/np.sum(1/(vmin+tau2_floor))))
    pooled_max_se=float((np.log(pooled_high+.005)-np.log(pooled_low-.005))/(2*Z))
    maximum_compatible_tau2=float(brentq(lambda s:np.sqrt(1/np.sum(1/(vmin+s)))-pooled_max_se,0,1))
    return {'assumptions':'Same tau2 applies to the displayed five effects; conventional inverse-variance normal 95% CI; nearest rounding at displayed precisions',
            'tau2_floor':tau2_floor,'minimum_possible_se':minimum_se,'maximum_se_from_pooled_ci':pooled_max_se,
            'compatible_under_assumptions':bool(minimum_se<=pooled_max_se),
            'maximum_tau2_compatible_with_pooled_ci':maximum_compatible_tau2,
            'interpretation':'Displayed uncertainty and tau2 cannot share this conventional model under these assumptions; estimator identity and exact source inputs remain unconfirmed'}

def run():
    rows=load_data(); y,v=effects(rows); out=ROOT/'results'; out.mkdir(exist_ok=True)
    models=[frequentist(y,v,m) for m in ['common','REML-z','REML-HKSJ','REML-mKH']]
    yr,vr=effects(rows,'RR'); rr=[frequentist(yr,vr,m) for m in ['common','REML-mKH']]
    bayes=[BayesianMixture(y,v,s).summary() for s in [.1,.2,.5]]
    errors=[]
    for s in [.1,.2,.5]:
        b=BayesianMixture(y,v,s);dense=BayesianMixture(y,v,s,points=16001,upper=max(4.,16*s))
        errors.append(max(abs(b.cdf(x,p)-dense.cdf(x,p)) for x in np.linspace(-.5,.5,41) for p in [False,True]))
    error=max(errors)
    if error>1e-6: raise RuntimeError('Quadrature failed convergence')
    loo=[dict(excluded=r['trial'],**frequentist(np.delete(y,i),np.delete(v,i))) for i,r in enumerate(rows)]
    rng=np.random.default_rng(20261206); rounding=[]
    for _ in range(1000):
        perturbed=[dict(r,hr=r['hr']+rng.uniform(-.005,.005),ci_low=r['ci_low']+rng.uniform(-.005,.005),ci_high=r['ci_high']+rng.uniform(-.005,.005)) for r in rows]
        yy,vv=effects(perturbed); rounding.append(frequentist(yy,vv,'REML-z'))
    result={'status':'AUTHOR_AND_INDEPENDENT_REVIEW_REQUIRED','population':'LVEF >=50%; early post-MI initiation',
            'counts':{k:sum(r[k] for r in rows) for k in ['n_tx','n_control','events_tx','events_control']},
            'HR_models':models,'RR_sensitivity':rr,'Bayesian_HR':bayes,'leave_one_out_mKH':loo,
            'quadrature_max_cdf_difference':error,
            'quadrature_cdf_differences_by_tau_scale':dict(zip(['0.1','0.2','0.5'],errors)),
            'effect_prior_sensitivity':[BayesianMixture(y,v,.2,mu_sd=s).summary() for s in [.2,.5,1.,2.]],
            'rounding_certificate':rounding_certificate(rows),
            'rounding_1000_seed_20261206':{k:[min(r[k] for r in rounding),max(r[k] for r in rounding)] for k in ['estimate','low','high','tau2']},
            'rounding_note':'Random bounded sensitivity, not exhaustive over rounding intervals',
            'software':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},
            'input_sha256':hashlib.sha256((ROOT/'data/trials.csv').read_bytes()).hexdigest()}
    (out/'analysis.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    write_csv(out/'HR_models.csv',[{k:r[k] for k in ['model','estimate','low','high','p','tau2','q','low90','high90']} for r in models])
    write_csv(out/'count_perturbations.csv',count_tipping(rows))
    validation_models=bayes+[m for m in result['effect_prior_sensitivity'] if m['mu_prior_sd']!=1.]
    write_csv(out/'Bayesian_validation.csv',[dict({k:r[k] for k in ['tau_prior_scale','mu_prior_sd','median','low','high','predictive_low','predictive_high','p_any_benefit','minimum_95pct_symmetric_margin']},p_within_10pct=r['thresholds']['0.1']['within']) for r in validation_models])
    (ROOT/'data.js').write_text('// Generated by analysis/reanalyse.py from data/trials.csv. Do not edit.\nwindow.TRIAL_DATA = '+json.dumps(rows,indent=2)+';\n')
    make_figures(rows,models,bayes,out)
    print(json.dumps({'models':models,'bayesian':bayes,'quadrature_error':error},indent=2))

def make_figures(rows,models,bayes,out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,5.3))
    records=[(r['trial'],r['hr'],r['ci_low'],r['ci_high']) for r in rows]+[(r['model'],r['estimate'],r['low'],r['high']) for r in models]
    for i,(name,e,l,h) in enumerate(records): ax.errorbar(e,len(records)-i,xerr=[[e-l],[h-e]],fmt='o',color='#194c65' if i<5 else '#b85a24',capsize=3)
    ax.set_yticks(range(1,len(records)+1),[r[0] for r in records][::-1]);ax.axvline(1,color='gray',lw=1)
    ax.set_xscale('log');ax.set_xlim(.5,1.7);ax.set_xticks([.5,.75,1.,1.25,1.5],['0.50','0.75','1.00','1.25','1.50']);ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator());ax.set_xlabel('Hazard ratio (95% confidence interval)')
    ax.set_title('Five harmonised trials: published HRs and aggregate reanalysis')
    fig.tight_layout();fig.savefig(out/'forest.png',dpi=220);fig.savefig(out/'forest.pdf');plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(11,4),sharey=True)
    for ax,d in zip(axes,[.05,.10,.20]):
        labels=[f"HN({r['tau_prior_scale']})" for r in bayes];bottom=np.zeros(3)
        for key,color,label in [('benefit','#26799a','Below lower bound'),('within','#abc5b7','Within bounds'),('harm','#d58a64','Above upper bound')]:
            vals=[r['thresholds'][str(d)][key] for r in bayes];ax.bar(labels,vals,bottom=bottom,color=color,label=label);bottom+=vals
        ax.set_title(f'HR {1-d:.2f} to {1+d:.2f}');ax.set_ylim(0,1);ax.tick_params(axis='x',rotation=30)
    axes[0].set_ylabel('Posterior probability (mean effect)');axes[2].legend(loc='upper left',bbox_to_anchor=(1,1))
    fig.suptitle('Exploratory thresholds; not validated clinical equivalence margins')
    fig.tight_layout();fig.savefig(out/'thresholds.png',dpi=220);fig.savefig(out/'thresholds.pdf');plt.close(fig)

if __name__=='__main__': run()
