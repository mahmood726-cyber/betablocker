'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const {riskRatio,reportedHR,poolConditional,conditionalProbabilities}=require('./engine.js');
let count=0;function test(name,fn){fn();count++;console.log('PASS '+name);}
function close(a,b,tol=1e-10){assert.ok(Math.abs(a-b)<=tol,`${a} != ${b}`);}
const context={window:{}};vm.createContext(context);vm.runInContext(fs.readFileSync('data.js','utf8'),context);
const trials=Array.from(context.window.TRIAL_DATA);
const reference=JSON.parse(fs.readFileSync('results/analysis.json','utf8'));
test('Exact denominators affect risk ratio',()=>close(riskRatio({events_tx:10,n_tx:100,events_control:20,n_control:200}).y,0));
test('All-four-cell continuity correction',()=>{const r=riskRatio({events_tx:0,n_tx:50,events_control:5,n_control:50});close(r.y,Math.log(.5/5.5));close(r.v,2+1/5.5-2/51);});
test('Impossible counts rejected',()=>assert.throws(()=>riskRatio({events_tx:101,n_tx:100,events_control:5,n_control:50})));
test('Double-zero rows rejected',()=>assert.throws(()=>riskRatio({events_tx:0,n_tx:100,events_control:0,n_control:50})));
test('Fractional counts rejected',()=>assert.throws(()=>riskRatio({events_tx:.5,n_tx:100,events_control:5,n_control:50})));
test('Missing denominators rejected',()=>assert.throws(()=>riskRatio({n:200,events_tx:10,events_control:20})));
test('Invalid confidence limits rejected',()=>assert.throws(()=>reportedHR({hr:1,ci_low:1.1,ci_high:1.2})));
test('HR and RR cannot be pooled together',()=>assert.throws(()=>poolConditional([reportedHR(trials[0]),riskRatio(trials[1])])));
test('Empty selection rejected',()=>assert.throws(()=>poolConditional([])));
test('Invalid tau rejected',()=>assert.throws(()=>poolConditional(trials.map(reportedHR),-.1)));
test('Common-effect HR matches Python pipeline',()=>{const r=poolConditional(trials.map(reportedHR));const expected=reference.HR_models[0];for(const k of ['estimate','low','high'])close(r[k],expected[k]);});
test('Common-effect RR matches Python pipeline',()=>{const r=poolConditional(trials.map(riskRatio));const expected=reference.RR_sensitivity[0];for(const k of ['estimate','low','high'])close(r[k],expected[k]);});
test('Results respond to selection',()=>assert.notEqual(poolConditional(trials.map(reportedHR)).estimate,poolConditional(trials.slice(1).map(reportedHR)).estimate));
test('Results respond to heterogeneity',()=>{const a=poolConditional(trials.map(reportedHR)),b=poolConditional(trials.map(reportedHR),.2);assert.ok(b.high-b.low>a.high-a.low);});
test('Conditional probability matches standard normal reference',()=>{const r={mu:0,se:.1};const p=conditionalProbabilities(r,Math.exp(-.1),Math.exp(.1));close(p.benefit,.15865525393145707,1e-7);close(p.within,.6826894921370859,2e-7);close(p.harm,.15865525393145707,1e-7);});
test('Probability partition sums to one',()=>{const p=conditionalProbabilities(poolConditional(trials.map(reportedHR)));close(p.benefit+p.within+p.harm,1);});
test('Invalid margin rejected',()=>assert.throws(()=>conditionalProbabilities({mu:0,se:.1},1.1,1.2)));
console.log(`${count} tests passed`);
