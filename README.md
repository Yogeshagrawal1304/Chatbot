# DocChat AI

A Streamlit-powered chatbot that lets you upload documents and ask questions about them using OpenAI's GPT-4o mini via LangChain RAG (Retrieval-Augmented Generation).

## Features

- Upload PDF, DOCX, TXT, and CSV files
- Chat with your documents using natural language
- Streaming responses with source citations (file name + page number)
- AI-generated follow-up question suggestions
- Persistent conversation history (pinning, renaming, deletion)
- Optional backend folder for pre-loading documents via `.env`

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd <repo-folder>
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-...
DOCS_FOLDER=        # optional: path to a local folder of documents to auto-load
```

### 4. Run the app

```bash
streamlit run chatbot.py
```

## Project Structure

```
├── chatbot.py       # Main Streamlit app (UI + session state)
├── chat.py          # LLM query logic, streaming, source building
├── extractors.py    # File parsers (PDF, DOCX, TXT, CSV)
├── vectorstore.py   # FAISS vector store creation and persistence
├── config.py        # Environment variable loading and constants
├── styles.py        # Custom CSS styles
├── data/            # Auto-created: persisted vector store, conversations, file names
├── requirements.txt
└── .env             # Not committed — add your API key here
```

## Requirements

- Python 3.9+
- OpenAI API key
