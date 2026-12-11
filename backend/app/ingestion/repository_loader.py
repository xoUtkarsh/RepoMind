import re
from pathlib import Path
from tempfile import mkdtemp

from git import Repo


class RepositoryLoader:

    def __init__(self, base_dir: str = "data/repositories"):
        self.base_dir = Path(base_dir).resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def validate_url(self, repo_url: str) -> bool:
        pattern = r"https://github\.com/[\w.-]+/[\w.-]+/?"

        return bool(re.fullmatch(pattern, repo_url))

    def clone_repository(self, repo_url: str) -> Repo:

        repo_url = repo_url.strip().rstrip("/")

        if not self.validate_url(repo_url):
            raise ValueError("Invalid GitHub repository URL")

        repo_name = repo_url.split("/")[-1].removesuffix(".git")

        repo_path = Path(
            mkdtemp(
                prefix=f"{repo_name}-",
                dir=self.base_dir
            )
        )

        print(f"Cloning repository: {repo_name}")

        repo = Repo.clone_from(
            repo_url,
            str(repo_path),
            depth=1
        )

        print(f"Repository cloned successfully: {repo_path}")

        return repo