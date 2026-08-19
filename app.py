import os
import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import streamlit as st
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from agents import (
    Agent,
    Runner,
    SQLiteSession,
    function_tool,
    RunContextWrapper,
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
)
from openai import AsyncOpenAI

# ---------------------------------------------------------
# Environment
# ---------------------------------------------------------

load_dotenv()

BASE_DIR = Path(__file__).parent
KB_DIR = BASE_DIR / "knowledge_base"
DATA_DIR = BASE_DIR / "data"
DB_PATH = str(DATA_DIR / "sessions.db")

DATA_DIR.mkdir(exist_ok=True)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL_NAME = os.getenv("OPENROUTER_MODEL", "openrouter/free")

if not OPENROUTER_API_KEY:
    raise RuntimeError(
        "OPENROUTER_API_KEY is missing. Add it to your .env file."
    )

# OpenRouter is not the OpenAI tracing provider.
set_tracing_disabled(disabled=True)

openrouter_client = AsyncOpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_BASE_URL,
    default_headers={
        "HTTP-Referer": "http://localhost:8501",
        "X-Title": "Enterprise Knowledge Manager",
    },
)

MODEL = OpenAIChatCompletionsModel(
    model=MODEL_NAME,
    openai_client=openrouter_client,
)


# ---------------------------------------------------------
# Run context
# ---------------------------------------------------------

@dataclass
class AppContext:
    approved_memory_write: bool = False


# Kept for project structure/documentation.
# We are NOT forcing specialist agents to return this schema,
# because some OpenRouter free models can fail strict JSON parsing.
class KnowledgeAnswer(BaseModel):
    answer: str = Field(description="Clear answer to the user's request")
    sources: list[str] = Field(
        default_factory=list,
        description="Knowledge-base filenames used",
    )
    confidence: Literal["high", "medium", "low"] = "medium"
    recommended_action: str = Field(
        description="One practical next step, or 'None'"
    )


# ---------------------------------------------------------
# Knowledge-base helpers
# ---------------------------------------------------------

def _docs():
    return sorted(KB_DIR.glob("*.md"))


@function_tool
def list_documents() -> str:
    """List all approved documents available in the internal knowledge base."""
    docs = _docs()
    return (
        "\n".join(f"- {p.name}" for p in docs)
        if docs
        else "No documents found."
    )


@function_tool
def read_document(filename: str) -> str:
    """Read one approved knowledge-base document by filename."""
    safe = Path(filename).name
    path = KB_DIR / safe

    if not path.exists() or path.suffix.lower() != ".md":
        return f"Document not found: {safe}"

    return path.read_text(encoding="utf-8")[:12000]


@function_tool
def search_knowledge(query: str) -> str:
    """Search approved knowledge-base documents using simple keyword matching."""
    terms = [t.lower() for t in query.split() if len(t) > 2]
    hits = []

    for path in _docs():
        text = path.read_text(encoding="utf-8")
        low = text.lower()

        score = sum(low.count(t) for t in terms)

        if score:
            lines = [
                ln.strip()
                for ln in text.splitlines()
                if any(t in ln.lower() for t in terms)
            ]
            hits.append((score, path.name, lines[:8]))

    hits.sort(reverse=True)

    if not hits:
        return "No matching knowledge-base content found."

    out = []

    for score, name, lines in hits[:5]:
        out.append(
            f"SOURCE: {name}\n" + "\n".join(lines)
        )

    return "\n\n".join(out)


# ---------------------------------------------------------
# Memory tools
# ---------------------------------------------------------

@function_tool
def save_memory(ctx: RunContextWrapper[AppContext], note: str) -> str:
    """Save a short user-approved note for later turns. Requires human approval."""

    if not ctx.context.approved_memory_write:
        return (
            "MEMORY WRITE BLOCKED: human approval is required "
            "before saving a note."
        )

    memory_path = DATA_DIR / "memory.txt"

    with memory_path.open("a", encoding="utf-8") as f:
        f.write(note.strip() + "\n")

    return "Memory saved successfully."


@function_tool
def get_memory() -> str:
    """Retrieve saved user-approved memory notes."""
    memory_path = DATA_DIR / "memory.txt"

    if not memory_path.exists():
        return "No saved memory."

    text = memory_path.read_text(encoding="utf-8").strip()

    return text[-6000:] if text else "No saved memory."


# ---------------------------------------------------------
# Recommendation tool
# ---------------------------------------------------------

@function_tool
def calculate_priority(impact: int, urgency: int) -> str:
    """Calculate a simple priority score from impact and urgency, each from 1 to 5."""

    impact = max(1, min(5, impact))
    urgency = max(1, min(5, urgency))

    score = impact * urgency

    if score >= 20:
        label = "Critical"
    elif score >= 12:
        label = "High"
    elif score >= 6:
        label = "Medium"
    else:
        label = "Low"

    return f"Priority score: {score}/25 ({label})"


# ---------------------------------------------------------
# Specialist agents
# ---------------------------------------------------------
# IMPORTANT:
# output_type=KnowledgeAnswer has intentionally been removed
# from the specialist agents.
#
# This avoids:
# "Invalid JSON when parsing model output"
# with OpenRouter free models.
# ---------------------------------------------------------

search_agent = Agent(
    name="Knowledge Search Agent",
    handoff_description=(
        "Handles questions requiring searching the approved "
        "internal knowledge base."
    ),
    instructions="""You are the Knowledge Search specialist.

Search the approved knowledge base instead of guessing.
Cite filenames in your answer.
If the knowledge base does not support a claim, say that clearly.

Give a concise, useful answer in normal text.""",
    model=MODEL,
    tools=[search_knowledge, list_documents],
)


reader_agent = Agent(
    name="Document Reader Agent",
    handoff_description=(
        "Reads and explains a specific internal document or section."
    ),
    instructions="""You are the Document Reader specialist.

Use read_document to inspect the requested document.
Do not invent policy.
Return a concise answer and identify the exact source filename.

Give the response in normal text.""",
    model=MODEL,
    tools=[read_document, list_documents],
)


policy_agent = Agent(
    name="Policy Expert Agent",
    handoff_description=(
        "Answers company policy, leave, security, travel, "
        "expense, and compliance process questions."
    ),
    instructions="""You are the Policy Expert.

Use search_knowledge and read_document.
Prefer exact policy wording and identify the source.
Never claim an exception is allowed unless a source supports it.

Answer in concise normal text and clearly mention the source document.""",
    model=MODEL,
    tools=[search_knowledge, read_document],
)


meeting_agent = Agent(
    name="Meeting Memory Agent",
    handoff_description=(
        "Retrieves meeting notes, decisions, follow-ups, "
        "and previously saved user-approved memory."
    ),
    instructions="""You are the Meeting Memory specialist.

Use search_knowledge and get_memory.
Distinguish official meeting notes from user memory.
Summarise decisions and follow-ups clearly.

Answer in normal text and mention the relevant source when available.""",
    model=MODEL,
    tools=[search_knowledge, get_memory],
)


recommendation_agent = Agent(
    name="Recommendation Agent",
    handoff_description=(
        "Turns internal knowledge into practical, source-grounded "
        "recommendations and prioritised next steps."
    ),
    instructions="""You are the Recommendation specialist.

Use internal knowledge before recommending actions.
Use calculate_priority when prioritising a task.
Recommendations must be grounded in retrieved material and should
identify assumptions.

Answer in concise normal text.""",
    model=MODEL,
    tools=[search_knowledge, calculate_priority],
)


curator_agent = Agent(
    name="Knowledge Curator Agent",
    handoff_description=(
        "Handles knowledge gaps, source maintenance requests, "
        "and approved memory updates."
    ),
    instructions="""You are the Knowledge Curator.

Check the knowledge base for evidence.
You may use save_memory only when human approval is available in context.
If asked to save a note and approval is absent, explain that the write
was blocked.

Answer in normal text.""",
    model=MODEL,
    tools=[
        search_knowledge,
        list_documents,
        save_memory,
        get_memory,
    ],
)


# ---------------------------------------------------------
# Central router
# ---------------------------------------------------------

router_agent = Agent(
    name="Knowledge Manager",
    instructions="""You are the central router for an enterprise
knowledge-management platform.

Route each request to exactly the most relevant specialist:

- Knowledge Search for broad internal knowledge lookup
- Document Reader for a specific document
- Policy Expert for policies/processes
- Meeting Memory for meetings, decisions, follow-ups, and memory
- Recommendation Agent for action planning/prioritisation
- Knowledge Curator for memory/source maintenance

Do not answer from general knowledge when the request is about
company facts.

Keep the final response source-grounded.
Return the specialist's answer as normal text.""",
    model=MODEL,
    handoffs=[
        search_agent,
        reader_agent,
        policy_agent,
        meeting_agent,
        recommendation_agent,
        curator_agent,
    ],
)


# ---------------------------------------------------------
# Agent runner
# ---------------------------------------------------------

async def run_agent(prompt: str, allow_memory: bool, session_id: str):
    session = SQLiteSession(session_id, DB_PATH)

    context = AppContext(
        approved_memory_write=allow_memory
    )

    result = await Runner.run(
        router_agent,
        prompt,
        session=session,
        context=context,
    )

    return result


# ---------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------

st.set_page_config(
    page_title="Enterprise Knowledge Manager",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 Enterprise Knowledge Manager")
st.caption("OpenAI Agents SDK multi-agent capstone demo")


with st.sidebar:
    st.header("Demo Controls")

    session_id = st.text_input(
        "Session ID",
        "demo_user_01",
    )

    allow_memory = st.checkbox(
        "Approve memory writes",
        value=False,
    )

    st.markdown("**Agents:** 7")
    st.markdown("**Function tools:** 6")
    st.markdown("**Memory:** SQLiteSession")
    st.markdown("**Handoffs:** Router → specialist")


examples = [
    "What is the leave policy?",
    "Summarise the Q3 leadership meeting decisions and follow-ups.",
    "What is the production release process?",
    "Which Q3 goal should we prioritise if reliability is urgent?",
    "Save a memory that my team owns the knowledge assistant pilot.",
]


prompt = st.chat_input("Ask the knowledge manager...")


if "messages" not in st.session_state:
    st.session_state.messages = []


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])


if not prompt:
    st.info("Try an example:")

    for ex in examples:
        st.write("• " + ex)

else:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    with st.chat_message("user"):
        st.write(prompt)

    output_text = ""

    with st.chat_message("assistant"):
        with st.spinner("Routing to the right specialist..."):

            try:
                result = asyncio.run(
                    run_agent(
                        prompt,
                        allow_memory,
                        session_id,
                    )
                )

                output = result.final_output

                # Free OpenRouter models may return plain text.
                # Display it directly instead of requiring strict JSON.
                if isinstance(output, str):
                    output_text = output
                elif isinstance(output, KnowledgeAnswer):
                    output_text = output.answer
                else:
                    output_text = str(output)

                st.write(output_text)

            except Exception as e:
                output_text = f"Run failed: {e}"
                st.error(output_text)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": output_text,
        }
    )
