import json
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from config import OPEN_API_KEY, SYSTEM_PROMPT


def _build_messages(question, context):
    """Build the message list with system prompt, doc context, and conversation history."""
    messages = [SystemMessage(content=f"{SYSTEM_PROMPT}\n\nDocument context:\n{context}")]
    for msg in st.session_state.chat_history[-10:]:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))
    return messages


def _generate_suggested_questions(question, answer):
    """Generate 3 follow-up questions based on the Q&A."""
    llm = ChatOpenAI(
        openai_api_key=OPEN_API_KEY,
        model_name="gpt-4o-mini",
        temperature=0.7,
        max_tokens=200
    )
    prompt = (
        f"Based on this Q&A, suggest 3 short follow-up questions a user might ask next.\n"
        f"Question: {question}\nAnswer: {answer[:500]}\n"
        f"Return ONLY a JSON array of 3 question strings, nothing else."
    )
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        questions = json.loads(response.content)
        return questions[:3] if isinstance(questions, list) else []
    except Exception:
        return []


def _build_source_info(matches):
    """Format source chunks with file name, page number, and excerpt."""
    if not matches:
        return ""
    previews = []
    for doc in matches:
        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", "?")
        excerpt = doc.page_content[:200].replace("\n", " ")
        previews.append(f"**{source} — Page {page}**\n> {excerpt}...")
    return "\n\n".join(previews)


def process_question(question):
    if st.session_state.vector_store is None:
        st.warning("Please upload documents first.")
        return

    with st.chat_message("user"):
        st.markdown(question)
    st.session_state.chat_history.append({"role": "user", "content": question})

    with st.chat_message("assistant"):
        try:
            matches = st.session_state.vector_store.similarity_search(question, k=4)
            context = "\n\n".join([doc.page_content for doc in matches])
            messages = _build_messages(question, context)

            llm = ChatOpenAI(
                openai_api_key=OPEN_API_KEY,
                model_name="gpt-4o-mini",
                temperature=0,
                max_tokens=1000,
                streaming=True
            )

            # Stream the response
            def response_generator():
                for chunk in llm.stream(messages):
                    yield chunk.content

            full_response = st.write_stream(response_generator())

            # Source highlighting with file + page
            source_info = _build_source_info(matches)
            with st.expander("View Sources"):
                st.markdown(source_info)

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": full_response,
                "sources": source_info
            })

            # Suggested follow-up questions
            suggested = _generate_suggested_questions(question, full_response)
            st.session_state.suggested_questions = suggested

        except Exception as e:
            error_msg = f"An error occurred: {e}"
            st.error(error_msg)
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": f"Error: {error_msg}"
            })
