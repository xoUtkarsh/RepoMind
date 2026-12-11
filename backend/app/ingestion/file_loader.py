from pathlib import PurePosixPath

from git import Repo
from langchain_core.documents import Document


class FileLoader:

    SUPPORTED_EXTENSIONS = {
        ".py": "python",
        ".java": "java",
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".html": "html",
        ".css": "css",
        ".sql": "sql",
        ".json": "json",
        ".xml": "xml",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".md": "markdown",
        ".txt": "text",
        ".properties": "properties",
        ".toml": "toml",
        ".sh": "shell"
    }

    EXCLUDED_DIRECTORIES = {
        ".git",
        ".idea",
        ".vscode",
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        "target",
        "build",
        "dist"
    }

    EXCLUDED_FILES = {
        "package-lock.json",
        "credentials.json",
        "secrets.json"
    }

    def __init__(self, max_file_size: int = 500_000):
        self.max_file_size = max_file_size

    def is_supported_file(self, file_path: PurePosixPath) -> bool:

        if any(
            part in self.EXCLUDED_DIRECTORIES
            for part in file_path.parts
        ):
            return False

        if file_path.name.lower() in self.EXCLUDED_FILES:
            return False

        return (
            file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS
            or file_path.name == "Dockerfile"
        )

    def load_files(self, repo: Repo) -> list[Document]:

        documents = []

        for entry in repo.head.commit.tree.traverse():

            if entry.type != "blob":
                continue

            # Only process regular files.
            if entry.mode not in (0o100644, 0o100755):
                continue

            file_path = PurePosixPath(entry.path)

            if not self.is_supported_file(file_path):
                continue

            if entry.size > self.max_file_size:
                continue

            try:
                content = entry.data_stream.read().decode("utf-8")
            except UnicodeDecodeError:
                continue

            if not content.strip() or "\x00" in content:
                continue

            language = self.SUPPORTED_EXTENSIONS.get(
                file_path.suffix.lower(),
                "dockerfile"
            )

            document = Document(
                page_content=content,
                metadata={
                    "repository": repo.remotes.origin.url,
                    "commit_sha": repo.head.commit.hexsha,
                    "file_path": entry.path,
                    "file_name": file_path.name,
                    "language": language,
                    "start_line": 1,
                    "end_line": len(content.splitlines())
                }
            )

            documents.append(document)

        print(f"Total documents loaded: {len(documents)}")

        return documents