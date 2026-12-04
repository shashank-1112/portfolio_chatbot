# resume_bot.py

from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader, TextLoader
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

# Projects newer than the resume PDF. Add new projects to projects.md instead of editing the PDF.
# Its "Quick facts" section repeats the current job from the resume (plain wording retrieves
# better for "where does he work?"), so update it whenever resume.pdf changes jobs.
docs += TextLoader("projects.md", encoding="utf-8").load()

# =========================
# LLM
# =========================
model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# =========================
# Split + Embed
# =========================
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)
chunks = splitter.split_documents(docs)

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

vectorstore = FAISS.from_documents(chunks, embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})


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
You are an AI assistant that answers questions about Shashank based ONLY on his resume and project notes below.

Resume and Project Context:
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
    # .content can be a list of content blocks (text plus a thinking signature) with
    # newer langchain-google-genai; .text is always the plain answer string.
    return {"answer": response.text}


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
