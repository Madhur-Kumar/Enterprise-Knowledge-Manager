# Project Documentation

## 1. Problem Analysis

### Business context
Employees spend time searching policies, SOPs, meeting notes and project documents. The proposed platform gives employees a single conversational interface backed by approved internal documents.

### Stakeholders
- Employees
- Managers
- Engineering teams
- Operations
- Security
- Knowledge administrators

### Problem statement
Build a multi-agent platform that understands company documentation, SOPs, policies, meeting notes and project documents and provides source-grounded answers, summaries and recommendations.

### Objectives
1. Search approved organisational knowledge.
2. Route requests to specialised agents.
3. Provide source-aware structured answers.
4. Maintain conversational memory.
5. Demonstrate human approval for persistent memory writes.

## 2. Multi-Agent Design

### Agents
- Knowledge Manager: central router.
- Knowledge Search Agent: broad document search.
- Document Reader Agent: specific document reading.
- Policy Expert Agent: policy/process questions.
- Meeting Memory Agent: meetings and memory.
- Recommendation Agent: recommendations and prioritisation.
- Knowledge Curator Agent: knowledge maintenance and memory.

### Handoff flow
The Knowledge Manager receives the request and chooses one specialist through an Agents SDK handoff. The specialist uses its tools and returns the structured answer.

## 3. Implementation

### Tools/APIs
Six local function tools are implemented with the Agents SDK:
- list_documents
- read_document
- search_knowledge
- save_memory
- get_memory
- calculate_priority

These tools simulate enterprise data/API integrations while keeping the project easy to run.

### Memory/context
SQLiteSession persists conversation history across turns. AppContext carries the human-approval flag for memory writes.

### Structured output
Pydantic model `KnowledgeAnswer` contains:
- answer
- sources
- confidence
- recommended_action

### Human approval
Persistent memory writes are blocked unless the user explicitly enables the approval switch in the UI.

## 4. Advanced Features
The implementation includes session persistence and a lightweight reflection-like source-grounding discipline. RAG can be upgraded later by replacing keyword search with OpenAI File Search or another vector database.

## 5. Testing Scenarios
1. Policy lookup.
2. Document-specific question.
3. Meeting summary.
4. Recommendation and priority scoring.
5. Memory write without approval.
6. Memory write with approval.
7. Follow-up question in the same session.

## 6. Limitations
The demo uses synthetic local documents and keyword retrieval rather than a production vector database. It is designed for a reliable capstone demonstration rather than enterprise deployment.

## 7. Future Scope
- OpenAI File Search/vector stores
- SSO and role-based access
- Slack/Google Drive/SharePoint connectors
- Audit logging
- Production database
- Evaluation dataset and automated scoring
