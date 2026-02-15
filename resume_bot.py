# resume_bot.py

from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv

# Load env
load_dotenv()

# =========================
# Load Resume
# =========================
loader = PyPDFLoader("resume.pdf")
docs = loader.load()

# =========================
# LLM
# =========================
model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# =========================
# Split + Embed
# =========================
splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150
)
chunks = splitter.split_documents(docs)

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

vectorstore = FAISS.from_documents(chunks, embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})


# =========================
# Graph State
# =========================
class ChatState(TypedDict):
    question: str
    context: str
    answer: str


# =========================
# Nodes
# =========================
def retrieve_node(state: ChatState):
    docs = retriever.invoke(state["question"])
    context = "\n\n".join([d.page_content for d in docs])
    return {"context": context}


def ask_llm(state: ChatState):
    prompt = f"""
You are an AI assistant that answers questions about Shashank based ONLY on the resume below.

Resume Context:
{state['context']}

Question:
{state['question']}

Instructions:
- Respond in clean markdown
- Use headings and bullet points
- Be professional but friendly
- Use emojis (2-5 max)
- If answer not in resume, say Sorry with polite tone"

Answer:
"""
    response = model.invoke(prompt)
    return {"answer": response.content}


# =========================
# Graph
# =========================
graph = StateGraph(ChatState)

graph.add_node("retrieve", retrieve_node)
graph.add_node("ask_llm", ask_llm)

graph.add_edge(START, "retrieve")
graph.add_edge("retrieve", "ask_llm")
graph.add_edge("ask_llm", END)

workflow = graph.compile()


# =========================
# Helper function (IMPORTANT)
# =========================
def ask_resume_bot(question: str) -> str:
    result = workflow.invoke({"question": question})
    return result["answer"]
