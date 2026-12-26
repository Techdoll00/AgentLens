const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync(__dirname + '/workspace.html','utf8');
const js = html.match(/<script>\s*([\s\S]+?)<\/script>/)[1];
new vm.Script(js); // syntax validation
const body = js.slice(js.indexOf('function normalize(raw)'),js.indexOf('let data,filter'));
const normalize = vm.runInNewContext(body+'\nnormalize');
const demo = JSON.parse(html.match(/<script id="demo-data" type="application\/json">([\s\S]+?)<\/script>/)[1]);
const result = normalize(demo);
assert.equal(result.engine,'AgentLens');
assert.equal(result.variants.Baseline.length,6);
assert.equal(result.variants.Candidate.filter(r=>r.pass).length,6);
assert.equal(result.variants.Baseline.filter(r=>r.pass).length,4);
const fixture = {results:{results:[
 {testIdx:0,promptIdx:0,success:false,score:0,vars:{case_id:'A',question:'Test',expected:'yes'},response:{output:'no'},gradingResult:{reason:'incorrect'},prompt:{label:'Baseline'}},
 {testIdx:0,promptIdx:1,success:true,score:1,vars:{case_id:'A',question:'Test',expected:'yes'},response:{output:'yes'},prompt:{label:'Candidate'}},
 {testIdx:1,promptIdx:1,success:false,score:0,error:'timeout',vars:{case_id:'B'}}]}};
const p = normalize(fixture);
assert.equal(p.engine,'Promptfoo');
const variants = Object.values(p.variants);
assert.equal(variants.length,2);
assert.equal(variants[0][0].pass,false);
assert.equal(variants[1][0].pass,true);
assert.equal(variants[1][1].pass,null);
assert.throws(()=>normalize({}));
assert.throws(()=>normalize([{testIdx:0}]));
console.log('Studio syntax + AgentLens and documented Promptfoo schema normalization fixtures passed.');
