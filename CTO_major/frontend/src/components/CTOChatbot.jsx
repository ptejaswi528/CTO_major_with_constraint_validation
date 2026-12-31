
import React, { useEffect, useRef, useState } from "react";
import axios from "axios";
import { useWorkspace } from "../context/WorkspaceContext";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import API_BASE_URL from "../config";

const welcome = {
  role: "assistant",
  content:
    "Hi! I'm your AI Virtual CTO. Ask me about software development, architecture, technology choices, project planning, or your uploaded project. I'm available even before you run an analysis.",
};

function AssistantMessage({ content }) {
  return (
    <div className="break-words text-[13px] leading-6 text-slate-700">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h1: ({ children }) => (
            <h1 className="mb-3 mt-2 text-lg font-bold text-slate-900">
              {children}
            </h1>
          ),
          h2: ({ children }) => (
            <h2 className="mb-2 mt-4 text-base font-bold text-slate-900">
              {children}
            </h2>
          ),
          h3: ({ children }) => (
            <h3 className="mb-2 mt-4 text-sm font-bold text-violet-800">
              {children}
            </h3>
          ),
          p: ({ children }) => <p className="mb-3 last:mb-0">{children}</p>,
          ul: ({ children }) => (
            <ul className="mb-3 ml-4 list-disc space-y-1.5">{children}</ul>
          ),
          ol: ({ children }) => (
            <ol className="mb-3 ml-4 list-decimal space-y-1.5">{children}</ol>
          ),
          li: ({ children }) => <li className="pl-1">{children}</li>,
          strong: ({ children }) => (
            <strong className="font-semibold text-slate-900">
              {children}
            </strong>
          ),
          blockquote: ({ children }) => (
            <blockquote className="my-3 border-l-4 border-violet-300 bg-violet-50 px-3 py-2">
              {children}
            </blockquote>
          ),
          code: ({ children }) => (
            <code className="rounded bg-slate-100 px-1.5 py-0.5 text-xs text-violet-700">
              {children}
            </code>
          ),
          pre: ({ children }) => (
            <pre className="my-3 overflow-x-auto rounded-xl bg-slate-900 p-3 text-xs text-white">
              {children}
            </pre>
          ),
          hr: () => <hr className="my-4 border-slate-200" />,
        }}
      >
        {content || ""}
      </ReactMarkdown>
    </div>
  );
}

export default function CTOChatbot({ projectContext }) {
  const { chatRestore } = useWorkspace();

  const [messages, setMessages] = useState([welcome]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const messagesRef = useRef(null);

  const conversationId = useRef(
    `chat-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`
  );

  useEffect(() => {
    if (chatRestore?.messages?.length) {
      setMessages(chatRestore.messages);

      if (chatRestore.conversation_id) {
        conversationId.current = chatRestore.conversation_id;
      }
    }
  }, [chatRestore]);

  useEffect(() => {
    if (messagesRef.current) {
      messagesRef.current.scrollTop = messagesRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const sendMessage = async (event) => {
    event.preventDefault();

    const message = input.trim();

    if (!message || loading) return;

    // Get the JWT token saved during login.
    const token = localStorage.getItem("token");

    if (!token) {
      setError("Your login session has expired. Please log in again.");
      return;
    }

    const history = messages.filter(
      (item) =>
        item.role === "user" || item.role === "assistant"
    );

    setMessages((previous) => [
      ...previous,
      { role: "user", content: message },
    ]);

    setInput("");
    setLoading(true);
    setError("");

    try {
      const response = await axios.post(
        `${API_BASE_URL}/api/cto/chat`,
        {
          message,
          history,
          conversation_id: conversationId.current,
          project_context: projectContext || {},
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "application/json",
          },
        }
      );

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content:
            response.data.reply || "I couldn't generate a response.",
        },
      ]);
    } catch (err) {
      if (err.response?.status === 401) {
        setError("Authentication failed. Please log out and log in again.");
      } else {
        setError(
          err.response?.data?.error ||
            "Unable to connect to your Virtual CTO. Check that the backend is running."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([
      {
        role: "assistant",
        content: "Chat cleared! What would you like to discuss?",
      },
    ]);

    conversationId.current = `chat-${Date.now()}-${Math.random()
      .toString(36)
      .slice(2, 9)}`;

    setError("");
  };

  return (
    <section className="flex max-h-[calc(100vh-6rem)] flex-col overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-md">

      {/* Header */}
      <div className="flex items-center justify-between gap-2 border-b border-slate-100 p-4">
        <div className="flex min-w-0 items-center gap-3">
          <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-violet-100 text-lg text-violet-700">
            ✦
          </span>

          <div>
            <h2 className="text-sm font-bold text-slate-900">
              AI Virtual CTO
            </h2>
            <p className="text-[10px] text-emerald-600">
              ● Gemini-powered · Available anytime
            </p>
          </div>
        </div>

        <button
          onClick={clearChat}
          className="shrink-0 rounded-lg border border-slate-200 px-2.5 py-2 text-[10px] font-semibold text-slate-500 hover:bg-slate-50"
        >
          Clear
        </button>
      </div>

      {/* Messages */}
      <div
        ref={messagesRef}
        className="min-h-[320px] flex-1 space-y-3 overflow-y-auto bg-slate-50/70 p-3 lg:h-[min(68vh,680px)]"
      >
        {messages.map((item, index) => (
          <div
            key={index}
            className={`flex ${
              item.role === "user" ? "justify-end" : "justify-start"
            }`}
          >
            <div
              className={`max-w-[94%] break-words rounded-2xl px-3 py-2.5 ${
                item.role === "user"
                  ? "rounded-br-sm bg-violet-600 text-xs leading-5 text-white whitespace-pre-wrap"
                  : "rounded-bl-sm border border-slate-200 bg-white px-3.5 py-3"
              }`}
            >
              {item.role === "assistant" ? (
                <AssistantMessage content={item.content} />
              ) : (
                item.content
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="rounded-2xl border border-slate-200 bg-white px-3 py-2.5 text-xs text-slate-500">
              Your CTO is thinking...
            </div>
          </div>
        )}
      </div>

      {/* Error */}
      {error && (
        <p className="mx-3 mt-2 rounded-xl bg-rose-50 p-2.5 text-[11px] text-rose-700">
          {error}
        </p>
      )}

      {/* Input */}
      <form
        onSubmit={sendMessage}
        className="flex items-center gap-2 border-t border-slate-100 p-3"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask your CTO anything..."
          disabled={loading}
          className="min-w-0 flex-1 rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-xs outline-none focus:border-violet-400 focus:bg-white"
        />

        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="rounded-xl bg-violet-600 px-3.5 py-3 text-xs font-bold text-white hover:bg-violet-700 disabled:opacity-50"
        >
          Send
        </button>
      </form>

      <p className="border-t border-slate-100 px-4 py-2 text-[10px] text-slate-400">
        Project context is attached automatically when analysis is available.
      </p>
    </section>
  );
}
