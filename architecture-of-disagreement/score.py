"""AOD-01 design preflight: synthetic accounting only; never accepts study submissions."""
VALID = {"valid", "false", "unresolved"}
STATES = {"complete", "missing", "incomplete", "refused", "withdrawn"}
def claim_set(items):
    if not isinstance(items, (list, tuple, set, frozenset)):
        raise ValueError("claims must be a collection")
    if any(not isinstance(i, str) or not i.strip() or i != i.strip() for i in items):
        raise ValueError("stable nonempty claim IDs required")
    return set(items)

def account(first_a, first_b, final, judgment, *, state="complete"):
    """Count distinct adjudicated IDs; missing adjudications remain unresolved.

    A non-complete artifact receives null outcomes. The caller must retain the
    assignment and state separately under the eventual approved protocol.
    """
    if state not in STATES:
        raise ValueError("unknown artifact state")
    if not isinstance(judgment, dict) or any(
        not isinstance(k, str) or not k.strip() or k != k.strip() or v not in VALID
        for k, v in judgment.items()
    ):
        raise ValueError("invalid adjudication")
    metrics = ("new_valid", "lost_valid", "final_false", "final_unresolved",
               "baseline_valid", "final_valid")
    if state != "complete":
        # No contents or counts retained here for an absent, refused or withdrawn artifact.
        return {"state": state, **dict.fromkeys(metrics)}
    baseline = claim_set(first_a) | claim_set(first_b)
    final_set = claim_set(final)
    valid_baseline = {i for i in baseline if judgment.get(i) == "valid"}
    valid_final = {i for i in final_set if judgment.get(i) == "valid"}
    return {
        "state": state,
        "new_valid": len(valid_final - valid_baseline),
        "lost_valid": len(valid_baseline - valid_final),
        "final_false": sum(judgment.get(i) == "false" for i in final_set),
        "final_unresolved": sum(judgment.get(i, "unresolved") == "unresolved" for i in final_set),
        "baseline_valid": len(valid_baseline),
        "final_valid": len(valid_final),
    }
