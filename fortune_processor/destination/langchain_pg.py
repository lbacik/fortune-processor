import os
from pydantic import SecretStr
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

from fortune_processor.abc_destination import AbstractDestination
from fortune_processor.fortune import Fortune
from fortune_processor.vectorstore.pgvector import PgVectorStore


class LangChainPostgres(AbstractDestination):

    _name: str = 'lcp'

    def __init__(self):
        super().__init__()
        self._vector_store = None

    def init(self, init_table = True) -> None:
        dimensions = int(os.getenv('VECTOR_SIZE'))
        embedding_service = OpenAIEmbeddings(
            model=os.getenv('EMBEDDING_MODEL'),
            api_key=SecretStr(os.getenv("OPENAI_API_KEY")),
            dimensions=dimensions,
        )
        self._vector_store = PgVectorStore.from_connection_string(
            os.getenv('PG_DSN'),
            os.getenv('LANGCHAIN_PG_TABLE'),
            embedding_service,
            vector_size=dimensions,
            init_table=init_table,
        )

    def populate(self, fortune_list: list[Fortune]) -> None:
        if self._vector_store is None:
            self.init(init_table=False)
        documents = self._convert_fortunes_to_documents(fortune_list)
        self._vector_store.upsert(documents)

    def _convert_fortunes_to_documents(self, fortune_list: list[Fortune]) -> list[Document]:
        documents: list[Document] = []
        for fortune in fortune_list:
            documents.append(Document(page_content=fortune.fortune, metadata=self._create_metadata(fortune)))
        return documents

    @staticmethod
    def _create_metadata(fortune: Fortune) -> dict:
        return {
            'file': fortune.file,
            'index': fortune.index,
            'language': fortune.language,
        }

