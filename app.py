"""Streamlit entry point for the read-only Sankalp workbench."""
import os
from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from agent.data import DataStore
from agent.graph import build_graph
from agent.llm import build_chat_model

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(page_title="Sankalp Channel Risk Workbench", layout="wide")


def _openrouter_api_key() -> str | None:
    key = os.getenv("OPENROUTER_API_KEY")
    if key:
        return key
    try:
        secret = st.secrets.get("OPENROUTER_API_KEY")
    except StreamlitSecretNotFoundError:
        return None
    return str(secret) if secret else None


@st.cache_resource
def _load_store(source_signature: tuple[tuple[str, int | None, int | None], ...]) -> DataStore:
    store = DataStore(BASE_DIR / "data")
    store.load()
    return store


data_dir = BASE_DIR / "data"
store = _load_store(DataStore(data_dir).source_signature())
graph = build_graph(store, build_chat_model(_openrouter_api_key()))
summary = store.summary()
datasets = summary["datasets"]
missing_files = [item["file"] for item in datasets.values() if not item["present"]]

st.caption("FICTIONAL TRAINING PILOT · READ-ONLY")
st.title("Channel Risk Workbench")
st.write("Evidence-backed exceptions for Supply Chain and Commercial Finance.")

if missing_files:
    st.warning(
        "Some source extracts are not available: "
        + ", ".join(missing_files)
        + ". Add the supplied training CSVs under data/ to load records."
    )

if not _openrouter_api_key():
    st.info("Assistant Q&A is optional. Configure OPENROUTER_API_KEY in Streamlit secrets to enable it.")

metric_columns = st.columns(4)
metric_columns[0].metric("Claims rows", summary["claims_rows"])
metric_columns[1].metric("Stock rows", summary["stock_rows"])
metric_columns[2].metric("Primary sales rows", summary["sales_rows"])
metric_columns[3].metric(
    "Data sources",
    f"{sum(item['present'] for item in datasets.values())} / {len(datasets)}",
)
st.caption(summary["scope_note"])

st.subheader("Inventory expiry queue")
st.caption("Sorted by days to expiry. Flags include source-row provenance.")
inventory_items = store.inventory_risks(limit=100)
if inventory_items:
    inventory_rows = [
        {
            "SKU": item["sku"],
            "Batch": item["batch"],
            "CFA": item["cfa"],
            "Quantity": item["quantity"],
            "Days to expiry": item["days_to_expiry"],
            "Risk": item["risk"],
            "Evidence": f"{item['evidence']['file']} row {item['evidence']['row']}",
            "Policy source": item["policy_source"],
        }
        for item in inventory_items
    ]
    st.dataframe(pd.DataFrame(inventory_rows), use_container_width=True, hide_index=True)
else:
    st.info("No inventory rows are available in the supplied extracts.")

with st.expander("Dataset status and source counts"):
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Dataset": name,
                    "Source file": status["file"],
                    "Rows": status["rows"],
                    "Present": status["present"],
                }
                for name, status in datasets.items()
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )

st.subheader("Exact claim lookup")
with st.form("claim_lookup_form"):
    claim_number = st.text_input("Claim number")
    claim_submitted = st.form_submit_button("Look up claim")

if claim_submitted:
    if not claim_number.strip():
        st.error("Enter a claim number.")
    else:
        claim_records = store.claim_lookup(claim_number)
        if claim_records:
            st.json(claim_records)
        else:
            st.info("Claim not found in the supplied extract.")

st.subheader("Ask the assistant")
st.caption("The assistant may explain supplied evidence; it cannot approve claims or write back.")
with st.form("assistant_form"):
    question = st.text_area("Question", max_chars=1500)
    assistant_submitted = st.form_submit_button("Ask")

if assistant_submitted:
    if len(question.strip()) < 3:
        st.error("Enter a question of at least 3 characters.")
    else:
        result = graph.invoke(
            {"question": question, "messages": [], "evidence": [], "answer": ""}
        )
        st.markdown(result.get("answer", "No answer generated."))
        evidence = result.get("evidence", [])
        if evidence:
            st.caption("Evidence")
            st.json(evidence)
