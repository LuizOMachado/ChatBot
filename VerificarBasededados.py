# listar_tudo.py

import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

FAISS_INDEX_PATH = "faiss_index"

def listar_todo_o_conteudo():
    """
    Carrega o índice FAISS e lista todos os documentos armazenados nele.
    """
    print("Iniciando a listagem de todo o conteúdo da base de conhecimento...")

    if not os.path.exists(FAISS_INDEX_PATH):
        print(f"\nERRO: A pasta '{FAISS_INDEX_PATH}' não foi encontrada.")
        print("Você precisa executar o script 'build_index.py' primeiro.")
        return

    # 1. Carregar o mesmo modelo de embedding usado para criar o índice
    print("Carregando modelo de embedding...")
    model_name = "all-MiniLM-L6-v2"
    embeddings = HuggingFaceEmbeddings(model_name=model_name)

    # 2. Carregar a base de dados FAISS do disco
    print(f"Carregando índice da pasta '{FAISS_INDEX_PATH}'...")
    vectorstore = FAISS.load_local(
        FAISS_INDEX_PATH, 
        embeddings, 
        allow_dangerous_deserialization=True
    )
    print("Índice carregado com sucesso!")

    # 3. Acessar o 'docstore' que contém os textos e metadados
    docstore_dict = vectorstore.docstore._dict

    # 4. Mostrar os resultados
    if not docstore_dict:
        print("\nNenhum documento foi encontrado na base de dados.")
    else:
        total_docs = len(docstore_dict)
        print(f"\n--- MOSTRANDO OS {total_docs} TRECHOS ('CHUNKS') SALVOS ---")
        
        # Itera sobre cada item no docstore e o imprime
        for i, (doc_id, doc) in enumerate(docstore_dict.items()):
            source = doc.metadata.get("source", "N/A")
            page = doc.metadata.get("page", "N/A")
            
            print(f"\n--- Trecho {i+1} de {total_docs} ---")
            print(f"  ID Interno: {doc_id}")
            print(f"  Fonte: {source}, Página: {page}")
            print(f"  Conteúdo:\n  '{doc.page_content.strip()}'")
            
        print("\n------------------------------")
        print("Listagem de todo o conteúdo concluída.")

if __name__ == "__main__":
    listar_todo_o_conteudo()