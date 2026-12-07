
import { useState, useEffect, useRef } from "react";
import {
  Landmark,
  Wallet,
  ShieldCheck,
  Banknote,
  Plus,
  MessageSquare,
  Trash2,
  Sun,
  Moon,
  ArrowUp,
  Copy,
  Check,
  FileText,
  Menu,
  X,
  LoaderCircle, Calculator, Percent, TrendingUp, Globe, Search, BookOpen, Info
} from "lucide-react";

import {
  sendMessage,
  getConversations,
  getChatHistory,
  deleteConversation,
  checkHealth
} from "./api";

import "./App.css";

const sections = [
  { title: "FINANCIAL SERVICES", items: [
    ["Banking", Landmark, "Explain my banking rights and zero customer liability."],
    ["Digital Payments & UPI", Wallet, "What happens if my UPI transaction fails?"],
    ["Loans & Credit", Banknote, "Explain loan and credit guidelines in India."],
    ["Cyber Fraud", ShieldCheck, "How can I report online financial fraud?"],
    ["Financial Knowledge", BookOpen, "Explain basic financial concepts."],
    ["RBI Guidelines", FileText, "What are the latest RBI guidelines on "]
  ]},
  { title: "FINANCIAL CALCULATORS", items: [
    ["EMI Calculator", Calculator, "Calculate EMI for a loan of ₹"],
    ["SIP Calculator", TrendingUp, "Calculate SIP for a monthly investment of ₹"],
    ["Simple Interest", Percent, "Calculate simple interest on ₹"],
    ["Compound Interest", TrendingUp, "Calculate compound interest on ₹"]
  ]},
  { title: "AI TOOLS", items: [
    ["Document Search", FileText, "Using financial documents, explain "],
    ["Official Web Search", Globe, "Search official financial websites for "]
  ]}
];

function App() {
  const [theme, setTheme] = useState(
    localStorage.getItem("finora-theme") || "dark"
  );

  const [conversations, setConversations] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [online, setOnline] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [copied, setCopied] = useState(null);

  const [historySearch, setHistorySearch] = useState("");
  const [aboutOpen, setAboutOpen] = useState(false);
  const composerRef = useRef(null);
  const filteredConversations = conversations.filter(chat =>
    (chat.title || "").toLowerCase().includes(historySearch.trim().toLowerCase())
  );
  function selectShortcut(prompt) {
    if (busyRef.current) return;
    setQuestion(prompt);
    if (window.innerWidth <= 650) setSidebarOpen(false);
    requestAnimationFrame(() => composerRef.current?.focus());
  }
  const bottomRef = useRef(null);
  const busyRef = useRef(false);

  useEffect(() => {
    localStorage.setItem("finora-theme", theme);
  }, [theme]);

  useEffect(() => {
    refreshConversations();

    checkHealth()
      .then(() => setOnline(true))
      .catch(() => setOnline(false));
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, loading]);

  async function refreshConversations() {
    try {
      const data = await getConversations();
      setConversations(data.conversations || []);
    } catch {
      setError("Unable to load chat history.");
    }
  }

  function newChat() {
    if (busyRef.current) return;

    setConversationId(null);
    setMessages([]);
    setQuestion("");
    setError("");
  }

  async function openChat(id) {
    if (busyRef.current) return;

    busyRef.current = true;
    setLoading(true);
    setError("");

    try {
      const data = await getChatHistory(id);

      const history = (data.history || []).flatMap(
        (item) => [
          {
            role: "user",
            content: item.question
          },
          {
            role: "assistant",
            content: item.answer,
            sources: item.sources || []
          }
        ]
      );

      setConversationId(id);
      setMessages(history);

    } catch {
      setError("Unable to open conversation.");
    } finally {
      busyRef.current = false;
      setLoading(false);
    }
  }

  async function removeChat(id) {
    if (busyRef.current) return;

    if (!window.confirm("Delete this conversation?")) {
      return;
    }

    busyRef.current = true;
    setLoading(true);

    try {
      await deleteConversation(id);

      if (conversationId === id) {
        setConversationId(null);
        setMessages([]);
        setQuestion("");
      }

      await refreshConversations();

    } catch {
      setError("Unable to delete conversation.");
    } finally {
      busyRef.current = false;
      setLoading(false);
    }
  }

  async function handleSend(text = question) {
    const input = text.trim();

    if (!input || busyRef.current) return;

    if (input.length > 2000) {
      setError("Please enter a shorter question.");
      return;
    }

    busyRef.current = true;
    setLoading(true);
    setError("");
    setQuestion("");

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: input
      }
    ]);

    try {
      const data = await sendMessage(
        input,
        conversationId
      );

      setConversationId(data.conversation_id);
      setOnline(true);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: data.answer,
          answer_type: data.answer_type,
          tools_used: data.tools_used,
          evidence_supported: data.evidence_supported,
          calculation: data.calculation,
          parameters: data.parameters,
          notice: data.notice,
          sources: data.sources || []
        }
      ]);

      await refreshConversations();

    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot connect to FastAPI. Check your backend server."
          : err.message
      );

      setMessages((previous) => previous.slice(0, -1));
      setQuestion(input);

    } finally {
      busyRef.current = false;
      setLoading(false);
    }
  }

  async function copyAnswer(text, index) {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(index);

      setTimeout(() => setCopied(null), 2000);

    } catch {
      setError("Unable to copy answer.");
    }
  }

  function renderSources(message) {
    const sources = message.sources || [];
    if (!sources.length) return null;
    return (
      <details className="sources">
        <summary><FileText size={15} /> Sources ({sources.length})</summary>
        {sources.map((source, index) => {
          let url = null;
          try {
            const parsed = new URL(source.url);
            if (parsed.protocol === "https:" || parsed.protocol === "http:") url = parsed.href;
          } catch { /* PDF or invalid URL */ }
          return <div className="source-card" key={index}>
            <FileText size={18} />
            <div>
              <strong>Source {source.id ?? index + 1}: {source.title || source.document || "Reference"}</strong>
              {url && <a href={url} target="_blank" rel="noopener noreferrer">Open source website</a>}
              <small>{source.page != null ? `Page ${source.page} · ` : ""}{source.category || "Reference"}</small>
            </div>
          </div>;
        })}
      </details>
    );
  }

  function renderAgentDetails(message) {
    const labels = { rag: "Document RAG", official_web: "Official web search", calculator: "Financial calculator", gemini_fallback: "General financial knowledge", clarification_required: "More information needed", insufficient_evidence: "Insufficient evidence", out_of_scope: "Outside financial scope", invalid_input: "Invalid input", unsupported: "Unsupported calculation" };
    return <>
      {message.answer_type && <div className="agent-meta">
        <span>{labels[message.answer_type] || message.answer_type}</span>
        {message.evidence_supported === true && <span><ShieldCheck size={14} /> AI evidence check passed</span>}
      </div>}
      {renderCalculation(message.calculation, message.parameters)}
      {message.tools_used?.length > 0 && <small className="agent-note">Tools: {message.tools_used.join(", ")}</small>}
      {message.notice && <small className="agent-note">{message.notice}</small>}
    </>;
  }

  function renderCalculation(c, params) {
    if (!c) return null;
    const money = value => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" }).format(value);
    const fields = {
      EMI: [["Monthly EMI", "monthly_emi"], ["Loan amount", "loan_amount"], ["Total interest", "total_interest"], ["Total repayment", "total_payment"]],
      SIP: [["Estimated value", "estimated_value"], ["Monthly investment", "monthly_investment"], ["Invested amount", "invested_amount"], ["Estimated returns", "estimated_returns"]],
      "Simple Interest": [["Total amount", "total_amount"], ["Principal", "principal"], ["Interest", "interest"]],
      "Compound Interest": [["Total amount", "total_amount"], ["Principal", "principal"], ["Interest", "interest"]]
    }[c.calculator];
    if (!fields) return null;
    const base = c.loan_amount ?? c.invested_amount ?? c.principal;
    const total = c.total_payment ?? c.estimated_value ?? c.total_amount;
    const percent = Number.isFinite(base) && Number.isFinite(total) && total > 0 ? Math.max(0, Math.min(100, base / total * 100)) : null;
    return <section className="calculation-card" aria-label={`${c.calculator} results`}>
      <small>{c.calculator} · Formula-based estimate</small>
      <div className="calc-grid">{fields.map(([label, key], i) => Number.isFinite(c[key]) && <div className={i === 0 ? "calc-primary" : ""} key={key}><small>{label}</small><strong>{money(c[key])}</strong></div>)}</div>
      {percent !== null && <><div className="calc-bar" role="img" aria-label={`Principal or contributions ${percent.toFixed(1)} percent of total`}><span style={{width: `${percent}%`}} /></div><small>Principal / contributions: {percent.toFixed(1)}% · Interest / growth: {(100-percent).toFixed(1)}%</small></>}
      {params && <small>Annual rate: {params.annual_rate}% · Duration: {params.years} years</small>}
      {c.notice && <small>{c.notice}</small>}
    </section>;
  }

  return (
    <div className={`app ${theme}`}>

      {sidebarOpen && (
        <aside className="sidebar">

          <div className="brand">
            <div className="brand-icon">
              <Landmark size={25} />
            </div>

            <div>
              <h2>Finora AI</h2>
              <small>Financial Intelligence</small>
            </div>

            <button
              className="icon-button close-sidebar"
              onClick={() => setSidebarOpen(false)}
              aria-label="Close sidebar"
            >
              <X size={18} />
            </button>
          </div>

          <button
            className="new-chat"
            onClick={newChat}
            disabled={loading}
          >
            <Plus size={20} />
            New Chat
          </button>

          <div className="sidebar-scroll">
            {sections.map(section => (
              <details className="sidebar-section" key={section.title} open>
                <summary>{section.title}</summary>
                {section.items.map(([label, Icon, prompt]) => (
                  <button key={label} className="sidebar-tool" disabled={loading}
                    onClick={() => selectShortcut(prompt)}>
                    <Icon size={17} /><span>{label}</span>
                  </button>
                ))}
              </details>
            ))}
            <p className="sidebar-label">CHAT HISTORY</p>
            <label className="history-search">
              <Search size={16} />
              <input aria-label="Search chat history" placeholder="Search chats..."
                value={historySearch} onChange={e => setHistorySearch(e.target.value)} />
            </label>
          <div className="history-list">
            {filteredConversations.length === 0 && (
              <p className="empty-history">
                {historySearch ? "No matching conversations." : "No conversations yet."}
              </p>
            )}

            {filteredConversations.map((chat) => (
              <div
                key={chat.id}
                className={`history-item ${
                  conversationId === chat.id ? "active" : ""
                }`}
              >
                <button
                  className="history-button"
                  onClick={() => openChat(chat.id)}
                  disabled={loading}
                >
                  <MessageSquare size={16} />
                  <span>{chat.title}</span>
                </button>

                <button
                  className="icon-button delete-button"
                  onClick={() => removeChat(chat.id)}
                  disabled={loading}
                  aria-label="Delete conversation"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            ))}
          </div>

          </div>
          <div className="sidebar-bottom">
            <button
              className="theme-button"
              onClick={() =>
                setTheme(theme === "dark" ? "light" : "dark")
              }
            >
              {theme === "dark"
                ? <Sun size={19} />
                : <Moon size={19} />}

              {theme === "dark"
                ? "Light Mode"
                : "Dark Mode"}
            </button>

            <button className="theme-button" onClick={() => setAboutOpen(v => !v)} aria-expanded={aboutOpen}>
              <Info size={19} /> About Finora AI
            </button>
            {aboutOpen && <p className="sidebar-about">Financial information assistant using Agentic RAG, Gemini, official web search and Python calculators. Tool shortcuts prepare questions; the backend selects the tool automatically.</p>}
            <small>Finora AI · Version 2.0</small>
          </div>

        </aside>
      )}

      <main className="main">

        <header className="header">
          <div className="header-title">
            <button
              className="icon-button"
              onClick={() => setSidebarOpen(!sidebarOpen)}
              aria-label="Toggle sidebar"
            >
              <Menu size={22} />
            </button>

            <span>Financial Assistant</span>
          </div>

          <div className="server-status">
            <span className={online ? "online" : "offline"} />
            {online ? "Connected" : "Disconnected"}
          </div>
        </header>

        <section className="chat-area">

          {messages.length === 0 && !loading && (
            <div className="welcome">

              <div className="welcome-icon">
                <Landmark size={38} />
              </div>

              <h1>Welcome to Finora AI</h1>

              <p>
                Understand finance with intelligent,
                document-grounded answers, official web search and financial calculations.
              </p>


            </div>
          )}

          <div className="messages">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`message ${message.role}`}
              >
                {message.role === "assistant" && (
                  <div className="assistant-avatar">
                    <Landmark size={20} />
                  </div>
                )}

                <div className="message-content">

                  <strong className="message-name">
                    {message.role === "user"
                      ? "You"
                      : "Finora AI"}
                  </strong>

                  <p>{message.content}</p>

                  {message.role === "assistant" && (
                    <>
                      {renderAgentDetails(message)}
                      {renderSources(message)}

                      <button
                        className="copy-button"
                        onClick={() =>
                          copyAnswer(message.content, index)
                        }
                      >
                        {copied === index
                          ? <Check size={15} />
                          : <Copy size={15} />}

                        {copied === index
                          ? "Copied"
                          : "Copy answer"}
                      </button>
                    </>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="loading-message">
                <LoaderCircle
                  className="spinner"
                  size={21}
                />
                Processing your request...
              </div>
            )}

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            <div ref={bottomRef} />
          </div>

        </section>

        <footer className="composer">

          <form
            className="input-box"
            onSubmit={(event) => {
              event.preventDefault();
              handleSend();
            }}
          >
            <textarea
              ref={composerRef}
              value={question}
              placeholder="Ask a financial question..."
              maxLength={2000}
              rows={2}
              onChange={(event) =>
                setQuestion(event.target.value)
              }
              onKeyDown={(event) => {
                if (
                  event.key === "Enter" &&
                  !event.shiftKey &&
                  !event.nativeEvent.isComposing
                ) {
                  event.preventDefault();
                  handleSend();
                }
              }}
            />

            <button
              type="submit"
              className="send-button"
              disabled={loading || !question.trim()}
              aria-label="Send question"
            >
              {loading
                ? <LoaderCircle className="spinner" size={22} />
                : <ArrowUp size={22} />}
            </button>
          </form>

          <p className="disclaimer">
            Powered by Agentic RAG, Gemini and Python calculators.
            For informational purposes only.
          </p>

        </footer>

      </main>
    </div>
  );
}

export default App;
