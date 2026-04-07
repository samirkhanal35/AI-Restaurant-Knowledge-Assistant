import streamlit as st
import requests

st.title("🍽️ AI Restaurant Knowledge Assistant")

query = st.text_input("Ask me about your restaurant:")

query_type = st.selectbox(
    "Query Type",
    ["general", "menu", "inventory", "sop"]
)

if query:
    try:
        response = requests.post(
            "http://127.0.0.1:8000/query",
            json={"query": query, "query_type": query_type}
        )
        response.raise_for_status()
        data = response.json()
        answers = data.get("answers", [])

        if answers:
            st.write("**Top Answers:**")
            for i, ans in enumerate(answers, 1):
                st.write(f"{i}. {ans}")
        else:
            st.write("No results found.")

    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {e}")
    except ValueError as e:
        st.error(f"Invalid JSON response: {e}")
