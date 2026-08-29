from pathlib import Path
from tempfile import TemporaryDirectory

from codeatlas.indexing.service import IndexingService
from codeatlas.repository.git import GitRepository


class RepositoryIngestionService:
    def __init__(
        self,
        git_repository: GitRepository,
        indexing_service: IndexingService,
    ):
        self.git_repository = git_repository
        self.indexing_service = indexing_service

    def ingest(self, repository_url: str) -> int:
        repository_name = self.git_repository.repository_name(
            repository_url
        )

        with TemporaryDirectory() as temp_dir:
            repository_path = Path(temp_dir) / repository_name

            self.git_repository.clone(
                repository_url=repository_url,
                destination=repository_path,
            )

            return self.indexing_service.index(
                repository_path=str(repository_path),
                repository_id=repository_name,
            )