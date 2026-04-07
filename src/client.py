import os
from dotenv import load_dotenv
from elasticsearch import Elasticsearch

load_dotenv()


def get_client() -> Elasticsearch:
    host = os.getenv("ES_HOST", "http://localhost:9200")
    return Elasticsearch(host)


def get_index() -> str:
    return os.getenv("ES_INDEX", "searchsquatch")
