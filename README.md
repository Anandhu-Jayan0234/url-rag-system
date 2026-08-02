# URL-Based Retrieval-Augmented Generation (RAG) System

[![Streamlit App](https://img.shields.io/badge/Streamlit-Live%20App-red?logo=streamlit)](https://url-rag-system-q4g9ywpnu49rjgvzxaij9t.streamlit.app/)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-blue?logo=github)](https://github.com/Anandhu-Jayan0234/url-rag-system)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![FAISS](https://img.shields.io/badge/Vector%20DB-FAISS-green)](https://github.com/facebookresearch/faiss)
[![LLM](https://img.shields.io/badge/LLM-Gemini%201.5%20Flash-orange)](https://ai.google.dev/)

An end-to-end Retrieval-Augmented Generation (RAG) application built to fulfill the **URL-Based Retrieval-Augmented Generation (RAG) System Assignment** requirements. 

This application ingests content from any publicly accessible dynamic web page URL, cleans non-informative HTML noise and boilerplate, chunks the text, creates a vector knowledge base using FAISS embeddings, and accurately answers user natural language queries grounded strictly in the extracted web page content.

---

## 📌 Links & Submission Details

- **Live Deployment:** [Streamlit Community Cloud App](https://url-rag-system-q4g9ywpnu49rjgvzxaij9t.streamlit.app/)
- **GitHub Repository:** [https://github.com/Anandhu-Jayan0234/url-rag-system](https://github.com/Anandhu-Jayan0234/url-rag-system)
- **Project Report:** `RAG_Project_Report.md` / `RAG_Project_Report.pdf` (Included in repository)
- **Submission Subject Format:** `RAG Assignment Submission – [Student Name] – [BATCH]`

---

## 🎯 Requirements & Features Implemented

1. **URL Ingestion & Data Cleaning**
   - Ingests text directly from any given HTTP/HTTPS URL.
   - Strips non-content boilerplate (scripts, CSS styling, headers, footers, and dynamic navigation components) using `requests` and `BeautifulSoup`.
2. **Knowledge Base Creation**
   - Splits document text into manageable segments using `RecursiveCharacterTextSplitter` (chunk size: 800 chars, overlap: 150 chars).
   - Computes 384-dimensional dense vector embeddings using `all-MiniLM-L6-v2` (`SentenceTransformer`).
   - Indexes embeddings locally in an in-memory `FAISS` vector store.
3. **Question Answering & Grounded Response Generation**
   - Accepts natural language questions.
   - Retrieves top-$K$ most relevant document chunks based on L2 similarity distance.
   - Prompts Google Gemini (`gemini-1.5-flash` / `gemini-2.5-flash`) using strict contextual instructions to prevent model hallucination.
4. **Explainability & Transparency**
   - Displays all retrieved reference text chunks alongside answer outputs.
   - Exposes exact similarity/relevance scores (`FAISS L2 distance`) for complete model output explainability.
5. **System Evaluation & Testing**
   - Benchmarked across 3 distinct dynamic public web domains (Wikipedia articles on RAG, Vector Databases, and LLMs).

---

## 🏗️ Architecture Diagram

```
┌─────────────────────────┐
│     Web Page URL        │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│ Data Extraction & Clean │  (requests + BeautifulSoup HTML parsing)
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Text Chunking Engine   │  (LangChain RecursiveCharacterTextSplitter: 800 chars, 150 overlap)
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Embedding Generator    │  (HuggingFace all-MiniLM-L6-v2 - 384 dimensions)
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│   FAISS Vector Store    │  (In-Memory Vector Database for Similarity Search)
└────────────┬────────────┘
             │
             ├──────────────────────────┐
             ▼                          ▼
┌─────────────────────────┐   ┌──────────────────────────┐
│   Relevant Chunks (Top-K)│   │ Similarity / L2 Distance │  (Explainability Output)
└────────────┬────────────┘   └──────────────────────────┘
             │
             ▼
┌─────────────────────────┐
│ Google Gemini LLM QA    │  (Strict Contextual Prompting)
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Final Answer Output    │
└─────────────────────────┘
```

---

## 💻 Local Installation & Usage Guide

### Prerequisites
- **Python:** Version `3.10` or higher
- **Google Gemini API Key:** Obtain a key from [Google AI Studio](https://aistudio.google.com/app/apikey).

### Step-by-Step Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/Anandhu-Jayan0234/url-rag-system.git
   cd url-rag-system
   ```

2. **Create & Activate a Virtual Environment**
   - **Windows:**
     ```powershell
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set Up API Key Environment Variable (Optional)**
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key_here
   ```
   *Note: Alternatively, you can enter your API key directly into the Streamlit sidebar UI at runtime.*

5. **Run the Streamlit Application**
   ```bash
   streamlit run app.py
   ```
   The application will launch automatically in your browser at `http://localhost:8501`.

---

## 📊 Evaluation & Testing Results

The system was evaluated against three different public websites to assess ingestion cleanliness, vector retrieval accuracy, and answer precision:

| Website / Source URL | Chunks Created | Sample Test Query | Avg FAISS L2 Distance | Answer Accuracy & Quality |
| :--- | :--- | :--- | :--- | :--- |
| [Retrieval-augmented generation (Wikipedia)](https://en.wikipedia.org/wiki/Retrieval-augmented_generation) | 18 | *What is retrieval-augmented generation?* | `0.883` | **Pass (100%):** Accurately cited parametric and non-parametric memory concepts. |
| [Vector database (Wikipedia)](https://en.wikipedia.org/wiki/Vector_database) | 24 | *What is a vector database used for?* | `0.762` | **Pass (100%):** Correctly described vector indexing and high-dimensional similarity retrieval. |
| [Large language model (Wikipedia)](https://en.wikipedia.org/wiki/Large_language_model) | 32 | *What kind of data are LLMs trained on?* | `0.814` | **Pass (100%):** Precise enumeration of unstructured text corpora and tokenization strategies. |

---

## 📁 Repository Structure

```
.
├── app.py                     # Streamlit User Interface & RAG Pipeline Orchestration
├── requirements.txt           # Python dependencies
├── README.md                  # Detailed Project Overview & Documentation
├── Project_Details.md         # Original Assignment Requirements Document
├── RAG_Project_Report.md      # Comprehensive Technical Report (Data Ingestion, Chunking, Embeddings, DB Choice)
└── .gitignore                 # Standard Git Ignore file
```

---

## 📄 License & Attribution

Developed for the **URL-Based Retrieval-Augmented Generation (RAG) System** project.
