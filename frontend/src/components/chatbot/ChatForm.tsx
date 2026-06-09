"use client";

import { useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { fetchGeminiResponse, type ChatEntry } from "./api/fetchGeminiResponse";

export default function ChatForm({
  chatHistory,
  setChatHistory,
}: {
  chatHistory: ChatEntry[];
  setChatHistory: React.Dispatch<React.SetStateAction<ChatEntry[]>>;
}) {
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);
  const [isWaiting, setIsWaiting] = useState(false);

  const handleFormSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isWaiting) return;

    const userMessage = inputRef.current?.value.trim();
    if (!userMessage) return;
    if (inputRef.current) inputRef.current.value = "";

    setIsWaiting(true);

    setChatHistory((history) => [
      ...history,
      { role: "user", text: userMessage },
      { role: "bot", text: "thinking..." },
    ]);

    const updatedChatHistory: ChatEntry[] = [
      ...chatHistory,
      { role: "user", text: userMessage },
    ];

    let responseReceived = false;
    const timeoutId = setTimeout(() => {
      if (!responseReceived) {
        setChatHistory((history) => {
          const newHistory = [...history];
          if (newHistory[newHistory.length - 1]?.text === "thinking...") newHistory.pop();
          newHistory.push({ role: "bot", text: "❌ Error: Server is not responding." });
          return newHistory;
        });
        setIsWaiting(false);
      }
    }, 15000);

    try {
      const result = await fetchGeminiResponse(updatedChatHistory);
      responseReceived = true;
      clearTimeout(timeoutId);

      setChatHistory((history) => {
        const newHistory = [...history];
        if (newHistory[newHistory.length - 1]?.text === "thinking...") newHistory.pop();
        newHistory.push({ role: "bot", text: result.text || "❌ Error: Empty response." });
        return newHistory;
      });

      if (result.navigateTo) {
        router.push(result.navigateTo);
      }
    } catch {
      responseReceived = true;
      clearTimeout(timeoutId);
      setChatHistory((history) => {
        const newHistory = [...history];
        if (newHistory[newHistory.length - 1]?.text === "thinking...") newHistory.pop();
        newHistory.push({ role: "bot", text: "❌ Error: Failed to fetch response." });
        return newHistory;
      });
    }

    setIsWaiting(false);
  };

  return (
    <form className="chat-form" onSubmit={handleFormSubmit}>
      <input
        ref={inputRef}
        type="text"
        placeholder="Message..."
        className="message-input"
        required
      />
      <button type="submit" className="chat-send-icon" disabled={isWaiting} aria-label="Send">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M5 12h14M12 5l7 7-7 7" />
        </svg>
      </button>
    </form>
  );
}
