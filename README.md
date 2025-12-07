# Level 1: Research Agent with Memory

A smart research agent that answers questions using web search and learns from past interactions through semantic memory.

## 🎯 Overview

This agent implements the SPOAR (Sense-Plan-Act-Observe-Reflect) loop to:
- Answer user questions by searching the web
- Remember all past Q&A pairs in a vector database
- Use semantic search to find and leverage similar past answers
- Improve responses over time through learning

## 🏗️ Architecture

### SPOAR Loop Implementation

```
SENSE    → Understand question + check memory for similar past questions
PLAN     → Decide whether to use memory, search web, or both
ACT      → Execute the plan (search, retrieve memory)
REFLECT  → Synthesize information and generate final answer
```

### Components

- **`agent.py`**: Main agent with SPOAR loop
- **`tools.py`**: Web search tool using Tavily API
- **`memory.py`**: Vector-based memory system using Supabase + sentence-transformers
- **`test_cases.py`**: Test suite with 4 test scenarios

## ✨ Features

- ✅ **Web Search**: Real-time information retrieval using Tavily
- ✅ **Semantic Memory**: Stores Q&A pairs with vector embeddings
- ✅ **Smart Retrieval**: Finds similar past questions (similarity > 0.7)
- ✅ **Learning**: Improves answers based on memory
- ✅ **Logging**: Complete execution logs for each phase
- ✅ **Free Embeddings**: Uses local sentence-transformers (no API cost)

## 🚀 Setup Instructions

### Prerequisites

- Python 3.9+
- Virtual environment support
- API keys (see below)

### 1. Clone and Setup

```bash
# Navigate to project directory
cd agent_level1

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Get API Keys

You need 3 API keys (all have free tiers):

#### Groq (LLM for reasoning) - FREE
1. Go to: https://console.groq.com/keys
2. Sign up and create API key
3. Copy key (starts with `gsk_...`)

#### Tavily (Web search) - FREE
1. Go to: https://tavily.com
2. Sign up and get API key
3. Copy key (starts with `tvly_...`)

#### Supabase (Memory storage) - FREE
1. Go to: https://supabase.com
2. Create new project
3. Go to: Project Settings → API
4. Copy: Project URL and anon/public key

### 3. Configure Environment

Create `.env` file in project root:

```env
# LLM for agent reasoning
GROQ_API_KEY=gsk_your_key_here

# Web search
TAVILY_API_KEY=tvly_your_key_here

# Memory storage
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key
```

### 4. Setup Supabase Database

Run this SQL in Supabase SQL Editor:

```sql
-- Enable pgvector extension
create extension if not exists vector;

-- Create memories table
create table memories (
  id bigserial primary key,
  question text not null,
  answer text not null,
  embedding vector(384),  -- sentence-transformers uses 384 dimensions
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Create index for faster similarity search
create index memories_embedding_idx 
on memories 
using ivfflat (embedding vector_cosine_ops)
with (lists = 100);
```

## 📖 Usage

### Run Individual Tests

Test the components individually:

```bash
# Test API connections
python test_setup.py

# Test search tool
python tools.py

# Test memory system
python memory.py
```

### Run Full Test Suite

```bash
python test_cases.py
```

This runs 4 test scenarios:
1. Basic question (web search)
2. Memory recall (similar question)
3. New topic (different question)
4. Follow-up question (related topic)

### Use the Agent Directly

```python
from agent import ResearchAgent

# Initialize agent
agent = ResearchAgent()

# Ask a question
answer = agent.run("What is machine learning?")
print(answer)

# Ask a similar question (will use memory!)
answer = agent.run("Tell me about machine learning")
print(answer)

# Save logs
agent.save_logs("my_test.json")
```

## 📊 Test Results

### Success Criteria Met ✅

- ✅ Execute SPOAR loop completely (all 5 phases)
- ✅ Successfully call search tool
- ✅ Generate accurate answers (4/4 test cases passed)
- ✅ Handle errors gracefully
- ✅ Store Q&A pairs in Supabase
- ✅ Generate embeddings for semantic search
- ✅ Search for similar past questions (threshold > 70%)
- ✅ Use memory to improve answers
- ✅ Log all operations

### Test Results Summary

```
✅ Tests Passed: 4/4
📈 Success Rate: 100.0%

1. Test 1 - Basic Question: ✅ PASSED
2. Test 2 - Memory Recall: ✅ PASSED
3. Test 3 - New Topic: ✅ PASSED
4. Test 4 - Follow-up: ✅ PASSED
```

See `logs/test_report.json` for detailed results.

## 📂 Project Structure

```
agent_level1/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── .env                         # API keys (not in git)
├── agent.py                     # Main SPOAR agent
├── tools.py                     # Web search tool
├── memory.py                    # Memory system
├── test_cases.py               # Test suite
├── test_setup.py               # Setup verification
└── logs/                       # Execution logs
    ├── test_test_1_-_basic_question.json
    ├── test_test_2_-_memory_recall.json
    ├── test_test_3_-_new_topic.json
    ├── test_test_4_-_follow-up.json
    └── test_report.json
```

## 🔧 How It Works

### Memory System

1. **Embedding Generation**: Uses `sentence-transformers` (all-MiniLM-L6-v2) to convert questions into 384-dimensional vectors
2. **Storage**: Stores embeddings in Supabase with pgvector extension
3. **Similarity Search**: Uses cosine similarity to find similar past questions
4. **Threshold**: Only retrieves memories with similarity > 0.7

### Example Memory Flow

```python
User asks: "What is Python?"
→ Agent searches web, stores answer + embedding

User asks: "Tell me about Python programming"
→ Agent finds similar memory (similarity: 0.84)
→ Uses memory + fresh search for comprehensive answer
```

## 🎓 Learning Outcomes

By completing this project, I learned:

- ✅ Agent reasoning with SPOAR loop
- ✅ Tool integration (external APIs)
- ✅ Vector embeddings and semantic search
- ✅ Memory systems for agents
- ✅ LLM-powered decision making
- ✅ Error handling and logging
- ✅ Production-ready code structure

## 🐛 Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'dotenv'`
```bash
pip install python-dotenv
```

**Issue**: Supabase connection error
- Verify `.env` has correct SUPABASE_URL and SUPABASE_KEY
- Check Supabase project is active
- Ensure `memories` table exists

**Issue**: Embedding model download slow
- First run downloads ~90MB model (one-time only)
- Subsequent runs are fast

**Issue**: No similar memories found
- Lower threshold: `search_similar_memories(query, threshold=0.5)`
- Check if memories exist in Supabase table
- Verify embeddings are being stored

## 🚀 Future Improvements

Potential enhancements:

- [ ] Add timestamps to memories (episodic memory)
- [ ] Implement memory expiration/cleanup
- [ ] Add memory categories (policy, coding, HR)
- [ ] Show "Related questions" to user
- [ ] Combine multiple memories into single answer
- [ ] Add user feedback loop (good/bad ratings)
- [ ] Multi-language support
- [ ] Conversation context tracking

## 📝 Notes

- **Embeddings**: Using free local model (sentence-transformers) - no API costs
- **Database**: Supabase free tier supports up to 500MB storage
- **Search**: Tavily free tier: 1000 searches/month
- **LLM**: Groq free tier: generous rate limits

## 🤝 Acknowledgments

Built as part of the 100xEngineers AI Agent Practice Sets - Level 1.

## 📄 License

This project is for educational purposes as part of the 100xEngineers course.

---

**Status**: ✅ Level 1 Complete - All tests passing (4/4)  
**Date**: December 2025 
