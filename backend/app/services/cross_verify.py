from typing import Any, Optional

def cross_verify_data(extractions: dict[str, Any]) -> list[dict]:
    """Cross-verify extracted data across multiple documents for consistency."""
    findings = []

    annual = extractions.get("ANNUAL_REPORT", {})
    borrowing = extractions.get("BORROWING_PROFILE", {})
    shareholding = extractions.get("SHAREHOLDING", {})
    alm = extractions.get("ALM", {})
    portfolio = extractions.get("PORTFOLIO_PERFORMANCE", {})

    # 1. Revenue vs Borrowing consistency
    revenue = _to_float(annual.get("revenue"))
    total_borrowings = _to_float(borrowing.get("total_borrowings"))
    if revenue and total_borrowings:
        ratio = total_borrowings / revenue
        if ratio > 3:
            findings.append({
                "check": "Borrowing to Revenue Ratio",
                "severity": "RED",
                "message": f"Total borrowings (₹{total_borrowings:.0f} Cr) are {ratio:.1f}x revenue (₹{revenue:.0f} Cr). Extremely high leverage.",
                "sources": ["ANNUAL_REPORT", "BORROWING_PROFILE"],
            })
        elif ratio > 1.5:
            findings.append({
                "check": "Borrowing to Revenue Ratio",
                "severity": "YELLOW",
                "message": f"Total borrowings (₹{total_borrowings:.0f} Cr) are {ratio:.1f}x revenue (₹{revenue:.0f} Cr). Elevated leverage.",
                "sources": ["ANNUAL_REPORT", "BORROWING_PROFILE"],
            })
        else:
            findings.append({
                "check": "Borrowing to Revenue Ratio",
                "severity": "GREEN",
                "message": f"Total borrowings (₹{total_borrowings:.0f} Cr) are {ratio:.1f}x revenue (₹{revenue:.0f} Cr). Acceptable level.",
                "sources": ["ANNUAL_REPORT", "BORROWING_PROFILE"],
            })

    # 2. Promoter pledge check
    pledge_pct = _to_float(shareholding.get("promoter_pledge_pct"))
    if pledge_pct is not None:
        if pledge_pct > 50:
            findings.append({
                "check": "Promoter Pledge Level",
                "severity": "RED",
                "message": f"Promoter pledge at {pledge_pct:.1f}% is critically high. Risk of forced selling.",
                "sources": ["SHAREHOLDING"],
            })
        elif pledge_pct > 20:
            findings.append({
                "check": "Promoter Pledge Level",
                "severity": "YELLOW",
                "message": f"Promoter pledge at {pledge_pct:.1f}% is elevated. Monitor for changes.",
                "sources": ["SHAREHOLDING"],
            })
        else:
            findings.append({
                "check": "Promoter Pledge Level",
                "severity": "GREEN",
                "message": f"Promoter pledge at {pledge_pct:.1f}% is within acceptable range.",
                "sources": ["SHAREHOLDING"],
            })

    # 3. ALM maturity mismatch
    total_assets_alm = _to_float(alm.get("total_assets"))
    total_liabilities_alm = _to_float(alm.get("total_liabilities"))
    net_gap = _to_float(alm.get("net_gap"))
    if total_assets_alm and total_liabilities_alm:
        gap_ratio = (net_gap or (total_assets_alm - total_liabilities_alm)) / total_assets_alm * 100
        if gap_ratio < -10:
            findings.append({
                "check": "ALM Maturity Mismatch",
                "severity": "RED",
                "message": f"Net ALM gap is {gap_ratio:.1f}% of total assets. Significant maturity mismatch.",
                "sources": ["ALM"],
            })
        elif gap_ratio < 0:
            findings.append({
                "check": "ALM Maturity Mismatch",
                "severity": "YELLOW",
                "message": f"Net ALM gap is {gap_ratio:.1f}% of total assets. Moderate maturity mismatch.",
                "sources": ["ALM"],
            })
        else:
            findings.append({
                "check": "ALM Maturity Mismatch",
                "severity": "GREEN",
                "message": f"Positive ALM gap of {gap_ratio:.1f}%. Assets adequately cover liabilities.",
                "sources": ["ALM"],
            })

    # 4. NPA vs Asset Quality
    gross_npa = _to_float(portfolio.get("gross_npa_pct"))
    net_npa = _to_float(portfolio.get("net_npa_pct"))
    if gross_npa is not None:
        if gross_npa > 10:
            findings.append({
                "check": "Asset Quality (NPA)",
                "severity": "RED",
                "message": f"Gross NPA at {gross_npa:.1f}% and Net NPA at {net_npa or 0:.1f}%. Severely stressed portfolio.",
                "sources": ["PORTFOLIO_PERFORMANCE"],
            })
        elif gross_npa > 5:
            findings.append({
                "check": "Asset Quality (NPA)",
                "severity": "YELLOW",
                "message": f"Gross NPA at {gross_npa:.1f}% and Net NPA at {net_npa or 0:.1f}%. Watch category.",
                "sources": ["PORTFOLIO_PERFORMANCE"],
            })
        else:
            findings.append({
                "check": "Asset Quality (NPA)",
                "severity": "GREEN",
                "message": f"Gross NPA at {gross_npa:.1f}%. Healthy asset quality.",
                "sources": ["PORTFOLIO_PERFORMANCE"],
            })

    # 5. Debt-Equity vs Balance Sheet
    de_ratio = _to_float(annual.get("debt_equity_ratio"))
    total_debt = _to_float(annual.get("total_debt"))
    net_worth = _to_float(annual.get("net_worth"))
    if de_ratio and total_debt and net_worth:
        calculated_de = total_debt / net_worth if net_worth > 0 else 999
        diff = abs(de_ratio - calculated_de)
        if diff > 0.5:
            findings.append({
                "check": "Debt-Equity Consistency",
                "severity": "YELLOW",
                "message": f"Reported D/E ratio ({de_ratio:.2f}) differs from calculated ({calculated_de:.2f}). Verify data.",
                "sources": ["ANNUAL_REPORT"],
            })
        else:
            findings.append({
                "check": "Debt-Equity Consistency",
                "severity": "GREEN",
                "message": f"Debt-Equity ratio ({de_ratio:.2f}) is consistent with balance sheet data.",
                "sources": ["ANNUAL_REPORT"],
            })

    # 6. Interest Coverage
    icr = _to_float(annual.get("interest_coverage_ratio"))
    if icr is not None:
        if icr < 1.5:
            findings.append({
                "check": "Interest Coverage",
                "severity": "RED",
                "message": f"Interest coverage ratio at {icr:.2f}x. Company may struggle to service debt.",
                "sources": ["ANNUAL_REPORT"],
            })
        elif icr < 2.5:
            findings.append({
                "check": "Interest Coverage",
                "severity": "YELLOW",
                "message": f"Interest coverage ratio at {icr:.2f}x. Adequate but limited buffer.",
                "sources": ["ANNUAL_REPORT"],
            })
        else:
            findings.append({
                "check": "Interest Coverage",
                "severity": "GREEN",
                "message": f"Interest coverage ratio at {icr:.2f}x. Strong debt servicing ability.",
                "sources": ["ANNUAL_REPORT"],
            })

    # 7. Current Ratio
    current_ratio = _to_float(annual.get("current_ratio"))
    if current_ratio is not None:
        if current_ratio < 1.0:
            findings.append({
                "check": "Liquidity (Current Ratio)",
                "severity": "RED",
                "message": f"Current ratio at {current_ratio:.2f}. Current liabilities exceed current assets.",
                "sources": ["ANNUAL_REPORT"],
            })
        elif current_ratio < 1.5:
            findings.append({
                "check": "Liquidity (Current Ratio)",
                "severity": "YELLOW",
                "message": f"Current ratio at {current_ratio:.2f}. Tight liquidity position.",
                "sources": ["ANNUAL_REPORT"],
            })
        else:
            findings.append({
                "check": "Liquidity (Current Ratio)",
                "severity": "GREEN",
                "message": f"Current ratio at {current_ratio:.2f}. Comfortable liquidity.",
                "sources": ["ANNUAL_REPORT"],
            })

    return findings


def _to_float(value: Any) -> Optional[float]:
    """Safely convert a value to float."""
    if value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None
