"""
PDF Knowledge Processor for HMPI Chatbot
This script extracts text from PDF files and adds them to ChromaDB
"""

import chromadb
from chromadb.utils import embedding_functions
import google.generativeai as genai
import PyPDF2
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DATA_DIRECTORY = "data"
def extract_text_from_pdf(data):
    """Extract text from PDF file"""
    try:
        with open(data, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n\n"
            
            return text.strip()
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None

def chunk_text(text, chunk_size=1000, overlap=200):
    """Split text into overlapping chunks for better retrieval"""
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        
        if end < len(text):
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            break_point = max(last_period, last_newline)
            
            if break_point > chunk_size // 2: 
                chunk = chunk[:break_point + 1]
                end = start + break_point + 1
        
        chunks.append(chunk.strip())
        start = end - overlap 
    
    return chunks

def add_pdf_to_knowledge_base(pdf_path, collection_name="hmpi_knowledge"):
    """Add PDF content to ChromaDB knowledge base"""
    
    
    genai.configure(api_key="GEMINI_API_KEY")
    
   
    chroma_client = chromadb.PersistentClient(path="./chroma_db")
    gemini = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
        api_key="GEMINI_API_KEY"
    )
    
    try:
        collection = chroma_client.get_collection(
            name=collection_name,
            embedding_function=gemini
        )
    except:
        print(f"Collection '{collection_name}' not found. Creating new collection...")
        collection = chroma_client.create_collection(
            name=collection_name,
            embedding_function=gemini
        )
    
    print(f"📄 Reading PDF: {pdf_path}")
    text = extract_text_from_pdf(pdf_path)
    
    if not text:
        print("❌ Failed to extract text from PDF")
        return False
    
    print(f"✅ Extracted {len(text)} characters")
    
    print("🔪 Chunking text...")
    chunks = chunk_text(text, chunk_size=1000, overlap=200)
    print(f"✅ Created {len(chunks)} chunks")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_name = os.path.basename(pdf_path).replace('.pdf', '')
    ids = [f"pdf_{pdf_name}_{timestamp}_{i}" for i in range(len(chunks))]
    
    metadatas = [{
        'source': pdf_path,
        'chunk_id': i,
        'total_chunks': len(chunks),
        'added_date': datetime.now().isoformat()
    } for i in range(len(chunks))]
    
    print("💾 Adding to ChromaDB...")
    try:
        collection.add(
            documents=chunks,
            ids=ids,
            metadatas=metadatas
        )
        print(f"✅ Successfully added {len(chunks)} chunks to knowledge base")
        return True
    except Exception as e:
        print(f"❌ Error adding to ChromaDB: {e}")
        return False

def add_multiple_pdfs(pdf_directory):
    """Add all PDFs from a directory"""
    pdf_files = [f for f in os.listdir(pdf_directory) if f.endswith('.pdf')]
    
    if not pdf_files:
        print(f"No PDF files found in {pdf_directory}")
        return
    
    print(f"📚 Found {len(pdf_files)} PDF files")
    success_count = 0
    
    for pdf_file in pdf_files:
        pdf_path = os.path.join(pdf_directory, pdf_file)
        print(f"\n{'='*60}")
        print(f"Processing: {pdf_file}")
        print('='*60)
        
        if add_pdf_to_knowledge_base(pdf_path):
            success_count += 1
    
    print(f"\n{'='*60}")
    print(f"✅ Successfully processed {success_count}/{len(pdf_files)} PDFs")
    print('='*60)

def search_knowledge_base(query, n_results=3):
    """Search the knowledge base"""
    genai.configure(api_key=GEMINI_API_KEY)
    chroma_client = chromadb.PersistentClient(path="./chroma_db")
    gemini_ef = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
        api_key="GEMINI_API_KEY"
    )
    
    collection = chroma_client.get_collection(
        name="hmpi_knowledge",
        embedding_function=gemini
    )
    
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    
    print(f"\n🔍 Search Results for: '{query}'")
    print('='*60)
    
    for i, (doc, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0]), 1):
        print(f"\nResult {i}:")
        print(f"Source: {metadata.get('source', 'Unknown')}")
        print(f"Content: {doc[:300]}...")
        print('-'*60)
        
if __name__ == "__main__":
    import sys
    
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║     HMPI PDF Knowledge Processor                       ║
    ║     Add PDF documents to the knowledge base            ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    if len(sys.argv) < 2:
        print("""
Usage:
  1. Add single PDF:
     python add_pdf_knowledge.py path/to/your/document.pdf
  
  2. Add all PDFs from directory:
     python add_pdf_knowledge.py path/to/pdf/directory/
  
  3. Search knowledge base:
     python add_pdf_knowledge.py --search "your search query"

Examples:
  python add_pdf_knowledge.py research_paper.pdf
  python add_pdf_knowledge.py ./research_papers/
  python add_pdf_knowledge.py --search "arsenic contamination"
        """)
        sys.exit(1)
    
    if sys.argv[1] == "--search":
        if len(sys.argv) < 3:
            print("Please provide a search query")
            sys.exit(1)
        query = " ".join(sys.argv[2:])
        search_knowledge_base(query)
    
    elif os.path.isfile(sys.argv[1]):
        # Single PDF file
        pdf_path = sys.argv[1]
        if not pdf_path.endswith('.pdf'):
            print("❌ File must be a PDF")
            sys.exit(1)
        add_pdf_to_knowledge_base(pdf_path)
    
    elif os.path.isdir(sys.argv[1]):
        # Directory of PDFs
        add_multiple_pdfs(sys.argv[1])
    
    else:
        print("❌ Invalid path. Please provide a valid PDF file or directory")
        sys.exit(1)
    
    print("\n🎉 Done!")