from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Sequence, Tuple

from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStore as BaseVectorStore

MetadataFilter = Dict[str, Any]


class VectorStore(ABC):

    _store: BaseVectorStore

    def get_vector_store(self) -> BaseVectorStore:
        return self._store

    @abstractmethod
    def upsert(self, documents: Sequence[Document]) -> List[str]:
        """Insert or update documents and return their IDs."""
        raise NotImplementedError

    @abstractmethod
    def delete_by_document_id(self, document_id: str) -> None:
        """Delete a document by its ID."""
        raise NotImplementedError

    @abstractmethod
    def search(
        self,
        query: str,
        k: int,
        metadata_filter: Optional[MetadataFilter] = None,
    ) -> List[Document]:
        """Return the top-k documents relevant to the query."""
        raise NotImplementedError

    @abstractmethod
    def search_with_score(
        self,
        query: str,
        k: int,
        metadata_filter: Optional[MetadataFilter] = None,
    ) -> List[Tuple[Document, float]]:
        """Return the top-k documents relevant to the query, with scores."""
        raise NotImplementedError

    @abstractmethod
    def count_by_document_id(self, document_id: str) -> int:
        """Return the number of stored chunks for a document."""
        raise NotImplementedError
