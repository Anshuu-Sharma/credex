DEFAULT_SCHEMAS = {
    "ALM": {
        "schema_name": "ALM Statement",
        "doc_type": "ALM",
        "fields": [
            {"name": "reporting_date", "type": "string", "description": "Date of ALM statement", "required": True},
            {"name": "maturity_buckets", "type": "array", "description": "Array of maturity buckets with range, assets, liabilities, gap", "required": True},
            {"name": "total_assets", "type": "number", "description": "Total assets in INR Crores", "required": True},
            {"name": "total_liabilities", "type": "number", "description": "Total liabilities in INR Crores", "required": True},
            {"name": "net_gap", "type": "number", "description": "Net gap (assets - liabilities) in INR Crores", "required": True},
            {"name": "cumulative_gap", "type": "number", "description": "Cumulative gap in INR Crores", "required": False},
            {"name": "gap_to_total_assets_ratio", "type": "number", "description": "Gap as percentage of total assets", "required": False},
        ]
    },
    "SHAREHOLDING": {
        "schema_name": "Shareholding Pattern",
        "doc_type": "SHAREHOLDING",
        "fields": [
            {"name": "reporting_quarter", "type": "string", "description": "Quarter of shareholding (e.g., Q3 FY2024)", "required": True},
            {"name": "promoter_holding_pct", "type": "number", "description": "Promoter & promoter group holding %", "required": True},
            {"name": "fii_holding_pct", "type": "number", "description": "Foreign Institutional Investor holding %", "required": True},
            {"name": "dii_holding_pct", "type": "number", "description": "Domestic Institutional Investor holding %", "required": True},
            {"name": "public_holding_pct", "type": "number", "description": "Public/retail holding %", "required": True},
            {"name": "promoter_pledge_pct", "type": "number", "description": "Percentage of promoter shares pledged", "required": True},
            {"name": "top_shareholders", "type": "array", "description": "Array of top shareholders with name and percentage", "required": False},
            {"name": "total_shares", "type": "number", "description": "Total number of shares", "required": False},
        ]
    },
    "BORROWING_PROFILE": {
        "schema_name": "Borrowing Profile",
        "doc_type": "BORROWING_PROFILE",
        "fields": [
            {"name": "total_borrowings", "type": "number", "description": "Total borrowings in INR Crores", "required": True},
            {"name": "long_term_debt", "type": "number", "description": "Long-term borrowings in INR Crores", "required": False},
            {"name": "short_term_debt", "type": "number", "description": "Short-term borrowings in INR Crores", "required": False},
            {"name": "facilities", "type": "array", "description": "Array of facilities: lender, type, sanctioned_amount, outstanding, utilization_pct", "required": True},
            {"name": "weighted_avg_cost", "type": "number", "description": "Weighted average cost of borrowing %", "required": False},
            {"name": "debt_maturity_profile", "type": "array", "description": "Debt repayment schedule by year", "required": False},
        ]
    },
    "ANNUAL_REPORT": {
        "schema_name": "Annual Report Financials",
        "doc_type": "ANNUAL_REPORT",
        "fields": [
            {"name": "fiscal_year", "type": "string", "description": "Fiscal year (e.g., FY2024)", "required": True},
            {"name": "revenue", "type": "number", "description": "Total revenue in INR Crores", "required": True},
            {"name": "ebitda", "type": "number", "description": "EBITDA in INR Crores", "required": True},
            {"name": "ebitda_margin", "type": "number", "description": "EBITDA margin %", "required": True},
            {"name": "pat", "type": "number", "description": "Profit After Tax in INR Crores", "required": True},
            {"name": "total_assets", "type": "number", "description": "Total assets in INR Crores", "required": True},
            {"name": "net_worth", "type": "number", "description": "Net worth / shareholders equity in INR Crores", "required": True},
            {"name": "total_debt", "type": "number", "description": "Total debt in INR Crores", "required": True},
            {"name": "cash_from_operations", "type": "number", "description": "Cash flow from operations in INR Crores", "required": True},
            {"name": "current_ratio", "type": "number", "description": "Current ratio", "required": True},
            {"name": "debt_equity_ratio", "type": "number", "description": "Debt to equity ratio", "required": True},
            {"name": "interest_coverage_ratio", "type": "number", "description": "Interest coverage ratio (EBITDA/Interest)", "required": True},
            {"name": "roe", "type": "number", "description": "Return on equity %", "required": False},
            {"name": "roce", "type": "number", "description": "Return on capital employed %", "required": False},
            {"name": "auditor_opinion", "type": "string", "description": "Auditor's opinion (Unqualified/Qualified/Adverse)", "required": False},
            {"name": "contingent_liabilities", "type": "number", "description": "Contingent liabilities in INR Crores", "required": False},
        ]
    },
    "PORTFOLIO_PERFORMANCE": {
        "schema_name": "Portfolio Performance",
        "doc_type": "PORTFOLIO_PERFORMANCE",
        "fields": [
            {"name": "reporting_date", "type": "string", "description": "Date of portfolio report", "required": True},
            {"name": "gross_npa_pct", "type": "number", "description": "Gross NPA percentage", "required": True},
            {"name": "net_npa_pct", "type": "number", "description": "Net NPA percentage", "required": True},
            {"name": "provision_coverage_ratio", "type": "number", "description": "Provision coverage ratio %", "required": True},
            {"name": "total_advances", "type": "number", "description": "Total advances in INR Crores", "required": False},
            {"name": "sector_exposure", "type": "array", "description": "Array of sector exposures: sector, amount, percentage", "required": True},
            {"name": "top_borrower_exposure", "type": "array", "description": "Top borrower exposures", "required": False},
            {"name": "restructured_assets", "type": "number", "description": "Restructured assets in INR Crores", "required": False},
            {"name": "write_offs", "type": "number", "description": "Write-offs during period in INR Crores", "required": False},
        ]
    }
}


def get_default_schema(doc_type: str) -> dict:
    """Get the default schema for a document type."""
    return DEFAULT_SCHEMAS.get(doc_type, DEFAULT_SCHEMAS["ANNUAL_REPORT"])


def get_all_default_schemas() -> dict:
    """Get all default schemas."""
    return DEFAULT_SCHEMAS
