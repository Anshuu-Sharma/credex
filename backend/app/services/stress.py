"""Stress testing / digital twin: apply what-if scenarios and re-run credit scoring."""
from typing import Any, Optional
import copy

from app.services.scoring import compute_credit_score


def _safe_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def _apply_revenue_shock(annual: dict, revenue_shock_pct: float) -> dict:
    """Apply revenue drop: scale revenue, EBITDA margin, CFO, and ICR."""
    out = dict(annual)
    mult = 1.0 - (revenue_shock_pct / 100.0)
    rev = _safe_float(out.get("revenue"))
    if rev is not None:
        out["revenue"] = round(rev * mult, 2)
    emb = _safe_float(out.get("ebitda_margin"))
    if emb is not None:
        margin_shock = (revenue_shock_pct / 100.0) * 0.2
        out["ebitda_margin"] = round(max(0.0, emb * (1 - margin_shock)), 2)
    cfo = _safe_float(out.get("cash_from_operations"))
    if cfo is not None:
        out["cash_from_operations"] = round(cfo * mult, 2)
    icr = _safe_float(out.get("interest_coverage_ratio"))
    if icr is not None and icr > 0:
        out["interest_coverage_ratio"] = round(max(0.1, icr * mult), 2)
    return out


def _apply_inflation_shock(annual: dict, rate_increase_bps: float) -> dict:
    """Apply interest rate rise: lower interest coverage ratio."""
    out = dict(annual)
    factor = 1.0 + (rate_increase_bps / 10000.0)
    icr = _safe_float(out.get("interest_coverage_ratio"))
    if icr is not None and icr > 0:
        out["interest_coverage_ratio"] = round(max(0.1, icr / factor), 2)
    return out


def apply_scenario(extractions: dict[str, Any], scenario: str, params: dict) -> dict[str, Any]:
    """Return a deep copy of extractions with the scenario applied."""
    out = copy.deepcopy(extractions)
    annual = out.get("ANNUAL_REPORT") or {}
    if not annual:
        return out
    if scenario == "revenue_down":
        pct = params.get("revenue_shock_pct", 10)
        out["ANNUAL_REPORT"] = _apply_revenue_shock(annual, float(pct))
    elif scenario == "inflation_up":
        bps = params.get("rate_increase_bps", 100)
        out["ANNUAL_REPORT"] = _apply_inflation_shock(annual, float(bps))
    return out


def debt_servicing_ability(capacity_score: float, interest_coverage_ratio: Optional[float]) -> dict:
    """Return label and 0-100 score for debt servicing ability."""
    if capacity_score >= 75:
        label = "Strong"
        score = min(100.0, 70.0 + (capacity_score - 75) / 2)
    elif capacity_score >= 55:
        label = "Adequate"
        score = 45.0 + (capacity_score - 55)
    elif capacity_score >= 40:
        label = "Stressed"
        score = 25.0 + (capacity_score - 40)
    else:
        label = "Weak"
        score = max(0.0, capacity_score)
    if interest_coverage_ratio is not None and interest_coverage_ratio < 1.0:
        label = "Weak"
        score = min(score, 20.0)
    return {"label": label, "score": int(round(min(100, max(0, score)), 0))}


def default_probability_band(total_score: float) -> dict:
    """Map credit score to default probability band."""
    if total_score >= 75:
        return {"label": "Low", "band": "0–2%", "description": "Low default risk"}
    if total_score >= 60:
        return {"label": "Moderate", "band": "2–8%", "description": "Moderate default risk"}
    if total_score >= 45:
        return {"label": "Elevated", "band": "8–15%", "description": "Elevated default risk"}
    if total_score >= 35:
        return {"label": "High", "band": "15–25%", "description": "High default risk"}
    return {"label": "Very High", "band": "25%+", "description": "Very high default risk"}


def build_key_insights(
    base_result: dict,
    stressed_result: dict,
    scenario: str,
    params: dict,
) -> list[dict]:
    """Build key insights: what would happen, what changed."""
    insights = []
    base_total = base_result.get("total_score") or 0
    stressed_total = stressed_result.get("total_score") or 0
    score_delta = round(float(stressed_total) - float(base_total), 1)
    base_decision = base_result.get("decision") or ""
    stressed_decision = stressed_result.get("decision") or ""

    if scenario == "revenue_down":
        pct = params.get("revenue_shock_pct", 10)
        scenario_desc = f"Revenue drops by {pct}%"
    elif scenario == "inflation_up":
        bps = params.get("rate_increase_bps", 100)
        scenario_desc = f"Interest rate rises by {bps} bps"
    else:
        scenario_desc = "Stressed scenario"

    if score_delta < 0:
        insights.append({
            "type": "summary",
            "title": "What would happen",
            "detail": f"Under {scenario_desc}, the credit score would fall by {abs(score_delta):.1f} points to {stressed_total:.1f}/100. Debt servicing ability and default risk would deteriorate accordingly.",
            "direction": "worse",
        })
    elif score_delta > 0:
        insights.append({
            "type": "summary",
            "title": "What would happen",
            "detail": f"Under {scenario_desc}, the credit score would improve by {score_delta:.1f} points. This scenario is favourable to the entity.",
            "direction": "better",
        })
    else:
        insights.append({
            "type": "summary",
            "title": "What would happen",
            "detail": f"Under {scenario_desc}, the credit score would remain unchanged at {base_total:.1f}/100.",
            "direction": "neutral",
        })

    insights.append({
        "type": "score_change",
        "title": "Credit score impact",
        "detail": f"Base score {base_total:.1f} → Stressed score {stressed_total:.1f} ({score_delta:+.1f})",
        "direction": "worse" if score_delta < 0 else ("better" if score_delta > 0 else "neutral"),
    })

    if base_decision != stressed_decision:
        insights.append({
            "type": "decision_change",
            "title": "Recommendation change",
            "detail": f"Recommendation would move from «{base_decision}» to «{stressed_decision}» under stress.",
            "direction": "worse" if score_delta < 0 else "better",
        })

    pillars = [
        ("character_score", "Character"),
        ("capacity_score", "Capacity"),
        ("capital_score", "Capital"),
        ("collateral_score", "Collateral"),
        ("conditions_score", "Conditions"),
    ]
    deltas = []
    for key, label in pillars:
        b = base_result.get(key)
        s = stressed_result.get(key)
        if b is not None and s is not None:
            d = round(float(s) - float(b), 1)
            if d != 0:
                deltas.append((label, d, float(s)))
    deltas.sort(key=lambda x: x[1])
    if deltas:
        worst = deltas[0]
        insights.append({
            "type": "pillar_impact",
            "title": "Biggest impact",
            "detail": f"{worst[0]} is most affected (stressed score: {worst[2]:.1f}, {worst[1]:+.1f} vs base). Capacity and Capital typically drive stress from revenue or rate shocks.",
            "direction": "worse" if worst[1] < 0 else "better",
        })

    return insights


def run_stress_test(
    base_extractions: dict[str, Any],
    mock_cibil: dict,
    research_findings: list[dict],
    cross_verification: list[dict],
    scenario: str,
    params: dict,
) -> dict:
    """Run base score and stressed score; return base, stressed, debt servicing, default prob, insights."""
    base_result = compute_credit_score(
        base_extractions, mock_cibil, research_findings, cross_verification
    )
    stressed_extractions = apply_scenario(base_extractions, scenario, params)
    stressed_result = compute_credit_score(
        stressed_extractions, mock_cibil, research_findings, cross_verification
    )
    capacity = stressed_result.get("capacity_score")
    annual_stressed = stressed_extractions.get("ANNUAL_REPORT") or {}
    icr = _safe_float(annual_stressed.get("interest_coverage_ratio"))
    debt_servicing = debt_servicing_ability(float(capacity or 50), icr)
    total = stressed_result.get("total_score") or 0
    default_prob = default_probability_band(float(total))
    key_insights = build_key_insights(base_result, stressed_result, scenario, params)

    def snapshot(score_dict: dict) -> dict:
        return {
            "total_score": score_dict.get("total_score"),
            "rating": score_dict.get("rating"),
            "decision": score_dict.get("decision"),
            "character_score": score_dict.get("character_score"),
            "capacity_score": score_dict.get("capacity_score"),
            "capital_score": score_dict.get("capital_score"),
            "collateral_score": score_dict.get("collateral_score"),
            "conditions_score": score_dict.get("conditions_score"),
        }

    stressed_snapshot = snapshot(stressed_result)
    stressed_snapshot["debt_servicing_ability"] = debt_servicing
    stressed_snapshot["default_probability"] = default_prob

    return {
        "base": snapshot(base_result),
        "stressed": stressed_snapshot,
        "scenario": scenario,
        "scenario_params": params,
        "scenario_label": _scenario_label(scenario, params),
        "key_insights": key_insights,
    }


def _scenario_label(scenario: str, params: dict) -> str:
    if scenario == "revenue_down":
        return f"Revenue down {params.get('revenue_shock_pct', 10)}%"
    if scenario == "inflation_up":
        return f"Rate up {params.get('rate_increase_bps', 100)} bps"
    return "Custom scenario"


def run_stress_test_cumulative(
    base_extractions: dict[str, Any],
    mock_cibil: dict,
    research_findings: list[dict],
    cross_verification: list[dict],
    scenarios: list[tuple[str, dict]],
) -> dict:
    """
    Apply all scenarios in sequence (each on top of the previous) and return one combined stressed result.
    scenarios: list of (scenario, params) e.g. [("revenue_down", {"revenue_shock_pct": 10}), ("inflation_up", {"rate_increase_bps": 100})]
    """
    if not scenarios:
        return run_stress_test(
            base_extractions, mock_cibil, research_findings, cross_verification,
            "revenue_down", {"revenue_shock_pct": 10},
        )
    base_result = compute_credit_score(
        base_extractions, mock_cibil, research_findings, cross_verification
    )
    current = base_extractions
    labels = []
    for scenario, params in scenarios:
        current = apply_scenario(current, scenario, params)
        labels.append(_scenario_label(scenario, params))
    stressed_result = compute_credit_score(
        current, mock_cibil, research_findings, cross_verification
    )
    annual_stressed = current.get("ANNUAL_REPORT") or {}
    capacity = stressed_result.get("capacity_score")
    icr = _safe_float(annual_stressed.get("interest_coverage_ratio"))
    debt_servicing = debt_servicing_ability(float(capacity or 50), icr)
    total = stressed_result.get("total_score") or 0
    default_prob = default_probability_band(float(total))
    combined_params = {"_labels": labels}
    key_insights = build_key_insights(
        base_result, stressed_result, "cumulative", combined_params
    )
    scenario_label_combined = "Cumulative: " + ", ".join(labels)

    def snapshot(score_dict: dict) -> dict:
        return {
            "total_score": score_dict.get("total_score"),
            "rating": score_dict.get("rating"),
            "decision": score_dict.get("decision"),
            "character_score": score_dict.get("character_score"),
            "capacity_score": score_dict.get("capacity_score"),
            "capital_score": score_dict.get("capital_score"),
            "collateral_score": score_dict.get("collateral_score"),
            "conditions_score": score_dict.get("conditions_score"),
        }

    stressed_snapshot = snapshot(stressed_result)
    stressed_snapshot["debt_servicing_ability"] = debt_servicing
    stressed_snapshot["default_probability"] = default_prob

    base_t = base_result.get("total_score") or 0
    stressed_t = stressed_result.get("total_score") or 0
    cum_direction = "worse" if stressed_t < base_t else ("better" if stressed_t > base_t else "neutral")
    summary_insight = {
        "type": "summary",
        "title": "Cumulative impact",
        "detail": f"With all {len(scenarios)} scenario(s) applied in sequence, the credit score moves from {base_t:.1f} to {stressed_t:.1f}. "
        + scenario_label_combined + ".",
        "direction": cum_direction,
    }
    if key_insights and key_insights[0]["type"] == "summary":
        key_insights = [summary_insight] + key_insights[1:]
    else:
        key_insights = [summary_insight] + key_insights

    return {
        "base": snapshot(base_result),
        "stressed": stressed_snapshot,
        "scenario": "cumulative",
        "scenario_params": combined_params,
        "scenario_label": scenario_label_combined,
        "key_insights": key_insights,
    }
