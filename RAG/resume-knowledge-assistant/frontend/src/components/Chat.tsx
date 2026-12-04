import { useState } from "react";
import { askAI } from "../services/api.service";
import type { ChatMessage } from "../types/chat.types";
import "./Chat.css";

function Chat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSend = async () => {
    const question = prompt.trim();

    if (!question || loading) return;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: question
    };

    setMessages((previous) => [...previous, userMessage]);
    setPrompt("");
    setLoading(true);
    setError(null);

    try {
      const answer = await askAI(question);

      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: answer
      };

      setMessages((previous) => [...previous, assistantMessage]);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h2>AI Assistant</h2>
        <p>Ask anything to Claude AI</p>
      </div>

      <div className="chat-messages">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`message ${message.role}`}
          >
            <strong>
              {message.role === "user" ? "You" : "AI"}
            </strong>
            <p>{message.content}</p>
          </div>
        ))}

        {loading && (
          <div className="message assistant">
            <p>AI is thinking...</p>
          </div>
        )}

        {error && <p className="error">{error}</p>}
      </div>

      <div className="chat-input">
        <textarea
          value={prompt}
          onChange={(event) => setPrompt(event.target.value)}
          placeholder="Ask your question..."
          rows={2}
          disabled={loading}
        />

        <button
          onClick={handleSend}
          disabled={loading || !prompt.trim()}
        >
          {loading ? "Thinking..." : "Send"}
        </button>
      </div>
    </div>
  );
}

export default Chat;