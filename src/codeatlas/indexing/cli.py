import sys

from google import genai
from qdrant_client import QdrantClient

from codeatlas.embeddings.gemini_provider import GeminiEmbeddingProvider
from codeatlas.indexing.service import IndexingService
from codeatlas.repository.git import GitRepository
from codeatlas.repository.ingestion import RepositoryIngestionService
from codeatlas.vectorstore.qdrant_store import QdrantVectorStore


def create_indexing_service() -> IndexingService:
    client = genai.Client()

    embedding_provider = GeminiEmbeddingProvider(client)

    qdrant_client = QdrantClient(
        host="localhost",
        port=6333,
    )

    vector_store = QdrantVectorStore(
        client=qdrant_client,
        collection_name="codeatlas",
        vector_size=3072,
    )

    vector_store.create_collection()

    return IndexingService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )


def main() -> None:
    if len(sys.argv) < 2:
        print(
            "Usage:\n"
            "  python -m codeatlas.indexing.cli "
            "<repository_path> <repository_id>\n"
            "  python -m codeatlas.indexing.cli "
            "<github_url>"
        )
        sys.exit(1)

    repository_source = sys.argv[1]

    indexing_service = create_indexing_service()

    if repository_source.startswith(
        ("https://github.com/", "http://github.com/")
    ):
        git_repository = GitRepository()

        ingestion_service = RepositoryIngestionService(
            git_repository=git_repository,
            indexing_service=indexing_service,
        )

        count = ingestion_service.ingest(
            repository_source,
        )

        repository_id = git_repository.repository_name(
            repository_source,
        )

        print(
            f"Indexed {count} chunks "
            f"from repository '{repository_id}'"
        )

        return

    if len(sys.argv) != 3:
        print(
            "Usage: python -m codeatlas.indexing.cli "
            "<repository_path> <repository_id>"
        )
        sys.exit(1)

    repository_path = sys.argv[1]
    repository_id = sys.argv[2]

    count = indexing_service.index(
        repository_path=repository_path,
        repository_id=repository_id,
    )

    print(
        f"Indexed {count} chunks "
        f"from repository '{repository_id}'"
    )


if __name__ == "__main__":
    main()

