import os
from dotenv import load_dotenv

load_dotenv()

OPEN_API_KEY = os.getenv("OPENAI_API_KEY")

# Backend folder path — set in .env or hardcode here
# Set to "" to disable
DOCS_FOLDER = os.getenv("DOCS_FOLDER", "")

SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer questions based on the provided document context. "
    "If the answer is not in the context, say so clearly."
)

SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".txt", ".csv")
