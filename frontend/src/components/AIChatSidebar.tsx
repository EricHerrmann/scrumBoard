"use client";

import { FormEvent, useMemo, useState } from "react";
import type { BoardData } from "@/lib/kanban";

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

type BoardAssistantResponse = {
  response: string;
  board_update: BoardData | null;
  board_update_applied: boolean;
};

type AIChatSidebarProps = {
  onApplyBoardUpdate: (board: BoardData) => void;
};

export const AIChatSidebar = ({ onApplyBoardUpdate }: AIChatSidebarProps) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const hasMessages = useMemo(() => messages.length > 0, [messages.length]);

  const sendMessage = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const question = inputValue.trim();
    if (!question || isSending) {
      return;
    }

    const nextUserMessage: ChatMessage = { role: "user", content: question };
    const historyForRequest = messages.map((message) => ({
      role: message.role,
      content: message.content,
    }));

    setMessages((prev) => [...prev, nextUserMessage]);
    setInputValue("");
    setErrorMessage(null);
    setIsSending(true);

    try {
      const response = await fetch("/api/ai/board-assistant", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question,
          conversation_history: historyForRequest,
        }),
      });

      if (!response.ok) {
        const data = (await response.json()) as { detail?: string };
        throw new Error(data.detail ?? "AI request failed");
      }

      const data = (await response.json()) as BoardAssistantResponse;
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.response.trim() || "No response." },
      ]);

      if (data.board_update_applied && data.board_update) {
        onApplyBoardUpdate(data.board_update);
      }
    } catch (error) {
      const message = error instanceof Error ? error.message : "AI request failed";
      setErrorMessage(message);
    } finally {
      setIsSending(false);
    }
  };

  return (
    <aside
      className="rounded-3xl border border-[var(--stroke)] bg-[var(--navy-dark)] text-white shadow-[var(--shadow)]"
      data-testid="ai-sidebar"
    >
      <div className="border-b border-white/15 px-5 py-4">
        <p className="text-[10px] font-semibold uppercase tracking-[0.25em] text-white/60">
          AI Sidebar
        </p>
        <h2 className="mt-2 font-display text-xl font-semibold">Cursor-style Assistant</h2>
        <p className="mt-2 text-xs leading-5 text-white/70">
          Ask for planning guidance or direct board updates.
        </p>
      </div>

      <div className="flex h-[560px] flex-col">
        <div className="flex-1 space-y-3 overflow-y-auto px-4 py-4">
          {!hasMessages ? (
            <p className="rounded-2xl border border-dashed border-white/20 px-3 py-3 text-sm text-white/70">
              Start a conversation. For example: "Move one backlog item to In Progress."
            </p>
          ) : null}

          {messages.map((message, index) => (
            <div
              key={`${message.role}-${index}`}
              className={
                message.role === "user"
                  ? "ml-8 rounded-2xl bg-[var(--primary-blue)] px-3 py-2 text-sm"
                  : "mr-8 rounded-2xl bg-white/10 px-3 py-2 text-sm text-white/90"
              }
              data-testid={`ai-message-${message.role}`}
            >
              {message.content}
            </div>
          ))}

          {isSending ? (
            <p className="mr-8 rounded-2xl bg-white/10 px-3 py-2 text-sm text-white/75">
              Thinking...
            </p>
          ) : null}

          {errorMessage ? (
            <p
              role="alert"
              className="rounded-2xl border border-red-300/40 bg-red-500/20 px-3 py-2 text-sm text-red-100"
            >
              {errorMessage}
            </p>
          ) : null}
        </div>

        <form onSubmit={sendMessage} className="border-t border-white/15 p-4">
          <textarea
            value={inputValue}
            onChange={(event) => setInputValue(event.target.value)}
            placeholder="Ask AI to help with your board..."
            rows={3}
            className="w-full resize-none rounded-xl border border-white/20 bg-white/10 px-3 py-2 text-sm text-white outline-none transition placeholder:text-white/40 focus:border-[var(--accent-yellow)]"
            disabled={isSending}
          />
          <div className="mt-3 flex justify-end">
            <button
              type="submit"
              disabled={isSending || !inputValue.trim()}
              className="rounded-full bg-[var(--accent-yellow)] px-4 py-2 text-xs font-semibold uppercase tracking-[0.2em] text-[var(--navy-dark)] transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-50"
            >
              Send
            </button>
          </div>
        </form>
      </div>
    </aside>
  );
};
