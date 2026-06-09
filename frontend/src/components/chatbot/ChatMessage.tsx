import ChatbotIcon from "./ChatbotIcon";
import TypingIndicator from "./TypingIndicator";
import type { ChatEntry } from "./api/fetchGeminiResponse";

export default function ChatMessage({ chat }: { chat: ChatEntry }) {
  return (
    <div className={`message ${chat.role === "bot" ? "bot" : "user"}-message`}>
      {chat.role === "bot" && <ChatbotIcon />}
      {chat.text === "thinking..." ? (
        <TypingIndicator />
      ) : (
        <p className="message-text">{chat.text}</p>
      )}
    </div>
  );
}
