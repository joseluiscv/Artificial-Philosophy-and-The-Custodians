import {scoreReview, expectedCoverage, checkHistory} from "./review.mjs";

let passed = 0;
function ok(test, message) {
  if (!test) throw new Error(message);
  passed++;
}
function rejected(fn, part) {
  try { fn(); } catch (err) { ok(err.message.includes(part), err.message); return; }
  throw new Error("Expected a rejection for " + part);
}
const sample = {key:["a","b","c","d"],firstA:["a","b"],firstB:["b","c"],final:["b","c","d","z"]};
const r = scoreReview(sample);
ok(r.firstVerified === 3 && r.finalVerified === 3, "Pooled baseline");
ok(r.net === 0 && String(r.added) === "d" && String(r.lost) === "a", "Offsetting changes");
ok(String(r.finalFalseAlarms) === "z" && r.opportunities === 1, "Adjudication");
ok(scoreReview({...sample,final:[]}).net === -3, "Empty completed answer");
ok(scoreReview({...sample,firstB:sample.key}).opportunities === 0, "Ceiling");
rejected(() => scoreReview({...sample,final:null}), "canonical");
rejected(() => scoreReview({...sample,final:["a","a"]}), "repeated");
ok(expectedCoverage(20,0.4,1) === 8, "Single pass");
ok(Math.abs(expectedCoverage(20,0.4,2)-12.8) < 1e-10, "Two passes");
ok(Math.abs(expectedCoverage(20,0.4,4)-17.408) < 1e-10, "Four passes");
ok(expectedCoverage(20,0,3) === 0 && expectedCoverage(20,1,2) === 20, "Probabilities at bounds");
rejected(() => expectedCoverage(20,1.2,2), "between");
rejected(() => expectedCoverage(20,0.4,1.5), "independent");
const a = {event:"e1",objection:"o1",action:"raise",actor:"reviewer-A",
  version:"d1",evidence:"figure-2",reason:"Axis appears inverted"};
const b = {...a,event:"e2",action:"override",actor:"editor-B",version:"d2",reason:"Release held to schedule"};
const c = {...a,event:"e3",action:"withdraw",version:"d3",reason:"Axis corrected in the source"};
const d = {...a,event:"e4",action:"reopen",version:"d4",reason:"Old axis returned"};
ok(checkHistory([a],[a,b])[0].status === "open", "Override leaves objection open");
ok(checkHistory([a],[a,{...b,action:"revise"}])[0].status === "open", "Revision leaves objection open");
ok(checkHistory([a],[a,{...b,action:"contest"}])[0].status === "contested", "Contest");
ok(checkHistory([a,b],[a,b,c])[0].status === "withdrawn", "Withdraw");
ok(checkHistory([a],[a,b,c,d])[0].status === "open", "Reopen");
rejected(() => checkHistory([a],[a,b,{...c,actor:b.actor}]), "original reviewer");
rejected(() => checkHistory([a],[{...a,reason:"rewritten"}]), "altered");
rejected(() => checkHistory([a,b],[a]), "shorter");
rejected(() => checkHistory([a],[a,a]), "Repeated event ID");
rejected(() => checkHistory([a],[a,{...c,reason:""}]), "Incomplete");
rejected(() => checkHistory([a],[a,d]), "Invalid status");
rejected(() => checkHistory([],[a]), "nonempty");
console.log(passed + " checks passed");
