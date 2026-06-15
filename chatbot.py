import os
import json
import streamlit as st
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import OPEN_API_KEY, DOCS_FOLDER
from styles import apply_styles
from extractors import extract_text, load_files_from_folder
from vectorstore import create_vector_store, load_vector_store, delete_vector_store
from chat import process_question

FILE_NAMES_PATH = "./data/file_names.json"
CONVERSATIONS_PATH = "./data/conversations.json"

# --- Page config ---
st.set_page_config(page_title="DocChat AI", page_icon="📄", layout="wide")
apply_styles()


def validate_api_key(key):
    return bool(key and key.strip())


def save_file_names(names):
    os.makedirs("./data", exist_ok=True)
    with open(FILE_NAMES_PATH, "w") as f:
        json.dump(names, f)


def load_file_names():
    if os.path.exists(FILE_NAMES_PATH):
        with open(FILE_NAMES_PATH, "r") as f:
            return json.load(f)
    return []


def save_conversations(convs):
    os.makedirs("./data", exist_ok=True)
    with open(CONVERSATIONS_PATH, "w") as f:
        json.dump(convs, f)


def load_conversations_from_disk():
    if os.path.exists(CONVERSATIONS_PATH):
        try:
            with open(CONVERSATIONS_PATH, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def _auto_save_conversation():
    """Create a new recents entry on first message, or update the existing one."""
    if not st.session_state.chat_history:
        return
    first_user_msg = next(
        (m["content"] for m in st.session_state.chat_history if m["role"] == "user"),
        None
    )
    if not first_user_msg:
        return

    history_copy = st.session_state.chat_history.copy()

    if st.session_state.current_conv_idx is not None:
        idx = st.session_state.current_conv_idx
        if idx < len(st.session_state.conversations):
            st.session_state.conversations[idx]["history"] = history_copy
            save_conversations(st.session_state.conversations)
    else:
        entry = {
            "title": first_user_msg[:80],
            "history": history_copy,
            "pinned": False
        }
        st.session_state.conversations.append(entry)
        st.session_state.conversations = st.session_state.conversations[-20:]
        st.session_state.current_conv_idx = len(st.session_state.conversations) - 1
        save_conversations(st.session_state.conversations)


# --- Session state ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "file_names" not in st.session_state:
    st.session_state.file_names = []
if "submit_question" not in st.session_state:
    st.session_state.submit_question = None
if "suggested_questions" not in st.session_state:
    st.session_state.suggested_questions = []
if "renaming_conv" not in st.session_state:
    st.session_state.renaming_conv = None
if "conversations" not in st.session_state:
    st.session_state.conversations = load_conversations_from_disk()
if "new_chat_pending" not in st.session_state:
    st.session_state.new_chat_pending = False
if "current_conv_idx" not in st.session_state:
    st.session_state.current_conv_idx = None

# Process new-chat action BEFORE rendering anything else
if st.session_state.new_chat_pending:
    st.session_state.new_chat_pending = False
    st.session_state.chat_history = []
    st.session_state.suggested_questions = []
    st.session_state.current_conv_idx = None
    st.rerun()


# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("")

    if st.button("+ New Chat", use_container_width=True, key="new_chat"):
        st.session_state.new_chat_pending = True
        st.rerun()

    st.markdown("---")

    files = st.file_uploader(
        "Upload documents",
        type=["pdf", "docx", "txt", "csv"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    # Show currently loaded docs
    persisted_names = load_file_names()
    if persisted_names and not files:
        st.markdown(
            '<p style="font-size:0.75rem; color:#888; text-transform:uppercase; '
            'letter-spacing:1px; margin-bottom:4px;">Loaded Documents</p>',
            unsafe_allow_html=True
        )
        for name in persisted_names:
            st.caption(f"📄 {name}")

        if st.button("Clear Documents", use_container_width=True, key="clear_docs"):
            delete_vector_store()
            save_file_names([])
            st.session_state.vector_store = None
            st.session_state.file_names = []
            st.rerun()

    st.markdown("---")

    # Recent conversations — persisted, clickable
    st.markdown(
        '<p style="font-size:0.75rem; color:#888; text-transform:uppercase; '
        'letter-spacing:1px; margin-bottom:10px;">Recent</p>',
        unsafe_allow_html=True
    )

    if st.session_state.conversations:
        # Pinned first, then rest — both in reverse order (newest on top)
        pinned   = [(i, c) for i, c in enumerate(st.session_state.conversations) if c.get("pinned")]
        unpinned = [(i, c) for i, c in enumerate(st.session_state.conversations) if not c.get("pinned")]
        display_convs = list(reversed(pinned)) + list(reversed(unpinned))

        def make_rename_callback(idx, key):
            def _save():
                new_name = st.session_state.get(key, "").strip()
                if new_name:
                    st.session_state.conversations[idx]["title"] = new_name
                    save_conversations(st.session_state.conversations)
                st.session_state.renaming_conv = None
            return _save

        for display_idx, (actual_idx, conv) in enumerate(display_convs):
            title     = conv["title"]
            is_pinned = conv.get("pinned", False)
            truncated = title[:36] + ("..." if len(title) > 36 else "")
            label     = f"📌 {truncated}" if is_pinned else truncated

            col1, col2 = st.columns([0.85, 0.15])
            with col1:
                if st.session_state.renaming_conv == actual_idx:
                    input_key = f"rename_inline_{display_idx}"
                    st.text_input(
                        "", value=title,
                        key=input_key,
                        label_visibility="collapsed",
                        on_change=make_rename_callback(actual_idx, input_key)
                    )
                else:
                    if st.button(label, key=f"conv_{display_idx}", use_container_width=True):
                        st.session_state.chat_history = conv["history"].copy()
                        st.session_state.current_conv_idx = actual_idx
                        st.session_state.suggested_questions = []
                        st.rerun()
            with col2:
                with st.popover("⋯"):
                    if st.button("✏️  Rename", key=f"rename_{display_idx}", use_container_width=True):
                        st.session_state.renaming_conv = actual_idx
                        st.rerun()

                    pin_label = "📌  Unpin" if is_pinned else "📌  Pin"
                    if st.button(pin_label, key=f"pin_{display_idx}", use_container_width=True):
                        st.session_state.conversations[actual_idx]["pinned"] = not is_pinned
                        save_conversations(st.session_state.conversations)
                        st.rerun()

                    if st.button("🗑️  Delete", key=f"delete_{display_idx}", use_container_width=True):
                        st.session_state.conversations.pop(actual_idx)
                        if st.session_state.current_conv_idx == actual_idx:
                            st.session_state.current_conv_idx = None
                        elif st.session_state.current_conv_idx is not None and st.session_state.current_conv_idx > actual_idx:
                            st.session_state.current_conv_idx -= 1
                        save_conversations(st.session_state.conversations)
                        st.rerun()
    else:
        st.caption("No conversations yet")


# ==================== MAIN AREA ====================

if not validate_api_key(OPEN_API_KEY):
    st.error("OpenAI API key not found. Set `OPENAI_API_KEY` in your `.env` file.")
    st.stop()

# Load persisted vector store on startup
if st.session_state.vector_store is None:
    persisted = load_vector_store(OPEN_API_KEY)
    if persisted:
        st.session_state.vector_store = persisted
        st.session_state.file_names = load_file_names()

# Process newly uploaded files
all_pages = []
current_file_names = []

if files:
    current_file_names += sorted([f.name for f in files])

if DOCS_FOLDER and os.path.isdir(DOCS_FOLDER):
    current_file_names += [f"[folder] {DOCS_FOLDER}"]

if current_file_names and current_file_names != st.session_state.file_names:
    with st.spinner("Processing documents..."):
        if files:
            for file in files:
                pages = extract_text(file)
                all_pages.extend(pages)

        if DOCS_FOLDER and os.path.isdir(DOCS_FOLDER):
            folder_pages, _ = load_files_from_folder(DOCS_FOLDER)
            all_pages.extend(folder_pages)

        if not all_pages:
            st.warning(
                "No text could be extracted from the uploaded file(s). "
                "They may be scanned images or image-based PDFs. "
                "Please upload a text-based PDF, DOCX, TXT, or CSV."
            )
            st.session_state.file_names = []
        else:
            text_splitter = RecursiveCharacterTextSplitter(
                separators=["\n\n", "\n", " ", ""],
                chunk_size=1000,
                chunk_overlap=150,
                length_function=len
            )

            documents = []
            for page in all_pages:
                chunks = text_splitter.split_text(page["text"])
                for chunk in chunks:
                    documents.append(Document(
                        page_content=chunk,
                        metadata={"source": page["source"], "page": page["page"]}
                    ))

            try:
                st.session_state.vector_store = create_vector_store(documents, OPEN_API_KEY)
                st.session_state.file_names = current_file_names
                save_file_names(current_file_names)
            except Exception as e:
                st.error(f"Failed to create embeddings: {e}")

# Welcome screen
if not st.session_state.chat_history:
    st.markdown("")
    st.markdown("")
    st.markdown("""
    <div class="welcome-card">
        <div class="icon">📄</div>
        <div class="title">What can I help you with?</div>
        <div class="hint">Upload a document and ask me anything about it</div>
    </div>
    """, unsafe_allow_html=True)

# Display chat history
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg and msg["sources"]:
            with st.expander("View Sources"):
                st.markdown(msg["sources"])


# ==================== SUGGESTED QUESTIONS ====================

if st.session_state.suggested_questions:
    st.markdown(
        '<p style="font-size:0.8rem; color:#888; margin-top:8px;">You might also want to ask:</p>',
        unsafe_allow_html=True
    )
    cols = st.columns(3)
    for i, q in enumerate(st.session_state.suggested_questions):
        with cols[i]:
            if st.button(q, key=f"suggest_{i}", use_container_width=True):
                st.session_state.suggested_questions = []
                st.session_state.submit_question = q
                st.rerun()


# ==================== BOTTOM INPUT BAR ====================

if st.session_state.submit_question:
    q = st.session_state.submit_question
    st.session_state.submit_question = None
    process_question(q)
    _auto_save_conversation()
    st.rerun()


def on_input_submit():
    val = st.session_state.get("chat_text_input", "").strip()
    if val:
        st.session_state.suggested_questions = []
        st.session_state.submit_question = val
        st.session_state.chat_text_input = ""


bar_cols = st.columns([0.90, 0.10], gap="small")

with bar_cols[0]:
    st.text_input(
        "Ask anything",
        placeholder="Ask anything",
        label_visibility="collapsed",
        key="chat_text_input",
        on_change=on_input_submit
    )

with bar_cols[1]:
    if st.button("⬆", key="send_btn", type="primary", help="Send"):
        val = st.session_state.get("chat_text_input", "").strip()
        if val:
            st.session_state.suggested_questions = []
            st.session_state.submit_question = val
            st.session_state.chat_text_input = ""
            st.rerun()
