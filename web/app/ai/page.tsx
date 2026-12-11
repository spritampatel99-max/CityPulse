"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";

import { AppShell } from "@/components/app/app-shell";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { ApiError, BASE_URL, api } from "@/lib/api";

interface Provider {
  name: string;
  display_name: string;
  configured: boolean;
  requires_key: boolean;
}

interface Session {
  id: number;
  title: string;
  provider: string | null;
  updated_at: string;
}

interface Message {
  role: "user" | "assistant" | "system";
  content: string;
}

export default function AIPage() {
  const [providers, setProviders] = useState<Provider[]>([]);
  const [providerState, setProviderState] = useState<"loading" | "ok" | "auth" | "error">("loading");
  const [selectedProvider, setSelectedProvider] = useState<string>("ollama");
  const [sessions, setSessions] = useState<Session[]>([]);
  const [currentSessionId, setCurrentSessionId] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const fetchSessions = useCallback(async () => {
    try {
      const data = await api.get<{ sessions: Session[] }>("/ai/sessions/");
      setSessions(data.sessions);
    } catch {
      setSessions([]);
    }
  }, []);

  useEffect(() => {
    let active = true;
    void (async () => {
      try {
        const data = await api.get<{ providers: Provider[] }>("/ai/providers/");
        if (!active) return;
        setProviders(data.providers);
        setProviderState("ok");
        const configured = data.providers.find((p) => p.configured);
        setSelectedProvider((current) => (configured && current === "ollama" ? configured.name : current));
      } catch (err) {
        if (active) {
          setProviders([]);
          setProviderState(err instanceof ApiError && (err.status === 401 || err.status === 403) ? "auth" : "error");
        }
      }
      try {
        const data = await api.get<{ sessions: Session[] }>("/ai/sessions/");
        if (active) setSessions(data.sessions);
      } catch {
        if (active) setSessions([]);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  const loadSession = (id: number) => {
    setCurrentSessionId(id);
    setMessages([]);
    setError(null);
  };

  const createNewSession = () => {
    setCurrentSessionId(null);
    setMessages([]);
    setError(null);
  };

  const sendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim()) return;
    if (loading) return;

    const userMessage: Message = { role: "user", content: inputValue };
    setMessages((prev) => [...prev, userMessage]);
    setInputValue("");
    setLoading(true);
    setError(null);

    try {
      const data = await api.post<{
        session_id: number;
        provider: string;
        reply: string;
        created_at: string;
      }>("/ai/chat/", {
        provider: selectedProvider,
        message: inputValue,
        session_id: currentSessionId ?? undefined,
      });

      setCurrentSessionId(data.session_id);
      setMessages((prev) => [...prev, { role: "assistant", content: data.reply }]);
      fetchSessions();
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Request failed";
      setError(message);
      setMessages((prev) => prev.filter((m) => !(m.role === "user" && m.content === inputValue)));
    } finally {
      setLoading(false);
    }
  };

  const configuredProviders = providers.filter((p) => p.configured);
  const hasConfigured = configuredProviders.length > 0;
  const ollamaAvailable = providers.some((p) => p.name === "ollama");

  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">AI chat</h1>
        <p className="text-sm text-muted-foreground">
          Talk to a language model. Responses come from the selected provider only — never simulated.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Sidebar: provider + sessions */}
        <div className="lg:col-span-4 space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Provider</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <select
                value={selectedProvider}
                onChange={(e) => setSelectedProvider(e.target.value)}
                className="w-full rounded-md border bg-transparent px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:cursor-not-allowed disabled:opacity-50"
              >
                {providers.map((p) => (
                  <option key={p.name} value={p.name} disabled={p.requires_key && !p.configured && p.name !== "ollama"}>
                    {p.display_name}
                    {p.requires_key && !p.configured && p.name !== "ollama" ? " (key not set)" : ""}
                  </option>
                ))}
              </select>
              {providerState === "auth" ? (
                <p className="text-xs text-muted-foreground">
                  Sign in to use AI chat. <Link href="/login" className="underline">Log in</Link>
                </p>
              ) : providerState === "error" ? (
                <p className="text-xs text-muted-foreground">
                  Could not load AI providers. Check that the API is running and try again.
                </p>
              ) : !hasConfigured && !ollamaAvailable ? (
                <p className="text-xs text-muted-foreground">
                  No provider keys configured. Open config/api-keys.env (or copy to config/api-keys.local.env), paste your AI key (GOOGLE_AI_STUDIO_API_KEY / OPENROUTER_API_KEY / GROQ_API_KEY), then restart the backend. Ollama works locally at http://localhost:11434 with no key.
                </p>
              ) : null}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Sessions</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex gap-2 mb-3">
                <Button variant="outline" size="sm" onClick={createNewSession} className="w-full">
                  New chat
                </Button>
              </div>
              <div className="space-y-1">
                {sessions.length === 0 ? (
                  <p className="text-xs text-muted-foreground">No sessions yet.</p>
                ) : (
                  sessions.map((s) => (
                    <Button
                      key={s.id}
                      variant={currentSessionId === s.id ? "default" : "ghost"}
                      onClick={() => loadSession(s.id)}
                      className="w-full text-left justify-between"
                    >
                      <span className="truncate mr-2">{s.title}</span>
                      <span className="text-xs text-muted-foreground">{s.provider ?? "—"}</span>
                    </Button>
                  ))
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Main chat area */}
        <div className="lg:col-span-8 flex flex-col">
          <Card className="flex-1 min-h-[600px] flex flex-col border-t border-b">
            <CardHeader>
              <CardTitle className="text-base">
                {currentSessionId ? "Chat session" : "Start a new chat"}
              </CardTitle>
            </CardHeader>
            <CardContent className="flex-1 overflow-y-auto p-4 space-y-4">
              {error ? (
                <div className="rounded border border-destructive/50 bg-destructive/10 p-3 text-sm text-destructive">
                  {error}
                </div>
              ) : null}
              {messages.length === 0 && !loading && !error ? (
                <p className="text-sm text-muted-foreground">Say something to get started.</p>
              ) : null}
              {messages.map((msg, i) => (
                <div
                  key={i}
                  className={`flex gap-3 max-w-[85%] ${msg.role === "user" ? "ml-auto flex-row-reverse" : "mr-auto"}`}
                >
                  <div
                    className={`rounded-lg p-3 text-sm ${
                      msg.role === "user"
                        ? "bg-primary text-primary-foreground"
                        : "bg-muted text-muted-foreground"
                    }`}
                  >
                    {msg.content}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex gap-3 mr-auto">
                  <div className="bg-muted text-muted-foreground rounded-lg p-3 text-sm flex items-center gap-2">
                    <span className="flex h-3 w-3 rounded-full bg-primary animate-pulse" /> Thinking…
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </CardContent>
            <form onSubmit={sendMessage} className="p-4 border-t flex gap-2">
              <Input
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                placeholder="Type a message…"
                disabled={loading}
                className="flex-1"
              />
              <Button type="submit" disabled={loading || !inputValue.trim()}>
                Send
              </Button>
            </form>
          </Card>
        </div>
      </div>

      <p className="mt-6 text-xs text-muted-foreground">
        Configure keys in backend/.env: GOOGLE_AI_STUDIO_API_KEY, OPENROUTER_API_KEY, GROQ_API_KEY. Ollama needs no key but must be running locally.
      </p>
    </AppShell>
  );
}
