# Enterprise

## 📁 Project Structure & File Documentation

```
enterprise-ai-support-bot/
├── .env                    # Environment variables (DO NOT commit)
├── .gitignore              # Git ignore file
├── README.md               # This comprehensive documentation
├── requirements.txt        # Python dependencies
├── app.py                 # Main FastAPI application
├── templates/
│   └── chat.html          # Modern frontend interface
├── chatbot/               # Intent classification & ticket handling
│   ├── intent_classifier.py    # Message intent detection
│   ├── issue_handler.py        # Legacy issue handler (DEPRECATED)
│   ├── stepwise_conversation.py # Stepwise conversation (SESSION ISSUES)
│   ├── question_handler.py     # Policy question wrapper
│   ├── conversation_handler.py # Legacy conversation handler (UNUSED)
│   └── form_handler.py         # NEW: Form-based ticket creation 
├── rag/                   # RAG implementation
│   ├── embed_documents.py      # Vector database creation
│   ├── rag_pipeline.py         # Original RAG implementation (UNUSED)
│   ├── rag_fixed.py            # Fixed RAG implementation 
│   ├── rag_minimal.py          # Minimal fallback implementation (UNUSED)
│   └── vector_db/               # Generated vector database
│       └── vector_store.pkl    # Serialized vector database
├── services/              # External integrations
│   ├── webhook_service.py       # Webhook integration
│   └── excel_logger.py          # Excel ticket logging
├── data/                  # Data storage
│   ├── policies/              # Company policy documents
│   │   └── company_policies.txt
│   └── tickets.xlsx          # Ticket logs (generated)
├── utils/                 # Utility functions (EMPTY)
│   ├── constants.py        # Empty file - not used
│   └── helpers.py          # Empty file - not used
└── test_session.py        # NEW: Session management test script 
```

### 📋 File Status & Purpose

#### Active & Working Files

##### Core Application
- **`app.py`**: Main FastAPI application with routing and session management
  - **Status**: Working (with session issues)
  - **Purpose**: API endpoints, request handling, business logic orchestration

##### Frontend
- **`templates/chat.html`**: Modern responsive chat interface
  - **Status**: Working
  - **Purpose**: User interface with Tailwind CSS and JavaScript

##### Chatbot Components (Active)
- **`chatbot/intent_classifier.py`**: Message intent detection with conversation awareness
  - **Status**: Working
  - **Purpose**: Classify user messages (policy_question, issue_reporting, general_query)

- **`chatbot/form_handler.py`**: NEW - Form-based ticket creation
  - **Status**: Working perfectly
  - **Purpose**: Single-request ticket creation without session dependency
  - **Why Created**: Bypass session management issues
  - **Features**: Issue type detection, priority assignment, webhook integration

- **`chatbot/question_handler.py`**: Policy question wrapper
  - **Status**: Working
  - **Purpose**: Wrapper for RAG pipeline policy questions

##### RAG System (Active)
- **`rag/embed_documents.py`**: Vector database creation
  - **Status**: Working
  - **Purpose**: Create embeddings from policy documents

- **`rag/rag_fixed.py`**: Fixed RAG implementation
  - **Status**: Working
  - **Purpose**: Reliable RAG without LangChain dependencies
  - **Why Created**: Replace problematic rag_pipeline.py

- **`rag/vector_db/vector_store.pkl`**: Serialized vector database
  - **Status**: Working
  - **Purpose**: Pre-computed embeddings for fast retrieval

##### Services (Active)
- **`services/webhook_service.py`**: Webhook integration
  - **Status**: Working
  - **Purpose**: Send ticket data to external n8n webhook

- **`services/excel_logger.py`**: Excel ticket logging
  - **Status**: Working
  - **Purpose**: Save tickets to Excel file with enhanced data fields

##### Data Files
- **`data/policies/company_policies.txt`**: Company policy documents
  - **Status**: Working
  - **Purpose**: Source text for RAG system

- **`data/tickets.xlsx`**: Generated ticket logs
  - **Status**: Working (auto-generated)
  - **Purpose**: Persistent storage of created tickets

##### Test Files
- **`test_session.py`**: NEW - Session management test script
  - **Status**: Working
  - **Purpose**: Validate session management logic
  - **Why Created**: Debug and verify conversation flow

---

#### Unused/Deprecated Files

##### Chatbot Components (Unused)
- **`chatbot/issue_handler.py`**: Legacy issue handler
  - **Status**: DEPRECATED
  - **Why Unused**: Replaced by stepwise_conversation.py and form_handler.py
  - **Can Delete**: Yes - no longer referenced

- **`chatbot/stepwise_conversation.py`**: Stepwise conversation handler
  - **Status**: SESSION ISSUES
  - **Why Problematic**: Session state not persisting between requests
  - **Can Delete**: No - still referenced in app.py (but broken)

- **`chatbot/conversation_handler.py`**: Legacy conversation handler
  - **Status**: UNUSED
  - **Why Unused**: Completely replaced by newer implementations
  - **Can Delete**: Yes - no longer referenced

##### RAG Components (Unused)
- **`rag/rag_pipeline.py`**: Original RAG implementation
  - **Status**: DEPRECATED
  - **Why Unused**: Had dependency conflicts with LangChain
  - **Can Delete**: Yes - replaced by rag_fixed.py

- **`rag/rag_minimal.py`**: Minimal fallback implementation
  - **Status**: UNUSED
  - **Why Unused**: Created as backup but rag_fixed.py works better
  - **Can Delete**: Yes - no longer referenced

##### Utility Files (Empty/Unused)
- **`utils/constants.py`**: Empty file
  - **Status**: EMPTY
  - **Why Unused**: Created but never populated with constants
  - **Can Delete**: Yes - completely empty

- **`utils/helpers.py`**: Empty file
  - **Status**: EMPTY
  - **Why Unused**: Created but never populated with helper functions
  - **Can Delete**: Yes - completely empty

##### RAG Components (Empty)
- **`rag/vector_store.py`**: Empty file
  - **Status**: EMPTY
  - **Why Unused**: Originally intended for vector store logic but never implemented
  - **Can Delete**: Yes - completely empty

---

#### Files with Issues

##### Configuration
- **`config.py`**: Empty configuration file
  - **Status**: EMPTY
  - **Why Unused**: Intended for global settings but never populated
  - **Recommendation**: Could be used for API keys and settings

---

### Files Safe to Delete

The following files can be safely deleted without affecting functionality:

```bash
# Deprecated chatbot components
chatbot/issue_handler.py
chatbot/conversation_handler.py

# Unused RAG implementations  
rag/rag_pipeline.py
rag/rag_minimal.py
rag/vector_store.py

# Empty utility files
utils/constants.py
utils/helpers.py

# Empty config file
config.py
```

**Total deletable files**: 7 files
**Estimated space saved**: ~50KB
**Risk**: None - all are unused or deprecated

---

### File Usage Summary

| Category | Working | Issues | Unused | Empty |
|----------|---------|---------|---------|--------|
| Core Files | 2 | 1 | 0 | 0 |
| Chatbot | 2 | 1 | 2 | 0 |
| RAG | 2 | 0 | 2 | 1 |
| Services | 2 | 0 | 0 | 0 |
| Utils | 0 | 0 | 0 | 2 |
| Config | 0 | 0 | 0 | 1 |
| **Total** | **8** | **2** | **4** | **4** |

---

### Recommendations

#### Immediate Actions
1. **Delete unused files** to clean up codebase
2. **Fix session issues** in stepwise_conversation.py or remove it
3. **Populate config.py** with environment variables

#### Future Improvements
1. **Add unit tests** for form_handler.py
2. **Create API documentation** with OpenAPI
3. **Add monitoring** and logging
4. **Implement Redis** for session storage

---

## Support