// 운영 도우미 챗 훅 (대화 이력 상태 + TanStack Query mutation).
// POST /api/assistant/chat — docs/api-spec.md §5 매핑.

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";

import { api } from "../api/client";
import type { ChatMessage } from "../types/assistant";

export function useAssistant() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const mutation = useMutation({
    mutationFn: (history: ChatMessage[]) => api.assistantChat(history),
    onSuccess: (res) =>
      setMessages((prev) => [...prev, { role: "assistant", content: res.reply }]),
  });

  // 서버는 무상태 — 매 요청에 대화 이력 전체를 보낸다
  const send = (content: string) => {
    const next: ChatMessage[] = [...messages, { role: "user", content }];
    setMessages(next);
    mutation.mutate(next);
  };

  return {
    messages,
    send,
    sending: mutation.isPending,
    error: mutation.error ? mutation.error.message : null,
  };
}
