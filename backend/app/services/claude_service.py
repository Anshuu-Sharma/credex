import anthropic
from app.config import settings

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY) if settings.ANTHROPIC_API_KEY else None

async def generate_with_claude(prompt: str, max_tokens: int = 1024) -> str:
    """Generate text using Anthropic Claude API with fallback to mock if key is missing."""
    if not client:
        return f"[Mock Claude Response] To use Claude, please set ANTHROPIC_API_KEY. Prompt was: {prompt[:50]}..."
        
    try:
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=max_tokens,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return response.content[0].text
    except Exception as e:
        return f"Error with Claude API: {str(e)}"
