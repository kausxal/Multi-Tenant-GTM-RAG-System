from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from config.settings import settings
import uuid
import datetime

client = QdrantClient(url=settings.QDRANT_URL)

def init_qdrant():
    collections = ["playbooks", "signals", "prospects"]
    for collection in collections:
        if not client.collection_exists(collection):
            client.create_collection(
                collection_name=collection,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )

def upsert_points(collection: str, points: list[dict]):
    """
    points payload: [{"client_id": str, "content": str, "source": str, "vector": list[float], "metadata": dict}]
    """
    qdrant_points = []
    for p in points:
        payload = {
            "client_id": p["client_id"],
            "content": p["content"],
            "source": p["source"],
            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "metadata": p.get("metadata", {})
        }
        qdrant_points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=p["vector"],
                payload=payload
            )
        )
    client.upsert(
        collection_name=collection,
        points=qdrant_points
    )

def query_collection(collection: str, client_id: str, query_vector: list[float] = None, top_k: int = 5):
    query_filter = Filter(
        must=[FieldCondition(key="client_id", match=MatchValue(value=client_id))]
    )
    if query_vector is None:
        results = client.scroll(
            collection_name=collection,
            scroll_filter=query_filter,
            limit=top_k
        )[0]
        return results

    results = client.search(
        collection_name=collection,
        query_vector=query_vector,
        query_filter=query_filter,
        limit=top_k
    )
    return results
