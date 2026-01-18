import streamlit as st
import requests
import os
import socket
def in_docker():
    try:
        socket.gethostbyname("backend")
        return True
    except socket.gaierror:
        return False

if in_docker():
    BACKEND_URL = "http://backend:8000/ask"

else:
    BACKEND_URL = "http://localhost:8000/ask"

st.set_page_config(page_title = "Netflix and Chill", layout="wide")

st.title("🎬 MOVIE RECOMMENDER 🎬")
st.write("WHAT ARE YOU PLANING TO WATCH TODAY!!")

user_question = st.text_input("How can I help?")

if st.button ("Enter!"):
    if not user_question.strip():
        st.warning("Please enter a question.")
    else:
        try:
            with st.spinner("Contacting backend..."):
                response = requests.post(BACKEND_URL, json={"question": user_question})

            if response.status_code != 200:
                st.error(f"Backend error: {response.text}")
            else:
                data = response.json()

                # --- LLM Answer ---
                st.subheader("Recommended Movies")
                st.write(data.get("answer", "No answer returned."))
        except Exception as e:
            st.error(f"Error connecting to backend: {e}")