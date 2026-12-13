import {
  BrainCircuit,
  GitFork as Github,
  GitBranch,
  FolderGit2,
  Trash2,
  Cpu,
  Database,
  RefreshCw,
  LoaderCircle,
  MessageSquarePlus
} from "lucide-react";

export default function Sidebar({
  repositories,
  selectedRepository,
  onSelectRepository,
  repoUrl,
  setRepoUrl,
  onIndex,
  onDelete,
  onRefresh,
  onClearChat,
  health,
  topK,
  setTopK,
  busy
}) {
  return (
    <aside className="sidebar">

      <div className="brand">
        <div className="brand-icon">
          <BrainCircuit size={29} />
        </div>

        <div>
          <h1>
            Repo<span>Mind</span>
          </h1>

          <p>Codebase Intelligence</p>
        </div>
      </div>

      <section className="sidebar-section">
        <div className="section-heading">
          REPOSITORY INDEXING
        </div>

        <form onSubmit={onIndex}>
          <div className="input-wrapper">
            <Github size={18} />

            <input
              type="url"
              value={repoUrl}
              onChange={(event) =>
                setRepoUrl(event.target.value)
              }
              placeholder="GitHub repository URL"
              disabled={Boolean(busy)}
              required
            />
          </div>

          <button
            type="submit"
            className="index-button"
            disabled={Boolean(busy)}
          >
            {busy === "index" ? (
              <LoaderCircle size={17} className="spin" />
            ) : (
              <GitBranch size={17} />
            )}

            {busy === "index"
              ? "Indexing repository..."
              : "Index Repository"}
          </button>
        </form>
      </section>

      <section className="sidebar-section repository-section">

        <div className="section-heading section-row">
          YOUR REPOSITORIES

          <button
            className="icon-button"
            title="Refresh repositories"
            onClick={onRefresh}
            disabled={Boolean(busy)}
          >
            <RefreshCw size={15} />
          </button>
        </div>

        <div className="repository-list">

          {repositories.length === 0 && (
            <p className="muted-text">
              Index a GitHub repository to get started.
            </p>
          )}

          {repositories.map((repo) => (
            <div
              key={repo.collection_id}
              className={`repository-item ${
                selectedRepository?.collection_id ===
                repo.collection_id
                  ? "selected"
                  : ""
              }`}
            >
              <button
                className="repository-select"
                disabled={Boolean(busy)}
                onClick={() => onSelectRepository(repo)}
              >
                <FolderGit2 size={19} />

                <div className="repository-info">
                  <strong>{repo.repo_name}</strong>

                  <p>
                    {repo.total_chunks} chunks ·{" "}
                    {repo.commit_sha.slice(0, 7)}
                  </p>

                  <span className="indexed-label">
                    ● Indexed
                  </span>
                </div>
              </button>

              <button
                className="delete-button"
                title={`Delete ${repo.repo_name}`}
                disabled={Boolean(busy)}
                onClick={() =>
                  onDelete(repo.collection_id)
                }
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>
      </section>

      <section className="sidebar-section">

        <div className="section-heading section-row">
          RETRIEVAL SETTINGS
          <span className="green-text">{topK}</span>
        </div>

        <label className="muted-text" htmlFor="top-k">
          Retrieved documents (Top K)
        </label>

        <input
          id="top-k"
          className="range-input"
          type="range"
          min="1"
          max="10"
          value={topK}
          disabled={Boolean(busy)}
          onChange={(event) =>
            setTopK(Number(event.target.value))
          }
        />

        <div className="range-labels">
          <span>1</span>
          <span>10</span>
        </div>

        <button
          className="secondary-button"
          onClick={onClearChat}
          disabled={Boolean(busy) || !selectedRepository}
        >
          <MessageSquarePlus size={17} />
          Clear conversation
        </button>
      </section>

      <section className="system-section">

        <div className="section-heading">
          SYSTEM STATUS
        </div>

        <div className="system-card">

          <div className="system-row">
            <Cpu size={17} />

            <div>
              <span>Inference device</span>
              <strong>
                {health?.device || "Unavailable"}
              </strong>
            </div>
          </div>

          <div className="system-row">
            <BrainCircuit size={17} />

            <div>
              <span>Language model</span>
              <strong>
                {health?.llm_model?.split("/").pop() ||
                  "Unavailable"}
              </strong>
            </div>
          </div>

          <div className="system-row">
            <Database size={17} />

            <div>
              <span>Vector database</span>
              <strong>ChromaDB</strong>
            </div>
          </div>

          <div className="connection-status">
            <span
              className={`status-dot ${
                health?.status === "UP"
                  ? "online"
                  : "offline"
              }`}
            />

            {health?.status === "UP"
              ? "Backend connected"
              : "Backend disconnected"}
          </div>
        </div>
      </section>

    </aside>
  );
}