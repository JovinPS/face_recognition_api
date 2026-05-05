from qdrant_client import QdrantClient
import os

qdrant_client = QdrantClient(
    host="localhost",
    port="6333",
    api_key="rn23",
    https=False
)

print(qdrant_client.get_collections())