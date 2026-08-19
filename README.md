# Enterprise Knowledge Manager

A capstone multi-agent enterprise knowledge assistant built with the OpenAI Agents SDK.

## Why this project
The capstone requires a minimum of 5 specialised AI agents, 5 tools/APIs, agent handoffs, memory/context management, structured outputs, and a 5-10 minute demo. This project intentionally keeps the data local so the demo does not depend on Gmail, Slack, CRM, or paid third-party APIs.

## Architecture
User -> Knowledge Manager (Router)
-> Knowledge Search Agent
-> Document Reader Agent
-> Policy Expert Agent
-> Meeting Memory Agent
-> Recommendation Agent
-> Knowledge Curator Agent

Shared components:
- 6 Python function tools
- Pydantic structured output
- SQLiteSession conversation memory
- Human approval switch for memory writes
- Local approved knowledge base

## Tools
1. list_documents
2. read_document
3. search_knowledge
4. save_memory
5. get_memory
6. calculate_priority

## Run on Windows
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
Put your OpenAI API key in `.env`.

Then:
```powershell
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal.

## Demo prompts
- What is the leave policy?
- Summarise the Q3 leadership meeting decisions and follow-ups.
- What is the production release process?
- Which Q3 goal should we prioritise if reliability is urgent?
- Save a memory that my team owns the knowledge assistant pilot.

For the memory-write demo, enable **Approve memory writes** in the sidebar.

## Portfolio note
The system is intentionally framed as an enterprise knowledge manager, one of the capstone options. The source documents are synthetic demo data, so no confidential company information is needed.
