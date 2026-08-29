from pathlib import Path

from codeatlas.indexing.service import IndexingService
from codeatlas.repository.git import GitRepository
from codeatlas.repository.ingestion import RepositoryIngestionService


class FakeGitRepository(GitRepository):
    def __init__(self):
        self.cloned_url = None
        self.cloned_destination = None

    def repository_name(self, repository_url: str) -> str:
        return "test-repo"

    def clone(
        self,
        repository_url: str,
        destination: Path,
    ) -> Path:
        self.cloned_url = repository_url
        self.cloned_destination = destination
        destination.mkdir(
            parents=True,
            exist_ok=True,
        )
        return destination


class FakeIndexingService(IndexingService):
    def __init__(self):
        self.indexed_path = None
        self.indexed_repository_id = None

    def index(
        self,
        repository_path: str,
        repository_id: str,
    ) -> int:
        self.indexed_path = repository_path
        self.indexed_repository_id = repository_id

        return 10


def test_repository_ingestion():
    git_repository = FakeGitRepository()
    indexing_service = FakeIndexingService()

    service = RepositoryIngestionService(
        git_repository=git_repository,
        indexing_service=indexing_service,
    )

    count = service.ingest(
        "https://github.com/user/test-repo.git"
    )

    assert count == 10

    assert (
        git_repository.cloned_url
        == "https://github.com/user/test-repo.git"
    )

    assert git_repository.cloned_destination is not None
    assert git_repository.cloned_destination.name == "test-repo"

    assert indexing_service.indexed_path is not None
    assert (
        indexing_service.indexed_path
        == str(git_repository.cloned_destination)
    )

    assert indexing_service.indexed_repository_id == "test-repo"