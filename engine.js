'use strict';
// Shared browser / Node core. No simulated clinical results.
function validateCounts(t) {
  for (const key of ['n_tx', 'n_control', 'events_tx', 'events_control'])
    if (!Number.isInteger(t[key]) || t[key] < 0) throw new Error('Invalid integer: ' + key);
  if (t.n_tx < 1 || t.n_control < 1 || t.events_tx > t.n_tx || t.events_control > t.n_control)
    throw new Error('Events must be within explicit arm denominators');
}
function riskRatio(t) {
  validateCounts(t);
  if (!t.events_tx && !t.events_control) throw new Error('Double-zero trial: no relative-risk information');
  let a=t.events_tx, c=t.events_control, n1=t.n_tx, n0=t.n_control;
  // If either events cell is zero, add 0.5 to all FOUR 2x2 cells.
  if (!a || !c) { a+=.5; c+=.5; n1+=1; n0+=1; }
  const v=1/a-1/n1+1/c-1/n0;
  if (!(v>0)) throw new Error('Degenerate sampling variance');
  return {trial:t.trial, measure:'RR', y:Math.log((a/n1)/(c/n0)), v};
}
function reportedHR(t) {
  const {hr,ci_low:low,ci_high:high}=t;
  if (![hr,low,high].every(x=>Number.isFinite(x)&&x>0) || !(low<hr&&hr<high)) throw new Error('Invalid HR or CI');
  return {trial:t.trial,measure:'HR',y:Math.log(hr),v:((Math.log(high)-Math.log(low))/(2*1.959963984540054))**2};
}
function poolConditional(rows,tau=0) {
  if (!rows.length || !Number.isFinite(tau) || tau<0) throw new Error('Need data and nonnegative tau');
  if (new Set(rows.map(t=>t.measure)).size!==1) throw new Error('Cannot mix HR and RR');
  if (rows.some(t=>!Number.isFinite(t.y)||!Number.isFinite(t.v)||t.v<=0)) throw new Error('Invalid effect or variance');
  const w=rows.map(t=>1/(t.v+tau*tau)), sumW=w.reduce((a,b)=>a+b,0);
  const mu=rows.reduce((s,t,i)=>s+w[i]*t.y,0)/sumW, se=Math.sqrt(1/sumW), z=1.959963984540054;
  return {measure:rows[0].measure,mu,se,estimate:Math.exp(mu),low:Math.exp(mu-z*se),high:Math.exp(mu+z*se),tau};
}
function erf(x) {
  const sign=x<0?-1:1; x=Math.abs(x); const t=1/(1+.3275911*x);
  return sign*(1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-x*x));
}
// Normal posterior: flat prior on mean log effect, CONDITIONAL ON fixed tau.
function conditionalProbabilities(r,lower=.9,upper=1.1) {
  if (!(lower>0&&lower<1&&upper>1)) throw new Error('Bounds must straddle 1');
  const cdf=x=>.5*(1+erf((Math.log(x)-r.mu)/(r.se*Math.sqrt(2))));
  return {benefit:cdf(lower),within:cdf(upper)-cdf(lower),harm:1-cdf(upper)};
}
if (typeof module!=='undefined') module.exports={validateCounts,riskRatio,reportedHR,poolConditional,conditionalProbabilities,erf};
