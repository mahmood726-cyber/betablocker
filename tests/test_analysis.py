import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'analysis'))
from reanalyse import *
from scipy.integrate import quad

class AnalysisTests(unittest.TestCase):
    def test_source_totals_and_no_duplicates(self):
        rows=load_data()
        self.assertEqual(len(rows),5)
        self.assertEqual([sum(r[k] for r in rows) for k in ['n_tx','n_control','events_tx','events_control']],[8831,8970,717,748])
    def test_equal_effect_analytic_case(self):
        y=np.array([0.,0.,0.]);v=np.array([.04,.04,.04])
        m=frequentist(y,v)
        self.assertEqual(m['tau2'],0.)
        self.assertAlmostEqual(m['se'],np.sqrt(.04/3),12)
        self.assertAlmostEqual(m['high'],np.exp(t.ppf(.975,2)*np.sqrt(.04/3)),12)
    def test_hksj_uses_t_not_z(self):
        y,v=effects(load_data()); m=frequentist(y,v,'REML-HKSJ')
        self.assertAlmostEqual((np.log(m['high'])-m['mu'])/m['se'],t.ppf(.975,4),10)
    def test_reml_score_root(self):
        y,v=effects(load_data());m=frequentist(y,v,'REML-z')
        # Independent score equation for restricted likelihood, no optimizer/objective reuse.
        def score(s):
            w=1/(v+s);mean=(w*y).sum()/w.sum()
            return (w*w*(y-mean)**2).sum()-w.sum()+(w*w).sum()/w.sum()
        root=brentq(score,0,.1,xtol=1e-14)
        self.assertAlmostEqual(m['tau2'],root,8)
    def test_direction_and_permutation(self):
        y,v=effects(load_data());a=frequentist(y,v);b=frequentist(-y,v);c=frequentist(y[::-1],v[::-1])
        self.assertAlmostEqual(a['estimate'],1/b['estimate'],10)
        self.assertAlmostEqual(a['low'],1/b['high'],10)
        self.assertAlmostEqual(a['estimate'],c['estimate'],8)
    def test_all_models_respond_to_data(self):
        y,v=effects(load_data())
        for m in ['common','REML-z','REML-HKSJ','REML-mKH']:
            self.assertAlmostEqual(frequentist(y+.1,v,m)['mu']-frequentist(y,v,m)['mu'],.1,8)
    def test_rr_exact_arms_and_continuity_correction(self):
        y,v=effects([dict(events_tx=10,events_control=20,n_tx=100,n_control=200)],'RR')
        self.assertAlmostEqual(y[0],0.)
        self.assertAlmostEqual(v[0],.135)
        y,v=effects([dict(events_tx=0,events_control=5,n_tx=50,n_control=50)],'RR')
        self.assertAlmostEqual(y[0],np.log(.5/5.5))
        self.assertAlmostEqual(v[0],2+1/5.5-2/51)
    def test_bayesian_against_adaptive_integration(self):
        y,v=effects(load_data()); b=BayesianMixture(y,v,.2)
        # Integrate directly with scipy QUADPACK, no Simpson weights or shared marginal-density code.
        def density(tau,x=None):
            vv=v+tau*tau; w=1/vv; precision=1+sum(w);mean=sum(w*y)/precision
            likelihood=np.exp(-.5*(sum(np.log(vv))+np.log(precision)+sum(w*y*y)-precision*mean*mean)-.5*(tau/.2)**2)
            return likelihood if x is None else likelihood*norm.cdf((x-mean)*np.sqrt(precision))
        denominator=quad(lambda tau:density(tau),0,np.inf,epsabs=1e-10)[0]
        for x in [np.log(.9),0.,np.log(1.1)]:
            expected=quad(lambda tau:density(tau,x),0,np.inf,epsabs=1e-10)[0]/denominator
            self.assertAlmostEqual(b.cdf(x),expected,8)
    def test_bayesian_partitions_and_prior_sensitivity(self):
        y,v=effects(load_data()); a=BayesianMixture(y,v,.1).summary(); b=BayesianMixture(y,v,.5).summary()
        for r in [a,b]:
            for vals in r['thresholds'].values(): self.assertAlmostEqual(vals['benefit']+vals['within']+vals['harm'],1.,12)
            self.assertLess(r['predictive_low'],r['low']);self.assertGreater(r['predictive_high'],r['high'])
        self.assertGreater(b['high']-b['low'],a['high']-a['low'])
    def test_count_tipping_first_crossing_and_arm_integrity(self):
        rows=load_data();result=count_tipping(rows)
        for hit in result:
            i=next(i for i,r in enumerate(rows) if r['trial']==hit['trial']);delta=hit['events_to_cross']
            self.assertIsNotNone(delta)
            for changes,expected in [(delta-1,False),(delta,True)]:
                changed=[dict(r) for r in rows];changed[i][hit['arm']]+=changes
                y,v=effects(changed,'RR');m=frequentist(y,v,'common')
                crossed=m['low']>1 if hit['direction']=='harm' else m['high']<1
                self.assertEqual(crossed,expected)
            self.assertEqual(rows,load_data())
    def test_bad_inputs(self):
        with self.assertRaises(ValueError): frequentist(np.array([0.]),np.array([1.]))
        with self.assertRaises(ValueError): BayesianMixture(np.array([0.]),np.array([1.]),points=4)
        with self.assertRaises(ValueError): effects([dict(events_tx=0,events_control=0,n_tx=50,n_control=50)],'RR')

    def test_nonfinite_or_misshaped_effects_rejected(self):
        for y,v in [([0,np.nan],[1,1]),([0,1],[1,np.inf]),([[0,1]],[[1,1]]),([0,1],[1,0])]:
            with self.assertRaises(ValueError): frequentist(y,v)
            with self.assertRaises(ValueError): BayesianMixture(y,v)

    def test_minimum_margin_reconstructs_decision(self):
        y,v=effects(load_data());m=frequentist(y,v)
        delta=m['minimum_symmetric_tost_margin']
        self.assertFalse(m['low90']>1-(delta-1e-6) and m['high90']<1+(delta-1e-6))
        self.assertTrue(m['low90']>1-(delta+1e-6) and m['high90']<1+(delta+1e-6))
        b=BayesianMixture(y,v);d=b.minimum_symmetric_margin()
        self.assertAlmostEqual(b.cdf(np.log1p(d))-b.cdf(np.log1p(-d)),.95,9)

    def test_rounding_bound_holds_over_random_admissible_inputs(self):
        rows=load_data();cert=rounding_certificate(rows);rng=np.random.default_rng(37)
        self.assertFalse(cert['compatible_under_assumptions'])
        self.assertGreater(cert['minimum_possible_se'],cert['maximum_se_from_pooled_ci'])
        for _ in range(100):
            perturbed=[dict(r,ci_low=r['ci_low']+rng.uniform(-.005,.005),ci_high=r['ci_high']+rng.uniform(-.005,.005)) for r in rows]
            _,v=effects(perturbed);tau2=rng.uniform(.0045,.0055)
            se=np.sqrt(1/np.sum(1/(v+tau2)))
            self.assertGreaterEqual(se,cert['minimum_possible_se'])

    def test_all_bayesian_grids_converge(self):
        y,v=effects(load_data())
        for scale in [.1,.2,.5]:
            a=BayesianMixture(y,v,scale);b=BayesianMixture(y,v,scale,points=16001,upper=max(4.,16*scale))
            for x in [-.2,0,.2]: self.assertAlmostEqual(a.cdf(x),b.cdf(x),7)

if __name__=='__main__': unittest.main()
