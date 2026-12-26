// Open Challenge Program · review methods 1.1
// All inputs are locally supplied. No file, network or database access.
function requireThat(ok, message) {
  if (!ok) throw new Error(message);
}
const label = v => typeof v === "string" && v.trim() === v && v.length > 0;
function labels(xs) {
  requireThat(Array.isArray(xs) && xs.every(label), "Use an array of canonical item IDs");
  requireThat(new Set(xs).size === xs.length, "Resolve repeated IDs within one list first");
  return new Set(xs);
}
const minus = (a, b) => [...a].filter(x => !b.has(x)).sort();
const overlap = (a, b) => new Set([...a].filter(x => b.has(x)));

// The independent scorer maps equivalent descriptions to the same ID.
// Non-key IDs are false alarms only after adjudication against a complete key.
export function scoreReview({key, firstA, firstB, final}) {
  const truth = labels(key);
  requireThat(truth.size > 0, "The adjudicated answer key must be nonempty");
  const pooled = new Set([...labels(firstA), ...labels(firstB)]);
  const submitted = labels(final);
  const baseline = overlap(pooled, truth);
  const after = overlap(submitted, truth);
  const added = minus(after, baseline);
  const lost = minus(baseline, after);
  return {
    firstVerified: baseline.size, finalVerified: after.size,
    opportunities: truth.size - baseline.size,
    added, lost, net: added.length - lost.length,
    firstFalseAlarms: minus(pooled, truth), finalFalseAlarms: minus(submitted, truth)
  };
}

// Toy calculation only. Each real error has the same probability p of being
// detected on every read, independently across reads of that error.
export function expectedCoverage(n, p, passes) {
  requireThat(Number.isSafeInteger(n) && n > 0, "Positive integer error count required");
  requireThat(Number.isSafeInteger(passes) && passes > 0, "Use at least one independent read");
  requireThat(Number.isFinite(p) && p >= 0 && p <= 1, "p must be between zero and one");
  return n * (1 - (1 - p) ** passes);
}

// Compare an independently retained earlier copy with the current event log.
// No inference about the authenticity of a named actor is possible from strings.
const fields = ["event","objection","action","actor","version","evidence","reason"];
const types = ["raise","revise","override","contest","withdraw","reopen"];
function validateEvent(e) {
  requireThat(e && Object.keys(e).length === fields.length &&
    fields.every(k => Object.hasOwn(e, k) && label(e[k])) &&
    types.includes(e.action), "Incomplete or unknown event");
}
export function checkHistory(earlier, current) {
  requireThat(Array.isArray(earlier) && Array.isArray(current) && earlier.length > 0,
    "Provide a nonempty independently retained copy and a current log");
  requireThat(current.length >= earlier.length, "The current log is shorter");
  earlier.forEach((e, i) => {
    validateEvent(e);
    requireThat(current[i] && fields.every(k => current[i][k] === e[k]),
      "Earlier entry missing, altered or reordered");
  });
  const seen = new Set();
  const cases = new Map();
  for (const e of current) {
    validateEvent(e);
    requireThat(!seen.has(e.event), "Repeated event ID");
    seen.add(e.event);
    let c = cases.get(e.objection);
    if (e.action === "raise") {
      requireThat(!c, "Repeated opening");
      cases.set(e.objection, {objection:e.objection, raisedBy:e.actor,
        status:"open", editorialAction:null, lastEvent:e.event});
      continue;
    }
    requireThat(c, "Action has no initial objection");
    if (e.action === "withdraw" || e.action === "reopen") {
      requireThat(c.raisedBy === e.actor, "Only the original reviewer can withdraw or reopen");
      requireThat((e.action === "reopen") === (c.status === "withdrawn"), "Invalid status change");
      c.status = e.action === "withdraw" ? "withdrawn" : "open";
    } else if (e.action === "contest") {
      requireThat(c.status !== "withdrawn", "Reopen or raise a new objection first");
      c.status = "contested";
    } else {
      c.editorialAction = e.action; // Editing does not settle the reviewer's position.
    }
    c.lastEvent = e.event;
  }
  return [...cases.values()];
}
