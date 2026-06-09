from typing import Any, Optional
import logging

logger = logging.getLogger(__name__)

shap_available = False
try:
    import shap
    import numpy as np
    shap_available = True
    logger.info("SHAP loaded successfully.")
except ImportError:
    logger.warning("SHAP not available. Falling back to static reasoning.")

def _get_shap_explanations(extractions: dict, mock_cibil: dict, research_findings: list, cross_verification: list):
    if not shap_available:
        return None
    try:
        annual = extractions.get("ANNUAL_REPORT", {}) or {}
        features = {
            "icr": _safe_float(annual.get("interest_coverage_ratio")) or 1.0,
            "ebitda_margin": _safe_float(annual.get("ebitda_margin")) or 10.0,
            "de_ratio": _safe_float(annual.get("debt_equity_ratio")) or 1.0,
            "net_worth": _safe_float(annual.get("net_worth")) or 100.0,
            "current_ratio": _safe_float(annual.get("current_ratio")) or 1.0,
            "cibil_cmr": mock_cibil.get("cibil_cmr_rank", 5),
            "high_risk_findings": sum(1 for f in research_findings if f.get("risk_level") == "HIGH")
        }
        
        feature_names = list(features.keys())
        feature_values = np.array([list(features.values())])
        
        def predict_fn(X):
            scores = []
            for row in X:
                s = 50 
                s += (row[0] - 1.0) * 5 
                s += (row[1] - 10.0) * 0.5 
                s -= (row[2] - 1.0) * 10 
                s += (row[3] - 100.0) * 0.05 
                s += (row[4] - 1.0) * 10 
                s -= (row[5] - 5) * 5 
                s -= row[6] * 5 
                scores.append(s)
            return np.array(scores)

        background = np.array([
            [1.0, 10.0, 1.0, 100.0, 1.0, 5, 0],
            [2.0, 15.0, 0.5, 500.0, 1.5, 3, 0],
            [0.5, 5.0, 2.0, 50.0, 0.8, 7, 2]
        ])
        
        explainer = shap.KernelExplainer(predict_fn, background)
        shap_values = explainer.shap_values(feature_values, silent=True)
        
        contributions = []
        for i, name in enumerate(feature_names):
            val = shap_values[0][i] if isinstance(shap_values, list) else shap_values[i]
            if isinstance(val, np.ndarray):
                val = val[0]
            contributions.append({"feature": name, "contribution": float(val), "value": features[name]})
            
        contributions.sort(key=lambda x: x["contribution"], reverse=True)
        
        top_pos = [c for c in contributions if c["contribution"] > 0][:2]
        top_neg = [c for c in contributions if c["contribution"] < 0]
        top_neg.sort(key=lambda x: x["contribution"])
        top_neg = top_neg[:2]
        
        pos_text = ", ".join([f"{c['feature']} ({c['value']})" for c in top_pos]) if top_pos else "None"
        neg_text = ", ".join([f"{c['feature']} ({c['value']})" for c in top_neg]) if top_neg else "None"
        
        return {
            "shap_summary": f"Top Positive Drivers: {pos_text}. Top Negative Drivers: {neg_text}.",
            "contributions": contributions
        }
    except Exception as e:
        logger.error(f"SHAP explanation failed: {e}")
        return None

def compute_credit_score(
    extractions: dict[str, Any],
    mock_cibil: dict,
    research_findings: list[dict],
    cross_verification: list[dict],
    benchmark_extractions: Optional[dict[str, Any]] = None,
) -> dict:
    """Compute Five Cs credit score. If benchmark_extractions is provided, score Capacity/Capital/Collateral relative to benchmark."""

    annual = extractions.get("ANNUAL_REPORT", {}) or {}
    shareholding = extractions.get("SHAREHOLDING", {}) or {}
    borrowing = extractions.get("BORROWING_PROFILE", {}) or {}
    benchmark_annual = (benchmark_extractions or {}).get("ANNUAL_REPORT") or {}
    benchmark_borrowing = (benchmark_extractions or {}).get("BORROWING_PROFILE") or {}

    # Character (20%) - entity-specific, no benchmark
    character_score = _score_character(mock_cibil, research_findings, shareholding)

    # Capacity (25%) - relative to benchmark when provided
    if benchmark_extractions and benchmark_annual:
        capacity_score = _score_capacity_relative(annual, benchmark_annual)
    else:
        capacity_score = _score_capacity(annual)

    # Capital (20%)
    if benchmark_extractions and benchmark_annual:
        capital_score = _score_capital_relative(annual, benchmark_annual)
    else:
        capital_score = _score_capital(annual)

    # Collateral (20%)
    if benchmark_extractions and benchmark_annual:
        collateral_score = _score_collateral_relative(annual, borrowing, benchmark_annual, benchmark_borrowing)
    else:
        collateral_score = _score_collateral(annual, borrowing)

    # Conditions (15%) - entity-specific
    conditions_score = _score_conditions(research_findings, cross_verification)

    # Weighted total
    total = (
        character_score * 0.20 +
        capacity_score * 0.25 +
        capital_score * 0.20 +
        collateral_score * 0.20 +
        conditions_score * 0.15
    )

    rating, decision = _get_rating_decision(total)

    # Benchmark Five Cs for radar (when comparing)
    benchmark_character_score = None
    benchmark_capacity_score = None
    benchmark_capital_score = None
    benchmark_collateral_score = None
    benchmark_conditions_score = None
    if benchmark_extractions and benchmark_annual:
        benchmark_capacity_score = _score_capacity(benchmark_annual)
        benchmark_capital_score = _score_capital(benchmark_annual)
        benchmark_collateral_score = _score_collateral(benchmark_annual, benchmark_borrowing)
        benchmark_character_score = 50.0  # no CIBIL for benchmark
        benchmark_conditions_score = 50.0  # no research for benchmark

    reasoning = {
        "character": _character_reasoning(character_score, mock_cibil, shareholding),
        "capacity": _capacity_reasoning(capacity_score, annual, benchmark_annual if benchmark_extractions else None),
        "capital": _capital_reasoning(capital_score, annual, benchmark_annual if benchmark_extractions else None),
        "collateral": _collateral_reasoning(collateral_score, annual, benchmark_annual if benchmark_extractions else None),
        "conditions": _conditions_reasoning(conditions_score, research_findings),
    }

    shap_data = _get_shap_explanations(extractions, mock_cibil, research_findings, cross_verification)
    if shap_data:
        reasoning["shap_explanation"] = shap_data["shap_summary"]
        reasoning["shap_contributions"] = shap_data["contributions"]

    out = {
        "character_score": round(character_score, 1),
        "capacity_score": round(capacity_score, 1),
        "capital_score": round(capital_score, 1),
        "collateral_score": round(collateral_score, 1),
        "conditions_score": round(conditions_score, 1),
        "total_score": round(total, 1),
        "rating": rating,
        "decision": decision,
        "reasoning": reasoning,
    }
    if benchmark_extractions:
        out["benchmark_character_score"] = round(benchmark_character_score, 1) if benchmark_character_score is not None else None
        out["benchmark_capacity_score"] = round(benchmark_capacity_score, 1) if benchmark_capacity_score is not None else None
        out["benchmark_capital_score"] = round(benchmark_capital_score, 1) if benchmark_capital_score is not None else None
        out["benchmark_collateral_score"] = round(benchmark_collateral_score, 1) if benchmark_collateral_score is not None else None
        out["benchmark_conditions_score"] = round(benchmark_conditions_score, 1) if benchmark_conditions_score is not None else None
    return out


def _score_character(cibil: dict, findings: list, shareholding: dict) -> float:
    score = 50.0  # base

    cmr = cibil.get("cibil_cmr_rank", 5)
    if cmr <= 2: score += 30
    elif cmr <= 4: score += 20
    elif cmr <= 6: score += 10
    else: score -= 10

    if not cibil.get("willful_defaulter", False):
        score += 10
    else:
        score -= 40

    pledge = _safe_float(shareholding.get("promoter_pledge_pct", 0))
    if pledge < 10: score += 10
    elif pledge < 30: score += 5
    elif pledge > 50: score -= 15

    neg_findings = sum(1 for f in findings if f.get("risk_level") == "HIGH")
    score -= neg_findings * 5

    return max(0, min(100, score))


def _score_relative_metric(entity_val: Optional[float], bench_val: Optional[float], higher_better: bool, points: float = 15) -> float:
    """Return delta to add to 50: positive if entity better than benchmark. higher_better=True means higher value is better."""
    if entity_val is None or bench_val is None or (bench_val == 0 and entity_val == 0):
        return 0.0
    if bench_val == 0:
        return points if entity_val > 0 and higher_better else (-points if entity_val < 0 and not higher_better else 0)
    ratio = entity_val / bench_val if bench_val else 0
    if higher_better:
        if ratio >= 1.2: return points
        if ratio >= 1.0: return points * 0.5
        if ratio >= 0.8: return -points * 0.5
        return -points
    else:
        # lower better (e.g. D/E)
        if ratio <= 0.8: return points
        if ratio <= 1.0: return points * 0.5
        if ratio <= 1.2: return -points * 0.5
        return -points


def _score_capacity_relative(annual: dict, benchmark_annual: dict) -> float:
    score = 50.0
    icr_e = _safe_float(annual.get("interest_coverage_ratio"))
    icr_b = _safe_float(benchmark_annual.get("interest_coverage_ratio"))
    score += _score_relative_metric(icr_e, icr_b, higher_better=True, points=25)
    emb_e = _safe_float(annual.get("ebitda_margin"))
    emb_b = _safe_float(benchmark_annual.get("ebitda_margin"))
    score += _score_relative_metric(emb_e, emb_b, higher_better=True, points=15)
    cfo_e = _safe_float(annual.get("cash_from_operations"))
    cfo_b = _safe_float(benchmark_annual.get("cash_from_operations"))
    if cfo_e is not None and cfo_b is not None:
        score += _score_relative_metric(cfo_e, cfo_b, higher_better=True, points=10)
    elif cfo_e is not None:
        score += 10 if cfo_e > 0 else -10
    return max(0, min(100, score))


def _score_capital_relative(annual: dict, benchmark_annual: dict) -> float:
    score = 50.0
    de_e = _safe_float(annual.get("debt_equity_ratio"))
    de_b = _safe_float(benchmark_annual.get("debt_equity_ratio"))
    score += _score_relative_metric(de_e, de_b, higher_better=False, points=25)
    nw_e = _safe_float(annual.get("net_worth"))
    nw_b = _safe_float(benchmark_annual.get("net_worth"))
    score += _score_relative_metric(nw_e, nw_b, higher_better=True, points=15)
    roe_e = _safe_float(annual.get("roe"))
    roe_b = _safe_float(benchmark_annual.get("roe"))
    score += _score_relative_metric(roe_e, roe_b, higher_better=True, points=10)
    return max(0, min(100, score))


def _score_collateral_relative(
    annual: dict, borrowing: dict, benchmark_annual: dict, benchmark_borrowing: dict
) -> float:
    score = 50.0
    ta_e = _safe_float(annual.get("total_assets"))
    td_e = _safe_float(annual.get("total_debt"))
    ta_b = _safe_float(benchmark_annual.get("total_assets"))
    td_b = _safe_float(benchmark_annual.get("total_debt"))
    cover_e = (ta_e / td_e) if (td_e and td_e > 0) else None
    cover_b = (ta_b / td_b) if (td_b and td_b > 0) else None
    score += _score_relative_metric(cover_e, cover_b, higher_better=True, points=25)
    cr_e = _safe_float(annual.get("current_ratio"))
    cr_b = _safe_float(benchmark_annual.get("current_ratio"))
    score += _score_relative_metric(cr_e, cr_b, higher_better=True, points=15)
    return max(0, min(100, score))


def _score_capacity(annual: dict) -> float:
    score = 50.0

    icr = _safe_float(annual.get("interest_coverage_ratio"))
    if icr:
        if icr > 4: score += 25
        elif icr > 2.5: score += 15
        elif icr > 1.5: score += 5
        else: score -= 15

    ebitda_margin = _safe_float(annual.get("ebitda_margin"))
    if ebitda_margin:
        if ebitda_margin > 20: score += 15
        elif ebitda_margin > 12: score += 10
        elif ebitda_margin > 5: score += 5
        else: score -= 10

    cfo = _safe_float(annual.get("cash_from_operations"))
    if cfo:
        if cfo > 0: score += 10
        else: score -= 10

    return max(0, min(100, score))


def _score_capital(annual: dict) -> float:
    score = 50.0

    de_ratio = _safe_float(annual.get("debt_equity_ratio"))
    if de_ratio is not None:
        if de_ratio < 0.5: score += 25
        elif de_ratio < 1: score += 15
        elif de_ratio < 2: score += 5
        elif de_ratio > 3: score -= 20
        else: score -= 10

    net_worth = _safe_float(annual.get("net_worth"))
    if net_worth:
        if net_worth > 5000: score += 15
        elif net_worth > 1000: score += 10
        elif net_worth > 100: score += 5

    roe = _safe_float(annual.get("roe"))
    if roe:
        if roe > 15: score += 10
        elif roe > 8: score += 5
        elif roe < 0: score -= 10

    return max(0, min(100, score))


def _score_collateral(annual: dict, borrowing: dict) -> float:
    score = 50.0

    total_assets = _safe_float(annual.get("total_assets"))
    total_debt = _safe_float(annual.get("total_debt"))
    if total_assets and total_debt:
        cover = total_assets / total_debt if total_debt > 0 else 10
        if cover > 3: score += 25
        elif cover > 2: score += 15
        elif cover > 1.5: score += 5
        else: score -= 10

    current_ratio = _safe_float(annual.get("current_ratio"))
    if current_ratio:
        if current_ratio > 2: score += 15
        elif current_ratio > 1.5: score += 10
        elif current_ratio > 1: score += 5
        else: score -= 10

    contingent = _safe_float(annual.get("contingent_liabilities"))
    if contingent and total_assets:
        ratio = contingent / total_assets
        if ratio > 0.1: score -= 10
        elif ratio > 0.05: score -= 5

    return max(0, min(100, score))


def _score_conditions(findings: list, cross_verification: list) -> float:
    score = 60.0

    high_risk = sum(1 for f in findings if f.get("risk_level") == "HIGH")
    med_risk = sum(1 for f in findings if f.get("risk_level") == "MEDIUM")
    score -= high_risk * 8
    score -= med_risk * 3

    red_flags = sum(1 for c in cross_verification if c.get("severity") == "RED")
    yellow_flags = sum(1 for c in cross_verification if c.get("severity") == "YELLOW")
    score -= red_flags * 10
    score -= yellow_flags * 3

    green_flags = sum(1 for c in cross_verification if c.get("severity") == "GREEN")
    score += green_flags * 3

    return max(0, min(100, score))


def _get_rating_decision(score: float) -> tuple[str, str]:
    if score >= 85: return ("AAA", "Approve")
    if score >= 75: return ("AA", "Approve")
    if score >= 70: return ("A", "Approve with Monitoring")
    if score >= 60: return ("BBB", "Conditional Approval")
    if score >= 55: return ("BB", "Conditional Approval")
    if score >= 40: return ("B", "Refer to Committee")
    return ("C", "Decline")


def _character_reasoning(score, cibil, shareholding):
    return f"CIBIL CMR Rank: {cibil.get('cibil_cmr_rank', 'N/A')}, Willful Defaulter: {'Yes' if cibil.get('willful_defaulter') else 'No'}, Promoter Pledge: {shareholding.get('promoter_pledge_pct', 'N/A')}%"

def _capacity_reasoning(score, annual, benchmark_annual=None):
    base = f"Interest Coverage: {annual.get('interest_coverage_ratio', 'N/A')}x, EBITDA Margin: {annual.get('ebitda_margin', 'N/A')}%, Cash from Ops: ₹{annual.get('cash_from_operations', 'N/A')} Cr"
    if benchmark_annual:
        base += f" (vs benchmark ICR: {benchmark_annual.get('interest_coverage_ratio', 'N/A')}x, EBITDA: {benchmark_annual.get('ebitda_margin', 'N/A')}%)"
    return base

def _capital_reasoning(score, annual, benchmark_annual=None):
    base = f"D/E Ratio: {annual.get('debt_equity_ratio', 'N/A')}, Net Worth: ₹{annual.get('net_worth', 'N/A')} Cr, ROE: {annual.get('roe', 'N/A')}%"
    if benchmark_annual:
        base += f" (vs benchmark D/E: {benchmark_annual.get('debt_equity_ratio', 'N/A')}, Net Worth: ₹{benchmark_annual.get('net_worth', 'N/A')} Cr)"
    return base

def _collateral_reasoning(score, annual, benchmark_annual=None):
    base = f"Total Assets: ₹{annual.get('total_assets', 'N/A')} Cr, Current Ratio: {annual.get('current_ratio', 'N/A')}, Contingent Liabilities: ₹{annual.get('contingent_liabilities', 'N/A')} Cr"
    if benchmark_annual:
        base += f" (vs benchmark assets: ₹{benchmark_annual.get('total_assets', 'N/A')} Cr, current ratio: {benchmark_annual.get('current_ratio', 'N/A')})"
    return base

def _conditions_reasoning(score, findings):
    high = sum(1 for f in findings if f.get("risk_level") == "HIGH")
    return f"High-risk findings: {high}, Total research findings: {len(findings)}"

def _safe_float(val) -> Optional[float]:
    if val is None: return None
    try: return float(val)
    except (ValueError, TypeError): return None
