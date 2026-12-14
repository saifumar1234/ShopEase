import os
import re
from typing import TypedDict

from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END

from guardrails import Guard, OnFailAction
from guardrails.hub import RegexMatch


# Load environment variables
load_dotenv()

# Initialize Groq AI
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.2
)

# Guardrails validation
response_guard = Guard().use(
    RegexMatch(
        regex=r"(?s).+",
        on_fail=OnFailAction.EXCEPTION
    )
)


# Load FAQ PDF
def load_faq():
    if not os.path.exists("FAQ.pdf"):
        raise FileNotFoundError("FAQ.pdf not found!")

    reader = PdfReader("FAQ.pdf")
    pages = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)

    return "\n".join(pages)


FAQ_TEXT = load_faq()


# Retrieve relevant FAQ information
def retrieve_faq(question):
    question_words = set(
        re.findall(r"\w+", question.lower())
    )

    stop_words = {
        "the", "is", "a", "an", "to", "of", "in",
        "how", "can", "i", "my", "do", "does",
        "what", "when", "where", "for", "and",
        "on", "me", "you", "your"
    }

    question_words -= stop_words

    sections = re.split(r"\n\s*\n", FAQ_TEXT)
    scored_sections = []

    for section in sections:
        section_words = set(
            re.findall(r"\w+", section.lower())
        )

        score = len(question_words & section_words)

        if score > 0:
            scored_sections.append((score, section))

    scored_sections.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return "\n\n".join(
        section for score, section in scored_sections[:5]
    )


# LangGraph state
class AgentState(TypedDict):
    question: str
    context: str
    answer: str


# Retrieval node
def retrieve_node(state: AgentState):
    context = retrieve_faq(state["question"])
    return {"context": context}


# AI response node
def generate_node(state: AgentState):

    if not state["context"].strip():
        return {
            "answer": (
                "Sorry, I could not find this information "
                "in the ShopEase FAQ. Please contact our "
                "customer support team."
            )
        }

    prompt = f"""
You are Alex, the ShopEase customer support assistant.

Answer using ONLY the FAQ information below.

Rules:
1. Never invent information or policies.
2. Give clear and friendly answers.
3. If information is unavailable, say so.
4. Keep answers concise.

FAQ INFORMATION:
{state["context"]}

CUSTOMER QUESTION:
{state["question"]}

ANSWER:
"""

    result = llm.invoke(prompt)
    answer = result.content

    if isinstance(answer, list):
        answer = " ".join(str(item) for item in answer)

    answer = str(answer).strip()

    # Validate AI response using Guardrails
    response_guard.validate(answer)

    return {"answer": answer}


# Build LangGraph workflow
workflow = StateGraph(AgentState)

workflow.add_node("retrieve", retrieve_node)
workflow.add_node("generate", generate_node)

workflow.add_edge(START, "retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)

agent = workflow.compile()


# Main function
def get_response(question):

    question = question.strip()

    if not question:
        return "Please enter a question."

    result = agent.invoke({
        "question": question,
        "context": "",
        "answer": ""
    })

    return result["answer"]