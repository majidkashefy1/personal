import os
import json
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

# Enable logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
QDRANT_HOST = os.getenv("QDRANT_HOST", "qdrant")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))

# Init Qdrant client
qdrant = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# Embedding model (small + CPU friendly)
embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

COLLECTION_NAME = "faq_collection"

# Load FAQ data
def load_faqs():
    with open("faqs.json", "r", encoding="utf-8") as f:
        return json.load(f)

faqs = load_faqs()

# Ensure Qdrant collection exists
def init_collection():
    from qdrant_client.models import VectorParams, Distance
    if COLLECTION_NAME not in [c.name for c in qdrant.get_collections().collections]:
        qdrant.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )

# Upload FAQs to Qdrant
def upload_faqs():
    vectors = embedder.encode([faq["question"] for faq in faqs]).tolist()
    payload = [{"answer": faq["answer"]} for faq in faqs]

    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            {"id": i, "vector": vec, "payload": payload[i]}
            for i, vec in enumerate(vectors)
        ],
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello! Ask me anything about our service.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_question = update.message.text
    query_vector = embedder.encode(user_question).tolist()

    search_result = qdrant.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=1
    )

    if search_result:
        answer = search_result[0].payload["answer"]
        await update.message.reply_text(answer)
    else:
        await update.message.reply_text("Sorry, I don’t know the answer yet.")

def main():
    init_collection()
    upload_faqs()

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
