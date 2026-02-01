import psycopg
import os

from fortune_processor.abc_destination import AbstractDestination
from fortune_processor.fortune import Fortune
from fortune_processor.tools.embedings import Embeddings


class PgRag(AbstractDestination):

    _name: str = 'pg_rag'

    def __init__(self) -> None:
        super().__init__()
        self.embeddings = Embeddings()
        self.pg_dsn: str = os.getenv('PG_DSN') or ''

    def test_connection(self) -> str:
        pass

    def init(self) -> str:
        pass

    def populate(self, fortune_list: list[Fortune]) -> None:
        for item in fortune_list:
            if item.fortune == '':
                continue

            try:
                vector: list[float] = self.embeddings.calculate(item.fortune)
            except Exception as e:
                print(e)
                print(item)
                exit(1)

            with psycopg.connect(conninfo=self.pg_dsn) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO documents (fortune, file, index, length, language, fortune_hash, embed)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            item.fortune,
                            item.file,
                            item.index,
                            item.length,
                            item.language,
                            item.text_hash,
                            vector,
                        )
                    )
