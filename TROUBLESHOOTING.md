# Troubleshooting Guide

This document covers all issues encountered during development and their solutions.

## 🚨 Issues Encountered & Solutions

### 1. Vector Database Serialization Error

**❌ Problem:**
```
Error loading vector database: Can't get attribute 'SimpleEmbeddings' on <module '__main__' (built-in)>
```

**🔍 Root Cause:**
- Vector database was pickled with the `SimpleEmbeddings` class object included
- When loading, Python couldn't deserialize the class properly

**✅ Solution:**
- Removed `embeddings_model` from vector store dictionary
- Only store `texts` and `embeddings` data, not the model object
- Recreated vector database with clean structure

**Code Change:**
```python
# BEFORE (problematic):
vector_store = {
    'texts': texts,
    'embeddings': text_embeddings,
    'embeddings_model': embeddings  # ❌ This caused the issue
}

# AFTER (fixed):
vector_store = {
    'texts': texts,
    'embeddings': text_embeddings  # ✅ Clean data only
}
```

---

### 2. Missing Dependencies

**❌ Problem:**
```
ModuleNotFoundError: No module named 'groq'
ModuleNotFoundError: No module named 'fastapi'
```

**🔍 Root Cause:**
- Dependencies not installed in the correct Python environment
- Virtual environment had different Python version than installed packages

**✅ Solution:**
- Created clean requirements file without conflicting LangChain versions
- Installed all required dependencies individually
- Used `requirements_simple.txt` with compatible versions

**Commands Used:**
```bash
# Install core dependencies
pip install fastapi uvicorn pydantic python-multipart jinja2

# Install AI/ML dependencies  
pip install sentence-transformers faiss-cpu groq pandas openpyxl

# Install environment management
pip install python-dotenv
```

---

### 3. Excel Save Format Error

**❌ Problem:**
```
Excel save failed: Excel file format cannot be determined, you must specify an engine manually.
```

**🔍 Root Cause:**
- pandas couldn't automatically determine Excel engine
- Missing `openpyxl` engine specification

**✅ Solution:**
- Added `engine='openpyxl'` parameter to `to_excel()` call

**Code Change:**
```python
# BEFORE:
updated.to_excel(FILE_PATH, index=False)

# AFTER:
updated.to_excel(FILE_PATH, index=False, engine='openpyxl')
```

---

### 4. Python Version Mismatch in Virtual Environment

**❌ Problem:**
```
Process SpawnProcess-1:
# Error in uvicorn subprocess
# Python 3.12 vs packages for Python 3.11
```

**🔍 Root Cause:**
- Virtual environment was created with Python 3.12
- Most packages were installed for Python 3.11
- Version incompatibility caused import failures

**✅ Solution:**
- Created new virtual environment with correct Python version
- Used system Python (3.11) instead of mismatched venv version
- Installed compatible package versions

**Commands Used:**
```bash
# Create new clean environment
python -m venv venv_new

# Activate and install
venv_new\Scripts\activate.bat
pip install -r requirements_simple.txt
```

---

### 5. Complex LangChain Dependency Conflicts

**❌ Problem:**
```
ERROR: Cannot install langchain==0.1.0 and langsmith==0.1.0 because these package versions have conflicting dependencies.
```

**🔍 Root Cause:**
- LangChain ecosystem has complex version dependencies
- `langchain 0.1.0` requires `langsmith<0.1.0`
- `langchain-community 0.0.10` requires `langsmith<0.1.0` and `langsmith>=0.0.63`
- Version conflicts between packages

**✅ Solution:**
- Bypassed LangChain entirely for core functionality
- Created minimal RAG implementation using only essential packages
- Used `sentence-transformers` directly instead of LangChain wrappers

**Files Created:**
- `rag_minimal.py` - Simple implementation without LangChain
- `requirements_simple.txt` - Clean dependency list

---

### 6. HuggingFace Hub Import Error

**❌ Problem:**
```
ImportError: cannot import name 'cached_download' from 'huggingface_hub'
```

**🔍 Root Cause:**
- `sentence-transformers 2.2.2` incompatible with newer `huggingface_hub`
- API changes in HuggingFace library

**✅ Solution:**
- Downgraded to compatible `huggingface_hub==0.17.1`
- Used minimal dependencies to avoid conflicts

**Alternative Solution:**
- Created `rag_minimal.py` that works without complex dependencies

---

## 🛠️ Prevention Strategies

### 1. Dependency Management
```bash
# Always use specific versions
pip install package==version

# Check compatibility before installing
pip install --dry-run package

# Use requirements files with pinned versions
pip install -r requirements_locked.txt
```

### 2. Virtual Environment Best Practices
```bash
# Create with specific Python version
python -m venv venv --python=python3.11

# Always activate before installing
venv\Scripts\activate

# Keep requirements.txt in source control
# Use .venv for local development
```

### 3. Serialization Safety
```python
# ✅ Safe: Store only data, not objects
vector_store = {
    'texts': texts,
    'embeddings': embeddings
}

# ❌ Unsafe: Store objects with classes
vector_store = {
    'texts': texts,
    'embeddings': embeddings,
    'model': embeddings_model  # Can cause loading issues
}
```

### 4. Error Handling Patterns
```python
# ✅ Good: Specific error handling
try:
    with open("file.pkl", "rb") as f:
        data = pickle.load(f)
except FileNotFoundError:
    return "Database not available"
except pickle.PickleError:
    return "Database corrupted"
except Exception as e:
    print(f"Unexpected error: {e}")
    return "Service unavailable"
```

### 5. Excel Operations
```python
# ✅ Always specify engine
df.to_excel("file.xlsx", engine='openpyxl')

# ✅ Handle file permissions
try:
    df.to_excel(FILE_PATH, engine='openpyxl')
except PermissionError:
    print("No write permissions")
except Exception as e:
    print(f"Excel error: {e}")
```

## 📋 Quick Fix Commands

### Complete Setup (if starting from scratch):
```bash
# 1. Create clean environment
python -m venv venv_clean
venv_clean\Scripts\activate

# 2. Install dependencies
pip install fastapi uvicorn pydantic python-multipart jinja2 sentence-transformers faiss-cpu groq pandas openpyxl python-dotenv

# 3. Create vector database
python rag/embed_documents.py

# 4. Start server
uvicorn app:app --host 0.0.0.0 --port 8000
```

### Fix Common Issues:
```bash
# Fix vector database
python rag/embed_documents.py

# Fix Excel permissions
# Check if data/ folder exists and is writable

# Fix missing packages
pip install -r requirements.txt

# Restart server
taskkill /f /im uvicorn.exe
uvicorn app:app --host 0.0.0.0 --port 8000
```

## 🎯 Lessons Learned

1. **Simplicity Over Complexity**: Minimal implementations often more reliable than complex frameworks
2. **Version Compatibility**: Always check package compatibility before installing
3. **Environment Isolation**: Use clean virtual environments for each project
4. **Incremental Development**: Test each component individually before integrating
5. **Error Prevention**: Add specific error handling for all failure modes
6. **Documentation**: Document all fixes for future reference

## 📞 Support

If you encounter issues not covered here:

1. **Check logs**: Look for specific error messages
2. **Verify dependencies**: Ensure all required packages are installed
3. **Test components**: Test each part of the system individually
4. **Check environment**: Verify Python version and virtual environment
5. **Review changes**: Identify what changed since last working state

---

**Last Updated**: March 15, 2026  
**Status**: All issues resolved, application fully functional
