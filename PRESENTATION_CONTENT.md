# 10-Slide Presentation Content

## Slide 1 - Title
Enterprise Knowledge Manager
OpenAI Agents SDK Capstone Project

## Slide 2 - Problem
Employees need fast answers from policies, SOPs, meeting notes and project documents.
Traditional search requires knowing where information is stored.

## Slide 3 - Solution
A conversational multi-agent knowledge platform that routes each request to the right specialist and returns source-grounded structured answers.

## Slide 4 - Architecture
Knowledge Manager Router → six specialist agents → knowledge base/tools.
SQLiteSession provides conversation memory.

## Slide 5 - Agents
Knowledge Search
Document Reader
Policy Expert
Meeting Memory
Recommendation
Knowledge Curator

## Slide 6 - Tools
list_documents
read_document
search_knowledge
save_memory
get_memory
calculate_priority

## Slide 7 - Agents SDK Concepts
Agent
Runner
Function tools
Handoffs
Context
SQLiteSession
Pydantic structured output

## Slide 8 - Human Approval
Persistent memory writes are blocked by default.
A user-controlled approval switch enables the save operation.

## Slide 9 - Demo Results
Policy lookup
Meeting summary
Priority recommendation
Memory write approval
Follow-up memory retrieval

## Slide 10 - Future Scope
OpenAI File Search / vector store
Enterprise connectors
RBAC and SSO
Audit logging
Production evaluation
