import {
  FileCode2,
  Layers3,
  GitCommitHorizontal,
  BrainCircuit,
  GitBranch,
  ShieldCheck,
  Network,
  Code2,
  ArrowUpRight
} from "lucide-react";

const suggestions = [
  {
    icon: Network,
    title: "Explore architecture",
    question: "Explain the architecture of this repository."
  },
  {
    icon: ShieldCheck,
    title: "Analyze authentication",
    question: "How does authentication work?"
  },
  {
    icon: Code2,
    title: "Understand code",
    question: "Explain the main application flow."
  },
  {
    icon: GitBranch,
    title: "Explore dependencies",
    question: "Which technologies are used in this project?"
  }
];

export default function Dashboard({ repository, onSuggestion, busy }) {
  return (
    <div className={repository ? "dashboard" : "dashboard empty-dashboard"}>
      {repository && (
        <div className="metrics-grid">
          <div className="metric-card green-card">
            <FileCode2 size={20} />
            <span>Indexed files</span>
            <strong>{repository.total_files}</strong>
          </div>

          <div className="metric-card red-card">
            <Layers3 size={20} />
            <span>Code chunks</span>
            <strong>{repository.total_chunks}</strong>
          </div>

          <div className="metric-card neutral-card">
            <GitCommitHorizontal size={20} />
            <span>Commit</span>
            <strong className="commit-value">
              {repository.commit_sha.slice(0, 7)}
            </strong>
          </div>
        </div>
      )}

      <div className={repository ? "welcome-screen compact" : "welcome-screen"}>
        <div className="welcome-icon" aria-hidden="true">          
          
          
          <BrainCircuit size={42} strokeWidth={1.5} />
        </div>

        <h2>
          What are we<br />
          <span>exploring today?</span>
        </h2>

        <p>
          Understand your codebase, discover its architecture and explore
          how your software works with AI.
        </p>

        {repository ? (
          <>
            <div className="active-repository">
              <span className="status-dot online" />
              {repository.repo_name}
            </div>

            <div className="suggestion-grid">
              {suggestions.map(({ icon: Icon, title, question }) => (
                <button
                  key={question}
                  type="button"
                  className="suggestion-card"
                  disabled={Boolean(busy)}
                  onClick={() => onSuggestion(question)}
                >
                  <div className="suggestion-header">
                    <span className="suggestion-icon">
                      <Icon size={19} />
                    </span>
                    <ArrowUpRight size={17} className="suggestion-arrow" />
                  </div>
                  <strong>{title}</strong>
                  <p>{question}</p>
                </button>
              ))}
            </div>
          </>
        ) : (
          <div className="welcome-highlight">
            <GitBranch size={17} />
            Start by indexing a GitHub repository in the sidebar.
          </div>
        )}
      </div>
    </div>
  );
}
