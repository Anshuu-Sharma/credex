# Chatbot component (Credex)

Floating AI assistant powered by Google Gemini. Adapted from GauZen's Chatbot for use in the Credex Next.js frontend.

## Tech stack (this component)

- **Next.js 16** (App Router), **React 19**, **TypeScript**
- **Lucide React** for icons (MessageCircle, ChevronDown)
- **Plain CSS** in `styles/chatbot.css` and `styles/TypingIndicator.css`
- **Gemini API** via `fetchGeminiResponse.ts` (client-side, using `NEXT_PUBLIC_*` env vars)

## Setup

1. **Backend**: Set `GEMINI_API_KEY` in `credex/backend/.env`. The chatbot uses the same key via the backend chat API (no key on frontend).

2. **Frontend**: Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in `frontend/.env.local` so the chatbot can reach the backend.

3. **Run**: Start the backend (e.g. `uvicorn app.main:app`) and the frontend. The chatbot calls `POST /api/chat` on the backend, which uses the backend’s Gemini key.

## Usage

The Chatbot is already mounted in the **dashboard layout**, so it appears on all dashboard routes (onboarding, ingestion, extraction, analysis) as a floating button in the bottom-right.

To use it on another layout or page:

```tsx
import Chatbot from "@/components/chatbot/Chatbot";

export default function SomeLayout({ children }) {
  return (
    <>
      {children}
      <Chatbot />
    </>
  );
}
```

To use it on a single page (e.g. only on analysis):

```tsx
"use client";
import Chatbot from "@/components/chatbot/Chatbot";

export default function AnalysisPage() {
  return (
    <div>
      {/* page content */}
      <Chatbot />
    </div>
  );
}
```

## GauZen vs Credex

| Aspect        | GauZen (source)     | Credex (this)        |
|---------------|---------------------|------------------------------|
| Framework     | Vite + React        | Next.js 16 + React           |
| Language      | JavaScript (JSX)    | TypeScript (TSX)             |
| Env vars      | `VITE_API_KEY`, `VITE_API_URL` | `NEXT_PUBLIC_GEMINI_API_KEY`, `NEXT_PUBLIC_GEMINI_API_URL` |
| Icons         | Material Symbols (Google Fonts) | Lucide React              |
| System prompt | Cow-related / GauZen | Credit assessment & Credex platform |
