// 운영 도우미 챗 타입. 백엔드 schemas/assistant.py 및 docs/api-spec.md §5 와 동기화.

export type ChatRole = "user" | "assistant";

export interface ChatMessage {
  role: ChatRole;
  content: string;
}

export interface ChatReply {
  reply: string;
  source: "anthropic" | "fallback";
}
