import streamlit as st
from rag import Assistant


@st.cache_resource(show_spinner="Indexing the document...")
def load():
    return Assistant()


st.title("On-device document assistant")
st.caption("Runs on this laptop. No cloud model and no paid API.")
assistant = load()
question = st.text_input("Ask a question about the document")
if question:
    with st.spinner("Thinking..."):
        answer, passages = assistant.answer(question)
    st.write(answer)
    st.subheader("Passages used")
    for p in passages:
        with st.expander(f"Page {p['page']}"):
            st.write(p["text"])
