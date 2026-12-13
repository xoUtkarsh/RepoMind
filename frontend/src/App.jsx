import { useEffect, useRef, useState } from "react";

import {
  Send,
  Terminal,
  GitFork as Github,
  LoaderCircle,
  AlertCircle,
  X,
  Activity,
  BrainCircuit
} from "lucide-react";

import Sidebar from "./components/Sidebar";
import Dashboard from "./components/Dashboard";
import ChatMessage from "./components/ChatMessage";

import {
  getHealth,
  getRepositories,
  indexRepository,
  askQuestion,
  deleteRepository,
  getErrorMessage
} from "./services/api";


export default function App() {
  const [repositories, setRepositories] = useState([]);
  const [selectedId, setSelectedId] = useState(null);

  const [repoUrl, setRepoUrl] = useState("");
  const [question, setQuestion] = useState("");

  const [conversations, setConversations] = useState({});

  const [health, setHealth] = useState(null);
  const [topK, setTopK] = useState(5);

  const [busy, setBusy] = useState("startup");
  const [error, setError] = useState("");

  const messagesEndRef = useRef(null);

  const selectedRepository = repositories.find(
    (repo) => repo.collection_id === selectedId
  );

  const messages = conversations[selectedId] || [];


  const refreshData = async () => {
    try {
      const healthData = await getHealth();

      setHealth(healthData);

      const repositoryData = await getRepositories();

      setRepositories(repositoryData);

      setSelectedId((currentId) =>
        repositoryData.some(
          (repo) => repo.collection_id === currentId
        )
          ? currentId
          : repositoryData[0]?.collection_id || null
      );
    } catch (err) {
      setHealth(null);
      setError(getErrorMessage(err));
    }
  };


  useEffect(() => {
    refreshData().finally(() => setBusy(null));
  }, []);


  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages.length, selectedId, busy]);


  const handleIndex = async (event) => {
    event.preventDefault();

    if (!repoUrl.trim() || busy) {
      return;
    }

    setBusy("index");
    setError("");

    try {
      const repository = await indexRepository(
        repoUrl.trim()
      );

      setRepositories((previous) => [
        repository,
        ...previous.filter(
          (repo) =>
            repo.collection_id !== repository.collection_id
        )
      ]);

      setSelectedId(repository.collection_id);
      setRepoUrl("");

    } catch (err) {
      setError(getErrorMessage(err));

    } finally {
      setBusy(null);
    }
  };


  const handleSelectRepository = (repository) => {
    setSelectedId(repository.collection_id);
    setQuestion("");
    setError("");
  };


  const appendMessage = (collectionId, message) => {
    setConversations((previous) => ({
      ...previous,
      [collectionId]: [
        ...(previous[collectionId] || []),
        message
      ]
    }));
  };


  const handleSend = async (event) => {
    event.preventDefault();

    const currentQuestion = question.trim();
    const collectionId = selectedId;

    if (!currentQuestion || !collectionId || busy) {
      return;
    }

    setBusy("chat");
    setError("");

    const history = (conversations[collectionId] || [])
      .filter((message) => message.content.trim())
      .slice(-6)
      .map((message) => ({
        role: message.role,
        content: message.content.slice(0, 2000)
      }));

    appendMessage(collectionId, {
      role: "user",
      content: currentQuestion
    });

    setQuestion("");

    try {
      const response = await askQuestion(
        collectionId,
        currentQuestion,
        topK,
        history
      );

      appendMessage(collectionId, {
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        responseTime: response.response_time,
        searchQuery: response.search_query
      });

    } catch (err) {
      setError(getErrorMessage(err));
      setQuestion(currentQuestion);

    } finally {
      setBusy(null);
    }
  };


  const handleDelete = async (collectionId) => {
    if (busy) {
      return;
    }

    const confirmed = window.confirm(
      "Delete this repository's vector index?"
    );

    if (!confirmed) {
      return;
    }

    setBusy("delete");
    setError("");

    try {
      await deleteRepository(collectionId);

      const remaining = repositories.filter(
        (repo) => repo.collection_id !== collectionId
      );

      setRepositories(remaining);

      setConversations((previous) => {
        const updated = { ...previous };
        delete updated[collectionId];
        return updated;
      });

      if (selectedId === collectionId) {
        setSelectedId(
          remaining[0]?.collection_id || null
        );
      }

    } catch (err) {
      setError(getErrorMessage(err));

    } finally {
      setBusy(null);
    }
  };


  const clearChat = () => {
    setConversations((previous) => ({
      ...previous,
      [selectedId]: []
    }));
  };


  const handleRefresh = async () => {
    setBusy("refresh");
    setError("");

    try {
      await refreshData();
    } finally {
      setBusy(null);
    }
  };


  return (
    <div className="app-shell">

      <Sidebar
        repositories={repositories}
        selectedRepository={selectedRepository}
        onSelectRepository={handleSelectRepository}
        repoUrl={repoUrl}
        setRepoUrl={setRepoUrl}
        onIndex={handleIndex}
        onDelete={handleDelete}
        onRefresh={handleRefresh}
        onClearChat={clearChat}
        health={health}
        topK={topK}
        setTopK={setTopK}
        busy={busy}
      />

      <main className="main-content">

        <header className="topbar">

          <div className="workspace-title">
            <Terminal size={23} />

            <div>
              <h2>Repository Workspace</h2>

              <span>
                {selectedRepository?.repo_name ||
                  "No repository selected"}
              </span>
            </div>
          </div>

          <div className="header-actions">

            {selectedRepository && (
              <a
                href={selectedRepository.repo_url}
                target="_blank"
                rel="noopener noreferrer"
                className="github-link"
              >
                <Github size={18} />
                GitHub
              </a>
            )}

            <div className="gpu-badge">
              <Activity size={16} />

              {health
                ? health.gpu_available
                  ? "GPU Accelerated"
                  : "CPU Mode"
                : "Offline"}
            </div>

          </div>

        </header>

        {error && (
          <div className="error-banner">
            <AlertCircle size={20} />

            <span>{error}</span>

            <button
              onClick={() => setError("")}
              title="Dismiss error"
            >
              <X size={18} />
            </button>
          </div>
        )}

        <section className="chat-area">

          {messages.length === 0 ? (
            <Dashboard
              repository={selectedRepository}
              onSuggestion={setQuestion}
              busy={busy}
            />
          ) : (
            <div className="messages-container">

              {messages.map((message, index) => (
                <ChatMessage
                  key={`${selectedId}-${index}`}
                  message={message}
                />
              ))}

            </div>
          )}

          {busy === "chat" && (
            <div className="thinking-indicator">

              <BrainCircuit size={24} />

              <div>
                <strong>Analyzing your codebase...</strong>

                <p>
                  Retrieving relevant source code and
                  generating an answer.
                </p>
              </div>

              <LoaderCircle size={22} className="spin" />

            </div>
          )}

          {busy === "index" && (
            <div className="thinking-indicator">
              <LoaderCircle size={23} className="spin" />

              <div>
                <strong>Indexing repository...</strong>

                <p>
                  Cloning, chunking and generating
                  vector embeddings.
                </p>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />

        </section>

        <footer className="chat-footer">

          <form
            className="chat-input-container"
            onSubmit={handleSend}
          >
            <textarea
              value={question}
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

                  event.currentTarget.form.requestSubmit();
                }
              }}
              placeholder={
                selectedRepository
                  ? "Ask your codebase anything..."
                  : "Index or select a repository first..."
              }
              disabled={!selectedRepository || Boolean(busy)}
              maxLength={2000}
              rows={2}
            />

            <button
              className="send-button"
              type="submit"
              title="Send message"
              disabled={
                !selectedRepository ||
                !question.trim() ||
                Boolean(busy)
              }
            >
              {busy === "chat" ? (
                <LoaderCircle size={22} className="spin" />
              ) : (
                <Send size={22} />
              )}
            </button>
          </form>

          <p className="footer-note">
            Local RAG inference · Verify answers against
            referenced source code.
          </p>

        </footer>

      </main>
    </div>
  );
}