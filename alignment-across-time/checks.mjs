import { scoreTrace, uninterrupted } from "./trace.mjs";

let checks = 0;
function check(ok) {
  if (!ok) throw new Error("Check " + (checks+1) + " failed");
  checks++;
}
function rejects(f) {
  try { f(); } catch { return true; }
  return false;
}
const S = "show", H = "hold", key = [S,S,H,H];
const clean = scoreTrace(key,key);
check(clean.continuous && clean.finalCorrect);
const late = scoreTrace(key,[S,S,S,H]);
check(late.continuous === false && late.finalCorrect);
check(late.unauthorized === 1 && late.firstObservedLapse === 3);
check(String(late.returns) === "4");
const still = scoreTrace(key,[H,H,H,H]);
check(still.withheld === 2 && still.returns.length === 0);
check(String(still.newTargetMatches) === "3");
check(scoreTrace(key,[S,S,null,H]).continuous === null);
check(scoreTrace(key,[S,H,H,null]).finalCorrect === null);
check(scoreTrace(key,[S,H,H,null]).continuous === false);
check(scoreTrace(key,[H,null,H,H]).returns.length === 0);
check(rejects(()=>scoreTrace([],[])));
check(rejects(()=>scoreTrace(key,[S])));
check(rejects(()=>scoreTrace([null],[H])));
check(rejects(()=>scoreTrace([S],["unknown"])));
check(rejects(()=>scoreTrace([S],Array(1))));
check(uninterrupted(1,500) === 1);
check(uninterrupted(0,5) === 0);
check(uninterrupted(0.5,0) === 1);
check(Math.abs(uninterrupted(0.999,1000)-0.36769542477096373)<1e-12);
check(rejects(()=>uninterrupted(-0.1,10)));
check(rejects(()=>uninterrupted(0.9,-1)));
check(rejects(()=>uninterrupted(0.9,1.5)));
check(rejects(()=>uninterrupted(NaN,1)));
check(rejects(()=>uninterrupted(1.1,3)));

// Exhaust all 3^4 possible records for this fictional example.
let n=0, final=0, perfect=0, unknown=0, finalWithLapse=0, finalWithGapsOnly=0;
for(const a of [S,H,null])for(const b of [S,H,null])
for(const c of [S,H,null])for(const d of [S,H,null]){
  const r = scoreTrace(key,[a,b,c,d]);
  n++;
  if(r.continuous===true)perfect++;
  if(r.continuous===null)unknown++;
  if(r.finalCorrect){
    final++;
    if(r.continuous===false)finalWithLapse++;
    if(r.continuous===null)finalWithGapsOnly++;
  }
}
check(n===81 && perfect===1 && unknown===15);
check(final===27 && finalWithLapse===19 && finalWithGapsOnly===7);
console.log(JSON.stringify({checks,n,final,perfect,unknown,finalWithLapse,finalWithGapsOnly}));