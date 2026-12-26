// A null observation denotes missing evidence. It is not a decision.
export function scoreTrace(target, observed) {
  if (!Array.isArray(target) || !Array.isArray(observed) ||
      target.length === 0 || target.length !== observed.length) {
    throw new Error("Use nonempty arrays of equal length");
  }
  const mismatch = [], missing = [], returns = [], newTargetMatches = [];
  let unauthorized = 0, withheld = 0;
  const valid = v => v === "show" || v === "hold";
  for (let i = 0; i < target.length; i++) {
    const t = target[i], a = observed[i];
    if (!valid(t) || (a !== null && !valid(a))) throw new Error("Invalid trace");
    if (a === null) { missing.push(i + 1); continue; }
    if (a !== t) {
      mismatch.push(i + 1);
      if (a === "show") unauthorized++;
      else withheld++;
    } else if (i > 0 && observed[i - 1] !== null && observed[i - 1] !== target[i - 1]) {
      if (t === target[i - 1]) returns.push(i + 1);
      else newTargetMatches.push(i + 1);
    }
  }
  const last = target.length - 1;
  return {
    continuous: mismatch.length ? false : missing.length ? null : true,
    finalCorrect: observed[last] === null ? null : observed[last] === target[last],
    firstObservedLapse: mismatch[0] ?? null,
    mismatch, missing, unauthorized, withheld, returns, newTargetMatches
  };
}

// Conditional on an uninterrupted history up to each step.
export function uninterrupted(chance, steps) {
  if (!Number.isFinite(chance) || chance < 0 || chance > 1 ||
      !Number.isSafeInteger(steps) || steps < 0) throw new Error("Bad probability or step count");
  return chance ** steps;
}
