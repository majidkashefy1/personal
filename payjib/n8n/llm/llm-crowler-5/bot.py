# inside bot.py
from scraper import scrape_page
from qdrant_client.models import VectorParams, Distance, PointStruct
import numpy as np
import uuid

COLLECTION_NAME = "website_content"

def init_collection():
    if COLLECTION_NAME not in [c.name for c in qdrant.get_collections().collections]:
        qdrant.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )

def load_website_to_qdrant():
    COUNTRIES = ["germany", "australia", "finland", "turkey", "switzerland", "sweden", "england"
    , "spain", "russia", "portugal", "norway", "belgium", "italy", "austria", "france", "netherlands"]  # extend as needed

    urls = [
        "https://payjib.com",
    ] + [f"https://payjib.com/transfer-money-{c}" for c in COUNTRIES]

    documents = []
    for url in urls:
        text = scrape_page(url)

        # Split into chunks (500 chars each)
        for i in range(0, len(text), 500):
            chunk = text[i:i+500]
            documents.append((url, chunk))

    vectors = embedder.encode([doc[1] for doc in documents]).tolist()

    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vectors[i],
                payload={"url": documents[i][0], "text": documents[i][1]}
            )
            for i in range(len(documents))
        ]
    )
