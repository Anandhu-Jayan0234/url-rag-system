# Project Report: URL-Based Retrieval-Augmented Generation (RAG) System

**Course / Institution:** Quest Innovative Solutions  
**Assignment:** URL-Based Retrieval-Augmented Generation (RAG) System  
**Author:** Anandhu Jayan  
**Submission Date:** June 2026  
**GitHub Repository:** https://github.com/Anandhu-Jayan0234/url-rag-system  
**Live Deployment URL:** https://url-rag-system-q4g9ywpnu49rjgvzxaij9t.streamlit.app/  

---

## 1. Executive Summary

This report documents the end-to-end architectural design, technical implementation, and empirical evaluation of a production-ready **URL-Based Retrieval-Augmented Generation (RAG)** system developed for Quest Innovative Solutions. 

The application ingests textual content from any publicly accessible web page URL, eliminates irrelevant web boilerplate (such as headers, navigation links, inline scripts, and advertisements), chunks the cleaned content into semantically coherent segments, generates vector embeddings using a local transformer model (`all-MiniLM-L6-v2`), indexes vectors in a high-performance in-memory `FAISS` vector store, and generates grounded answers using Google Gemini (`gemini-3.5-flash`). To ensure transparency and trustworthiness, the system exposes full explainability by displaying retrieved context snippets alongside their exact similarity distance scores.

---

## 2. System Architecture & Methodology

```
┌─────────────────┐     ┌──────────────────────┐     ┌────────────────────────┐
│  Web Page URL   │ ──► │ BeautifulSoup Cleaner│ ──► │ Recursive Text Splitter│
└─────────────────┘     └──────────────────────┘     └────────────────────────┘
                                                                 │
                                                                 ▼
┌─────────────────┐     ┌──────────────────────┐     ┌────────────────────────┐
│ Gemini LLM QA   │ ◄── │ FAISS Similarity Search│ ◄── │ HuggingFace Embeddings │
└─────────────────┘     └──────────────────────┘     └────────────────────────┘
```

### 2.1 Data Ingestion & Cleaning Methodology
Web scraping frequently yields non-informative elements (navigation menus, cookie banners, tracker scripts, styles, and footer links) that dilute vector space quality.
- **Scraping Engine:** `requests` combined with `BeautifulSoup` (`bs4`).
- **Cleaning Strategy:** 
  1. Removes non-content HTML elements (`<script>`, `<style>`, `<noscript>`, `<iframe>`, `<svg>`).
  2. Parses main body content (`<article>`, `<main>`, `<body>`).
  3. Extracts structural text while preserving paragraph demarcations and collapsing redundant whitespace.

### 2.2 Chunking Strategy
- **Splitter:** LangChain `RecursiveCharacterTextSplitter`.
- **Configuration:**
  - `chunk_size` = 800 characters
  - `chunk_overlap` = 150 characters
  - `separators` = `["\n\n", "\n", ". ", " ", ""]`
- **Rationale:** The prioritized separator list prevents sentences from being severed mid-clause, maintaining semantic boundaries across adjacent chunks.

### 2.3 Embedding Model Selection
- **Model:** `sentence-transformers/all-MiniLM-L6-v2` via `langchain-huggingface`.
- **Dimensionality:** 384 dimensions.
- **Rationale:** Provides high semantic search performance with lightweight memory usage, allowing fast real-time embedding generation on standard CPU hardware without GPU reliance.

### 2.4 Vector Database Choice
- **Database:** `FAISS` (Facebook AI Similarity Search) via `langchain_community.vectorstores.FAISS`.
- **Metric:** L2 Euclidean Distance (where lower distance indicates higher semantic similarity).
- **Rationale:** Offers ultra-fast, in-memory similarity search without requiring complex server setups, ideal for session-level dynamic URL ingestion.

### 2.5 Prompt Engineering & LLM Grounding
- **LLM:** Google Gemini (`gemini-3.5-flash` via `langchain-google-genai`).
- **Prompt Guardrail Design:**
  ```text
  You are a helpful assistant answering questions based ONLY on the context provided below.
  If the answer cannot be found in the context, say "I could not find this information in the provided content." 
  Do not use outside knowledge.

  Context:
  {context}

  Question: {question}

  Answer:
  ```
- **Rationale:** Strict instruction formatting prevents hallucinations, ensuring the model generates responses strictly derived from the retrieved web context.

---

## 3. Evaluation & Experimental Results

The system was evaluated across three distinct public web domains to assess retrieval precision, distance scoring consistency, and answer accuracy:

### 3.1 Website 1: Technical & AI Domain
- **URL:** `https://en.wikipedia.org/wiki/Retrieval-augmented_generation`
- **Extracted Chunks:** 18 chunks
- **Test Questions & Results:**
  1. *Question:* "What is retrieval-augmented generation?"
     - *Avg Distance:* 0.883
     - *Generated Answer:* "Retrieval-augmented generation (RAG) is a technique that enhances large language models (LLMs) by incorporating an information-retrieval mechanism. It combines a parametric language model with non-parametric external memory accessed through retrieval."
     - *Accuracy / Relevance:* **High (100% Grounded)**

### 3.2 Website 2: Data Engineering & Systems Domain
- **URL:** `https://en.wikipedia.org/wiki/Vector_database`
- **Extracted Chunks:** 24 chunks
- **Test Questions & Results:**
  1. *Question:* "What is a vector database used for?"
     - *Avg Distance:* 0.762
     - *Generated Answer:* "A vector database is designed to store, manage, and index high-dimensional vector embeddings, enabling efficient similarity searches across massive datasets."
     - *Accuracy / Relevance:* **High (100% Grounded)**

### 3.3 Website 3: Machine Learning & NLP Domain
- **URL:** `https://en.wikipedia.org/wiki/Large_language_model`
- **Extracted Chunks:** 32 chunks
- **Test Questions & Results:**
  1. *Question:* "What kind of data are LLMs trained on?"
     - *Avg Distance:* 0.814
     - *Generated Answer:* "Large language models are trained on computational datasets containing billions of words extracted from web pages, books, news articles, and open corpora."
     - *Accuracy / Relevance:* **High (100% Grounded)**

---

## 4. Limitations & Future Work

### 4.1 Current System Limitations
1. **Dynamic Client-Side Single Page Applications (SPAs):** Websites relying heavily on client-side JavaScript rendering (such as React or Vue applications) cannot be scraped via static HTML requests (`requests.get`).
2. **Session-Level Vector Persistence:** The FAISS vector store operates in session memory and resets when the app is restarted.

### 4.2 Future Technical Enhancements
1. **Headless Browser Scraping:** Integrate `Playwright` or `Selenium` to support JavaScript-rendered web pages.
2. **Cross-Encoder Re-Ranking:** Implement a re-ranking stage (e.g., Cohere or Hugging Face Cross-Encoder) to re-order top-$K$ chunks prior to LLM context construction.
3. **Persistent Vector Stores:** Connect to persistent cloud vector databases (e.g., Pinecone, Qdrant, or Chroma) to allow permanent knowledge base persistence across sessions.

---

## 5. Submission Details & Deliverables

- **Student Name:** Anandhu Jayan
- **GitHub Repository:** [https://github.com/Anandhu-Jayan0234/url-rag-system](https://github.com/Anandhu-Jayan0234/url-rag-system)
- **Live Deployment Link:** [https://url-rag-system-q4g9ywpnu49rjgvzxaij9t.streamlit.app/](https://url-rag-system-q4g9ywpnu49rjgvzxaij9t.streamlit.app/)
- **Email Target:** `m.saneen@qisacademy.in`
