import requests
import streamlit as st

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(page_title="LLM Hallucination Detector", page_icon="🧠", layout="centered")
st.title("LLM Hallucination Detector")
st.caption("Check whether an LLM-generated answer is likely hallucinated.")

with st.sidebar:
    st.subheader("API Status")
    try:
        health = requests.get(f"{API_BASE}/health", timeout=3)
        status = health.json().get("status", "unknown")
        if status == "ok":
            st.success("Connected")
        else:
            st.warning(f"Status: {status}")
    except Exception:
        st.error("Offline — run scripts/api.sh")

context = st.text_area("Context", height=180, placeholder="Enter source context/question...")
answer = st.text_area("Answer", height=180, placeholder="Enter generated answer...")

if st.button("Check Hallucination"):
    if not context.strip() or not answer.strip():
        st.error("Context and answer are both required.")
    else:
        try:
            response = requests.post(
                f"{API_BASE}/predict",
                json={"context": context, "answer": answer},
                timeout=120,
            )
            if response.status_code != 200:
                st.error(f"API error ({response.status_code}): {response.text}")
            else:
                result = response.json()
                st.subheader("Result")
                label = result["label"]
                if label == "hallucination":
                    st.error(f"**Label:** {label}")
                else:
                    st.success(f"**Label:** {label}")
                st.write(f"**Confidence:** {result['confidence']:.4f}")
                st.write(f"**Similarity:** {result['similarity']:.4f}")
                st.write("**NLI Scores:**")
                st.json(result["nli_result"])
        except requests.RequestException as exc:
            st.error(f"Could not connect to API: {exc}")
