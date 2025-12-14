import streamlit as st
import requests
from bs4 import BeautifulSoup
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from groq import Groq
import tempfile
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get configuration from .env
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "llama-3.1-8b-instant")  # Default fallback

# Page configuration
st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if 'vector_db' not in st.session_state:
    st.session_state.vector_db = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'rag_type' not in st.session_state:
    st.session_state.rag_type = None

# Sidebar configuration
with st.sidebar:
    st.title("⚙️ Configuration")
    
    # Display API Key status
    if GROQ_API_KEY:
        st.success("✅ API Key loaded from .env")
        st.text(f"Model: {MODEL_NAME}")
    else:
        st.error("❌ No API Key found in .env file")
        st.info("Please add GROQ_API_KEY to your .env file")
    
    st.divider()
    
    # RAG Type selection
    rag_type = st.radio(
        "Select RAG Source",
        ["📄 PDF Upload", "🌐 Web Scraping"],
        key="rag_selector"
    )
    
    st.divider()
    
    # PDF Upload section
    if rag_type == "📄 PDF Upload":
        st.subheader("Upload PDF")
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type="pdf",
            help="Upload a PDF document to create knowledge base"
        )
        
        if uploaded_file and st.button("Process PDF", type="primary"):
            if not GROQ_API_KEY:
                st.error("Please set GROQ_API_KEY in .env file first!")
            else:
                with st.spinner("Processing PDF..."):
                    try:
                        # Save uploaded file temporarily
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                            tmp_file.write(uploaded_file.read())
                            tmp_path = tmp_file.name
                        
                        # Load PDF
                        loader = PyPDFLoader(tmp_path)
                        docs = loader.load()
                        
                        # Split into chunks
                        text_splitter = CharacterTextSplitter(
                            chunk_size=1000,
                            chunk_overlap=200
                        )
                        chunks = text_splitter.split_documents(docs)
                        
                        # Create embeddings and vector store
                        embeddings = HuggingFaceEmbeddings(
                            model_name="all-MiniLM-L6-v2"
                        )
                        st.session_state.vector_db = FAISS.from_documents(chunks, embeddings)
                        st.session_state.rag_type = "pdf"
                        st.session_state.chat_history = []
                        
                        # Clean up
                        os.unlink(tmp_path)
                        
                        st.success(f"✅ PDF processed! Created {len(chunks)} chunks.")
                    except Exception as e:
                        st.error(f"Error processing PDF: {str(e)}")
    
    # Web Scraping section
    else:
        st.subheader("Web Scraping")
        url = st.text_input(
            "Enter Website URL",
            value="https://www.icmr.gov.in/tenders",
            help="Enter the URL to scrape and create knowledge base"
        )
        
        if st.button("Scrape & Process", type="primary"):
            if not GROQ_API_KEY:
                st.error("Please set GROQ_API_KEY in .env file first!")
            else:
                with st.spinner("Scraping website..."):
                    try:
                        # Scrape website
                        response = requests.get(url, timeout=10)
                        response.raise_for_status()
                        soup = BeautifulSoup(response.text, "html.parser")
                        
                        texts = []
                        for tag in soup.find_all(["p", "li", "a", "td", "h1", "h2", "h3"]):
                            text = tag.get_text(strip=True)
                            if text and len(text) > 30:
                                texts.append(text)
                        
                        full_text = "\n".join(texts)
                        
                        # Create document
                        documents = [Document(
                            page_content=full_text,
                            metadata={"source": url}
                        )]
                        
                        # Split into chunks
                        text_splitter = CharacterTextSplitter(
                            chunk_size=1000,
                            chunk_overlap=200
                        )
                        chunks = text_splitter.split_documents(documents)
                        
                        # Create embeddings and vector store
                        embeddings = HuggingFaceEmbeddings(
                            model_name="sentence-transformers/all-MiniLM-L6-v2"
                        )
                        st.session_state.vector_db = FAISS.from_documents(chunks, embeddings)
                        st.session_state.rag_type = "web"
                        st.session_state.chat_history = []
                        
                        st.success(f"✅ Website scraped! Created {len(chunks)} chunks.")
                    except Exception as e:
                        st.error(f"Error scraping website: {str(e)}")
    
    st.divider()
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()

# Main content area
st.title("🤖 RAG Chatbot")
st.markdown("Ask questions about your documents or scraped website content!")

# Check if API key is available
if not GROQ_API_KEY:
    st.warning("⚠️ Please configure your .env file with GROQ_API_KEY to use the chatbot.")
    st.code("""
# Create a .env file in the same directory with:
GROQ_API_KEY=your_api_key_here
MODEL_NAME=llama-3.1-8b-instant
    """)

# Check if vector DB is initialized
elif st.session_state.vector_db is None:
    st.info("👈 Please upload a PDF or scrape a website from the sidebar to get started!")
else:
    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your knowledge base..."):
        # Add user message to chat history
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Retrieve relevant chunks
                    k_value = 3 if st.session_state.rag_type == "pdf" else 5
                    result = st.session_state.vector_db.similarity_search(prompt, k=k_value)
                    
                    # Build context
                    context = []
                    for i in result:
                        context.append(f"Chunk: {i.page_content}")
                    
                    # Create prompt
                    system_prompt = """
You are a smart chatbot. You need to respond to user questions only by referring to the data present within the knowledge base provided.
Don't give any reference to the chunks you are referring to, just return a well-structured response as the answer to the user question.
If the answer is not available in the knowledge base, say "Information not found in the knowledge base".
"""
                    
                    final_prompt = f"{system_prompt}\n\nKnowledge Base: {context}"
                    
                    # Call Groq API
                    client = Groq(api_key=GROQ_API_KEY)
                    completion = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=[
                            {"role": "system", "content": final_prompt},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0,
                        max_completion_tokens=1024
                    )
                    
                    response = completion.choices[0].message.content
                    
                    # Display response
                    st.markdown(response)
                    
                    # Add assistant response to chat history
                    st.session_state.chat_history.append({"role": "assistant", "content": response})
                    
                except Exception as e:
                    error_msg = f"Error generating response: {str(e)}"
                    st.error(error_msg)
                    st.session_state.chat_history.append({"role": "assistant", "content": error_msg})

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: gray; font-size: 0.8em;'>
        Built with Streamlit • Powered by Groq & LangChain
    </div>
    """,
    unsafe_allow_html=True
)