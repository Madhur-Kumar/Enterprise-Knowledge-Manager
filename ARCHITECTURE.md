# Architecture Diagram

```text
                         ┌───────────────────────┐
                         │        User           │
                         │   Streamlit Chat UI   │
                         └───────────┬───────────┘
                                     │
                                     ▼
                         ┌───────────────────────┐
                         │  Knowledge Manager    │
                         │    Central Router     │
                         └───────────┬───────────┘
                                     │ Handoffs
        ┌────────────────────────────┼────────────────────────────┐
        ▼             ▼              ▼             ▼              ▼
 ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐
 │ Knowledge  │ │ Document   │ │  Policy    │ │  Meeting   │ │Recommendation│
 │   Search   │ │   Reader   │ │  Expert    │ │  Memory    │ │   Agent     │
 └─────┬──────┘ └─────┬──────┘ └─────┬──────┘ └─────┬──────┘ └─────┬──────┘
       │              │              │              │              │
       └──────────────┴──────────────┴───────┬──────┴──────────────┘
                                             ▼
                                  ┌─────────────────────┐
                                  │ Knowledge Base      │
                                  │ Markdown Documents  │
                                  └─────────────────────┘

                          ┌──────────────────────────────┐
                          │ Knowledge Curator Agent      │
                          │ source maintenance + memory │
                          └──────────────┬───────────────┘
                                         │
                            ┌────────────▼─────────────┐
                            │ SQLiteSession + memory  │
                            │ Human approval required │
                            └──────────────────────────┘
```
