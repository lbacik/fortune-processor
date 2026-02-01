import os
import json
import logging
from typing import Any

from elasticsearch import Elasticsearch
from fortune_processor.abc_destination import AbstractDestination


class ElasticIndex(AbstractDestination):

    _name: str = 'elastic'

    def __init__(self) -> None:
        super().__init__()
        self.es: Elasticsearch = self.create_connection()

    def set_options(self, options: dict) -> None:
        self.options = options

    def test_connection(self) -> str:
        ping_result = self.es.ping()
        info_result = self.es.info()
        return json.dumps({'ping': ping_result, 'info': info_result.raw}, indent=2)

    def init(self) -> Any:
        if self.options.keys() != {'index', 'mapping'}:
            print('required options: index (name), mapping (path)')
            exit(1)

        mapping: dict = self.file_to_dict(self.options['mapping'])

        return self.es.indices.create(
            index=self.options['index'],
            ignore=400,
            body={"mappings": mapping},
        )

    def populate(self, fortune_list: list) -> None:
        if self.options.keys() != {'index'}:
            print('required options: index (name)')
            exit(1)

        for item in fortune_list:
            self.es.index(
                index=self.options['index'],
                body=item.dict(),
            )

    @staticmethod
    def file_to_dict(filename) -> dict:
        with open(filename, 'r') as f:
            return json.load(f)

    @staticmethod
    def create_connection() -> Elasticsearch:
        es_host = f"{os.getenv('ES_SCHEME')}://{os.getenv('ES_HOST')}:{os.getenv('ES_PORT')}"

        logging.info(f'Connecting to Elasticsearch: {es_host}')
        logging.getLogger("elastic_transport").setLevel(logging.ERROR)

        return Elasticsearch(
            hosts=[es_host],
            http_auth=(os.getenv('ES_USER'), os.getenv('ES_PASS')),
        )
