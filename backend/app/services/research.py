import json
from app.services.gemini_service import search_web_research

async def run_research(company_name: str, sector: str = None) -> list[dict]:
    """Run secondary research queries for the company."""
    queries = [
        ("news", f"{company_name} financial news latest"),
        ("litigation", f"{company_name} litigation legal cases"),
        ("rating", f"{company_name} credit rating agency"),
        ("regulatory", f"{sector or 'industry'} outlook India regulatory"),
    ]

    all_findings = []
    for category, query in queries:
        try:
            findings = await search_web_research(company_name, query)
            for finding in findings:
                finding["category"] = category
            all_findings.extend(findings)
        except Exception as e:
            all_findings.append({
                "title": f"Research query failed: {category}",
                "summary": str(e),
                "source": "System",
                "risk_level": "LOW",
                "category": category,
            })

    return all_findings
