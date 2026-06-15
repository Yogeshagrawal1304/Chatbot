import os
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

VECTORSTORE_PATH = "./data/vectorstore"


def create_vector_store(documents, api_key):
    embeddings = OpenAIEmbeddings(openai_api_key=api_key)
    store = FAISS.from_documents(documents, embeddings)
    os.makedirs(VECTORSTORE_PATH, exist_ok=True)
    store.save_local(VECTORSTORE_PATH)
    return store


def load_vector_store(api_key):
    index_path = os.path.join(VECTORSTORE_PATH, "index.faiss")
    if os.path.exists(index_path):
        embeddings = OpenAIEmbeddings(openai_api_key=api_key)
        return FAISS.load_local(VECTORSTORE_PATH, embeddings, allow_dangerous_deserialization=True)
    return None


def delete_vector_store():
    import shutil
    if os.path.exists(VECTORSTORE_PATH):
        shutil.rmtree(VECTORSTORE_PATH)
