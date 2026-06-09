import json
from app.services.gemini_service import generate_swot as gemini_swot

async def generate_swot_analysis(
    entity_data: dict,
    extractions: dict,
    research_findings: list,
    credit_score: dict,
) -> dict:
    """Generate SWOT analysis from all available data."""
    combined_data = {
        "entity": entity_data,
        "financials": extractions.get("ANNUAL_REPORT", {}),
        "shareholding": extractions.get("SHAREHOLDING", {}),
        "borrowing": extractions.get("BORROWING_PROFILE", {}),
        "credit_score": {
            "total": credit_score.get("total_score"),
            "rating": credit_score.get("rating"),
            "decision": credit_score.get("decision"),
        },
        "research_highlights": [
            {"title": f.get("title"), "risk": f.get("risk_level")}
            for f in research_findings[:10]
        ],
    }

    try:
        swot = await gemini_swot(combined_data)
        # Ensure structure
        return {
            "strengths": swot.get("strengths", ["Strong market position"]),
            "weaknesses": swot.get("weaknesses", ["Limited data available"]),
            "opportunities": swot.get("opportunities", ["Market growth potential"]),
            "threats": swot.get("threats", ["Competitive pressure"]),
        }
    except Exception as e:
        return {
            "strengths": ["Unable to generate - using defaults", "Existing operations indicate going concern"],
            "weaknesses": ["SWOT generation failed", str(e)],
            "opportunities": ["Market conditions to be assessed"],
            "threats": ["External risks to be evaluated"],
        }
