import os
from pathlib import Path
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

# --- CONFIGURAÇÃO ---
FAISS_INDEX_PATH = "faiss_index"

def build_knowledge_base():
    """
    Lê os documentos da pasta de PDFs, processa e salva
    uma base de conhecimento vetorial (FAISS).
    """
    print("Iniciando a criação da base de conhecimento a partir dos PDFs...")

    # 1. Carregar os PDFs
    docs = []
    caminho_pdfs = Path("./pdfs/")
    print(f"Lendo documentos da pasta '{caminho_pdfs}'...")
    
    # Verifica se a pasta existe antes de tentar ler
    if not caminho_pdfs.is_dir():
        print(f"ERRO: A pasta '{caminho_pdfs}' não foi encontrada. Por favor, crie-a e adicione seus PDFs.")
        return

    for n in caminho_pdfs.glob("*.pdf"):
        try:
            loader_pdf = PyMuPDFLoader(str(n))
            docs.extend(loader_pdf.load())
        except Exception as e:
            print(f"Erro ao carregar o PDF {n.name}: {e}")
            
    if not docs:
        print("Nenhum documento PDF foi encontrado na pasta. Encerrando.")
        return
        
    print(f"Encontradas {len(docs)} páginas nos PDFs.")

    # 2. Dividir em chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    print(f"Documentos divididos em {len(chunks)} chunks.")

    # 3. Criar Embeddings e Salvar o Índice
    model_name = "all-MiniLM-L6-v2"
    embeddings = HuggingFaceEmbeddings(model_name=model_name)
    
    print("Criando e salvando a base de conhecimento (FAISS index)... Este processo pode demorar.")
    vectorstore = FAISS.from_documents(chunks, embeddings)
    vectorstore.save_local(FAISS_INDEX_PATH)
    
    print(f"\nBase de conhecimento criada/atualizada com sucesso na pasta '{FAISS_INDEX_PATH}'!")

if __name__ == "__main__":
    build_knowledge_base()