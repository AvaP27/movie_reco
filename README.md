---
title: Movie Recommendation AI
emoji: 🎬
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 8501
pinned: false
---

# 🎬 Movie Recommendation AI

A full-stack AI-powered movie recommendation system that combines **SQL-based retrieval** with **LLM-generated natural language recommendations**.

The application allows users to ask questions like:
- “Top comedy movies”
- “Best sci-fi films”
- “Movies like Interstellar”

and receive intelligent, ranked recommendations.

---

## 🚀 Live Demo

Hugging Face Space:  
https://huggingface.co/spaces/AvaP27/movie-recommender-ai

(Replace link with your actual Space URL once created)

---

## 🏗️ Tech Stack

Frontend: Streamlit  
Backend: FastAPI + Uvicorn  
Database: SQLite (MovieLens dataset)  
Data Processing: Pandas  
AI Model: OpenAI GPT  
Deployment: Docker (Hugging Face Spaces)

---

## ⚙️ How It Works

1. User enters a movie-related question in the Streamlit UI  
2. Streamlit sends the question to FastAPI backend  
3. Backend runs SQL queries on SQLite database:
   - Top rated movies  
   - Top movies by genre  
   - Movies similar to a given title  
4. SQL results are passed as context to the LLM  
5. OpenAI GPT generates final ranked recommendations  
6. Results are displayed in the UI  

This creates a **Retrieval + LLM hybrid recommendation system**.

---

## 🐳 Docker Configuration

This Space uses Hugging Face’s **Docker SDK**.

The container:
- Starts FastAPI backend on port 8000
- Starts Streamlit frontend on port **8501**
- Hugging Face automatically routes web traffic to Streamlit

No manual commands are required — Hugging Face builds and runs the container.

---

## 🔐 Environment Variable Required

In Hugging Face Space → **Settings → Secrets**, add:

