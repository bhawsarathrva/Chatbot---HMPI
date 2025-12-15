# 🚀 HMPI Platform - Quick Reference

## 📦 What You Have

### ✅ Complete Backend (FastAPI)
- **Main Application**: `backend/main.py`
- **5 API Routers**: Chatbot, HMPI, Upload, Locations, Dashboard
- **AI/ML**: LangChain agent with Pinecone RAG
- **Database**: MongoDB + Pinecone vector DB
- **HMPI Engine**: Automated calculation with WHO/BIS standards

### 📁 Key Files Created

```
backend/
├── main.py                     # FastAPI app
├── config.py                   # Settings
├── init_system.py              # Initialization script
├── requirements.txt            # Dependencies
├── .env.example                # Environment template
│
├── api/                        # 5 API routers
│   ├── chatbot_api.py         # Chat endpoints
│   ├── hmpi.py                # HMPI calculation
│   ├── upload.py              # Dataset upload
│   ├── locations.py           # Location queries
│   └── dashboard.py           # Statistics
│
├── core/
│   └── hmpi_calculator.py     # HMPI engine
│
├── ai/
│   ├── langchain_agent.py     # LangChain chatbot
│   └── tools.py               # Custom tools
│
└── database/
    ├── mongodb.py             # MongoDB ops
    └── pinecone_db.py         # Pinecone ops
```

---

## ⚡ Quick Start

### 1. Setup Environment

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

### 2. Configure .env

```bash
copy .env.example .env
```

Edit `.env`:
```env
MONGODB_URI=mongodb://localhost:27017/
PINECONE_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
```

### 3. Initialize System

```bash
python init_system.py
```

### 4. Run Server

```bash
uvicorn main:app --reload
```

**Access**:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

---

## 🔌 API Endpoints

### Chatbot
```bash
POST /api/v1/chat/message
GET  /api/v1/chat/history/{session_id}
DELETE /api/v1/chat/session/{session_id}
```

### HMPI
```bash
POST /api/v1/hmpi/calculate
GET  /api/v1/hmpi/standards
GET  /api/v1/hmpi/standards/{metal}
```

### Upload
```bash
POST /api/v1/upload/dataset
GET  /api/v1/upload/template
```

### Locations
```bash
GET /api/v1/locations
GET /api/v1/locations/{name}/details
GET /api/v1/locations/{name}/history
```

### Dashboard
```bash
GET /api/v1/dashboard/stats
GET /api/v1/dashboard/map-data
```

---

## 💬 Example Usage

### 1. Chat with Bot
```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "What is HMPI?"}'
```

### 2. Calculate HMPI
```bash
curl -X POST http://localhost:8000/api/v1/hmpi/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "concentrations": {
      "arsenic": 15.5,
      "lead": 12.0,
      "cadmium": 2.3
    }
  }'
```

### 3. Upload Dataset
```bash
curl -X POST http://localhost:8000/api/v1/upload/dataset \
  -F "file=@data.csv"
```

### 4. Get Location Data
```bash
curl http://localhost:8000/api/v1/locations/Delhi/details
```

---

## 🎯 Key Features

### ✅ Automated HMPI Calculation
- Upload CSV/Excel → Auto-calculate HMPI
- WHO/BIS standards compliance
- Risk assessment & recommendations

### ✅ AI Chatbot (LangChain)
- RAG with Pinecone vector search
- Context-aware responses
- Access to real-time data
- Multi-turn conversations

### ✅ Location-Based Analysis
- Query by location name
- Historical trends
- Map visualization data
- Comparative analysis

### ✅ Dashboard & Analytics
- Overall statistics
- Classification distribution
- Risk level breakdown
- Map data for visualization

---

## 🛠️ Tech Stack

**Backend**: FastAPI, Python 3.9+
**AI/ML**: LangChain, OpenAI GPT-4, Pinecone
**Database**: MongoDB, Pinecone Vector DB
**Data**: Pandas, NumPy
**Validation**: Pydantic

---

## 📊 Database Schema

### MongoDB Collections

**raw_samples**
- Original uploaded data
- Geo-coordinates
- Metal concentrations

**processed_results**
- Calculated HMPI, HEI, CD
- Risk assessment
- Recommendations

**locations**
- Aggregated statistics
- Historical trends
- Average HMPI

**chat_history**
- Conversation logs
- Session management

### Pinecone Index
- Knowledge base embeddings
- Semantic search
- RAG context retrieval

---

## 🔑 Environment Variables

```env
# Required
MONGODB_URI=mongodb://localhost:27017/
PINECONE_API_KEY=pk-xxxxx
OPENAI_API_KEY=sk-xxxxx

# Optional
GEMINI_API_KEY=xxxxx
USE_GEMINI=False
DEBUG=True
```

---

## 📚 Documentation Files

- **README.md** - Main documentation
- **PROJECT_ARCHITECTURE.md** - System architecture
- **SETUP_GUIDE.md** - Detailed setup instructions
- **IMPLEMENTATION_SUMMARY.md** - What's been built
- **QUICK_REFERENCE.md** - This file

---

## 🎓 For SIH Presentation

### Problem Solved ✅
✅ Automated HMPI calculation
✅ Minimal manual intervention
✅ Geo-coordinate integration
✅ Water quality categorization
✅ AI-powered decision support
✅ Researcher-friendly platform

### Innovation Points 🌟
🤖 LangChain-based AI chatbot
🔍 RAG for context-aware responses
📊 Real-time HMPI calculation
🗺️ Location-based analysis
📈 Historical trend tracking
🎯 Automated recommendations

---

## 🚀 Next Steps

### To Complete the Solution:

1. **Frontend Development**
   - Next.js with TypeScript
   - Interactive dashboard
   - Map visualization (Leaflet)
   - Chatbot UI
   - Premium design

2. **Integration**
   - Connect frontend to backend APIs
   - Real-time updates
   - State management

3. **Deployment**
   - Docker containerization
   - Cloud deployment (AWS/Azure)
   - CI/CD pipeline

---

## 🐛 Troubleshooting

### MongoDB Not Running
```bash
# Windows
net start MongoDB

# Linux
sudo systemctl start mongod
```

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux
lsof -i :8000
kill -9 <PID>
```

### API Key Issues
- Check `.env` file exists
- Verify API keys are valid
- Ensure no extra spaces in keys

---

## 📞 Quick Commands

```bash
# Start backend
cd backend
uvicorn main:app --reload

# Initialize system
python init_system.py

# View logs
tail -f logs/app.log

# Test API
curl http://localhost:8000/health

# View API docs
# Open: http://localhost:8000/docs
```

---

## 🎯 Status

✅ **Backend**: 100% Complete
✅ **AI Chatbot**: Fully Functional
✅ **HMPI Calculator**: Working
✅ **Database**: Integrated
✅ **APIs**: All Endpoints Ready
⏳ **Frontend**: To Be Developed

---

**Ready for SIH Demo! 🏆**
