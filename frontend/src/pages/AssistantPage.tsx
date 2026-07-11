// 운영 도우미 챗 페이지 (FR-AI-02).
// 대화 상태는 useAssistant 훅이 관리하고, 화면은 이력 렌더 + 입력만 담당한다.

import { useState } from "react";

import { PageHeader } from "../components/common/PageHeader";
import { useAssistant } from "../hooks/useAssistant";

export function AssistantPage() {
  const { messages, send, sending, error } = useAssistant();
  const [input, setInput] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const content = input.trim();
    if (!content || sending) return;
    send(content);
    setInput("");
  };

  return (
    <section>
      <PageHeader
        title="운영 도우미"
        description="상품·주문·회원 관리와 할인 정책을 AI에게 물어보세요."
      />
      <div className="chat">
        <div className="chat__history" data-testid="chat-history">
          {messages.length === 0 && (
            <p className="chat__empty">예: “VIP 등급 할인 정책 알려줘”</p>
          )}
          {messages.map((m, i) => (
            <div key={i} className={`chat__bubble chat__bubble--${m.role}`}>
              {m.content}
            </div>
          ))}
          {sending && <div className="chat__bubble chat__bubble--assistant">…</div>}
        </div>
        {error && <p role="alert">{error}</p>}
        <form className="chat__form" onSubmit={handleSubmit}>
          <input
            className="chat__input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="질문을 입력하세요"
            aria-label="도우미 질문"
          />
          <button className="chat__send" type="submit" disabled={sending || !input.trim()}>
            보내기
          </button>
        </form>
      </div>
    </section>
  );
}
