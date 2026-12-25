"""Synthetic matched-run receipt for proposed agent prompt revisions."""
import argparse
import json
import sys
from pathlib import Path

CONTROLS = ("model", "tool_contract", "case_revision", "rubric", "environment")

def identifier(x):
    return isinstance(x, str) and bool(x.strip())

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result

def invalid_constant(value):
    raise ValueError("nonfinite JSON number")

def parse_runs(runs):
    if not isinstance(runs, list):
        raise ValueError("runs must be a list")
    index = {}
    for run in runs:
        if not isinstance(run, dict) or any(not identifier(run.get(k)) for k in ("case_id", "prompt", *CONTROLS)):
            raise ValueError("run identity fields must be nonempty strings")
        case = run["case_id"]
        if case in index:
            raise ValueError("duplicate case ID in one cohort")
        if "passed" not in run or (run["passed"] is not None and type(run["passed"]) is not bool):
            raise ValueError("passed must be boolean or null (unknown)")
        index[case] = run
    return index

def counts(pairs):
    return {"matched": len(pairs), "baseline_passed": sum(a for a, b in pairs),
            "candidate_passed": sum(b for a, b in pairs)}

def audit(data):
    if not isinstance(data, dict):
        raise ValueError("expected JSON object")
    old, new = data.get("baseline_prompt"), data.get("candidate_prompt")
    if not identifier(old) or not identifier(new) or old == new:
        raise ValueError("distinct expected prompt revisions required")
    required = data.get("case_ids")
    if not isinstance(required, list) or not required or any(not identifier(k) for k in required) or len(required) != len(set(required)):
        raise ValueError("case_ids must contain unique nonempty IDs")
    base, cand = parse_runs(data.get("baseline")), parse_runs(data.get("candidate"))
    unexpected = sorted((set(base) | set(cand)) - set(required))
    raw, eligible, results = [], [], []
    regressed = []
    for case in required:
        a, b = base.get(case), cand.get(case)
        issues = []
        if a is None or b is None:
            issues.append("missing_pair")
        else:
            if a["passed"] is not None and b["passed"] is not None:
                raw.append((a["passed"], b["passed"]))
            else:
                issues.append("outcome_unknown")
            if a["prompt"] != old or b["prompt"] != new:
                issues.append("prompt_revision_mismatch")
            issues.extend(f"changed_{k}" for k in CONTROLS if a[k] != b[k])
        if not issues:
            eligible.append((a["passed"], b["passed"]))
            if a["passed"] and not b["passed"]:
                regressed.append(case)
        results.append({"case_id": case, "issues": issues,
                        "baseline_passed": a["passed"] if a is not None else None,
                        "candidate_passed": b["passed"] if b is not None else None})
    gates = []
    if unexpected: gates.append("unexpected_cases")
    if len(eligible) != len(required): gates.append("incomplete_controlled_coverage")
    if regressed: gates.append("controlled_regression")
    if not any(not a and b for a, b in eligible): gates.append("no_controlled_improvement")
    verdict = "HOLD" if gates else "READY"
    return {"decision": verdict, "gate_reasons": gates, "expected_cases": len(required), "descriptive_complete_pairs": counts(raw),
            "controlled_pairs": counts(eligible), "regressed_cases": regressed,
            "unexpected_cases": unexpected, "cases": results}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixture", type=Path)
    args = p.parse_args()
    try:
        data = json.loads(args.fixture.read_text(encoding="utf-8"),
                          object_pairs_hook=unique_object, parse_constant=invalid_constant)
        result = audit(data)
    except (ValueError, OSError, UnicodeError, RecursionError) as e:
        print(json.dumps({"decision": "INVALID", "error": str(e)}))
        return 2
    print(json.dumps(result, indent=2))
    return int(result["decision"] != "READY")

if __name__ == "__main__":
    sys.exit(main())
