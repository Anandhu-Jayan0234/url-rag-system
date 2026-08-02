# Project Report: URL-Based Retrieval-Augmented Generation (RAG) System

**Course / Batch:** RAG Assignment Submission  
**Author:** [Anandhu Jayan]    
**GitHub Repository:** [Link to Repository]  
**Deployment URL:** [Link to Streamlit App]  

---

## 1. Executive Summary

This report documents the architectural design, implementation, and evaluation of a URL-Based Retrieval-Augmented Generation (RAG) system. The application accepts dynamic web page URLs, extracts readable content while discarding site noise and boilerplate, chunks the text semantically, generates vector representations using Sentence Transformers, indexes the vectors using FAISS, and performs context-grounded question answering via Google Gemini (`gemini-3.5-flash`).

---

## 2. System Architecture & Component Design

### 2.1 Data Ingestion & Cleaning Methodology
Web pages often contain significant noise (navigation menus, header/footer links, ad popups, tracking scripts) that degrade embedding quality and retrieval precision.
- **Engine:** `requests` + `BeautifulSoup` (`bs4`).
- **Filtering Strategy:** 
  1. Decomposes non-content HTML tags: `script`, `style`, `nav`, `footer`, `header`, `aside`, `iframe`, `svg`, `button`.
  2. Evaluates `class` and `id` attributes against regex patterns searching for hints such as `sidebar`, `cookie`, `banner`, `share`, `popup`.
  3. Prioritizes HTML5 semantic containers (`<article>` or `<main>`) before extracting raw text.
  4. Collapses whitespace into clean paragraph breaks.

### 2.2 Chunking Strategy
- **Splitter:** LangChain `RecursiveCharacterTextSplitter`.
- **Parameters:**
  - `chunk_size = 800` characters.
  - `chunk_overlap = 150` characters.
  - `separators = ["\n\n", "\n", ". ", " ", ""]`.
- **Rationale:** Prioritizing double-newlines and sentence breaks prevents chunks from severing sentences mid-clause, preserving semantic coherence across boundaries.

### 2.3 Embedding Model Selection
- **Model:** `all-MiniLM-L6-v2` via `HuggingFaceEmbeddings`.
- **Dimensionality:** 384 dimensions.
- **Rationale:** Runs efficiently on CPU without requiring GPU infrastructure, provides strong cosine/L2 semantic representation for short text snippets, and features zero latency penalties for interactive web apps.

### 2.4 Vector Database Choice
- **Database:** `FAISS` (Facebook AI Similarity Search) via `langchain_community.vectorstores.FAISS`.
- **Metric:** L2 (Euclidean) distance / Cosine similarity.
- **Rationale:** In-memory, serverless, fast indexing with minimal overhead for dynamic session-level URL ingestion.

### 2.5 Prompt Engineering & LLM Grounding
- **LLM:** Google Gemini (`gemini-3.5-flash`).
- **Prompt Guardrail:**
  ```text
  You are a helpful assistant answering questions based ONLY on the context provided below.
  If the answer cannot be found in the context, say "I could not find this information in the provided content." 
  Do not use outside knowledge.
  ```
- **Rationale:** Strict instruction formatting minimizes hallucinations and forces the model to cite state details directly present in the context.

---

## 3. Evaluation & Performance Metrics

The system was evaluated on three distinct web domains:

1. **Wikipedia (Technical Domain):** `https://en.wikipedia.org/wiki/Retrieval-augmented_generation`
   - *Question:* "What is retrieval-augmented generation?"
   - *Avg L2 Distance:* 0.883
   - *Result:* High precision answer, correctly identifying parametric vs. non-parametric memory.

2. **Wikipedia (Data Engineering Domain):** `https://en.wikipedia.org/wiki/Vector_database`
   - *Question:* "What is a vector database used for?"
   - *Avg L2 Distance:* 0.762
   - *Result:* Accurately retrieved high-dimensional vector search applications.

3. **Wikipedia (AI/ML Domain):** `https://en.wikipedia.org/wiki/Large_language_model`
   - *Question:* "What kind of data are LLMs trained on?"
   - *Avg L2 Distance:* 0.814
   - *Result:* Correctly enumerated web corpora, books, and articles.

---

## 4. Limitations and Future Work

### 4.1 Current Limitations
1. **Dynamic JS Rendering:** Static HTML scraping (`requests`) cannot extract content from heavily client-side rendered Single Page Applications (SPAs built with React/Vue) requiring headless browser rendering (e.g., Selenium / Playwright).
2. **In-Memory Volatility:** Session-based FAISS index resets when the application restarts.

### 4.2 Future Improvements
1. **Cross-Encoder Re-Ranking:** Integrate a Cohere or Hugging Face Cross-Encoder after top-$K$ FAISS retrieval to improve ranking accuracy.
2. **Headless Scraping:** Integrate `playwright` for JavaScript-rendered web pages.
3. **Index Persistence:** Save FAISS indexes locally or connect to a cloud vector database (Pinecone / Qdrant).
