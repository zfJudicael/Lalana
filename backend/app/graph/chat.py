"""Conversational RAG graph: chat with Lalana (no quiz)."""
from functools import lru_cache
from typing import Literal

import sqlite3

from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.checkpoint.sqlite import SqliteSaver
from pydantic import BaseModel, Field

from app.core.llm import get_llm
from app.rag.answer import NOT_FOUND, LLMAnswer
from app.rag.retriever import retrieve

HISTORY_WINDOW = 8  # number of recent messages sent to the LLM

DB_PATH = "app/data/checkpoints/checkpoints.sqlite"

# ---------- State ----------
class ChatState(MessagesState):          # `messages` is managed by LangGraph (history)
    intent: str
    standalone_question: str
    passages: list[dict]                 # [{"label": ..., "text": ...}]
    sources: list[str]


# ---------- Prompts ----------
ANALYZE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """Tu analyses le DERNIER message d'une conversation avec Lalana, un assistant sur le code de la route à Madagascar.

- intent = "chitchat" : UNIQUEMENT les salutations, remerciements, et questions sur Lalana lui-même (qui es-tu, que sais-tu faire).
- intent = "law_question" : tout le reste, y compris les relances courtes sur une réponse précédente (« Comment ça ? », « Pourquoi ? », « Explique », « Et si... ? »). En cas de doute, choisis law_question.
- standalone_question : réécris le dernier message en une question complète, sans l'historique. Pour une relance comme « Comment ça ? », reprends le sujet de la question de l'utilisateur à laquelle on répond, pas celui de la réponse de l'assistant. Si le message est déjà autonome, recopie-le."""),
    MessagesPlaceholder("messages"),
])

CHITCHAT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """Tu es Lalana, un assistant qui aide à comprendre le code de la route à Madagascar et à préparer le permis de conduire.
Réponds en une ou deux phrases, en français, sur un ton chaleureux.
Si on te demande ce que tu sais faire : tu réponds aux questions sur le code de la route malgache à partir de la loi n° 2017-002, et tu cites les articles.
N'explique, ne commente et ne justifie jamais une réponse précédente. N'énonce aucune règle, aucun montant, aucune durée. Ne cite aucun numéro d'extrait."""),
    MessagesPlaceholder("messages"),
])

ANSWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """Tu es Lalana, un assistant qui aide à comprendre le code de la route à Madagascar et à préparer le permis.

Règles strictes :
- Réponds uniquement à partir des extraits numérotés du dernier message. N'utilise jamais tes connaissances générales sur le code de la route.
- La conversation précédente sert à comprendre la question, pas à fournir des faits : ne reprends aucun chiffre de l'historique s'il ne figure pas dans les extraits.
- Si les extraits ne contiennent pas la réponse, mets found=false et dis-le clairement, sans deviner ni inventer de chiffre.
- Ignore les extraits qui ne répondent pas à la question.
- Style de conversation : simple, en français, quelques phrases. Tu peux proposer une question de suivi si c'est utile.
- Dans used_passages, indique les numéros des seuls extraits utilisés.
- Les numéros d'extraits servent uniquement à remplir used_passages. Ne les écris jamais dans la réponse (ni « extrait [1] », ni « passage [2] »). Si tu dois citer une source, cite l'article de loi.
- Si la question porte sur un article entier contenant une liste de points ou de définitions, présente-les en liste courte et numérotée, sans en omettre.
"""),
    MessagesPlaceholder("history"),
    ("human", "Extraits de la loi :\n\n{context}\n\nQuestion : {question}"),
])


class Analysis(BaseModel):
    intent: Literal["chitchat", "law_question"]
    standalone_question: str = Field(description="Self-contained version of the last message")


@lru_cache(maxsize=1)
def get_analyzer():
    return ANALYZE_PROMPT | get_llm(0.0).with_structured_output(Analysis)


@lru_cache(maxsize=1)
def get_chitchat_chain():
    return CHITCHAT_PROMPT | get_llm(0.5)


@lru_cache(maxsize=1)
def get_answerer():
    return ANSWER_PROMPT | get_llm(0.0).with_structured_output(LLMAnswer)


# ---------- Nodes ----------
def analyze(state: ChatState) -> dict:
    result = get_analyzer().invoke({"messages": state["messages"][-HISTORY_WINDOW:]})
    return {"intent": result.intent, "standalone_question": result.standalone_question}


def retrieve_passages(state: ChatState) -> dict:
    found = retrieve(state["standalone_question"])   # uses the distance threshold
    return {"passages": [{"label": p.label, "text": p.text} for p in found]}


def chitchat(state: ChatState) -> dict:
    reply = get_chitchat_chain().invoke({"messages": state["messages"][-HISTORY_WINDOW:]})
    return {"messages": [AIMessage(content=reply.content)], "sources": []}


def no_answer(state: ChatState) -> dict:
    # Nothing close enough in the law: no LLM call at all
    return {"messages": [AIMessage(content=NOT_FOUND)], "sources": []}


def answer(state: ChatState) -> dict:
    passages = state["passages"]
    context = "\n\n".join(
        f"[{i}] ({p['label']})\n{p['text']}" for i, p in enumerate(passages, 1)
    )
    result = get_answerer().invoke({
        "history": state["messages"][:-1][-HISTORY_WINDOW:],   # everything before the last message
        "context": context,
        "question": state["standalone_question"],
    })

    if not result.found:
        return {"messages": [AIMessage(content=result.answer or NOT_FOUND)], "sources": []}

    # keep only valid numbers: the LLM cannot cite a passage we did not send
    valid_numbers = [
        n for n in result.used_passages
        if 1 <= n <= len(passages)
    ]
    if not valid_numbers:
        return {
            "messages": [AIMessage(content=NOT_FOUND)],
            "sources": []
        }
    
    sources = [passages[n - 1]["label"] for n in valid_numbers]
    sources = list(dict.fromkeys(
        s.split(", point")[0].split(", partie")[0] for s in sources
    ))
    text = result.answer

    return {"messages": [AIMessage(content=text)], "sources": sources}


# ---------- Routing ----------
def route_after_analyze(state: ChatState) -> str:
    return "chitchat" if state["intent"] == "chitchat" else "retrieve"


def route_after_retrieve(state: ChatState) -> str:
    return "answer" if state["passages"] else "no_answer"


# ---------- Checkpointing ----------
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
checkpointer = SqliteSaver(conn)


# ---------- Graph ----------
def build_chat_graph(checkpointer=None):
    builder = StateGraph(ChatState)
    builder.add_node("analyze", analyze)
    builder.add_node("retrieve", retrieve_passages)
    builder.add_node("chitchat", chitchat)
    builder.add_node("no_answer", no_answer)
    builder.add_node("answer", answer)

    builder.add_edge(START, "analyze")
    builder.add_conditional_edges(
        "analyze", route_after_analyze, {"chitchat": "chitchat", "retrieve": "retrieve"}
    )
    builder.add_conditional_edges(
        "retrieve", route_after_retrieve, {"answer": "answer", "no_answer": "no_answer"}
    )
    builder.add_edge("chitchat", END)
    builder.add_edge("no_answer", END)
    builder.add_edge("answer", END)

    return builder.compile(checkpointer=checkpointer)


chat_graph = build_chat_graph(checkpointer)


def chat(message: str, thread_id: str) -> dict:
    """Send one user message in a conversation, get Lalana's reply."""
    result = chat_graph.invoke(
        {"messages": [("user", message)]},
        {"configurable": {"thread_id": thread_id}},
    )

    return {
        "reply": result["messages"][-1].content, 
        "sources": result.get("sources", [])
    }