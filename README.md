---
title: URL-Based RAG System
emoji: 🔍
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.35.0
app_file: app.py
pinned: false
license: mit
---

# URL-Based Retrieval-Augmented Generation (RAG) System

A production-grade, end-to-end Retrieval-Augmented Generation (RAG) application that ingests textual content from any publicly accessible URL, builds a local FAISS vector store, and provides grounded question answering powered by Google Gemini (`gemini-3.5-flash`).

---

## 🌟 Features
- **Smart URL Ingestion:** Custom cleaning via `BeautifulSoup` to strip boilerplate (scripts, ads, navigation, headers/footers).
- **Semantic Chunking:** Context-preserving splitting with LangChain's `RecursiveCharacterTextSplitter`.
- **Vector Search & Storage:** Local in-memory `FAISS` index powered by `all-MiniLM-L6-v2` embeddings.
- **Strictly Grounded QA:** Uses Google Gemini via `langchain-google-genai` with custom grounding prompts to prevent hallucinations.
- **Explainability:** Displays top-$K$ retrieved chunks alongside exact FAISS L2 distance scores and source URLs.

---

## 🏗️ System Architecture

```
[ Web URL ] 
     │
     ▼
[ BeautifulSoup Cleanup ] ──► Strips boilerplate, navigation, ads
     │
     ▼
[ RecursiveTextSplitter ] ──► 800-char chunks with 150-char overlap
     │
     ▼
[ HuggingFace Embeddings ] ──► all-MiniLM-L6-v2 (384 dims)
     │
     ▼
[ FAISS Vector Index ] ──► Local similarity search
     │
     ▼ (User Question)
[ Similarity Search ] ──► Retrieves Top-K chunks with L2 distance scores
     │
     ▼
[ Google Gemini LLM ] ──► gemini-3.5-flash generates grounded response
```

---

## 🚀 Quickstart & Local Installation

### Prerequisites
- Python 3.10 or higher
- A free Google Gemini API Key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/url-rag-system.git
cd url-rag-system
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables (Optional)
Create a `.env` file in the root directory:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

### 4. Run the Streamlit Web Application
```bash
streamlit run app.py
```

---

## 📊 Evaluation Results

| Test Site URL | Chunks Created | Sample Question | Avg Distance (L2) | Answer Quality |
| :--- | :--- | :--- | :--- | :--- |
| `https://en.wikipedia.org/wiki/Retrieval-augmented_generation` | 18 | What is retrieval-augmented generation? | 0.883 | **High:** Accurately defined RAG with parametric & non-parametric memory. |
| `https://en.wikipedia.org/wiki/Vector_database` | 24 | What is a vector database used for? | 0.762 | **High:** Correctly highlighted similarity search for high-dimensional vectors. |
| `https://en.wikipedia.org/wiki/Large_language_model` | 32 | What kind of data are LLMs trained on? | 0.814 | **High:** Correctly listed web text, books, and articles. |

---

## 📄 License
MIT License.
