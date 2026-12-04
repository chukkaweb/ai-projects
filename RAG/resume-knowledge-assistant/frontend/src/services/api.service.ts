import type { AIResponse } from "../types/chat.types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export const askAI = async (prompt: string): Promise<string> => {
  const response = await fetch(`${API_BASE_URL}/ai/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ prompt })
  });

  const result = (await response.json()) as AIResponse;

  if (!response.ok || !result.success) {
    throw new Error("Unable to generate AI response");
  }

  return result.data.answer;
};
