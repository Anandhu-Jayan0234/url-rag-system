import os
import re
import requests
from bs4 import BeautifulSoup
import streamlit as st
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# --- Page Configuration ---
st.set_page_config(
    page_title="URL RAG System",
    page_icon="🔍",
    layout="wide"
)

st.title("🌐 URL-Based Retrieval-Augmented Generation (RAG) System")
st.markdown("Ingest any web page URL and ask questions based strictly on its content.")

# --- Sidebar Configuration ---
st.sidebar.header("🔑 Configuration")

api_key = st.sidebar.text_input(
    "Google Gemini API Key",
    type="password",
    value=os.environ.get("GOOGLE_API_KEY", ""),
    help="Get a free key from https://aistudio.google.com/app/apikey"
)

CHUNK_SIZE = st.sidebar.slider("Chunk Size", 300, 1500, 800, step=50)
CHUNK_OVERLAP = st.sidebar.slider("Chunk Overlap", 50, 300, 150, step=25)
TOP_K = st.sidebar.slider("Top-K Chunks Retrieved", 1, 10, 4)
MODEL_NAME = st.sidebar.selectbox("Gemini Model", ["gemini-3.5-flash", "gemini-2.0-flash"])

# --- Helper Functions ---
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}
BOILERPLATE_TAGS = ["script", "style", "noscript", "nav", "footer", "header", "aside", "form", "iframe", "svg", "button", "input"]
BOILERPLATE_HINTS = re.compile(r"nav|menu|sidebar|footer|header|advert|ads|banner|cookie|popup|subscribe|social|share|breadcrumb", re.IGNORECASE)

@st.cache_data(show_spinner=False)
def fetch_and_clean_url(url: str, timeout: int = 15) -> str:
    resp = requests.get(url, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    
    for tag in soup(BOILERPLATE_TAGS):
        tag.decompose()
        
    for tag in soup.find_all(True):
        if getattr(tag, "decomposed", False):
            continue
        attrs = tag.attrs or {}
        # Ensure class attribute is a list before joining
        raw_classes = attrs.get("class", [])
        class_list = raw_classes if isinstance(raw_classes, list) else [str(raw_classes)]
        raw_id = attrs.get("id", "") or ""
        classes_and_id = " ".join(class_list + [str(raw_id)])
        
        if classes_and_id and BOILERPLATE_HINTS.search(classes_and_id):
            tag.decompose()
            
    main = soup.find("article") or soup.find("main") or soup.body or soup
    if main is None:
        main = soup
        
    text = main.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    cleaned = "\n".join(lines)
    return re.sub(r"\n{2,}", "\n\n", cleaned)

@st.cache_resource
def load_embedding_model():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

embeddings = load_embedding_model()

# --- State Management ---
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "ingested_urls" not in st.session_state:
    st.session_state.ingested_urls = []

# --- Ingestion Section ---
st.subheader("1. Ingest Web Page")
url_input = st.text_input("Enter Web Page URL", placeholder="https://en.wikipedia.org/wiki/Retrieval-augmented_generation")

if st.button("Ingest & Process URL"):
    if not url_input.strip():
        st.warning("Please enter a valid URL.")
    else:
        with st.spinner("Fetching, cleaning, and indexing URL content..."):
            try:
                raw_text = fetch_and_clean_url(url_input.strip())
                if not raw_text.strip():
                    st.error("No readable text content could be extracted from this URL.")
                else:
                    text_splitter = RecursiveCharacterTextSplitter(
                        chunk_size=CHUNK_SIZE,
                        chunk_overlap=CHUNK_OVERLAP,
                        separators=["\n\n", "\n", ". ", " ", ""]
                    )
                    docs = text_splitter.create_documents([raw_text], metadatas=[{"source": url_input.strip()}])
                    
                    if not docs:
                        st.error("Text splitting produced 0 chunks. Try reducing the chunk size.")
                    else:
                        if st.session_state.vector_store is None:
                            st.session_state.vector_store = FAISS.from_documents(docs, embeddings)
                        else:
                            st.session_state.vector_store.add_documents(docs)
                            
                        st.session_state.ingested_urls.append(url_input.strip())
                        st.success(f"Successfully ingested URL! Extracted {len(raw_text)} chars into {len(docs)} chunks.")
            except Exception as e:
                st.error(f"Error ingesting URL: {e}")

if st.session_state.ingested_urls:
    st.info(f"**Knowledge Base Active URLs:** {', '.join(set(st.session_state.ingested_urls))}")

# --- Question Answering Section ---
st.subheader("2. Ask a Question")
question = st.text_input("Ask a question based on ingested content:")

if st.button("Get Answer"):
    if not api_key:
        st.error("Please provide your Google Gemini API key in the sidebar.")
    elif st.session_state.vector_store is None:
        st.warning("Please ingest at least one URL before asking questions.")
    elif not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Retrieving relevant context and generating answer..."):
            try:
                results = st.session_state.vector_store.similarity_search_with_score(question, k=TOP_K)
                retrieved = [
                    {"chunk": doc.page_content, "source": doc.metadata.get("source", "unknown"), "score": float(score)}
                    for doc, score in results
                ]
                
                context = "\n\n---\n\n".join(
                    f"[Chunk {i+1} | source: {r['source']} | distance: {r['score']:.3f}]\n{r['chunk']}"
                    for i, r in enumerate(retrieved)
                )
                
                llm = ChatGoogleGenerativeAI(
                    model=MODEL_NAME,
                    google_api_key=api_key,
                    temperature=0.2
                )
                
                qa_prompt = ChatPromptTemplate.from_template("""You are a helpful assistant answering questions based ONLY on the context provided below.
If the answer cannot be found in the context, say "I could not find this information in the provided content." Do not use outside knowledge.

Context:
{context}

Question: {question}

Answer:""")
                
                qa_chain = qa_prompt | llm | StrOutputParser()
                answer = qa_chain.invoke({"context": context, "question": question})
                
                st.markdown("### 💡 Answer")
                st.write(answer)
                
                # --- Explainability Section ---
                st.markdown("### 📊 Explainability & Evidence Chunks")
                for i, r in enumerate(retrieved, 1):
                    with st.expander(f"Chunk #{i} | FAISS Distance: {r['score']:.3f} | Source: {r['source']}"):
                        st.write(r["chunk"])
            except Exception as e:
                st.error(f"Error generating answer: {e}")
