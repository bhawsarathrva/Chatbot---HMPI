# 🚀 HMPI Platform - Complete Setup Guide

## 📋 Prerequisites

Before starting, ensure you have:

1. **Python 3.9+** installed
2. **MongoDB** (local or cloud - MongoDB Atlas)
3. **Pinecone Account** ([Sign up](https://www.pinecone.io/))
4. **OpenAI API Key** ([Get it here](https://platform.openai.com/api-keys))
5. **Node.js 18+** (for frontend)

---

## 🔧 Backend Setup

### Step 1: Navigate to Backend Directory

```bash
cd backend
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

```bash
# Copy the example env file
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac
```

Edit `.env` and add your API keys:

```env
# MongoDB
MONGODB_URI=mongodb://localhost:27017/
# OR for MongoDB Atlas:
# MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/

# Pinecone
PINECONE_API_KEY=your_actual_pinecone_key
PINECONE_ENVIRONMENT=gcp-starter

# OpenAI
OPENAI_API_KEY=your_actual_openai_key
```

### Step 5: Start MongoDB

```bash
# Windows (if installed as service)
net start MongoDB

# Linux
sudo systemctl start mongod

# Mac
brew services start mongodb-community
```

### Step 6: Initialize Knowledge Base

Create a script to populate initial knowledge:

```bash
python scripts/init_knowledge.py
```

### Step 7: Run the Backend

```bash
# Development mode
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

Backend will be available at: **http://localhost:8000**

API Documentation: **http://localhost:8000/docs**

---

## 🎨 Frontend Setup (Next.js)

### Step 1: Navigate to Frontend Directory

```bash
cd ../frontend
```

### Step 2: Install Dependencies

```bash
npm install
# or
yarn install
```

### Step 3: Configure Environment

Create `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_MAP_TILE_URL=https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png
```

### Step 4: Run Development Server

```bash
npm run dev
# or
yarn dev
```

Frontend will be available at: **http://localhost:3000**

---

## 📊 Testing the System

### 1. Test Backend Health

```bash
curl http://localhost:8000/health
```

### 2. Test Chatbot

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "What is HMPI?"}'
```

### 3. Upload Sample Dataset

Use the API docs at `http://localhost:8000/docs` to upload a CSV file.

### 4. Calculate HMPI

```bash
curl -X POST http://localhost:8000/api/v1/hmpi/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "concentrations": {
      "arsenic": 15.5,
      "cadmium": 2.3,
      "lead": 12.0
    }
  }'
```

---

## 🗄️ Database Setup

### MongoDB Collections

The system will automatically create these collections:

1. **raw_samples** - Original uploaded data
2. **processed_results** - Calculated HMPI results
3. **locations** - Location aggregates
4. **chat_history** - Chatbot conversations
5. **knowledge_base** - Additional knowledge documents

### Pinecone Index

The system will automatically create the Pinecone index on first run.

---

## 📦 Project Structure

```
hmpibot/
├── backend/
│   ├── main.py                 # FastAPI entry point
│   ├── config.py               # Configuration
│   ├── requirements.txt        # Python dependencies
│   │
│   ├── api/                    # API endpoints
│   │   ├── chatbot_api.py
│   │   ├── hmpi.py
│   │   ├── upload.py
│   │   ├── locations.py
│   │   └── dashboard.py
│   │
│   ├── core/                   # Business logic
│   │   └── hmpi_calculator.py
│   │
│   ├── ai/                     # AI/ML components
│   │   ├── langchain_agent.py
│   │   └── tools.py
│   │
│   ├── database/               # Database operations
│   │   ├── mongodb.py
│   │   └── pinecone_db.py
│   │
│   └── logs/                   # Application logs
│
└── frontend/                   # Next.js frontend
    ├── src/
    │   ├── components/
    │   ├── pages/
    │   └── services/
    └── package.json
```

---

## 🔑 API Endpoints

### Chatbot
- `POST /api/v1/chat/message` - Send message
- `GET /api/v1/chat/history/{session_id}` - Get history
- `DELETE /api/v1/chat/session/{session_id}` - Clear session

### HMPI Calculation
- `POST /api/v1/hmpi/calculate` - Calculate HMPI
- `GET /api/v1/hmpi/standards` - Get all standards
- `GET /api/v1/hmpi/standards/{metal}` - Get metal standard

### Data Upload
- `POST /api/v1/upload/dataset` - Upload CSV/Excel
- `GET /api/v1/upload/template` - Download template

### Locations
- `GET /api/v1/locations` - Get all locations
- `GET /api/v1/locations/{name}/details` - Location details
- `GET /api/v1/locations/{name}/history` - Historical data

### Dashboard
- `GET /api/v1/dashboard/stats` - Overall statistics
- `GET /api/v1/dashboard/map-data` - Map visualization data

---

## 🐛 Troubleshooting

### MongoDB Connection Error

```bash
# Check if MongoDB is running
# Windows
sc query MongoDB

# Linux
sudo systemctl status mongod
```

### Pinecone Connection Error

- Verify API key in `.env`
- Check Pinecone environment (gcp-starter, aws, etc.)
- Ensure you have created an account

### OpenAI API Error

- Verify API key is valid
- Check you have credits in your OpenAI account
- Ensure you're not hitting rate limits

### Port Already in Use

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8000
kill -9 <PID>
```

---

## 🚀 Deployment

### Backend Deployment (Docker)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Deployment (Vercel)

```bash
npm run build
vercel --prod
```

---

## 📝 Usage Examples

### 1. Researcher Uploads Dataset

1. Go to Upload page
2. Select CSV file with location data
3. System automatically calculates HMPI
4. View results on dashboard

### 2. Query Specific Location

1. Enter location name in search
2. View HMPI classification
3. See metals of concern
4. Get recommendations

### 3. Ask Chatbot

- "What is the HMPI for Delhi?"
- "How do I treat arsenic contamination?"
- "Show me locations with critical pollution"

---

## 🎯 Next Steps

1. ✅ Setup backend and frontend
2. ✅ Upload sample data
3. ✅ Test chatbot functionality
4. ✅ Explore dashboard
5. ✅ Generate reports

---

## 📞 Support

For issues or questions:
- Check API docs: http://localhost:8000/docs
- Review logs in `backend/logs/app.log`
- Check MongoDB collections for data

---

**Happy Analyzing! 🔬💧**
