from __future__ import annotations

from typing import List, Optional, Sequence, Tuple, override

from langchain_core.documents import Document
from langchain_postgres import PGEngine, PGVectorStore
from sqlalchemy.exc import ProgrammingError
from sqlalchemy import text

from .base import MetadataFilter, VectorStore


class PgVectorStore(VectorStore):
    """Thin wrapper around LangChain PGVectorStore."""

    def __init__(self, store: PGVectorStore) -> None:
        self._store = store

    @override
    def upsert(self, documents: Sequence[Document]) -> List[str]:
        return self._store.add_documents(documents)

    @override
    def delete_by_document_id(self, document_id: str) -> None:
        vs = getattr(self._store, "_PGVectorStore__vs", None)
        engine = getattr(self._store, "_engine", None)
        if vs is None or engine is None:
            # Fallback for unexpected store implementations.
            self._store.delete(filter={"document_id": document_id})
            return

        def _escape_identifier(name: str) -> str:
            return name.replace('"', '""')

        schema_name = _escape_identifier(vs.schema_name)
        table_name = _escape_identifier(vs.table_name)
        metadata_json_column = vs.metadata_json_column
        metadata_columns = set(vs.metadata_columns)

        if metadata_json_column:
            column_name = _escape_identifier(metadata_json_column)
            query = (
                f'DELETE FROM "{schema_name}"."{table_name}" '
                f'WHERE "{column_name}"->>\'document_id\' = :document_id'
            )
        elif "document_id" in metadata_columns:
            query = (
                f'DELETE FROM "{schema_name}"."{table_name}" '
                f'WHERE "document_id" = :document_id'
            )
        else:
            raise ValueError(
                "Document metadata does not include document_id in a "
                "JSON column or a dedicated metadata column."
            )

        async def _delete() -> None:
            async with engine._pool.connect() as conn:
                await conn.execute(text(query), {"document_id": document_id})
                await conn.commit()

        engine._run_as_sync(_delete())

    @override
    def search(
            self,
            query: str,
            k: int,
            metadata_filter: Optional[MetadataFilter] = None,
    ) -> List[Document]:
        return self._store.similarity_search(query, k=k, filter=metadata_filter)

    @override
    def search_with_score(
            self,
            query: str,
            k: int,
            metadata_filter: Optional[MetadataFilter] = None,
    ) -> List[Tuple[Document, float]]:
        return self._store.similarity_search_with_score(query, k=k, filter=metadata_filter)

    @override
    def count_by_document_id(self, document_id: str) -> int:
        vs = getattr(self._store, "_PGVectorStore__vs", None)
        engine = getattr(self._store, "_engine", None)
        if vs is None or engine is None:
            # Fallback for unexpected store implementations.
            return 0

        def _escape_identifier(name: str) -> str:
            return name.replace('"', '""')

        schema_name = _escape_identifier(vs.schema_name)
        table_name = _escape_identifier(vs.table_name)
        metadata_json_column = vs.metadata_json_column
        metadata_columns = set(vs.metadata_columns)

        if metadata_json_column:
            column_name = _escape_identifier(metadata_json_column)
            query = (
                f'SELECT COUNT(*) FROM "{schema_name}"."{table_name}" '
                f'WHERE "{column_name}"->>\'document_id\' = :document_id'
            )
        elif "document_id" in metadata_columns:
            query = (
                f'SELECT COUNT(*) FROM "{schema_name}"."{table_name}" '
                f'WHERE "document_id" = :document_id'
            )
        else:
            return 0

        async def _count() -> int:
            async with engine._pool.connect() as conn:
                result = await conn.execute(text(query), {"document_id": document_id})
                row = result.fetchone()
                return int(row[0]) if row else 0

        return int(engine._run_as_sync(_count()))


    @classmethod
    def from_connection_string(
            cls,
            connection_string: str,
            table_name: str,
            embedding,
            vector_size: int,
            metadata_json_column: str = "langchain_metadata",
            overwrite_existing: bool = False,
            init_table: bool = True,
    ) -> "PgVectorStore":
        engine = PGEngine.from_connection_string(connection_string)
        if init_table:
            try:
                engine.init_vectorstore_table(
                    table_name=table_name,
                    vector_size=vector_size,
                    metadata_json_column=metadata_json_column,
                    overwrite_existing=overwrite_existing,
                )
            except ProgrammingError as exc:
                if not _is_duplicate_table_error(exc):
                    raise
        store = PGVectorStore.create_sync(
            engine=engine,
            embedding_service=embedding,
            table_name=table_name,
        )
        return cls(store)


def _is_duplicate_table_error(exc: ProgrammingError) -> bool:
    orig = getattr(exc, "orig", None)
    if orig is not None and getattr(orig, "sqlstate", None) == "42P07":
        return True
    message = str(exc).lower()
    return "already exists" in message or "duplicate table" in message
