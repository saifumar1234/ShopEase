import streamlit as st
import agent
from datetime import datetime

st.set_page_config(
    page_title="ShopEase | AI Support",
    page_icon="🛍️",
    layout="wide"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0

if "successful" not in st.session_state:
    st.session_state.successful = 0

st.markdown("""
<style>
.stApp {
    background: #f4f7fb;
}
.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #172554;
}
.subtitle {
    color: #64748b;
    font-size: 16px;
}
.metric-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
}
.stButton button {
    background: #2563eb;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🛍️ ShopEase")
    st.caption("AI Customer Support")
    st.divider()

    st.subheader("Navigation")
    st.write("💬 Customer Chat")
    st.write("📊 Monitoring")
    st.write("📚 FAQ Knowledge Base")

    st.divider()
    st.success("Agent System Ready")
    st.caption("Powered by Groq + LangGraph")

st.markdown(
    '<div class="main-title">ShopEase Dashboard</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Your AI-powered customer support assistant</div>',
    unsafe_allow_html=True
)

st.write("")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Queries", st.session_state.total_queries)

with col2:
    st.metric("Successful Responses", st.session_state.successful)

with col3:
    st.metric(
        "Agent Status",
        "Online",
        delta="Ready"
    )

st.divider()

st.subheader("💬 Customer Support Chat")
st.caption("Ask anything about ShopEase orders, delivery, returns or refunds.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("Type your question here...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })
    st.session_state.total_queries += 1

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                answer = agent.get_response(prompt)

                if not answer:
                    answer = "Sorry, I could not generate a response."

                st.write(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                st.session_state.successful += 1

            except Exception as error:
                st.error("Sorry, something went wrong.")
                st.caption(str(error))

st.divider()

st.subheader("📈 Recent Activity")
st.write("Last updated:", datetime.now().strftime("%d %b %Y, %I:%M %p"))
st.write("Conversation messages:", len(st.session_state.messages))