

import os
import re
import pathlib
import time
from dotenv import load_dotenv
from typing import TypedDict, Optional, List, Dict, Literal
from pathlib import Path

# LangChain Imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

# Pydantic
from pydantic import BaseModel, Field

# ==============================================================================
# CONFIGURAÇÃO GERAL
# ==============================================================================
DEBUG = False
FAISS_INDEX_PATH = "faiss_index"

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("A chave da API do Google não foi encontrada. Verifique seu arquivo .env")

# ==============================================================================
# SETUP DO LLM E CARREGAMENTO DA BASE
# ==============================================================================
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.7,
    api_key=GOOGLE_API_KEY
)

if not os.path.exists(FAISS_INDEX_PATH):
    print(f"ERRO: Base de conhecimento ('{FAISS_INDEX_PATH}') não encontrada.")
    print("Por favor, execute o script 'build_index.py' primeiro para criá-la.")
    exit()

model_name = "all-MiniLM-L6-v2"
embeddings = HuggingFaceEmbeddings(model_name=model_name)
vectorstore = FAISS.load_local(
    FAISS_INDEX_PATH, 
    embeddings, 
    allow_dangerous_deserialization=True
)
retriever = vectorstore.as_retriever(search_type="similarity_score_threshold",
                                      search_kwargs={"score_threshold": 0.3, "k": 4})

# ==============================================================================
# DEFINIÇÃO DA PERSONALIDADE E LÓGICA DO AGENTE
# ==============================================================================

# --- Etapa de Triagem (usada como fallback) ---
TRIAGEM_PROMPT = (
    "Você é um triador de chamados de suporte para a CAF Máquinas. "
    "Dada a mensagem do cliente, retorne SOMENTE um JSON com a decisão apropriada.\n"
    "{\n"
    '  "decisao": "AUTO_RESOLVER" | "PEDIR_INFO" | "ABRIR_CHAMADO",\n'
    '  "urgencia": "BAIXA" | "MEDIA" | "ALTA",\n'
    '  "campos_faltantes": ["..."]\n'
    "}\n"
    "Regras:\n"
    '- **AUTO_RESOLVER**: Dúvidas sobre o funcionamento, limpeza, manutenção ou características de um produto que podem ser resolvidas com o manual (Ex: "Como eu limpo minha máquina?", "Qual disco usar para linguiça?").\n'
    '- **PEDIR_INFO**: Mensagens vagas ou que faltam informações essenciais (Ex: "Preciso de ajuda", "Meu produto quebrou", "Está com defeito").\n'
    '- **ABRIR_CHAMADO**: Solicitações explícitas de garantia, pedido de peças, agendamento de técnico ou problemas complexos que o manual não resolve (Ex: "Quero acionar a garantia", "A luz vermelha não apaga", "Preciso de uma peça nova").'
)

class TriagemOut(BaseModel):
    decisao: Literal["AUTO_RESOLVER", "PEDIR_INFO", "ABRIR_CHAMADO"]
    urgencia: Literal["BAIXA", "MEDIA", "ALTA"]
    campos_faltantes: List[str] = Field(default_factory=list)

triagem_chain = llm.with_structured_output(TriagemOut)

def triagem(mensagem: str) -> Dict:
    saida: TriagemOut = triagem_chain.invoke([
        SystemMessage(content=TRIAGEM_PROMPT),
        HumanMessage(content=mensagem)
    ])
    return saida.model_dump()
    
# --- PROMPT DE RAG (PERSONALIDADE PRINCIPAL) ---
prompt_rag = ChatPromptTemplate.from_messages([
    ("system",
     "Você é um especialista de suporte técnico da CAF Máquinas. Sua principal função é ajudar os clientes com dúvidas sobre o uso, manutenção e garantia dos produtos, baseando-se estritamente nos manuais e guias fornecidos no contexto. "
     "Seja claro, objetivo e forneça respostas em formato de passo a passo sempre que possível. Se a informação não estiver no contexto, informe que não encontrou detalhes sobre aquele tópico específico."),
    ("human", "Pergunta: {input}\n\nContexto:\n{context}")
])

document_chain = create_stuff_documents_chain(llm, prompt_rag)

def formatar_citacoes(docs_rel: List, query: str) -> List[Dict]:

    return [] 

def perguntar_politica_RAG(pergunta: str) -> Dict:
    docs_relacionados = retriever.invoke(pergunta)
    if not docs_relacionados:
        return {"answer": "Não encontrei detalhes sobre esse assunto nos documentos.", "contexto_encontrado": False}
    answer = document_chain.invoke({"input": pergunta, "context": docs_relacionados})
    txt = (answer or "").strip()
    if txt.startswith("Não sei"):
        return {"answer": "Não encontrei detalhes sobre esse assunto nos documentos.", "contexto_encontrado": False}
    return {"answer": txt, "citacoes": [], "contexto_encontrado": True}

# --- LÓGICA DOS NÓS DO AGENTE ---
class AgentState(TypedDict, total=False):
    pergunta: str
    triagem: dict
    resposta: Optional[str]
    rag_sucesso: bool
    acao_final: str

def node_auto_resolver(state: AgentState) -> AgentState:
    if DEBUG: print("Executando nó de auto_resolver...")
    resposta_rag = perguntar_politica_RAG(state["pergunta"])
    update: AgentState = {
        "resposta": resposta_rag["answer"],
        "rag_sucesso": resposta_rag["contexto_encontrado"],
    }
    if resposta_rag["contexto_encontrado"]:
        update["acao_final"] = "AUTO_RESOLVER"
    if "triagem" not in state:
        update["triagem"] = triagem(state["pergunta"])
    return update

def node_pedir_info(state: AgentState) -> AgentState:
    if DEBUG: print("Executando nó de pedir_info...")
    faltantes = state["triagem"].get("campos_faltantes", [])
    detalhe = ",".join(faltantes) if faltantes else "mais detalhes sobre o problema"
    return {
        "resposta": f"Entendido. Para te ajudar melhor, preciso que forneça: {detalhe}.",
        "acao_final": "PEDIR_INFO"
    }

def node_abrir_chamado(state: AgentState) -> AgentState:
    if DEBUG: print("Executando nó de abrir_chamado...")
    triagem_data = state["triagem"]
    return {
        "resposta": f"Compreendi. Estou abrindo um chamado de suporte com urgência {triagem_data['urgencia']} para o seu problema. Um de nossos especialistas entrará em contato em breve.",
        "acao_final": "ABRIR_CHAMADO"
    }

KEYWORDS_ABRIR_TICKET = ["garantia", "defeito", "quebrado", "não funciona", "visita técnica", "peça de reposição", "conserto", "acionar"]

def decidir_pos_auto_resolver(state: AgentState) -> str:
    # ... (esta função continua a mesma) ...
    if DEBUG: print("Decidindo após o auto_resolver...")
    if state.get("rag_sucesso"):
        if DEBUG: print("Rag com sucesso, finalizando o fluxo.")
        return "ok"
    decisao_triagem = state.get("triagem", {}).get("decisao")
    if decisao_triagem == "ABRIR_CHAMADO":
        if DEBUG: print("RAG falhou, triagem indica ABRIR_CHAMADO.")
        return "chamado"
    state_da_pergunta = (state["pergunta"] or "").lower()
    if any(k in state_da_pergunta for k in KEYWORDS_ABRIR_TICKET):
        if DEBUG: print("Rag falhou, mas foram encontradas keywords de abertura de ticket. Abrindo...")
        return "chamado"
    if DEBUG: print("Rag falhou, sem keywords, vou pedir mais informações...")
    return "info"

# --- MONTAGEM DO GRAFO ---
workflow = StateGraph(AgentState)
workflow.add_node("auto_resolver", node_auto_resolver)
workflow.add_node("pedir_info", node_pedir_info)
workflow.add_node("abrir_chamado", node_abrir_chamado)
workflow.add_edge(START, "auto_resolver")
workflow.add_conditional_edges("auto_resolver", decidir_pos_auto_resolver, {
    "info": "pedir_info",
    "chamado": "abrir_chamado",
    "ok": END
})
workflow.add_edge("pedir_info", END)
workflow.add_edge("abrir_chamado", END)

grafo = workflow.compile()

# ==============================================================================
# EXECUÇÃO INTERATIVA DO AGENTE
# ==============================================================================
print("Assistente de Suporte Técnico da CAF Máquinas iniciado.")
print("Digite sua pergunta ou 'sair' para terminar.")

while True:
    pergunta = input("\nVocê: ")
    if pergunta.lower() in ['sair', 'fim', 'exit']:
        print("Até logo!")
        break
    resposta_final = grafo.invoke({"pergunta": pergunta})
    print(f"\nAgente: {resposta_final.get('resposta')}")