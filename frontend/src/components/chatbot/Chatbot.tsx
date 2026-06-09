"use client";

import { useState, useEffect, useRef } from "react";
import { MessageCircle, ChevronDown } from "lucide-react";
import ChatbotIcon from "./ChatbotIcon";
import ChatForm from "./ChatForm";
import ChatMessage from "./ChatMessage";
import type { ChatEntry } from "./api/fetchGeminiResponse";
import "./styles/chatbot.css";

export default function Chatbot() {
  const [chatHistory, setChatHistory] = useState<ChatEntry[]>([]);
  const [showChatbot, setShowChatbot] = useState(false);
  const chatContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTo({
        top: chatContainerRef.current.scrollHeight,
        behavior: "smooth",
      });
    }
  }, [chatHistory]);

  return (
    <div className={`chatbot-container ${showChatbot ? "show-chatbot" : ""}`}>
      <button
        type="button"
        onClick={() => setShowChatbot((prev) => !prev)}
        id="chatbot-toggler"
        aria-label={showChatbot ? "Close chat" : "Open chat"}
      >
        <MessageCircle size={22} strokeWidth={1.8} />
      </button>

      <div className={`chatbot-popup ${showChatbot ? "show-chatbot" : ""}`}>
        <div className="chat-header">
          <div className="header-info">
            <ChatbotIcon />
            <h2 className="logo-text">Credex Assistant</h2>
          </div>
          <button
            type="button"
            className="chat-minimize-btn"
            onClick={() => setShowChatbot(false)}
            aria-label="Minimize chat"
          >
            <ChevronDown size={20} />
          </button>
        </div>

        <div className="chat-body" ref={chatContainerRef}>
          <div className="message bot-message">
            <ChatbotIcon />
            <p className="message-text">
              Hi — how can I help with credit assessment or the platform?
            </p>
          </div>

          {chatHistory.map((chat, index) => (
            <ChatMessage key={index} chat={chat} />
          ))}
        </div>

        <div className="chat-footer">
          <ChatForm chatHistory={chatHistory} setChatHistory={setChatHistory} />
        </div>
      </div>
    </div>
  );
}
