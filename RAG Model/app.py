
import streamlit as st
from pathlib import Path

from rag.vector_store import VectorStore
from rag.retriver import SemanticRetriever
from rag.answer_generator import AnswerGenerator


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RAG Chat",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# CHATBOT DESIGN
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #0f0f0f;
    color: #eeeeee;
}

/* Hide Streamlit branding and unnecessary elements */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    visibility: hidden;
}

/* Main content width */
.block-container {
    max-width: 850px;
    padding-top: 1.5rem;
    padding-bottom: 7rem;
}

/* Header */
.chat-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 0 20px 0;
    border-bottom: 1px solid #292929;
    margin-bottom: 25px;
}

.chat-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 20px;
    font-weight: 600;
    color: #ffffff;
}

.chat-icon {
    width: 38px;
    height: 38px;
    background: #292929;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 19px;
}

.status {
    color: #a3a3a3;
    font-size: 12px;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: transparent;
    border: none;
    padding: 12px 0;
}

/* Message text */
[data-testid="stChatMessageContent"] {
    color: #e5e5e5;
    font-size: 15px;
    line-height: 1.75;
}

/* Chat input */
[data-testid="stChatInput"] {
    border: 1px solid #383838;
    border-radius: 18px;
    background: #1b1b1b;
    padding: 5px;
}

[data-testid="stChatInput"] textarea {
    color: #ffffff !important;
    font-size: 15px;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #777777 !important;
}

/* Buttons */
.stButton button {
    background: #252525;
    color: #ffffff;
    border: 1px solid #383838;
    border-radius: 10px;
}

.stButton button:hover {
    background: #333333;
    border-color: #555555;
    color: #ffffff;
}

/* Remove unnecessary gaps */
[data-testid="stVerticalBlock"] {
    gap: 0.5rem;
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 6px;
}

::-webkit-scrollbar-thumb {
    background: #383838;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD RAG COMPONENTS
# --------------------------------------------------

@st.cache_resource
def load_rag_components():

    vector_store = VectorStore.load(
        "storage/vector_store.npz"
    )

    retriever = SemanticRetriever(vector_store)

    answer_generator = AnswerGenerator()

    return retriever, answer_generator


# --------------------------------------------------
# INITIALIZE SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------------------------
# LOAD BACKEND
# --------------------------------------------------

try:
    retriever, answer_generator = load_rag_components()

except Exception as error:
    st.error(f"Unable to initialize RAG: {error}")
    st.stop()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header_col, button_col = st.columns([5, 1])

with header_col:
    st.markdown("""
        <div class="chat-brand">
            <div class="chat-icon">💬</div>
            <span>RAG Chat</span>
        </div>
    """, unsafe_allow_html=True)

with button_col:
    if st.button("New chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.markdown(
    '<div style="border-bottom:1px solid #292929; margin:18px 0 25px 0;"></div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

question = st.chat_input("Message RAG Chat...")


# --------------------------------------------------
# PROCESS USER QUESTION
# --------------------------------------------------

if question:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                # STEP 1: Retrieve relevant chunks
                retrieved_chunks = retriever.search(
                    question,
                    top_k=3
                )

                # STEP 2: Generate answer
                answer = answer_generator.generate_answer(
                    question,
                    retrieved_chunks
                )

                st.markdown(answer)

                # STEP 3: Save assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:

                error_message = (
                    "Something went wrong while generating the answer. "
                    "Please try again."
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })
