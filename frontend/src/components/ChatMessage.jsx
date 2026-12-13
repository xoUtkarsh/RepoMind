import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";

import {
  BrainCircuit,
  User,
  FileCode2,
  ExternalLink,
  Clock3,
  Copy
} from "lucide-react";

export default function ChatMessage({ message }) {
  const isAssistant = message.role === "assistant";

  const copyMessage = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
    } catch {
      window.alert("Unable to copy the response.");
    }
  };

  return (
    <article
      className={`chat-message ${
        isAssistant ? "assistant-message" : "user-message"
      }`}
    >
      <div className="message-avatar">
        {isAssistant ? (
          <BrainCircuit size={21} />
        ) : (
          <User size={21} />
        )}
      </div>

      <div className="message-content">

        <div className="message-header">

          <strong>
            {isAssistant ? "RepoMind" : "You"}
          </strong>

          {message.responseTime !== undefined && (
            <span className="response-time">
              <Clock3 size={13} />
              {message.responseTime}s
            </span>
          )}

          {isAssistant && (
            <button
              className="icon-button"
              title="Copy response"
              onClick={copyMessage}
            >
              <Copy size={15} />
            </button>
          )}

        </div>

        <div className="markdown-content">

          {isAssistant ? (
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              rehypePlugins={[rehypeHighlight]}
              skipHtml
            >
              {message.content}
            </ReactMarkdown>
          ) : (
            <p className="whitespace-pre-wrap">
              {message.content}
            </p>
          )}

        </div>

        {isAssistant && message.sources?.length > 0 && (
          <div className="source-section">

            <h4>
              <FileCode2 size={17} />
              Retrieved source references
            </h4>

            {message.sources.map((source) => (
              <a
                key={source.reference}
                className="source-card"
                href={source.github_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                <FileCode2 size={18} />

                <div>
                  <strong>
                    [{source.reference}]{" "}
                    {source.file_path}
                  </strong>

                  <p>
                    {source.language} · Lines{" "}
                    {source.start_line}–{source.end_line}
                  </p>
                </div>

                <ExternalLink size={15} />
              </a>
            ))}

          </div>
        )}

      </div>
    </article>
  );
}