# 5-7 Minute Demo Script

## 0:00-0:45 Introduction
“Today I am demonstrating an Enterprise Knowledge Manager built with the OpenAI Agents SDK. The problem is simple: employees have policies, SOPs, meeting notes and goals spread across documents. Instead of asking which document to open, they can ask one conversational assistant.”

## 0:45-1:30 Architecture
“The system has a central Knowledge Manager that routes requests to six specialist agents. The specialists are Knowledge Search, Document Reader, Policy Expert, Meeting Memory, Recommendation, and Knowledge Curator. The system also has six function tools, structured outputs, SQLite session memory and a human approval control.”

## 1:30-2:15 Demo 1: Policy
Ask:
“What is the leave policy?”

Explain:
“The router sends this to the Policy Expert. The agent searches the approved knowledge base and returns the answer with the source filename.”

## 2:15-3:00 Demo 2: Meeting memory
Ask:
“Summarise the Q3 leadership meeting decisions and follow-ups.”

Explain:
“This request is routed to Meeting Memory. It retrieves meeting notes and separates decisions from follow-ups.”

## 3:00-3:45 Demo 3: Recommendation
Ask:
“Which Q3 goal should we prioritise if reliability is urgent?”

Explain:
“The Recommendation Agent retrieves the goals and uses the priority tool to make the recommendation. This shows tool use rather than only text generation.”

## 3:45-4:45 Demo 4: Memory + human approval
First ask:
“Save a memory that my team owns the knowledge assistant pilot.”

Keep approval OFF. Explain:
“The write is blocked because persistent memory requires human approval.”

Turn approval ON and repeat the request. Explain:
“Now the tool is permitted to save the note.”

Then ask:
“What do you remember about my team?”

Explain:
“The Meeting Memory or Curator path can retrieve the saved memory.”

## 4:45-5:45 SDK concepts
“The project demonstrates the core Agents SDK concepts from the training material: Agent objects, Runner execution, function tools, handoffs, context, structured Pydantic output and SQLiteSession memory.”

## 5:45-6:30 Closing
“This design is intentionally modular. In a production system, the local search tool could be replaced with OpenAI File Search or enterprise connectors, while the specialist-agent architecture can remain largely unchanged.”
