import streamlit as st
from agentic_chatbot_backend import chatbot, generate_chat_title
from langchain_core.messages import HumanMessage
import uuid

st.set_page_config(page_title="Agentic Chatbot", page_icon="🤖", layout="centered")


st.title("🤖 My AI Chatbot")
st.caption("Powered by LangGraph and Groq")

if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "active_thread_id" not in st.session_state:
    st.session_state.active_thread_id = None

if not st.session_state.conversations:

    thread_id = str(uuid.uuid4())

    st.session_state.conversations[thread_id] = {"title": "New chat", "messages": []}

    st.session_state.active_thread_id = thread_id

with st.sidebar:
    st.title("Chats")

    if st.button("＋ New Chat", use_container_width=True):

        thread_id = str(uuid.uuid4())

        st.session_state.conversations[thread_id] = {
            "title": "New chat",
            "messages": [],
        }

        st.session_state.active_thread_id = thread_id

    for thread_id, conversation in reversed(
        list(st.session_state.conversations.items())
    ):

        if conversation["title"] != "New chat":

            if st.button(
                conversation["title"], key=thread_id, use_container_width=True
            ):
                st.session_state.active_thread_id = thread_id


# message list of each conversation
messages = st.session_state.conversations[st.session_state.active_thread_id]["messages"]

# looping through message list in current conversation
for message in messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

user_input = st.chat_input("Ask me anything...")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)

    messages.append({"role": "user", "content": user_input})

    conversation = st.session_state.conversations[st.session_state.active_thread_id]

    if conversation["title"] == "New chat":
        conversation["title"] = generate_chat_title(user_input)

    config = {"configurable": {"thread_id": st.session_state.active_thread_id}}

    def generate_response():
        for message_chunk, metadata in chatbot.stream(
            {"message": [HumanMessage(content=user_input)]},
            config=config,
            stream_mode="messages",
        ):
            if message_chunk.content:
                yield message_chunk.content

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            assistant_response = st.write_stream(generate_response())

    messages.append({"role": "assistant", "content": assistant_response})
