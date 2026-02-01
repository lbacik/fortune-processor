import os
from collections.abc import Sequence

from ollama import Client, EmbedResponse


class Embeddings:

    def __init__(self) -> None:
        self.client = Client(
            host='%s:%s' % (os.getenv('LLM_HOST'), os.getenv('LLM_PORT')),
        )
        self.embeddings_model: str = os.getenv('EMBEDDINGS_MODEL') or ''

    def calculate(self, text: str) -> list[float]:
        response: EmbedResponse = self.client.embed(model=self.embeddings_model, input=text)
        # return list(response.embeddings[0]) if response.embeddings else []
        result = response.embeddings
        if not result or not isinstance(result[0], Sequence):
            raise Exception('Invalid response')

        return list(result[0]) if result else []
