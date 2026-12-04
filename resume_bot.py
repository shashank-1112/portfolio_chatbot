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

# Short list of every project (name, type, link, tech). It is always sent with the question,
# not searched, so "list all projects" style questions see the complete list.
# Keep it in sync with the Projects section of the portfolio site.
with open("overview.md", encoding="utf-8") as f:
    PROJECTS_OVERVIEW = f.read()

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

#========================

def ask_llm(state: ChatState):
    prompt = f"""
You are the assistant on Shashank Patgaonkar's portfolio website. Visitors (often recruiters)
ask about his experience, skills and projects. Answer ONLY from the context below.

Project list (always complete):
{PROJECTS_OVERVIEW}

Relevant resume and project details:
{state['context']}

Question:
{state['question']}

How to answer:
- Start with the answer itself. No greeting, and don't say "based on the resume" or "based on the notes".
- Write clean Markdown for a narrow chat window (about 40 characters wide):
  - Short answers: 1-3 sentences.
  - Longer answers: one short "###" heading, then bullet points with **bold** labels.
  - Use a table only when the visitor asks for one or compares several items. Keep it to at most
    3 columns, with short cells (tech: the 3-4 most important items, comma-separated).
- Write links as Markdown links with a short label, e.g. [GitHub](https://github.com/...) or
  [Live site](https://...). Never invent a link; for company and client projects write "Private".
- Use 1-3 relevant emojis at most.
- If the answer isn't in the context, say politely that you don't have that detail and suggest
  contacting Shashank through the links on the site.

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
