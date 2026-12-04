export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
}

export interface AIResponse {
  success: boolean;
  data: {
    answer: string;
  };
}