
interface ClaudeMessage {
  role: "user" | "assistant";
  content: string;
}

interface ClaudeResponse {
  content: Array<{
    type: string;
    text?: string;
  }>;
}

export const generateAIResponse = async (
  prompt: string
): Promise<string> => {
  const apiKey = process.env.ANTHROPIC_API_KEY;
  const baseUrl = process.env.ANTHROPIC_BASE_URL;
  const model = process.env.ANTHROPIC_MODEL;

  if (!apiKey || !baseUrl || !model) {
    throw new Error("Claude API configuration is missing");
  }

console.log("Calling Claude API...");
console.log("Claude URL:", `${baseUrl}/v1/messages`);
  const response = await fetch(`${baseUrl}/v1/messages`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-api-key": apiKey,
      "anthropic-version": "2023-06-01"
    },
    body: JSON.stringify({
      model,
      max_tokens: 1024,
      messages: [
        {
          role: "user",
          content: prompt
        }
      ] satisfies ClaudeMessage[]
    }),
     signal: AbortSignal.timeout(30000)
  });
  console.log("Claude API response status:", response.status);

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Claude API error (${response.status}): ${error}`);
  }

  const result = (await response.json()) as ClaudeResponse;

  const answer = result.content
    .filter((item) => item.type === "text")
    .map((item) => item.text ?? "")
    .join("\n");

  return answer;
};
