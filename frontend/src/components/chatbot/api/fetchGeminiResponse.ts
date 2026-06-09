/**
 * Chat with Credex assistant via backend. Uses the same Gemini key
 * configured in the backend (.env GEMINI_API_KEY). No API key on frontend.
 * Response may include navigateTo for convention-based navigation.
 */
export type ChatEntry = { role: "user" | "bot"; text: string };

export type ChatResponse = {
  text: string;
  navigateTo?: string;
};

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchGeminiResponse(chatHistory: ChatEntry[]): Promise<ChatResponse> {
  try {
    const response = await fetch(`${API_BASE}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        messages: chatHistory.map((c) => ({ role: c.role, text: c.text })),
      }),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      console.error("❌ Chat API Error:", err);
      if (response.status === 429) {
        return { text: "I'm currently at capacity. Please try again in a few minutes." };
      }
      return { text: "Sorry, I couldn't process that. Please try again later." };
    }

    const data = (await response.json()) as { text?: string; navigate_to?: string };
    return {
      text: data?.text ?? "⚠️ No valid response received.",
      navigateTo: data?.navigate_to ?? undefined,
    };
  } catch (error) {
    console.error("Fetch Error:", error);
    return {
      text: "❌ Unable to connect. Make sure the backend is running at " + API_BASE,
    };
  }
}
