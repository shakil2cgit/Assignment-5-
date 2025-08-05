import streamlit as st
import asyncio
import uuid
from datetime import datetime

# Import agents and models from our news_agents file
from news_agents import (
    conversation_agent,
    TrendingNews,
    FactCheckResult,
    NewsSummary
)
from agents import Runner

# --- Page Configuration ---
st.set_page_config(
    page_title="NewsSense AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS ---
st.markdown("""
<style>
    .chat-message {
        padding: 1.5rem; border-radius: 0.5rem; margin-bottom: 1rem; display: flex;
        flex-direction: column;
    }
    .chat-message.user {
        background-color: #e6f7ff; border-left: 5px solid #2196F3;
    }
    .chat-message.assistant {
        background-color: #f0f0f0; border-left: 5px solid #4CAF50;
    }
    .chat-message .content { display: flex; margin-top: 0.5rem; }
    .avatar { width: 40px; height: 40px; border-radius: 50%; object-fit: cover; margin-right: 1rem; }
    .message { flex: 1; color: #000000; }
    .timestamp { font-size: 0.8rem; color: #888; margin-top: 0.2rem; }
    .stButton>button { width: 100%; }
</style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())
if "processing_message" not in st.session_state:
    st.session_state.processing_message = None

# --- Response Formatting Function ---
def format_agent_response(output):
    if isinstance(output, TrendingNews):
        html = f"<h3>📈 Trending News in {output.topic.title()}</h3>"
        html += "<ul>"
        for headline in output.headlines:
            html += f"<li>{headline}</li>"
        html += "</ul>"
        html += f"<p><strong>Summary:</strong> {output.summary}</p>"
        return html
    elif isinstance(output, FactCheckResult):
        status_icon = "✅ Verified" if output.is_verified else "❌ Unverified"
        html = f"<h3>{status_icon}: {output.claim}</h3>"
        html += f"<p><strong>Evidence:</strong> {output.evidence}</p>"
        return html
    elif isinstance(output, NewsSummary):
        html = "<h3>✍️ News Summary</h3>"
        html += f"<p><em>(Original article length: {output.original_length} characters)</em></p>"
        html += "<ul>"
        for point in output.summary_points:
            html += f"<li>{point}</li>"
            html += "<ul>"
        for point in output.summary_points:
            html += f"<li>{point}</li>"
        html += "</ul>"
        return html

    # Default case for conversational agent or other string outputs
    return str(output)

# --- Helper function to handle user messages ---
def handle_user_message(user_input: str):
    """Adds user message to history and sets it for processing."""
    timestamp = datetime.now().strftime("%I:%M %p")
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input,
        "timestamp": timestamp
    })
    st.session_state.processing_message = user_input

# --- Sidebar for Example Queries ---
with st.sidebar:
    st.title("NewsSense AI")
    st.markdown("Your intelligent news assistant. Ask about trending topics, verify claims, or summarize articles.")
    st.divider()
    st.subheader("Example Queries")

    if st.button("What's trending in tech?"):
        handle_user_message("What's trending in tech today?")
        st.rerun()

    if st.button("Is Apple acquiring OpenAI?"):
        handle_user_message("Is it true that Apple is acquiring OpenAI?")
        st.rerun()

    st.subheader("Summarize an Article")
    article_to_summarize = st.text_area("Paste article text here to summarize:", height=150, key="summarize_area")
    if st.button("Summarize Text"):
        if article_to_summarize:
            handle_user_message(f"Please summarize this article for me: {article_to_summarize}")
            st.rerun()
        else:
            st.warning("Please paste some text to summarize.")

# --- Main Chat Interface ---
st.title("🧠 NewsSense AI")
st.caption("Ask me what's trending, to verify a claim, or to summarize an article.")

# Display chat history
for message in st.session_state.chat_history:
    with st.container():
        if message["role"] == "user":
            st.markdown(f"""
            <div class="chat-message user">
                <div class="content">
                    <img src="https://api.dicebear.com/7.x/avataaars/svg?seed={st.session_state.user_id}" class="avatar" />
                    <div class="message">{message["content"]}</div>
                </div>
                <div class="timestamp" style="text-align: right;">{message["timestamp"]}</div>
            </div>
            """, unsafe_allow_html=True)
        else: # assistant
            st.markdown(f"""
            <div class="chat-message assistant">
                <div class="content">
                    <img src="https://api.dicebear.com/7.x/bottts/svg?seed=news-sense" class="avatar" />
                    <div class="message">{message["content"]}</div>
                </div>
                <div class="timestamp" style="text-align: right;">{message["timestamp"]}</div>
            </div>
            """, unsafe_allow_html=True)

# Handle user input
if prompt := st.chat_input("What would you like to know?"):
    handle_user_message(prompt)
    st.rerun()

# Process the message if one is pending
if st.session_state.processing_message:
    user_input = st.session_state.processing_message
    st.session_state.processing_message = None

    with st.spinner("NewsSense is thinking..."):
        try:
            result = asyncio.run(Runner.run(conversation_agent, user_input))
            response_content = format_agent_response(result.final_output)
        except Exception as e:
            response_content = f"Sorry, I encountered an error: {str(e)}"

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response_content,
            "timestamp": datetime.now().strftime("%I:%M %p")
        })
        st.rerun()