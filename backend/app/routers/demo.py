from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.entity import Entity
from app.models.document import Document
from app.models.extraction import Extraction
from app.models.analysis import ResearchFinding, CreditScore, Report

router = APIRouter(prefix="/api/demo", tags=["demo"])


# ── Sample entity definitions ────────────────────────────────────

DEMO_ENTITIES = [
    # ── 1. Reliance Industries ────────────────────────────────────
    {
        "entity": {
            "company_name": "Reliance Industries Ltd",
            "cin": "L17110MH1973PLC019786",
            "pan": "AAACR5055K",
            "sector": "Oil & Gas",
            "incorporation_date": "1973-05-08",
            "annual_turnover": 9740.0,
            "loan_type": "Term Loan",
            "loan_amount": 2500.0,
            "loan_tenure_months": 120,
            "interest_rate": 8.75,
            "status": "completed",
        },
        "documents": [
            {"original_filename": "RIL_ALM_Q3_FY25.pdf", "file_path": "demo/ril_alm.pdf", "doc_type": "ALM", "classified_type": "ALM", "classification_confidence": 0.96, "classification_reasoning": "Asset-liability maturity schedule with gap analysis", "is_approved": True, "page_count": 5},
            {"original_filename": "RIL_Shareholding_Dec2024.pdf", "file_path": "demo/ril_sh.pdf", "doc_type": "SHAREHOLDING", "classified_type": "SHAREHOLDING", "classification_confidence": 0.98, "classification_reasoning": "Shareholding pattern per SEBI format", "is_approved": True, "page_count": 4},
            {"original_filename": "RIL_Borrowing_FY25.pdf", "file_path": "demo/ril_bp.pdf", "doc_type": "BORROWING_PROFILE", "classified_type": "BORROWING_PROFILE", "classification_confidence": 0.93, "classification_reasoning": "Debt schedule with facility-wise breakdowns", "is_approved": True, "page_count": 6},
            {"original_filename": "RIL_Annual_Report_FY24.pdf", "file_path": "demo/ril_ar.pdf", "doc_type": "ANNUAL_REPORT", "classified_type": "ANNUAL_REPORT", "classification_confidence": 0.99, "classification_reasoning": "Complete annual report with financials, MD&A and auditor report", "is_approved": True, "page_count": 280},
            {"original_filename": "RIL_Portfolio_Q3_FY25.pdf", "file_path": "demo/ril_pp.pdf", "doc_type": "PORTFOLIO_PERFORMANCE", "classified_type": "PORTFOLIO_PERFORMANCE", "classification_confidence": 0.90, "classification_reasoning": "Portfolio quality metrics and sector exposure", "is_approved": True, "page_count": 7},
        ],
        "extractions": [
            {"schema_name": "ALM Statement", "doc_idx": 0, "extracted_data": {"reporting_date": "December 2024", "maturity_buckets": [{"range": "1-30 days", "assets": 1850.0, "liabilities": 1600.0, "gap": 250.0}, {"range": "31-90 days", "assets": 2400.0, "liabilities": 2100.0, "gap": 300.0}, {"range": "91-180 days", "assets": 3100.0, "liabilities": 2800.0, "gap": 300.0}, {"range": "181-365 days", "assets": 4500.0, "liabilities": 4200.0, "gap": 300.0}, {"range": "1-3 years", "assets": 12000.0, "liabilities": 10500.0, "gap": 1500.0}, {"range": "3-5 years", "assets": 9800.0, "liabilities": 8200.0, "gap": 1600.0}, {"range": "Over 5 years", "assets": 18000.0, "liabilities": 14500.0, "gap": 3500.0}], "total_assets": 51650.0, "total_liabilities": 43900.0, "net_gap": 7750.0, "gap_to_total_assets_ratio": 15.0}, "confidence": 0.90},
            {"schema_name": "Shareholding Pattern", "doc_idx": 1, "extracted_data": {"reporting_quarter": "Q3 FY2025", "promoter_holding_pct": 50.33, "fii_holding_pct": 23.15, "dii_holding_pct": 14.82, "public_holding_pct": 11.70, "promoter_pledge_pct": 0.0, "top_shareholders": [{"name": "Mukesh D. Ambani (Family Trust)", "pct": 50.33}, {"name": "Life Insurance Corporation", "pct": 5.21}, {"name": "SBI Mutual Fund", "pct": 3.89}, {"name": "Vanguard Group", "pct": 2.12}, {"name": "BlackRock Inc", "pct": 1.85}], "total_shares": 6766000000}, "confidence": 0.95},
            {"schema_name": "Borrowing Profile", "doc_idx": 2, "extracted_data": {"total_borrowings": 3100.0, "long_term_debt": 2200.0, "short_term_debt": 900.0, "facilities": [{"lender": "State Bank of India", "type": "Term Loan", "sanctioned_amount": 1200.0, "outstanding": 980.0, "utilization_pct": 81.7}, {"lender": "HDFC Bank", "type": "Working Capital", "sanctioned_amount": 600.0, "outstanding": 485.0, "utilization_pct": 80.8}, {"lender": "ICICI Bank", "type": "Term Loan", "sanctioned_amount": 800.0, "outstanding": 680.0, "utilization_pct": 85.0}, {"lender": "Bond Holders", "type": "NCD", "sanctioned_amount": 500.0, "outstanding": 500.0, "utilization_pct": 100.0}, {"lender": "Axis Bank", "type": "CC/OD", "sanctioned_amount": 500.0, "outstanding": 455.0, "utilization_pct": 91.0}], "weighted_avg_cost": 8.1}, "confidence": 0.89},
            {"schema_name": "Annual Report Financials", "doc_idx": 3, "extracted_data": {"fiscal_year": "FY2024", "revenue": 9740.0, "ebitda": 1780.0, "ebitda_margin": 18.3, "pat": 790.0, "total_assets": 15200.0, "net_worth": 5200.0, "total_debt": 3100.0, "cash_from_operations": 1420.0, "current_ratio": 1.52, "debt_equity_ratio": 0.60, "interest_coverage_ratio": 7.2, "roe": 15.2, "roce": 18.8, "auditor_opinion": "Unqualified", "contingent_liabilities": 480.0}, "confidence": 0.93},
            {"schema_name": "Portfolio Performance", "doc_idx": 4, "extracted_data": {"reporting_date": "December 2024", "gross_npa_pct": 1.2, "net_npa_pct": 0.4, "provision_coverage_ratio": 82.5, "total_advances": 48000.0, "sector_exposure": [{"sector": "Petrochemicals", "amount": 14400.0, "percentage": 30.0}, {"sector": "Refining", "amount": 12000.0, "percentage": 25.0}, {"sector": "Retail", "amount": 9600.0, "percentage": 20.0}, {"sector": "Telecom", "amount": 7200.0, "percentage": 15.0}, {"sector": "Others", "amount": 4800.0, "percentage": 10.0}], "restructured_assets": 45.0, "write_offs": 8.2}, "confidence": 0.85},
        ],
        "research": [
            {"category": "news", "title": "Reliance posts record quarterly revenue", "summary": "Reliance Industries reported INR 2.44 lakh crore revenue in Q3 FY2025, up 16% YoY driven by Jio and Retail segments.", "source_url": "Economic Times", "sentiment_score": 0.8, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "news", "title": "Jio subscriber base crosses 500 million", "summary": "Reliance Jio crossed 500 million subscribers marking its dominance in Indian telecom with ARPU improvement to INR 203.", "source_url": "LiveMint", "sentiment_score": 0.7, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "rating", "title": "Moody's affirms Baa2 rating with stable outlook", "summary": "Moody's affirmed Reliance Industries' Baa2 issuer rating with stable outlook citing diversified business profile and strong cash generation.", "source_url": "Moody's", "sentiment_score": 0.6, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "regulatory", "title": "Windfall tax on crude production", "summary": "India's windfall tax on crude production continues to impact upstream margins, though impact is limited given RIL's diversified revenue base.", "source_url": "Reuters", "sentiment_score": -0.2, "sentiment_label": "neutral", "risk_level": "LOW"},
            {"category": "news", "title": "Global refining margins under pressure", "summary": "Global refining margins have compressed due to new capacity additions in Middle East and Asia, posing medium-term risk to O2C segment.", "source_url": "Bloomberg", "sentiment_score": -0.4, "sentiment_label": "negative", "risk_level": "MEDIUM"},
            {"category": "litigation", "title": "KG-D6 gas arbitration settled", "summary": "Long-pending KG-D6 gas dispute with the government resolved after Supreme Court ruling. No material financial impact expected.", "source_url": "eCourts", "sentiment_score": 0.1, "sentiment_label": "neutral", "risk_level": "LOW"},
        ],
        "credit_score": {
            "character_score": 92.0, "capacity_score": 90.0, "capital_score": 85.0, "collateral_score": 88.0, "conditions_score": 82.0,
            "total_score": 88.0, "rating": "AAA", "decision": "Approve",
            "reasoning": {
                "character": "CIBIL CMR Rank: 1, No willful default history. Promoter Mukesh Ambani holds 50.33% with zero pledge. Tata-level governance standards with independent board oversight.",
                "capacity": "Interest Coverage Ratio of 7.2x is very strong. EBITDA margin at 18.3% with INR 1420 Cr operating cash flow. Diversified revenue across petrochemicals, refining, retail, and telecom reduces concentration risk.",
                "capital": "D/E ratio of 0.60 is conservative for the sector. Net worth of INR 5200 Cr with ROE of 15.2% and ROCE of 18.8%. Strong retained earnings history.",
                "collateral": "Total assets of INR 15200 Cr provide excellent coverage. Current ratio of 1.52 indicates healthy liquidity. Asset base is diversified across multiple business verticals.",
                "conditions": "Oil & Gas sector faces global refining margin pressure, but RIL's diversification into telecom and retail provides strong counter-cyclical cushion. Windfall tax impact is manageable.",
            },
        },
        "report_sections": {
            "executive_summary": "Reliance Industries Ltd demonstrates exceptional creditworthiness with a diversified conglomerate structure spanning petrochemicals, refining, retail, and digital services. The company's AAA rating reflects its dominant market position, strong cash flow generation of INR 1420 Cr from operations, conservative leverage with D/E of 0.60, and visionary leadership under Mukesh Ambani. The recommended credit decision is unconditional approval of the INR 2500 Cr term loan facility.",
            "company_overview": "Incorporated in 1973, Reliance Industries is India's largest private sector company by market capitalization and revenue. The conglomerate operates across Oil-to-Chemicals (O2C), Jio Platforms (telecom and digital), Reliance Retail, and new energy ventures. With annual revenue of INR 9740 Cr and a workforce exceeding 3.6 lakh employees, RIL is a systemically important enterprise in the Indian economy.",
            "financial_analysis": "RIL's FY2024 financials demonstrate robust performance: revenue of INR 9740 Cr with EBITDA of INR 1780 Cr (18.3% margin). PAT stood at INR 790 Cr. The balance sheet remains healthy with total assets of INR 15200 Cr and net worth of INR 5200 Cr. Key ratios are strong — current ratio 1.52, interest coverage 7.2x, ROE 15.2%, ROCE 18.8%. Auditor has issued an unqualified opinion.",
            "borrowing_profile": "Total borrowings stand at INR 3100 Cr with a weighted average cost of 8.1%. The debt profile is well-diversified across SBI, HDFC Bank, ICICI Bank, and NCD holders. Long-term debt constitutes 71% of total borrowings, indicating a stable funding structure. All credit facilities show healthy utilization rates between 80-100%.",
            "shareholding_analysis": "Promoter holding stands at 50.33% with zero pledge — a strong positive signal. FII holding of 23.15% reflects global investor confidence. DII at 14.82% with LIC and SBI MF among top shareholders. The concentrated promoter ownership with zero encumbrance provides stability and alignment of interests.",
            "asset_liability_management": "The ALM profile shows positive gaps across all maturity buckets with a cumulative net gap of INR 7750 Cr (15% of total assets). Short-term liquidity is well-managed with positive gaps in 1-30 day and 31-90 day buckets. The long-term structure shows increasing positive gaps, indicating no structural ALM mismatch.",
            "portfolio_quality": "Portfolio quality metrics are healthy with gross NPA at 1.2% and net NPA at 0.4%. Provision coverage ratio of 82.5% provides adequate buffer. Sector diversification across petrochemicals (30%), refining (25%), retail (20%), and telecom (15%) reduces concentration risk. Restructured assets at INR 45 Cr are minimal.",
            "credit_score_assessment": "The Five Cs analysis yields a total credit score of 88/100 (AAA rating). Character (92/100) is exceptional given zero promoter pledge and strong governance. Capacity (90/100) reflects superior debt servicing ability. Capital (85/100) shows conservative leverage. Collateral (88/100) indicates excellent asset coverage. Conditions (82/100) account for sectoral tailwinds balanced by global margin pressures.",
            "cross_verification_findings": "Cross-verification of financial data across documents shows high consistency. Revenue figures in annual report match with segment-wise data. Debt figures in borrowing profile align with balance sheet disclosures. Shareholding data matches BSE filings. No material discrepancies identified.",
            "research_findings": "Secondary research is predominantly positive. Moody's Baa2 rating with stable outlook confirms international credit standing. Record quarterly revenue and Jio's 500M subscriber milestone indicate growth momentum. Key risks include global refining margin compression and windfall tax, both assessed as manageable given diversification.",
            "swot_analysis": "Strengths: Market-leading positions across verticals, strong cash generation, visionary leadership, zero promoter pledge. Weaknesses: High capex requirements for new energy transition, dependence on O2C for near-term profits. Opportunities: 5G monetization via Jio, retail expansion in Tier 2/3 cities, green hydrogen initiative. Threats: Global refining overcapacity, regulatory changes in telecom, competitive intensity in retail.",
            "recommendation": "APPROVED. Reliance Industries qualifies for unconditional approval of the INR 2500 Cr term loan over 120 months at 8.75% interest rate. The company's diversified revenue streams, strong promoter backing, conservative leverage, and dominant market positions across verticals make it an exemplary credit. No special conditions or enhanced monitoring required.",
        },
    },
    # ── 2. Infosys Limited ────────────────────────────────────────
    {
        "entity": {
            "company_name": "Infosys Limited",
            "cin": "L85110KA1981PLC013115",
            "pan": "AAACI1195H",
            "sector": "Information Technology",
            "incorporation_date": "1981-07-02",
            "annual_turnover": 1620.0,
            "loan_type": "Working Capital",
            "loan_amount": 200.0,
            "loan_tenure_months": 36,
            "interest_rate": 7.5,
            "status": "completed",
        },
        "documents": [
            {"original_filename": "Infosys_ALM_Q3_FY25.pdf", "file_path": "demo/infy_alm.pdf", "doc_type": "ALM", "classified_type": "ALM", "classification_confidence": 0.94, "classification_reasoning": "Asset-liability gap analysis with maturity buckets", "is_approved": True, "page_count": 3},
            {"original_filename": "Infosys_Shareholding_Dec2024.pdf", "file_path": "demo/infy_sh.pdf", "doc_type": "SHAREHOLDING", "classified_type": "SHAREHOLDING", "classification_confidence": 0.97, "classification_reasoning": "SEBI-format shareholding pattern", "is_approved": True, "page_count": 3},
            {"original_filename": "Infosys_Borrowing_FY25.pdf", "file_path": "demo/infy_bp.pdf", "doc_type": "BORROWING_PROFILE", "classified_type": "BORROWING_PROFILE", "classification_confidence": 0.91, "classification_reasoning": "Minimal debt schedule — near zero-debt company", "is_approved": True, "page_count": 2},
            {"original_filename": "Infosys_Annual_Report_FY24.pdf", "file_path": "demo/infy_ar.pdf", "doc_type": "ANNUAL_REPORT", "classified_type": "ANNUAL_REPORT", "classification_confidence": 0.99, "classification_reasoning": "Full annual report with financial statements and notes", "is_approved": True, "page_count": 220},
            {"original_filename": "Infosys_Portfolio_Q3_FY25.pdf", "file_path": "demo/infy_pp.pdf", "doc_type": "PORTFOLIO_PERFORMANCE", "classified_type": "PORTFOLIO_PERFORMANCE", "classification_confidence": 0.87, "classification_reasoning": "Client portfolio and revenue concentration data", "is_approved": True, "page_count": 5},
        ],
        "extractions": [
            {"schema_name": "ALM Statement", "doc_idx": 0, "extracted_data": {"reporting_date": "December 2024", "maturity_buckets": [{"range": "1-30 days", "assets": 620.0, "liabilities": 280.0, "gap": 340.0}, {"range": "31-90 days", "assets": 450.0, "liabilities": 210.0, "gap": 240.0}, {"range": "91-180 days", "assets": 380.0, "liabilities": 150.0, "gap": 230.0}, {"range": "181-365 days", "assets": 520.0, "liabilities": 180.0, "gap": 340.0}, {"range": "1-3 years", "assets": 280.0, "liabilities": 100.0, "gap": 180.0}, {"range": "3-5 years", "assets": 150.0, "liabilities": 50.0, "gap": 100.0}, {"range": "Over 5 years", "assets": 200.0, "liabilities": 30.0, "gap": 170.0}], "total_assets": 2600.0, "total_liabilities": 1000.0, "net_gap": 1600.0, "gap_to_total_assets_ratio": 61.5}, "confidence": 0.88},
            {"schema_name": "Shareholding Pattern", "doc_idx": 1, "extracted_data": {"reporting_quarter": "Q3 FY2025", "promoter_holding_pct": 14.78, "fii_holding_pct": 35.42, "dii_holding_pct": 33.65, "public_holding_pct": 16.15, "promoter_pledge_pct": 0.0, "top_shareholders": [{"name": "Nandan Nilekani (Founder)", "pct": 2.01}, {"name": "Salil Parekh (CEO)", "pct": 0.05}, {"name": "Vanguard Group", "pct": 4.82}, {"name": "BlackRock Inc", "pct": 3.91}, {"name": "LIC of India", "pct": 5.44}], "total_shares": 4150000000}, "confidence": 0.94},
            {"schema_name": "Borrowing Profile", "doc_idx": 2, "extracted_data": {"total_borrowings": 12.0, "long_term_debt": 0.0, "short_term_debt": 12.0, "facilities": [{"lender": "ICICI Bank", "type": "CC/OD", "sanctioned_amount": 50.0, "outstanding": 12.0, "utilization_pct": 24.0}], "weighted_avg_cost": 6.8}, "confidence": 0.92},
            {"schema_name": "Annual Report Financials", "doc_idx": 3, "extracted_data": {"fiscal_year": "FY2024", "revenue": 1620.0, "ebitda": 440.0, "ebitda_margin": 27.2, "pat": 280.0, "total_assets": 1950.0, "net_worth": 820.0, "total_debt": 12.0, "cash_from_operations": 310.0, "current_ratio": 2.85, "debt_equity_ratio": 0.01, "interest_coverage_ratio": 95.0, "roe": 34.1, "roce": 38.5, "auditor_opinion": "Unqualified", "contingent_liabilities": 35.0}, "confidence": 0.95},
            {"schema_name": "Portfolio Performance", "doc_idx": 4, "extracted_data": {"reporting_date": "December 2024", "gross_npa_pct": 0.0, "net_npa_pct": 0.0, "provision_coverage_ratio": 100.0, "total_advances": 0.0, "sector_exposure": [{"sector": "Financial Services", "amount": 486.0, "percentage": 30.0}, {"sector": "Retail & CPG", "amount": 324.0, "percentage": 20.0}, {"sector": "Manufacturing", "amount": 243.0, "percentage": 15.0}, {"sector": "Hi-Tech", "amount": 243.0, "percentage": 15.0}, {"sector": "Others", "amount": 324.0, "percentage": 20.0}], "restructured_assets": 0.0, "write_offs": 0.0}, "confidence": 0.80},
        ],
        "research": [
            {"category": "news", "title": "Infosys wins $2B mega deal with European bank", "summary": "Infosys secured a landmark $2 billion deal for digital transformation of a top European bank, its largest deal in FY25.", "source_url": "Economic Times", "sentiment_score": 0.9, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "rating", "title": "CRISIL reaffirms AAA rating", "summary": "CRISIL reaffirmed AAA rating for Infosys citing near-zero debt, industry-leading margins, and strong free cash flow generation.", "source_url": "CRISIL", "sentiment_score": 0.7, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "news", "title": "AI-first strategy driving margin expansion", "summary": "Infosys' AI-first platform strategy is delivering efficiency gains, with AI-led automation contributing 150bps to operating margin improvement.", "source_url": "LiveMint", "sentiment_score": 0.6, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "regulatory", "title": "US H-1B visa policy uncertainty", "summary": "Potential tightening of H-1B visa policies in the US could increase onsite delivery costs for Indian IT firms.", "source_url": "Reuters", "sentiment_score": -0.3, "sentiment_label": "negative", "risk_level": "MEDIUM"},
            {"category": "news", "title": "Client spending cautiousness in discretionary IT", "summary": "Enterprise clients continue to delay discretionary technology spends amid macro uncertainty, impacting near-term deal volumes.", "source_url": "Bloomberg", "sentiment_score": -0.3, "sentiment_label": "negative", "risk_level": "MEDIUM"},
        ],
        "credit_score": {
            "character_score": 95.0, "capacity_score": 92.0, "capital_score": 90.0, "collateral_score": 85.0, "conditions_score": 88.0,
            "total_score": 91.0, "rating": "AAA", "decision": "Approve",
            "reasoning": {
                "character": "Near-zero debt company with pristine credit history. Founders' legacy and professional management under Salil Parekh. Zero promoter pledge with institutional-dominated shareholding (FII 35.42%, DII 33.65%).",
                "capacity": "Exceptional debt servicing — interest coverage ratio of 95x is among the highest in corporate India. EBITDA margin of 27.2% with INR 310 Cr operating cash flow. Virtually no debt servicing obligations.",
                "capital": "D/E ratio of 0.01 makes Infosys effectively a zero-debt company. Net worth of INR 820 Cr with outstanding ROE of 34.1% and ROCE of 38.5%. Consistent dividend payouts and share buybacks.",
                "collateral": "Total assets of INR 1950 Cr with current ratio of 2.85 indicating strong liquidity. Large cash reserves on balance sheet. Contingent liabilities of INR 35 Cr are immaterial.",
                "conditions": "IT sector faces near-term headwinds from discretionary spend slowdown and H-1B uncertainty. However, AI-driven demand and digital transformation mega-deals provide strong medium-term visibility.",
            },
        },
        "report_sections": {
            "executive_summary": "Infosys Limited exhibits the highest creditworthiness with a near-zero debt profile, industry-leading margins of 27.2%, and exceptional free cash flow generation. The AAA rating reflects the company's dominant position in global IT services, pristine balance sheet with D/E of 0.01, and consistent shareholder returns. Unconditional approval recommended for the INR 200 Cr working capital facility.",
            "company_overview": "Infosys is India's second-largest IT services company, founded in 1981 by N.R. Narayana Murthy and co-founders. Headquartered in Bengaluru, the company serves 1800+ clients across 56 countries with a workforce of 3.2 lakh employees. Revenue streams span digital transformation, cloud, cybersecurity, and AI/ML consulting.",
            "financial_analysis": "FY2024 financials are exceptional: revenue INR 1620 Cr with EBITDA of INR 440 Cr (27.2% margin). PAT of INR 280 Cr. Balance sheet is fortress-like — total assets INR 1950 Cr, net worth INR 820 Cr, total debt merely INR 12 Cr. ROE of 34.1% and ROCE of 38.5% are among sector-best. Auditor issued unqualified opinion.",
            "borrowing_profile": "Infosys operates as a near-zero debt company with total borrowings of only INR 12 Cr against a single CC/OD facility with ICICI Bank (sanctioned INR 50 Cr, 24% utilized). Weighted average cost of debt at 6.8% is academic given the minimal outstanding. The company funds operations entirely through internal accruals.",
            "shareholding_analysis": "Unique ownership structure — low promoter holding (14.78%) but heavily institutional. FII at 35.42% and DII at 33.65% signal strong global and domestic institutional confidence. Zero promoter pledge. Top shareholders include Vanguard, BlackRock, and LIC — a sign of highest governance standards.",
            "asset_liability_management": "Extremely healthy ALM with positive gaps across all buckets and net gap of INR 1600 Cr (61.5% of total assets). The company has far more assets than liabilities at every maturity point, reflecting its cash-rich, low-debt business model. No ALM risk whatsoever.",
            "portfolio_quality": "As a services company, traditional NPA metrics are not applicable. Client concentration is well-diversified: Financial Services (30%), Retail & CPG (20%), Manufacturing (15%), Hi-Tech (15%), Others (20%). No restructured assets or write-offs. Long-term contracts with Fortune 500 clients provide revenue stability.",
            "credit_score_assessment": "Total credit score of 91/100 (AAA) — among the highest possible. Character (95) reflects pristine governance and zero debt history. Capacity (92) demonstrates unmatched debt servicing ability. Capital (90) shows fortress balance sheet. Collateral (85) reflects strong liquidity. Conditions (88) account for sectoral headwinds balanced by AI-driven growth.",
            "cross_verification_findings": "All financial data cross-verified with complete consistency. Revenue matches segment-wise filings on BSE. Debt figures in borrowing profile match balance sheet. Shareholding aligns with quarterly SEBI filings. Audit opinion is clean. No discrepancies found.",
            "research_findings": "Research is overwhelmingly positive. CRISIL AAA rating reaffirmed. $2B mega deal win validates competitive positioning. AI-first strategy drives margin expansion. Monitored risks include H-1B visa policy uncertainty and discretionary IT spending slowdown — both assessed as short-term and manageable.",
            "swot_analysis": "Strengths: Near-zero debt, industry-best margins, strong brand, global client base, AI-first strategy. Weaknesses: Revenue concentration in US (62%), attrition management, rupee appreciation risk. Opportunities: AI/ML consulting boom, cloud migration wave, client vendor consolidation favoring large players. Threats: H-1B visa restrictions, discretionary spend delays, intense competition from Accenture and TCS.",
            "recommendation": "APPROVED. Infosys qualifies for unconditional approval of the INR 200 Cr working capital facility over 36 months at 7.5%. The company's near-zero debt profile, exceptional cash generation, and AAA credit rating make it among the lowest-risk borrowers in India. No conditions or monitoring required.",
        },
    },
    # ── 3. Adani Green Energy ─────────────────────────────────────
    {
        "entity": {
            "company_name": "Adani Green Energy Ltd",
            "cin": "L40106GJ2015PLC082007",
            "pan": "AANCA4325M",
            "sector": "Renewable Energy",
            "incorporation_date": "2015-01-23",
            "annual_turnover": 105.0,
            "loan_type": "Project Finance",
            "loan_amount": 800.0,
            "loan_tenure_months": 180,
            "interest_rate": 9.25,
            "status": "completed",
        },
        "documents": [
            {"original_filename": "AGEL_ALM_Q3_FY25.pdf", "file_path": "demo/agel_alm.pdf", "doc_type": "ALM", "classified_type": "ALM", "classification_confidence": 0.93, "classification_reasoning": "Asset-liability maturity analysis for project finance", "is_approved": True, "page_count": 4},
            {"original_filename": "AGEL_Shareholding_Dec2024.pdf", "file_path": "demo/agel_sh.pdf", "doc_type": "SHAREHOLDING", "classified_type": "SHAREHOLDING", "classification_confidence": 0.96, "classification_reasoning": "Quarterly shareholding pattern per SEBI norms", "is_approved": True, "page_count": 3},
            {"original_filename": "AGEL_Borrowing_FY25.pdf", "file_path": "demo/agel_bp.pdf", "doc_type": "BORROWING_PROFILE", "classified_type": "BORROWING_PROFILE", "classification_confidence": 0.90, "classification_reasoning": "Project finance facilities and debt schedule", "is_approved": True, "page_count": 8},
            {"original_filename": "AGEL_Annual_Report_FY24.pdf", "file_path": "demo/agel_ar.pdf", "doc_type": "ANNUAL_REPORT", "classified_type": "ANNUAL_REPORT", "classification_confidence": 0.98, "classification_reasoning": "Annual report with consolidated financials", "is_approved": True, "page_count": 160},
            {"original_filename": "AGEL_Portfolio_Q3_FY25.pdf", "file_path": "demo/agel_pp.pdf", "doc_type": "PORTFOLIO_PERFORMANCE", "classified_type": "PORTFOLIO_PERFORMANCE", "classification_confidence": 0.86, "classification_reasoning": "Renewable energy portfolio with plant-wise capacity data", "is_approved": True, "page_count": 6},
        ],
        "extractions": [
            {"schema_name": "ALM Statement", "doc_idx": 0, "extracted_data": {"reporting_date": "December 2024", "maturity_buckets": [{"range": "1-30 days", "assets": 18.0, "liabilities": 25.0, "gap": -7.0}, {"range": "31-90 days", "assets": 22.0, "liabilities": 30.0, "gap": -8.0}, {"range": "91-180 days", "assets": 35.0, "liabilities": 42.0, "gap": -7.0}, {"range": "181-365 days", "assets": 48.0, "liabilities": 55.0, "gap": -7.0}, {"range": "1-3 years", "assets": 120.0, "liabilities": 150.0, "gap": -30.0}, {"range": "3-5 years", "assets": 180.0, "liabilities": 160.0, "gap": 20.0}, {"range": "Over 5 years", "assets": 450.0, "liabilities": 280.0, "gap": 170.0}], "total_assets": 873.0, "total_liabilities": 742.0, "net_gap": 131.0, "gap_to_total_assets_ratio": 15.0}, "confidence": 0.82},
            {"schema_name": "Shareholding Pattern", "doc_idx": 1, "extracted_data": {"reporting_quarter": "Q3 FY2025", "promoter_holding_pct": 56.37, "fii_holding_pct": 18.92, "dii_holding_pct": 12.45, "public_holding_pct": 12.26, "promoter_pledge_pct": 4.2, "top_shareholders": [{"name": "Adani Family (via SPVs)", "pct": 56.37}, {"name": "TotalEnergies SE", "pct": 19.75}, {"name": "LIC of India", "pct": 3.21}, {"name": "SBI Mutual Fund", "pct": 2.15}, {"name": "Government of Norway", "pct": 1.85}], "total_shares": 1585000000}, "confidence": 0.91},
            {"schema_name": "Borrowing Profile", "doc_idx": 2, "extracted_data": {"total_borrowings": 520.0, "long_term_debt": 480.0, "short_term_debt": 40.0, "facilities": [{"lender": "SBI (Project Finance)", "type": "Term Loan", "sanctioned_amount": 200.0, "outstanding": 185.0, "utilization_pct": 92.5}, {"lender": "PFC", "type": "Term Loan", "sanctioned_amount": 150.0, "outstanding": 142.0, "utilization_pct": 94.7}, {"lender": "REC Limited", "type": "Term Loan", "sanctioned_amount": 120.0, "outstanding": 115.0, "utilization_pct": 95.8}, {"lender": "Green Bond Holders", "type": "Green Bond", "sanctioned_amount": 50.0, "outstanding": 50.0, "utilization_pct": 100.0}, {"lender": "HDFC Bank", "type": "Working Capital", "sanctioned_amount": 40.0, "outstanding": 28.0, "utilization_pct": 70.0}], "weighted_avg_cost": 9.6}, "confidence": 0.86},
            {"schema_name": "Annual Report Financials", "doc_idx": 3, "extracted_data": {"fiscal_year": "FY2024", "revenue": 105.0, "ebitda": 72.0, "ebitda_margin": 68.6, "pat": 15.0, "total_assets": 980.0, "net_worth": 180.0, "total_debt": 520.0, "cash_from_operations": 65.0, "current_ratio": 0.85, "debt_equity_ratio": 2.89, "interest_coverage_ratio": 1.8, "roe": 8.3, "roce": 9.1, "auditor_opinion": "Unqualified with Emphasis of Matter", "contingent_liabilities": 45.0}, "confidence": 0.88},
            {"schema_name": "Portfolio Performance", "doc_idx": 4, "extracted_data": {"reporting_date": "December 2024", "gross_npa_pct": 0.0, "net_npa_pct": 0.0, "provision_coverage_ratio": 100.0, "total_advances": 0.0, "sector_exposure": [{"sector": "Solar", "amount": 63.0, "percentage": 60.0}, {"sector": "Wind", "amount": 26.25, "percentage": 25.0}, {"sector": "Hybrid", "amount": 15.75, "percentage": 15.0}], "restructured_assets": 0.0, "write_offs": 0.0}, "confidence": 0.78},
        ],
        "research": [
            {"category": "news", "title": "AGEL operational capacity crosses 10 GW", "summary": "Adani Green Energy achieved 10.9 GW operational renewable capacity, making it one of the world's largest renewable energy companies.", "source_url": "Business Standard", "sentiment_score": 0.6, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "news", "title": "TotalEnergies partnership strengthens balance sheet", "summary": "French energy major TotalEnergies' 19.75% stake provides strategic support, technology access, and balance sheet comfort.", "source_url": "Economic Times", "sentiment_score": 0.5, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "rating", "title": "ICRA assigns A+ with stable outlook", "summary": "ICRA assigned A+ rating to AGEL's long-term facilities citing long-duration PPAs, diversified portfolio, and TotalEnergies partnership. High leverage remains a concern.", "source_url": "ICRA", "sentiment_score": 0.2, "sentiment_label": "neutral", "risk_level": "MEDIUM"},
            {"category": "litigation", "title": "Hindenburg allegations and SEBI investigation", "summary": "SEBI investigation into Hindenburg Research allegations regarding Adani Group entities is ongoing. AGEL has denied all allegations. Supreme Court-appointed expert committee found no conclusive evidence of stock manipulation.", "source_url": "eCourts / SEBI", "sentiment_score": -0.5, "sentiment_label": "negative", "risk_level": "HIGH"},
            {"category": "regulatory", "title": "India targets 500 GW renewable capacity by 2030", "summary": "Government's ambitious 500 GW renewable target by 2030 creates massive opportunity for established players like AGEL.", "source_url": "Ministry of New & Renewable Energy", "sentiment_score": 0.5, "sentiment_label": "positive", "risk_level": "LOW"},
            {"category": "news", "title": "High leverage a concern for group companies", "summary": "Adani Group's aggregate debt levels remain elevated. While individual entity leverage varies, group-level concentration risk is flagged by analysts.", "source_url": "Bloomberg", "sentiment_score": -0.5, "sentiment_label": "negative", "risk_level": "HIGH"},
        ],
        "credit_score": {
            "character_score": 68.0, "capacity_score": 55.0, "capital_score": 58.0, "collateral_score": 72.0, "conditions_score": 60.0,
            "total_score": 62.0, "rating": "BBB", "decision": "Approve with Monitoring",
            "reasoning": {
                "character": "Promoter holds 56.37% with 4.2% pledge — the pledge is a negative signal. Ongoing SEBI investigation into Hindenburg allegations creates governance uncertainty. TotalEnergies partnership partially mitigates concerns.",
                "capacity": "Interest coverage of 1.8x is thin for project finance. EBITDA margin is high at 68.6% (typical for renewable PPAs) but absolute cash flow of INR 65 Cr leaves limited headroom. Revenue of INR 105 Cr against INR 520 Cr debt requires careful monitoring.",
                "capital": "D/E ratio of 2.89 is elevated. Net worth of INR 180 Cr against total debt of INR 520 Cr. ROE of 8.3% is below cost of equity. Aggressive leverage for capacity expansion is the primary concern.",
                "collateral": "Total assets of INR 980 Cr provide reasonable coverage for INR 520 Cr debt. Current ratio of 0.85 below 1.0 indicates near-term liquidity tightness. Long-duration PPAs provide future cash flow visibility.",
                "conditions": "Renewable energy sector has strong tailwinds from India's 500 GW target. However, execution risk on ambitious capacity addition plans and group-level leverage concerns weigh on the assessment.",
            },
        },
        "report_sections": {
            "executive_summary": "Adani Green Energy Ltd presents a mixed credit profile. While the company benefits from India's massive renewable energy opportunity and long-duration PPAs providing revenue visibility, high leverage (D/E 2.89), thin interest coverage (1.8x), and governance concerns from the Hindenburg episode require enhanced monitoring. The BBB rating reflects adequate but not strong creditworthiness. Conditional approval with quarterly monitoring covenants is recommended for the INR 800 Cr project finance facility.",
            "company_overview": "Incorporated in 2015, AGEL is one of the world's largest renewable energy companies with 10.9 GW operational capacity. Part of the Adani Group, the company operates solar, wind, and hybrid renewable plants across India. Strategic partnership with TotalEnergies (19.75% stake) provides technology and balance sheet support. Revenue is underpinned by 25-year PPAs with state discoms and SECI.",
            "financial_analysis": "FY2024 revenue of INR 105 Cr with EBITDA of INR 72 Cr (68.6% margin — typical for PPA-backed renewable assets). PAT of INR 15 Cr indicates thin bottom line after high interest costs. Balance sheet shows total assets of INR 980 Cr, net worth INR 180 Cr, and total debt of INR 520 Cr. D/E of 2.89 is concerning. Interest coverage at 1.8x is below comfortable thresholds. Auditor issued unqualified opinion with emphasis of matter regarding group structure.",
            "borrowing_profile": "Total borrowings of INR 520 Cr with 92% in long-term project finance (SBI, PFC, REC). Weighted average cost of 9.6% is reasonable for project finance. Facility utilization is high (92-100%) indicating full deployment. Green bond issuance of INR 50 Cr shows ESG-aligned funding. Working capital is modest at INR 28 Cr outstanding.",
            "shareholding_analysis": "Promoter holding of 56.37% with 4.2% pledge is a monitored risk. TotalEnergies' 19.75% strategic stake is a significant positive. FII at 18.92% and DII at 12.45% show reasonable institutional interest. The promoter pledge, though below critical levels, is flagged for quarterly tracking.",
            "asset_liability_management": "ALM shows negative gaps in short-to-medium term buckets (up to 3 years) totaling INR -59 Cr, reflecting the project finance nature of the business. Positive gaps emerge in 3-5 year and beyond-5-year buckets as PPA revenues materialize. Near-term negative gaps require careful liquidity management.",
            "portfolio_quality": "Renewable energy portfolio is concentrated in Solar (60%), Wind (25%), and Hybrid (15%). All capacity backed by long-term PPAs providing revenue certainty. No NPA or restructuring. Key risk is off-taker concentration in state discoms with varying financial health.",
            "credit_score_assessment": "Total score of 62/100 (BBB rating). Character (68) impacted by promoter pledge and Hindenburg overhang. Capacity (55) reflects thin interest coverage. Capital (58) shows high leverage. Collateral (72) benefits from asset base and PPA visibility. Conditions (60) balanced between strong sector tailwinds and group-level risks.",
            "cross_verification_findings": "Financial data shows reasonable consistency across documents. Revenue figures align with PPA tariff calculations. Debt in borrowing profile matches annual report balance sheet. Minor variance of INR 2.3 Cr in short-term debt classification — flagged for clarification but not material. Shareholding matches BSE filings.",
            "research_findings": "Mixed sentiment in secondary research. Positive: 10 GW milestone, TotalEnergies partnership, India's 500 GW renewable target. Negative: Hindenburg allegations and SEBI investigation (HIGH risk), group-level leverage concerns (HIGH risk). ICRA A+ rating with stable outlook provides some comfort but flags leverage.",
            "swot_analysis": "Strengths: Largest renewable portfolio in India, 25-year PPAs, TotalEnergies partnership, high EBITDA margins. Weaknesses: High leverage (D/E 2.89), thin interest coverage (1.8x), promoter pledge, group concentration risk. Opportunities: India's 500 GW target, green hydrogen, carbon credit monetization, declining solar module costs. Threats: Hindenburg/SEBI investigation, discom payment delays, interest rate increases impacting project IRRs, execution risk on expansion plans.",
            "recommendation": "APPROVED WITH MONITORING. Adani Green Energy qualifies for conditional approval of the INR 800 Cr project finance facility over 180 months at 9.25%. Mandatory conditions: (1) Quarterly D/E covenant — must not exceed 3.5x, (2) Interest coverage ratio to be maintained above 1.5x, (3) Promoter pledge monitoring — breach above 10% triggers review, (4) Escrow account for debt service from PPA revenues, (5) No additional group-level guarantee without lender consent.",
        },
    },
]


async def seed_demo_entities(db: AsyncSession):
    """Seed demo entities if none exist. Called on app startup."""
    result = await db.execute(
        select(func.count()).select_from(Entity).where(Entity.cin.in_([
            d["entity"]["cin"] for d in DEMO_ENTITIES
        ]))
    )
    existing = result.scalar() or 0
    if existing >= len(DEMO_ENTITIES):
        return  # Already seeded

    for demo in DEMO_ENTITIES:
        # Check if this specific entity already exists
        check = await db.execute(
            select(Entity).where(Entity.cin == demo["entity"]["cin"])
        )
        if check.scalar_one_or_none():
            continue

        # Create entity
        entity = Entity(**demo["entity"])
        db.add(entity)
        await db.flush()

        # Create documents
        doc_objects = []
        for d in demo["documents"]:
            doc = Document(entity_id=entity.id, **d)
            db.add(doc)
            doc_objects.append(doc)
        await db.flush()

        # Create extractions
        for ext in demo["extractions"]:
            extraction = Extraction(
                entity_id=entity.id,
                document_id=doc_objects[ext["doc_idx"]].id,
                schema_name=ext["schema_name"],
                extracted_data=ext["extracted_data"],
                confidence=ext["confidence"],
            )
            db.add(extraction)

        # Create research findings
        for r in demo["research"]:
            finding = ResearchFinding(entity_id=entity.id, **r)
            db.add(finding)

        # Create credit score
        cs_data = demo["credit_score"]
        credit_score = CreditScore(entity_id=entity.id, **cs_data)
        db.add(credit_score)

        # Create report
        report = Report(
            entity_id=entity.id,
            sections=demo["report_sections"],
            file_path=None,  # No DOCX file for demo — generated on-demand
            status="completed",
        )
        db.add(report)

    await db.commit()


@router.post("/seed")
async def seed_demo_data(db: AsyncSession = Depends(get_db)):
    """Seed 3 complete demo entities with all stages done."""
    await seed_demo_entities(db)
    return {"message": "Demo data seeded successfully", "entities": len(DEMO_ENTITIES)}
