import json
from pathlib import Path

import streamlit as st

from guards import guard
from rag import chunks, answer_question
from mock_llm import FALLBACK, REFUSAL


ROOT = Path(__file__).resolve().parent


@st.cache_resource
def build_chunk_store():
    return chunks("article")


st.title("Airtel Care Assistant")

if "history" not in st.session_state:
    st.session_state.history = []

question = st.text_input("Ask the care desk", key="question")
ask = st.button("Ask", key="ask")

if ask:
    decision = guard(question)
    if decision != "allow":
        st.warning("Blocked: " + decision)
        outcome = "blocked:" + decision
    else:
        choice = json.loads((ROOT / "outputs" / "rag_choice.json").read_text(encoding="utf-8"))
        answer = answer_question(question, build_chunk_store(), choice["k"], choice["threshold"])
        if answer in (FALLBACK, REFUSAL):
            st.error(answer)
        else:
            st.success(answer)
        outcome = answer
    st.session_state.history.append({"question": question, "outcome": outcome})

for item in st.session_state.history:
    st.sidebar.markdown(item["question"] + " — " + item["outcome"])
    st.sidebar.divider()
