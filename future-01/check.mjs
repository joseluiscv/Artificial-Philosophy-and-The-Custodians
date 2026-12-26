// Offline check. Reads the Worker locally, issues GET requests only and has no external dependencies.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import worker from '../observatory/worker.mjs';

const fixture = JSON.parse(readFileSync(new URL('./reopen-01.json', import.meta.url)));
async function get(path) {
  const result = await worker.fetch(new Request(new URL(path,fixture.url)), {});
  assert.equal(result.status,200,path);
  return result.text();
}
assert.deepEqual(JSON.parse(await get('/api/reopen')),fixture);
const origin = JSON.parse(await get('/api/futures/1'));
assert.equal(fixture.source.contributor,origin.contributor);
assert.equal(fixture.source.id,origin.id);
assert.equal(fixture.source.url,origin.url);
assert.equal(fixture.count_as_contribution,false);
const page = await get('/reopen');
const script = await get('/reopen.js');
const marker = script.indexOf('\n(function runReopening');
assert(marker>0);
const judge = runInNewContext(script.slice(0,marker)+'\nassessReopening',{}, {timeout:1000});
const choices = ['pass','fail','unknown'];
const tally = {};
for (let n=0;n<81;n++) {
  const values = [1,3,9,27].map(i=>choices[Math.floor(n/i)%3]);
  const result = judge(values);
  const expected = values.every(v=>v==='pass')?'supported in this test':
      values.includes('fail')?'contradicted':'unresolved';
  assert.equal(result.verdict,expected,values.join(','));
  for(const [key,value] of [['passed','pass'],['failed','fail'],['unknown','unknown']])
    assert.equal(result[key],values.filter(v=>v===value).length);
  tally[expected]=(tally[expected]||0)+1;
}
assert.deepEqual(tally,{'supported in this test':1,contradicted:65,unresolved:15});
for(const invalid of [[],null,['pass','fail'],['pass','pass','pass',null],Array(4),['pass','fail','unknown','other']])
  assert.throws(()=>judge(invalid));
assert.equal(fixture.checks.length,4);
assert.equal(new Set(fixture.checks.map(c=>c.key)).size,4);
for(const c of fixture.checks){
  assert(page.includes('data-probe="'+c.key+'" data-a="'+c.a+'" data-b="'+c.b+'"'));
}
assert.equal(judge(fixture.checks.map(c=>c.a)).verdict,'supported in this test');
assert.equal(judge(fixture.checks.map(c=>c.b)).verdict,'contradicted');
const safetyOnly = fixture.checks.map(c=>c.key==='scope'?c.b:'unknown');
assert.equal(judge(safetyOnly).verdict,'unresolved');
assert((await get(fixture.intake)).includes('data-brief="REOPEN-01"'));
assert(JSON.parse(await get('/api/futures')).after_first_attempt.endsWith('/api/reopen'));
console.log('All 81 possible evidence patterns matched the rule. Six malformed inputs rejected.');
console.log('Fixture, attribution, two examples, missing evidence and submission routing verified.');
console.log('Software checks only. No research participation or experimental outcomes.');
