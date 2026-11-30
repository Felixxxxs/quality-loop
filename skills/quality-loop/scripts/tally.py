#!/usr/bin/env python3
"""tally.py · the mechanical part of a round's aggregation (quality loop).

Usage:
  tally.py --run <run folder> --round <NN | 01b | NN-confirm> --mode rank|pair|single|component
           [--prev <round folder of the current kept version's last evaluation>] [--weights <library>/calibration.md]
           [--out <round>/numbers.json]
  tally.py --selftest

Reads the first fenced ```json block of every report in <round>/panel/ and <round>/judges/, the gatekeeper's
checks.json, spec/criteria.md (dimension layers), spec/gate.md (thresholds) and blind-map.json. Computes
everything in PROCESS.md §12 that is arithmetic: committee verdicts (pair), committee rankings (rank, component),
intents, pass ratios, hard-check status, check deltas, dispersion flags, the severity-3 raw list and every gate
line it can decide. Leaves the two semantic parts (deduplication, message match) to the aggregator, marked
"pending". Python 3.11 or newer, standard library only.

calibration.md table format (optional weights): a Markdown table with the columns
| committee | role | criterion | correct | total | trust |; rows with an empty role and criterion carry the
committee's trust weight (0 to 1), used to weight committee votes.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import tempfile
from pathlib import Path

VERSION = "0.1.0"
JSON_BLOCK = re.compile(r"```json\s*\n(.*?)\n```", re.S)


# ----------------------------------------------------------------------------------------------
# parsing


def first_json_block(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    m = JSON_BLOCK.search(text)
    if not m:
        return None, "no fenced json block"
    try:
        return json.loads(m.group(1)), None
    except json.JSONDecodeError as exc:
        return None, f"json error: {exc}"


def load_reports(folder: Path, prefix: str) -> tuple[dict, list[str]]:
    out, problems = {}, []
    if not folder.is_dir():
        return out, problems
    for p in sorted(folder.glob(f"{prefix}*.md")):
        obj, err = first_json_block(p)
        if err:
            problems.append(f"{p.name}: {err}")
            continue
        out[p.stem] = obj
    return out, problems


def parse_layers(criteria_md: Path) -> dict[str, str]:
    """Dimension id → layer (heuristic | constraint), from the criteria.md YAML block."""
    layers: dict[str, str] = {}
    if not criteria_md.is_file():
        return layers
    current = None
    for line in criteria_md.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^\s*-\s*id:\s*[\"']?([A-Za-z]+\d*)[\"']?\s*$", line)
        if m and "." not in m.group(1):
            current = m.group(1)
            layers.setdefault(current, "heuristic")
            continue
        m = re.match(r"^\s*layer:\s*(\w+)", line)
        if m and current:
            layers[current] = m.group(1)
    return layers


def parse_thresholds(gate_md: Path) -> dict:
    th = {"intent_median": 70.0, "committee_floor": 55.0, "soft_ratio": 0.80}
    if gate_md.is_file():
        text = gate_md.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"intent_median:\s*([\d.]+)", text)
        if m:
            th["intent_median"] = float(m.group(1))
        m = re.search(r"committee_floor:\s*([\d.]+)", text)
        if m:
            th["committee_floor"] = float(m.group(1))
        m = re.search(r"soft_dimensions:\s*pass_ratio\s*>=\s*([\d.]+)", text)
        if m:
            th["soft_ratio"] = float(m.group(1))
    return th


def parse_weights(path: Path | None) -> dict[str, float]:
    weights: dict[str, float] = {}
    if not path or not path.is_file():
        return weights
    header = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            if "trust" in [c.lower() for c in cells]:
                header = [c.lower() for c in cells]
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        row = dict(zip(header, cells))
        if row.get("committee") and not row.get("role") and not row.get("criterion"):
            try:
                weights[row["committee"]] = max(0.0, min(1.0, float(row.get("trust", "1"))))
            except ValueError:
                pass
    return weights


# ----------------------------------------------------------------------------------------------
# helpers


def median(xs: list[float]) -> float | None:
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(statistics.median(xs), 1) if xs else None


def norm_text(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-zäöüß0-9]+", (s or "").lower()) if len(w) > 2}


def same_substance(a: str, b: str) -> bool:
    sa, sb = norm_text(a), norm_text(b)
    if not sa or not sb:
        return False
    return len(sa & sb) / len(sa | sb) >= 0.5


def severity_of(o: dict) -> int:
    """Tolerant severity parsing: 1..3 as int or string; words map to 3 (blocker, high), 2 (major, medium), 1 (minor, low)."""
    v = o.get("severity", 0)
    try:
        return int(v)
    except (TypeError, ValueError):
        w = str(v).lower()
        return 3 if w in ("3", "blocker", "high", "critical", "hoch") else 2 if w in ("2", "major", "medium", "mittel") else 1 if w else 0


def sev3_texts(block: dict) -> list[str]:
    return [o.get("objection", "") for o in (block or {}).get("objections", []) if severity_of(o) == 3]


# ----------------------------------------------------------------------------------------------
# normalizing persona reports


def observations(report: dict, mode: str, bmap: dict, problems: list[str] | None = None) -> list[dict]:
    """Flatten one persona report into per-case observations with version labels resolved.

    Labels: pair → 'new' | 'previous'; rank/single/component → the token."""
    pid = report.get("persona_id")
    pos = (bmap.get("positions") or {}).get(pid, {})
    token_label = {}
    if mode == "pair":
        new_t, prev_t = bmap.get("new"), bmap.get("previous")
        for ab, tok in pos.items():
            token_label[ab] = "new" if tok == new_t else ("previous" if tok == prev_t else ab)
    cases = report.get("by_case") or {"_": {k: report.get(k) for k in ("versions", "rank", "preference", "preference_reason")}}
    obs = []
    for case_id, data in cases.items():
        versions = {}
        for label, block in (data.get("versions") or {}).items():
            lab = token_label.get(label, label) if mode == "pair" else label
            versions[lab] = block or {}
        rank = [token_label.get(t, t) if mode == "pair" else t for t in (data.get("rank") or [])]
        pref = data.get("preference")
        if mode == "pair" and pref in ("A", "B"):
            pref = token_label.get(pref, None)
        if mode == "pair" and pref not in ("new", "previous", "tie"):
            if problems is not None and pid not in (bmap.get("positions") or {}):
                problems.append(f"{pid}: no A/B position in blind-map.json; preference ignored (abstains)")
            pref = None  # unresolved position: abstain
        obs.append({"persona_id": pid, "committee": report.get("committee") or "unassigned", "role": report.get("role") or "",
                    "lead": bool(report.get("lead")), "case": case_id, "versions": versions, "rank": rank, "preference": pref})
    return obs


# ----------------------------------------------------------------------------------------------
# committees


def committee_pair_verdicts(obs: list[dict]) -> dict:
    """Per committee: per case the lead's preference, downgraded on new blockers; then the majority over cases."""
    committees: dict[str, dict] = {}
    by_c: dict[str, list[dict]] = {}
    for o in obs:
        by_c.setdefault(o["committee"], []).append(o)
    for cid, items in by_c.items():
        members = sorted({o["persona_id"] for o in items})
        leads = sorted({o["persona_id"] for o in items if o["lead"]})
        lead = leads[0] if leads else None
        cases = sorted({o["case"] for o in items})
        per_case = {}
        for case in cases:
            case_obs = [o for o in items if o["case"] == case]
            lead_obs = next((o for o in case_obs if o["persona_id"] == lead), None)
            verdict = lead_obs["preference"] if lead_obs else None
            note = []
            if verdict is None and lead_obs is None:
                note.append("no lead report")
            new_blockers = []
            for o in case_obs:
                new_s = sev3_texts(o["versions"].get("new"))
                prev_s = sev3_texts(o["versions"].get("previous"))
                fresh = [t for t in new_s if not any(same_substance(t, p) for p in prev_s)]
                if fresh:
                    new_blockers.append({"persona_id": o["persona_id"], "objections": fresh})
            if verdict == "new" and new_blockers:
                verdict = "tie"
                note.append("downgraded: new severity-3 blocker(s) on the new version")
            if verdict is None:
                verdict = "tie"  # no lead report: the committee abstains this round (no committee yes without the lead's yes)
            per_case[case] = {"verdict": verdict, "lead_preference": lead_obs["preference"] if lead_obs else None,
                              "members": {o["persona_id"]: o["preference"] for o in case_obs}, "new_blockers": new_blockers, "note": "; ".join(note)}
        verdicts = [v["verdict"] for v in per_case.values()]
        n_new, n_prev = verdicts.count("new"), verdicts.count("previous")
        overall = "new" if n_new > n_prev else ("previous" if n_prev > n_new else "tie")
        committees[cid] = {"members": members, "lead": lead, "lead_count": len(leads), "cases": per_case, "verdict": overall}
    return committees


def committee_rankings(obs: list[dict], hard_fail_tokens: set[str]) -> dict:
    committees: dict[str, dict] = {}
    by_c: dict[str, list[dict]] = {}
    for o in obs:
        by_c.setdefault(o["committee"], []).append(o)
    for cid, items in by_c.items():
        members = sorted({o["persona_id"] for o in items})
        leads = sorted({o["persona_id"] for o in items if o["lead"]})
        lead = leads[0] if leads else None
        scores: dict[str, list[tuple[float, float]]] = {}
        for o in items:
            w = 1.5 if o["persona_id"] == lead else 1.0
            for i, tok in enumerate(o["rank"], 1):
                scores.setdefault(tok, []).append((i, w))
        table, means = {}, {}
        for tok, pairs in scores.items():
            ordered = sorted(pairs)
            total = sum(w for _, w in ordered)
            acc, med = 0.0, ordered[-1][0]
            for r, w in ordered:  # lower weighted median: the first rank at which the cumulative weight reaches half
                acc += w
                if acc >= total / 2:
                    med = r
                    break
            table[tok] = med
            means[tok] = round(sum(r * w for r, w in pairs) / total, 3)
        lead_obs = next((o for o in items if o["persona_id"] == lead and o["rank"]), None)
        lead_rank = {t: i for i, t in enumerate(lead_obs["rank"])} if lead_obs else {}
        order = sorted(table, key=lambda t: (table[t], means[t], lead_rank.get(t, 99), t))
        eligible = [t for t in order if t not in hard_fail_tokens]
        committees[cid] = {"members": members, "lead": lead, "lead_count": len(leads), "median_rank": table, "mean_rank": means, "order": order,
                           "vote": eligible[0] if eligible else None, "lead_first": lead_obs["rank"][0] if lead_obs else None,
                           "ranks": {o["persona_id"]: o["rank"] for o in items if o["rank"]}}
    return committees


def panel_vote(committees: dict, key: str, weights: dict[str, float], excluded: set[str]) -> dict:
    tally: dict[str, float] = {}
    for cid, c in committees.items():
        if cid in excluded or c.get(key) in (None, "tie"):
            continue
        tally[c[key]] = tally.get(c[key], 0.0) + weights.get(cid, 1.0)
    if not tally:
        return {"tally": tally, "winner": None, "tie": []}
    best = max(tally.values())
    winners = sorted(k for k, v in tally.items() if v == best)
    return {"tally": tally, "winner": winners[0] if len(winners) == 1 else None, "tie": winners if len(winners) > 1 else []}


# ----------------------------------------------------------------------------------------------
# version metrics, dispersion


def version_metrics(obs: list[dict], label: str, thresholds: dict) -> dict:
    """Per committee and persona the intents, would_act, value_clear, severity-3 objections for one version label."""
    per_persona: dict[str, dict] = {}
    for o in obs:
        block = o["versions"].get(label)
        if not block:
            continue
        p = per_persona.setdefault(o["persona_id"], {"committee": o["committee"], "role": o["role"], "lead": o["lead"], "intents": [],
                                                      "would_act": [], "value_clear": [], "task_results": [], "sev3": [], "objections": [], "keep": [], "in_my_words": []})
        p["intents"].append(block.get("intent_0_100"))
        p["would_act"].append(bool(block.get("would_act")))
        p["value_clear"].append(bool(block.get("value_clear")))
        p["task_results"].append(block.get("task_result"))
        for ob in block.get("objections", []) or []:
            entry = {"case": o["case"], "component": ob.get("component", "whole"), "location": ob.get("location", ""),
                     "objection": ob.get("objection", ""), "severity": severity_of(ob), "fix": ob.get("fix", "")}
            p["objections"].append(entry)
            if entry["severity"] == 3:
                p["sev3"].append(entry)
        p["keep"].extend(block.get("keep", []) or [])
        p["in_my_words"].append({"case": o["case"], **(block.get("in_my_words") or {})})
    for pid, p in per_persona.items():
        p["intent"] = median(p["intents"])
        p["would_act_majority"] = p["would_act"].count(True) > len(p["would_act"]) / 2 if p["would_act"] else False
        p["value_clear_majority"] = p["value_clear"].count(True) > len(p["value_clear"]) / 2 if p["value_clear"] else False
    committees: dict[str, dict] = {}
    for pid, p in per_persona.items():
        c = committees.setdefault(p["committee"], {"members": [], "lead": None, "intents": []})
        c["members"].append(pid)
        if p["lead"] and c["lead"] is None:
            c["lead"] = pid
        if p["intent"] is not None:
            c["intents"].append(p["intent"])
    for cid, c in committees.items():
        lead = per_persona.get(c["lead"]) if c["lead"] else None
        budget = next((p for p in per_persona.values() if p["committee"] == cid and "budget" in p["role"].lower()), None)
        members = [per_persona[m] for m in c["members"]]
        intents = [p["intent"] for p in members if p["intent"] is not None]
        objections_all = [o["objection"] for p in members for o in p["objections"]]
        overlap = None
        if len(members) >= 2 and objections_all:
            matched = 0
            for p in members:
                for o in p["objections"]:
                    if any(same_substance(o["objection"], q["objection"]) for m in members if m is not p for q in m["objections"]):
                        matched += 1
            overlap = round(matched / len(objections_all), 2)
        tight = len(intents) >= 2 and (max(intents) - min(intents)) <= 10
        c.update({
            "median_intent": median(intents),
            "lead_would_act": bool(lead and lead["would_act_majority"]),
            "lead_sev3": len(lead["sev3"]) if lead else 0,
            "budget_role": next((m for m in c["members"] if "budget" in per_persona[m]["role"].lower()), None),
            "budget_value_clear": (bool(budget["value_clear_majority"]) if budget else None),
            "members_with_sev3": [m for m in c["members"] if per_persona[m]["sev3"]],
            "intent_range": (max(intents) - min(intents)) if len(intents) >= 2 else None,
            "objection_overlap": overlap,
            "collapsed_candidate": bool(tight and overlap is not None and overlap >= 0.8),
            "floor_ok": (median(intents) is not None and median(intents) >= thresholds["committee_floor"]),
        })
    all_intents = [p["intent"] for p in per_persona.values() if p["intent"] is not None]
    sev3_raw = [{"persona_id": pid, **e} for pid, p in per_persona.items() for e in p["sev3"]]
    # crude shared-blocker candidates: severity-3 objections with similar substance from different personas
    shared = []
    for i, a in enumerate(sev3_raw):
        for b in sev3_raw[i + 1:]:
            if a["persona_id"] != b["persona_id"] and same_substance(a["objection"], b["objection"]):
                shared.append({"personas": [a["persona_id"], b["persona_id"]], "component": a["component"], "objection": a["objection"]})
    return {"personas": per_persona, "committees": committees, "intent_median": median(all_intents), "sev3_raw": sev3_raw,
            "sev3_shared_candidates": shared, "n_personas": len(per_persona)}


# ----------------------------------------------------------------------------------------------
# judges, checks, gate lines


def dimension_results(judges: dict, layers: dict[str, str], soft_ratio: float) -> dict:
    dims, passed_checks, failed_checks = {}, [], []
    coherence = None
    for name, j in judges.items():
        did = j.get("dimension_id") or name
        checks = j.get("checks", []) or []
        n_pass = sum(1 for c in checks if c.get("verdict") == "PASS")
        ratio = round(n_pass / len(checks), 3) if checks else 0.0
        for c in checks:
            (passed_checks if c.get("verdict") == "PASS" else failed_checks).append(c.get("check_id"))
        if did == "COH":
            coherence = {"verdict": j.get("verdict") or ("PASS" if checks and n_pass == len(checks) else "FAIL"), "pass_ratio": ratio,
                         "fails": [c.get("check_id") for c in checks if c.get("verdict") != "PASS"]}
            continue
        layer = layers.get(did, "heuristic")
        ok = (n_pass == len(checks) and bool(checks)) if layer == "constraint" else (ratio >= soft_ratio)
        dims[did] = {"layer": layer, "checks": len(checks), "pass": n_pass, "pass_ratio": ratio, "ok": ok,
                     "fails": [c.get("check_id") for c in checks if c.get("verdict") == "FAIL"],
                     "unknown": [c.get("check_id") for c in checks if c.get("verdict") == "UNKNOWN"]}
    return {"dimensions": dims, "coherence": coherence, "passed_checks": sorted(set(x for x in passed_checks if x)),
            "failed_checks": sorted(set(x for x in failed_checks if x))}


def hard_check_status(path: Path) -> dict:
    if not path.is_file():
        return {"status": "not_measured", "required_not_passed": [], "passed": [], "note": f"{path.name} missing"}
    data = json.loads(path.read_text(encoding="utf-8"))
    s = data.get("summary", {})
    checks = data.get("checks", [])
    return {"status": s.get("gate", "not_measured"), "required_not_passed": s.get("required_not_passed", []),
            "required_failed": s.get("required_failed", [c["id"] for c in checks if c.get("required") and c.get("status") == "fail"]),
            "passed": [c["id"] for c in checks if c.get("status") == "pass"],
            "not_measured": data.get("not_measured", [])}


def vetoes(tier2: dict) -> list[dict]:
    out = []
    for name, g in tier2.items():
        for v in g.get("veto_checks", []) or []:
            if v.get("verdict") == "VETO":
                out.append({"persona_id": g.get("persona_id") or name, "check_id": v.get("check_id"), "evidence": v.get("evidence", "")})
    return out


def gate_lines(hard: dict, veto_list: list, dims: dict, metrics: dict, thresholds: dict, has_components: bool, weights: dict | None = None) -> dict:
    d = dims["dimensions"]
    constraint = [k for k, v in d.items() if v["layer"] == "constraint"]
    heuristic = [k for k, v in d.items() if v["layer"] == "heuristic"]
    voting = {cid: c for cid, c in metrics["committees"].items() if (weights or {}).get(cid, 1.0) > 0}
    lines = {
        "hard_checks": "pass" if hard["status"] == "pass" else "fail",
        "gatekeepers": "pass" if not veto_list else "fail",
        "must_pass_dimensions": ("pass" if all(d[k]["ok"] for k in constraint) else "fail") if constraint else "n/a",
        "soft_dimensions": ("pass" if all(d[k]["ok"] for k in heuristic) else "fail") if heuristic else "n/a",
        "coherence": ("pass" if dims["coherence"]["verdict"] == "PASS" else "fail") if dims["coherence"] else ("fail" if has_components else "n/a"),
        "intent_median": ("pass" if (metrics["intent_median"] is not None and metrics["intent_median"] >= thresholds["intent_median"]) else "fail"),
        "committee_floor": ("pass" if voting and all(c["floor_ok"] for c in voting.values()) else "fail"),
        "committee_pass": "pending",
        "open_severity_3_shared_by_2": "pending",
        "message_match": "pending",
    }
    lines["_values"] = {"intent_median": metrics["intent_median"], "committee_medians": {cid: c["median_intent"] for cid, c in metrics["committees"].items()},
                        "soft_ratios": {k: d[k]["pass_ratio"] for k in heuristic}, "constraint_fails": {k: d[k]["fails"] + d[k]["unknown"] for k in constraint},
                        "vetoes": [v["check_id"] for v in veto_list], "required_not_passed": hard.get("required_not_passed", []),
                        "zero_trust_committees": sorted(set(metrics["committees"]) - set(voting))}
    lines["_thresholds"] = {"intent_median": thresholds["intent_median"], "committee_floor": thresholds["committee_floor"], "soft_ratio": thresholds["soft_ratio"]}
    return lines


# ----------------------------------------------------------------------------------------------
# main computation


def compute(run: Path, round_dir: Path, mode: str, prev_dir: Path | None, weights: dict[str, float]) -> dict:
    problems: list[str] = []
    bmap = {}
    bm = round_dir / "blind-map.json"
    if bm.is_file():
        bmap = json.loads(bm.read_text(encoding="utf-8"))
    else:
        problems.append("blind-map.json missing: pair positions cannot be resolved")
    tier1, p1 = load_reports(round_dir / "panel", "P")
    tier2, p2 = load_reports(round_dir / "panel", "G")
    judges, p3 = load_reports(round_dir / "judges", "")
    problems += p1 + p2 + p3
    layers = parse_layers(run / "spec" / "criteria.md")
    thresholds = parse_thresholds(run / "spec" / "gate.md")
    has_components = (run / "spec" / "components.md").is_file()
    obs = [o for r in tier1.values() for o in observations(r, mode, bmap, problems)]
    for cid in sorted({o["committee"] for o in obs}):
        members = sorted({o["persona_id"] for o in obs if o["committee"] == cid})
        leads = sorted({o["persona_id"] for o in obs if o["committee"] == cid and o["lead"]})
        if len(leads) != 1:
            problems.append(f"committee {cid}: {len(leads)} lead(s) among {members} (expected exactly one; the first by id is used)")
        if len(members) == 1:
            problems.append(f"committee {cid}: only one member ({members[0]}); check the committee field of the reports")
    dims = dimension_results(judges, layers, thresholds["soft_ratio"])
    veto_list = vetoes(tier2)
    result = {"version": VERSION, "round": round_dir.name, "mode": mode, "reports": {"tier1": sorted(tier1), "tier2": sorted(tier2), "judges": sorted(judges)},
              "problems": problems, "thresholds": thresholds, "weights": weights, "dimensions": dims, "vetoes": veto_list}
    if mode == "pair":
        committees = committee_pair_verdicts(obs)
        metrics_new = version_metrics(obs, "new", thresholds)
        metrics_prev = version_metrics(obs, "previous", thresholds)
        collapsed = {cid for cid, c in metrics_new["committees"].items() if c["collapsed_candidate"]}
        vote = panel_vote(committees, "verdict", weights, collapsed)
        n_c = len([c for c in committees if c not in collapsed])
        tally_new = vote["tally"].get("new", 0.0)
        tally_prev = vote["tally"].get("previous", 0.0)
        total_w = sum(weights.get(c, 1.0) for c in committees if c not in collapsed)
        if total_w and tally_new > total_w / 2:
            verdict = "new"
        elif total_w and tally_prev > total_w / 2:
            verdict = "previous"
        else:
            verdict = "tie"
        hard = hard_check_status(round_dir / "checks.json")
        if hard["status"] == "not_measured" and "missing" in hard.get("note", ""):
            problems.append("checks.json missing in the round folder: the hard_checks gate line fails until the gatekeeper step wrote it")
        result.update({"committees": committees, "panel_verdict": verdict, "vote": vote, "collapsed_committees": sorted(collapsed),
                       "metrics_new": metrics_new, "metrics_previous": metrics_prev, "hard_checks": hard,
                       "gate_lines": gate_lines(hard, veto_list, dims, metrics_new, thresholds, has_components, weights)})
        passed_now = set(hard["passed"]) | set(dims["passed_checks"])
        result["passed_checks"] = sorted(passed_now)
        if prev_dir and (prev_dir / "numbers.json").is_file():
            prev = json.loads((prev_dir / "numbers.json").read_text(encoding="utf-8"))
            prev_passed = set(prev.get("passed_checks", []))
            result["check_deltas"] = {"against": prev_dir.name, "newly_passed": sorted(passed_now - prev_passed), "lost": sorted(prev_passed - passed_now)}
            prev_lines = prev.get("gate_lines", {})
            lost_constraints = [k for k in ("hard_checks", "gatekeepers", "must_pass_dimensions", "coherence") if prev_lines.get(k) == "pass" and result["gate_lines"].get(k) == "fail"]
            result["constraints_lost"] = lost_constraints
        else:
            result["check_deltas"] = {"against": None, "newly_passed": [], "lost": [], "note": "no previous numbers.json given (--prev)"}
            result["constraints_lost"] = []
    elif mode in ("rank", "component"):
        hard_fail = set()
        per_token_hard = {}
        for tok, target in (bmap.get("tokens") or {}).items():
            t = Path(target.rstrip("/"))
            cand = (t.parent if t.name == "artifact" else t).name  # candidates/c2 or candidates/c2/artifact → c2
            hs = hard_check_status(round_dir / f"checks-{cand}.json")
            per_token_hard[tok] = hs
            if hs["status"] == "not_measured":
                problems.append(f"checks-{cand}.json missing for token {tok}: hard checks not measured")
            if hs.get("required_failed"):  # a required check that FAILED; not_measured blocks the gate line, not the ranking
                hard_fail.add(tok)
        committees = committee_rankings(obs, hard_fail)
        metrics = {tok: version_metrics(obs, tok, thresholds) for tok in sorted({t for o in obs for t in o["versions"]})}
        # collapse is judged on each committee's own top candidate (§12.3), never on the union over all candidates
        collapsed = set()
        for cid, c in committees.items():
            top = c["order"][0] if c["order"] else None
            if top and metrics.get(top, {}).get("committees", {}).get(cid, {}).get("collapsed_candidate"):
                collapsed.add(cid)
        if collapsed and len(collapsed) >= len(committees):  # the last voting committee is marked, not silenced
            problems.append(f"every committee collapsed ({sorted(collapsed)}); their votes count as hints, but the vote is kept so a winner exists")
            collapsed = set()
        vote = panel_vote(committees, "vote", weights, collapsed)
        # the tie ladder of §12.1: (1) comparator (orchestrator), (2) most lead-first votes, (3) most required checks passed, (4) lowest index
        ladder = {"winner": vote["winner"], "step": "vote" if vote["winner"] else None, "tie": vote["tie"]}
        if not vote["winner"] and vote["tie"]:
            tied = vote["tie"]
            lead_votes = {t: sum(1 for c in committees.values() if c["lead_first"] == t) for t in tied}
            best = max(lead_votes.values())
            cands = [t for t in tied if lead_votes[t] == best]
            if len(cands) == 1:
                ladder = {"winner": cands[0], "step": "lead_first", "tie": tied}
            else:
                passed = {t: len(per_token_hard.get(t, {}).get("passed", [])) for t in cands}
                best_p = max(passed.values())
                cands2 = [t for t in cands if passed[t] == best_p]
                if len(cands2) == 1:
                    ladder = {"winner": cands2[0], "step": "required_checks_passed", "tie": tied}
                else:
                    by_index = sorted(cands2, key=lambda t: (bmap.get("tokens") or {}).get(t, t))
                    ladder = {"winner": by_index[0], "step": "lowest_index", "tie": tied}
            ladder["note"] = "step (1), the comparator, is the orchestrator's call; use winner_after_ladder only when the comparator's two calls disagree"
        result.update({"committees": committees, "vote": vote, "winner": vote["winner"], "tie": vote["tie"], "hard_fail_tokens": sorted(hard_fail),
                       "winner_after_ladder": ladder["winner"], "ladder_step": ladder["step"], "ladder": ladder,
                       "hard_checks_per_token": per_token_hard, "collapsed_committees": sorted(collapsed), "metrics": metrics})
        if mode == "component":
            answers = {}
            for o in obs:
                for tok, block in o["versions"].items():
                    answers.setdefault(tok, {"yes": 0, "partly": 0, "no": 0})
                    a = (block or {}).get("answer")
                    if a in answers[tok]:
                        answers[tok][a] += 1
            result["answers"] = answers
        if ladder["winner"]:
            m = metrics.get(ladder["winner"])
            hard = per_token_hard.get(ladder["winner"], {"status": "not_measured", "passed": [], "required_not_passed": []})
            result["winner_gate_lines"] = gate_lines(hard, veto_list, dims, m, thresholds, has_components, weights) if m else {}
            result["gate_lines"] = result["winner_gate_lines"]  # same keys as the other modes, so a later --prev can read them
            result["passed_checks"] = sorted(set(hard["passed"]) | set(dims["passed_checks"]))
    else:  # single
        tokens = sorted({t for o in obs for t in o["versions"]})
        tok = tokens[0] if tokens else None
        metrics = version_metrics(obs, tok, thresholds) if tok else {"personas": {}, "committees": {}, "intent_median": None, "sev3_raw": [], "sev3_shared_candidates": [], "n_personas": 0}
        hard = hard_check_status(round_dir / "checks.json")
        result.update({"token": tok, "metrics": metrics, "hard_checks": hard, "collapsed_committees": sorted(c for c, v in metrics["committees"].items() if v["collapsed_candidate"]),
                       "gate_lines": gate_lines(hard, veto_list, dims, metrics, thresholds, has_components, weights),
                       "passed_checks": sorted(set(hard["passed"]) | set(dims["passed_checks"]))})
    result["pending"] = ["committee_pass (needs deduplicated shared blockers)", "open_severity_3_shared_by_2 (dedup)", "message_match"]
    return result


def to_markdown(r: dict) -> str:
    lines = [f"# Numbers · {r['round']} · mode {r['mode']}", ""]
    if r["problems"]:
        lines += ["## Problems"] + [f"- {p}" for p in r["problems"]] + [""]
    if r["mode"] == "pair":
        lines += [f"**Panel verdict: {r['panel_verdict']}** (votes {r['vote']['tally']}; collapsed excluded: {r['collapsed_committees']})", ""]
        lines += ["| committee | lead | verdict | cases |", "|---|---|---|---|"]
        for cid, c in r["committees"].items():
            cases = "; ".join(f"{k}: {v['verdict']}" + (f" ({v['note']})" if v["note"] else "") for k, v in c["cases"].items())
            lines.append(f"| {cid} | {c['lead']} | {c['verdict']} | {cases} |")
        lines += ["", f"intent median (new): {r['metrics_new']['intent_median']} · previous: {r['metrics_previous']['intent_median']}",
                  f"check deltas: {r['check_deltas']}", f"constraints lost: {r.get('constraints_lost')}", ""]
    elif r["mode"] in ("rank", "component"):
        lines += [f"**Winner by vote: {r['winner']}** tie: {r['tie']} · after ladder: {r['winner_after_ladder']} ({r['ladder_step']}) · hard-fail tokens: {r['hard_fail_tokens']} · collapsed: {r['collapsed_committees']}", ""]
        lines += ["| committee | lead | order (best first, weighted median rank, mean as tie-break) | vote | lead's first |", "|---|---|---|---|---|"]
        for cid, c in r["committees"].items():
            lines.append(f"| {cid} | {c['lead']} | {', '.join(f'{t} ({c['median_rank'][t]}/{c['mean_rank'][t]})' for t in c['order'])} | {c['vote']} | {c['lead_first']} |")
        lines.append("")
    else:
        lines += [f"token {r['token']} · intent median {r['metrics']['intent_median']}", ""]
    gl = r.get("gate_lines") or r.get("winner_gate_lines") or {}
    if gl:
        lines += ["## Gate lines (script view)", "| line | status |", "|---|---|"] + [f"| {k} | {v} |" for k, v in gl.items() if not k.startswith("_")] + [""]
        if gl.get("_values"):
            lines += [f"values: {json.dumps(gl['_values'], ensure_ascii=False)}", f"thresholds: {json.dumps(gl['_thresholds'])}", ""]
    lines += ["## Dimensions", "| id | layer | pass | ratio | ok | fails | unknown |", "|---|---|---|---|---|---|---|"]
    for did, d in r["dimensions"]["dimensions"].items():
        lines.append(f"| {did} | {d['layer']} | {d['pass']}/{d['checks']} | {d['pass_ratio']} | {d['ok']} | {', '.join(d['fails'])} | {', '.join(d['unknown'])} |")
    coh = r["dimensions"]["coherence"]
    lines += ["", f"coherence: {coh['verdict'] if coh else 'no report'} · vetoes: {len(r['vetoes'])}", "", "## Pending for the aggregator"] + [f"- {p}" for p in r["pending"]]
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------------------------------------
# self-test


def _persona_md(pid, committee, role, lead, mode, versions, rank=None, preference=None, by_case=None):
    env = {"persona_id": pid, "committee": committee, "role": role, "relation": "consumes", "lead": lead, "mode": mode}
    if by_case:
        env["by_case"] = by_case
    else:
        env["versions"] = versions
        if rank:
            env["rank"] = rank
        if preference:
            env["preference"] = preference
            env["preference_reason"] = "x"
    return "```json\n" + json.dumps(env) + "\n```\nnarrative\n"


def _block(intent, would_act=True, value_clear=True, sev3=None, words=None):
    return {"in_my_words": words or {"what": "w", "for_whom": "f", "why": "y", "next_step": "n"}, "task_result": "success", "intent_0_100": intent,
            "would_act": would_act, "value_clear": value_clear, "blocker": "", "objections": [{"location": "l", "component": "K1", "objection": t, "severity": 3, "fix": "f"} for t in (sev3 or [])],
            "keep": ["k"], "confidence_0_100": 80}


def selftest() -> int:
    failures = []

    def expect(name, cond, info=""):
        if not cond:
            failures.append(f"{name}: {info}")

    with tempfile.TemporaryDirectory() as td:
        run = Path(td)
        (run / "spec").mkdir()
        (run / "spec" / "criteria.md").write_text("```yaml\ndimensions:\n  - id: D1\n    name: a\n    layer: heuristic\n    checks:\n      - id: D1.1\n  - id: D2\n    layer: constraint\n    checks:\n      - id: D2.1\n```\n", encoding="utf-8")
        (run / "spec" / "gate.md").write_text("gate:\n  receivers:\n    intent_median: 70\n    committee_floor: 55\n  soft_dimensions: pass_ratio >= 0.80\n", encoding="utf-8")
        (run / "spec" / "components.md").write_text("x", encoding="utf-8")
        rd = run / "rounds" / "round-03"
        (rd / "panel").mkdir(parents=True)
        (rd / "judges").mkdir()
        new_t, prev_t = "t-aaaa", "t-bbbb"
        positions = {"P01": {"A": new_t, "B": prev_t}, "P02": {"A": prev_t, "B": new_t}, "P03": {"A": new_t, "B": prev_t},
                     "P04": {"A": prev_t, "B": new_t}, "P05": {"A": new_t, "B": prev_t}, "P06": {"A": prev_t, "B": new_t}}
        (rd / "blind-map.json").write_text(json.dumps({"round": 3, "mode": "pair", "tokens": {new_t: "versions/v3", prev_t: "versions/v2"}, "new": new_t, "previous": prev_t, "positions": positions}), encoding="utf-8")
        # committee A: lead P01 prefers new (A), P02 budget prefers previous, P03 tie → verdict new
        (rd / "panel" / "P01.md").write_text(_persona_md("P01", "A", "driver", True, "pair", {"A": _block(80), "B": _block(60)}, preference="A"), encoding="utf-8")
        (rd / "panel" / "P02.md").write_text(_persona_md("P02", "A", "budget", False, "pair", {"A": _block(50), "B": _block(72, value_clear=True)}, preference="A"), encoding="utf-8")
        (rd / "panel" / "P03.md").write_text(_persona_md("P03", "A", "user", False, "pair", {"A": _block(75), "B": _block(74)}, preference="tie"), encoding="utf-8")
        # committee B: lead P04 prefers new (B), but P06 raises a fresh severity-3 on new → downgraded to tie; members split → tie
        (rd / "panel" / "P04.md").write_text(_persona_md("P04", "B", "driver", True, "pair", {"A": _block(55), "B": _block(78)}, preference="B"), encoding="utf-8")
        (rd / "panel" / "P05.md").write_text(_persona_md("P05", "B", "technical", False, "pair", {"A": _block(70), "B": _block(68)}, preference="B"), encoding="utf-8")
        (rd / "panel" / "P06.md").write_text(_persona_md("P06", "B", "budget", False, "pair", {"A": _block(66), "B": _block(40, sev3=["price missing for forty users"])}, preference="B"), encoding="utf-8")
        (rd / "panel" / "G01.md").write_text("```json\n" + json.dumps({"persona_id": "G01", "tier": 2, "veto_checks": [{"check_id": "C3", "verdict": "PASS"}], "findings": []}) + "\n```\n", encoding="utf-8")
        (rd / "judges" / "D1.md").write_text("```json\n" + json.dumps({"dimension_id": "D1", "checks": [{"check_id": "D1.1", "verdict": "PASS"}, {"check_id": "D1.2", "verdict": "FAIL"}, {"check_id": "D1.3", "verdict": "PASS"}], "pass_ratio": 0.667}) + "\n```\n", encoding="utf-8")
        (rd / "judges" / "D2.md").write_text("```json\n" + json.dumps({"dimension_id": "D2", "checks": [{"check_id": "D2.1", "verdict": "PASS"}, {"check_id": "D2.2", "verdict": "PASS"}], "pass_ratio": 1.0}) + "\n```\n", encoding="utf-8")
        (rd / "judges" / "coherence.md").write_text("```json\n" + json.dumps({"dimension_id": "COH", "verdict": "PASS", "checks": [{"check_id": "COH.1", "verdict": "PASS"}], "pass_ratio": 1.0}) + "\n```\n", encoding="utf-8")
        (rd / "checks.json").write_text(json.dumps({"summary": {"gate": "pass", "required_not_passed": []}, "checks": [{"id": "C1", "status": "pass"}, {"id": "C3", "status": "pass"}], "not_measured": []}), encoding="utf-8")
        prev = run / "rounds" / "round-02"
        prev.mkdir()
        (prev / "numbers.json").write_text(json.dumps({"passed_checks": ["C1", "D1.1", "D2.1", "D2.2"], "gate_lines": {"hard_checks": "pass", "gatekeepers": "pass", "coherence": "pass"}}), encoding="utf-8")
        r = compute(run, rd, "pair", prev, {})
        expect("committee A verdict new", r["committees"]["A"]["verdict"] == "new", r["committees"]["A"])
        expect("committee B downgraded to tie", r["committees"]["B"]["verdict"] == "tie" and "downgraded" in r["committees"]["B"]["cases"]["_"]["note"], r["committees"]["B"])
        # lead tie: no committee yes without the lead's yes, even when every member prefers new
        (rd / "panel" / "P03.md").write_text(_persona_md("P03", "A", "user", False, "pair", {"A": _block(75), "B": _block(74)}, preference="A"), encoding="utf-8")
        (rd / "panel" / "P01.md").write_text(_persona_md("P01", "A", "driver", True, "pair", {"A": _block(80), "B": _block(60)}, preference="tie"), encoding="utf-8")
        r_tie = compute(run, rd, "pair", prev, {})
        expect("lead tie stays tie", r_tie["committees"]["A"]["verdict"] == "tie", r_tie["committees"]["A"])
        (rd / "panel" / "P01.md").write_text(_persona_md("P01", "A", "driver", True, "pair", {"A": _block(80), "B": _block(60)}, preference="A"), encoding="utf-8")
        (rd / "panel" / "P03.md").write_text(_persona_md("P03", "A", "user", False, "pair", {"A": _block(75), "B": _block(74)}, preference="tie"), encoding="utf-8")
        expect("values exposed", r["gate_lines"]["_values"]["intent_median"] == 73.5 and r["gate_lines"]["_thresholds"]["committee_floor"] == 55.0, r["gate_lines"].get("_values"))
        expect("panel verdict tie (1 of 2 committees)", r["panel_verdict"] == "tie", r["panel_verdict"])
        expect("intent median new", r["metrics_new"]["intent_median"] == 73.5, r["metrics_new"]["intent_median"])
        expect("D1 soft fail, D2 constraint pass", r["dimensions"]["dimensions"]["D1"]["ok"] is False and r["dimensions"]["dimensions"]["D2"]["ok"] is True, r["dimensions"])
        gl = r["gate_lines"]
        expect("gate lines", gl["hard_checks"] == "pass" and gl["gatekeepers"] == "pass" and gl["must_pass_dimensions"] == "pass" and gl["soft_dimensions"] == "fail" and gl["coherence"] == "pass" and gl["intent_median"] == "pass" and gl["committee_floor"] == "pass", gl)
        expect("check deltas", r["check_deltas"]["newly_passed"] == ["C3", "COH.1", "D1.3"] and r["check_deltas"]["lost"] == [], r["check_deltas"])
        expect("sev3 raw from P06 on new", len(r["metrics_new"]["sev3_raw"]) == 1 and r["metrics_new"]["sev3_raw"][0]["persona_id"] == "P06", r["metrics_new"]["sev3_raw"])
        expect("budget value_clear in B", r["metrics_new"]["committees"]["B"]["budget_value_clear"] is True, r["metrics_new"]["committees"]["B"])
        # weights: committee A trusted 1.0, B 0.0 → panel verdict new
        cal = run / "calibration.md"
        cal.write_text("| committee | role | criterion | correct | total | trust |\n|---|---|---|---|---|---|\n| A | | | 3 | 3 | 1.0 |\n| B | | | 0 | 2 | 0.0 |\n", encoding="utf-8")
        w = parse_weights(cal)
        r2 = compute(run, rd, "pair", prev, w)
        expect("weights parsed", w == {"A": 1.0, "B": 0.0}, w)
        expect("weighted verdict new", r2["panel_verdict"] == "new", r2["panel_verdict"])
        # rank mode
        rr = run / "rounds" / "round-01"
        (rr / "panel").mkdir(parents=True)
        (rr / "judges").mkdir()
        toks = {"t-c1": "candidates/c1", "t-c2": "candidates/c2", "t-c3": "candidates/c3"}
        (rr / "blind-map.json").write_text(json.dumps({"round": 1, "mode": "rank", "tokens": toks, "orders": {}}), encoding="utf-8")
        for cand in ("c1", "c2", "c3"):
            (rr / f"checks-{cand}.json").write_text(json.dumps({"summary": {"gate": "fail" if cand in ("c2", "c3") else "pass", "required_not_passed": ["C3"] if cand == "c2" else (["H1"] if cand == "c3" else []),
                                                                            "required_failed": ["C3"] if cand == "c2" else []}, "checks": [{"id": "C1", "status": "pass", "required": True}], "not_measured": []}), encoding="utf-8")
        vs = {t: _block(60 + i * 5) for i, t in enumerate(toks)}
        (rr / "panel" / "P01.md").write_text(_persona_md("P01", "A", "driver", True, "rank", vs, rank=["t-c2", "t-c1", "t-c3"]), encoding="utf-8")
        (rr / "panel" / "P02.md").write_text(_persona_md("P02", "A", "budget", False, "rank", vs, rank=["t-c3", "t-c1", "t-c2"]), encoding="utf-8")
        (rr / "panel" / "P03.md").write_text(_persona_md("P03", "A", "user", False, "rank", vs, rank=["t-c1", "t-c3", "t-c2"]), encoding="utf-8")
        r3 = compute(run, rr, "rank", None, {})
        cA = r3["committees"]["A"]
        # weighted medians (lead 1.5): c1 ranks (2 w1.5, 2, 1) → 2; c2 ranks (1 w1.5, 3, 3) → 3 (half weight 1.75 reached at rank 3); c3 (3 w1.5, 1, 2) → 2
        # c1 and c3 tie on the median 2; means c1 1.714 < c3 2.143 → c1 first; lead_first is c2
        expect("rank order c1 first (median, mean tie-break)", cA["order"][0] == "t-c1" and cA["median_rank"]["t-c1"] == 2 and cA["median_rank"]["t-c2"] == 3 and cA["lead_first"] == "t-c2", cA)
        # zero-trust committee is excluded from committee_floor
        rw = compute(run, rd, "pair", prev, {"A": 1.0, "B": 0.0})
        expect("zero-trust committee excluded from floor", rw["gate_lines"]["_values"]["zero_trust_committees"] == ["B"], rw["gate_lines"]["_values"])
        expect("hard-fail token excluded, not_measured not excluded", r3["hard_fail_tokens"] == ["t-c2"], r3["hard_fail_tokens"])
        # tie ladder: two committees voting for different candidates → lead_first decides
        (rr / "panel" / "P04.md").write_text(_persona_md("P04", "B", "driver", True, "rank", vs, rank=["t-c3", "t-c1", "t-c2"]), encoding="utf-8")
        (rr / "panel" / "P05.md").write_text(_persona_md("P05", "B", "user", False, "rank", vs, rank=["t-c3", "t-c2", "t-c1"]), encoding="utf-8")
        r3b = compute(run, rr, "rank", None, {})
        expect("vote tie between committees", r3b["winner"] is None and sorted(r3b["tie"]) == ["t-c1", "t-c3"], r3b["vote"])
        expect("ladder lead_first picks c3 (lead of A chose c2, lead of B chose c3)", r3b["winner_after_ladder"] == "t-c3" and r3b["ladder_step"] == "lead_first", r3b["ladder"])
        (rr / "panel" / "P04.md").unlink(); (rr / "panel" / "P05.md").unlink()
        expect("winner c1", r3["winner"] == "t-c1", r3["winner"])
        # running artifacts by_case in pair mode: majority over cases
        rc = run / "rounds" / "round-04"
        (rc / "panel").mkdir(parents=True)
        (rc / "blind-map.json").write_text(json.dumps({"mode": "pair", "tokens": {new_t: "v4", prev_t: "v3"}, "new": new_t, "previous": prev_t, "positions": {"P01": {"A": new_t, "B": prev_t}}}), encoding="utf-8")
        by_case = {"C1": {"versions": {"A": _block(70), "B": _block(50)}, "preference": "A"}, "C2": {"versions": {"A": _block(60), "B": _block(65)}, "preference": "B"}, "C3": {"versions": {"A": _block(80), "B": _block(55)}, "preference": "A"}}
        (rc / "panel" / "P01.md").write_text(_persona_md("P01", "A", "driver", True, "pair", None, by_case=by_case), encoding="utf-8")
        r4 = compute(run, rc, "pair", None, {})
        expect("cases majority new (2 of 3)", r4["committees"]["A"]["verdict"] == "new" and r4["panel_verdict"] == "new", r4["committees"]["A"])
        expect("per-persona intent is median over cases", r4["metrics_new"]["personas"]["P01"]["intent"] == 70, r4["metrics_new"]["personas"]["P01"])
        md = to_markdown(r)
        expect("markdown", "Panel verdict: tie" in md and "Gate lines" in md)
    if failures:
        print("SELFTEST FAILED")
        for f in failures:
            print(" -", f)
        return 1
    print("selftest ok: pair verdicts (lead, downgrade on new blocker, lead tie stays tie), panel vote, weights, zero-trust exclusion, intents, dimensions and gate lines with values, check deltas, rank mode (weighted median, hard-fail only on real fails, lead_first, tie ladder), by_case majority, markdown")
    return 0


# ----------------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run")
    ap.add_argument("--round", help="round folder suffix: 01, 01b, 03, 03-confirm")
    ap.add_argument("--round-dir", help="explicit round folder (overrides --round)")
    ap.add_argument("--mode", choices=["rank", "pair", "single", "component"])
    ap.add_argument("--prev", help="round folder holding the previous numbers.json of the current kept version")
    ap.add_argument("--weights", help="library calibration.md with trust weights")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if not (args.run and (args.round or args.round_dir) and args.mode):
        ap.error("--run, --round (or --round-dir) and --mode are required (or --selftest)")
    run = Path(args.run)
    round_dir = Path(args.round_dir) if args.round_dir else run / "rounds" / f"round-{args.round}"
    if not round_dir.is_dir():
        print(f"round folder not found: {round_dir}", file=sys.stderr)
        return 2
    prev = None
    if args.prev:
        prev = Path(args.prev)
        if not prev.is_dir():
            prev = run / "rounds" / (args.prev if args.prev.startswith("round-") else f"round-{args.prev}")
        if not (prev / "numbers.json").is_file():
            print(f"--prev {args.prev}: no numbers.json in {prev}", file=sys.stderr)
            return 2
    result = compute(run, round_dir, args.mode, prev, parse_weights(Path(args.weights) if args.weights else None))
    out = Path(args.out) if args.out else round_dir / "numbers.json"
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    out.with_suffix(".md").write_text(to_markdown(result), encoding="utf-8")
    if args.mode == "pair":
        print(f"{out}: panel verdict {result['panel_verdict']} · committees {len(result['committees'])} · collapsed {result['collapsed_committees']} · problems {len(result['problems'])}")
    elif args.mode in ("rank", "component"):
        print(f"{out}: winner by vote {result['winner']} · tie {result['tie']} · after ladder {result['winner_after_ladder']} ({result['ladder_step']}) · hard-fail {result['hard_fail_tokens']} · problems {len(result['problems'])}")
    else:
        print(f"{out}: intent median {result['metrics']['intent_median']} · problems {len(result['problems'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
