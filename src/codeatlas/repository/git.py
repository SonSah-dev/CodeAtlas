import subprocess
from pathlib import Path
from urllib.parse import urlparse


class GitRepository:
    def clone(
        self,
        repository_url: str,
        destination: Path,
    ) -> Path:
        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        subprocess.run(
            [
                "git",
                "clone",
                "--depth",
                "1",
                repository_url,
                str(destination),
            ],
            check=True,
        )

        return destination

    def repository_name(self, repository_url: str) -> str:
        path = urlparse(repository_url).path.rstrip("/")

        name = Path(path).name

        if name.endswith(".git"):
            name = name[:-4]

        if not name:
            raise ValueError(
                f"Could not determine repository name from URL: "
                f"{repository_url}"
            )

        return name