"""
HMPI Chatbot Diagnostic Script
This script checks all dependencies and configurations
"""

import sys
import os

print("="*60)
print("🔍 HMPI Chatbot System Diagnostic")
print("="*60)
print()

# Check Python version
print("1️⃣  Python Version Check")
print(f"   Python: {sys.version}")
if sys.version_info >= (3, 8):
    print("   ✅ Python version OK (3.8+)")
else:
    print("   ❌ Python version too old! Need 3.8+")
print()

# Check required packages
print("2️⃣  Required Packages Check")
required_packages = {
    'flask': 'Flask',
    'flask_cors': 'Flask-CORS',
    'pymongo': 'PyMongo',
    'google.generativeai': 'Google Generative AI',
    'chromadb': 'ChromaDB',
    'numpy': 'NumPy',
    'pandas': 'Pandas',
    'dotenv': 'python-dotenv'
}

missing_packages = []
for module, name in required_packages.items():
    try:
        __import__(module)
        print(f"   ✅ {name}")
    except ImportError:
        print(f"   ❌ {name} - NOT INSTALLED")
        missing_packages.append(name)

if missing_packages:
    print(f"\n   ⚠️  Missing packages: {', '.join(missing_packages)}")
    print(f"   Run: pip install {' '.join(missing_packages)}")
print()

# Check .env file
print("3️⃣  Environment Configuration Check")
if os.path.exists('.env'):
    print("   ✅ .env file exists")
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key and api_key != 'YOUR_API_KEY_HERE' and len(api_key) > 20:
        print(f"   ✅ GEMINI_API_KEY configured (length: {len(api_key)})")
    else:
        print("   ❌ GEMINI_API_KEY not properly configured")
    
    mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
    print(f"   ℹ️  MONGODB_URI: {mongo_uri}")
    
else:
    print("   ❌ .env file not found!")
    print("   Create .env file with:")
    print("   GEMINI_API_KEY=your_api_key_here")
    print("   MONGODB_URI=mongodb://localhost:27017/")
print()

# Check MongoDB connection
print("4️⃣  MongoDB Connection Check")
try:
    from pymongo import MongoClient
    from dotenv import load_dotenv
    load_dotenv()
    
    mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=3000)
    client.server_info()
    print("   ✅ MongoDB is running and accessible")
    
    # Check database
    db = client['hmpi_database']
    count = db['heavy_metals_data'].count_documents({})
    print(f"   ✅ Database 'hmpi_database' found")
    print(f"   ℹ️  Records in heavy_metals_data: {count}")
    
    if count == 0:
        print("   ⚠️  Database is empty! Run: python populate_data.py")
    
except Exception as e:
    print(f"   ❌ MongoDB connection failed: {e}")
    print("   Start MongoDB:")
    print("   - Windows: net start MongoDB")
    print("   - Linux: sudo systemctl start mongod")
    print("   - Mac: brew services start mongodb-community")
print()

# Check ChromaDB
print("5️⃣  ChromaDB Check")
if os.path.exists('chroma_db'):
    print("   ✅ chroma_db directory exists")
    try:
        import chromadb
        client = chromadb.PersistentClient(path="./chroma_db")
        collections = client.list_collections()
        print(f"   ℹ️  Collections found: {len(collections)}")
        if len(collections) == 0:
            print("   ⚠️  No collections! Run: python setup_knowledge.py")
        else:
            for coll in collections:
                print(f"      - {coll.name}")
    except Exception as e:
        print(f"   ❌ ChromaDB error: {e}")
else:
    print("   ❌ chroma_db directory not found!")
    print("   Run: python setup_knowledge.py")
print()

# Check templates
print("6️⃣  Template Files Check")
if os.path.exists('templates'):
    if os.path.exists('templates/index.html'):
        print("   ✅ templates/index.html exists")
    else:
        print("   ❌ templates/index.html not found!")
else:
    print("   ❌ templates/ directory not found!")
    print("   Create templates/ directory and add index.html")
print()

# Check static files
print("7️⃣  Static Files Check")
if os.path.exists('static'):
    print("   ✅ static/ directory exists")
    if os.path.exists('static/css'):
        if os.path.exists('static/css/style.css'):
            print("   ✅ static/css/style.css exists")
        else:
            print("   ⚠️  static/css/style.css not found (optional)")
    else:
        print("   ⚠️  static/css/ directory not found (optional)")
else:
    print("   ⚠️  static/ directory not found (optional)")
print()

# Test Flask
print("8️⃣  Flask Application Check")
try:
    from flask import Flask
    test_app = Flask(__name__)
    print("   ✅ Flask can be imported and initialized")
except Exception as e:
    print(f"   ❌ Flask error: {e}")
print()

# Port check
print("9️⃣  Port Availability Check")
import socket
port = int(os.getenv('PORT', 5000))
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
result = sock.connect_ex(('localhost', port))
sock.close()

if result == 0:
    print(f"   ⚠️  Port {port} is already in use!")
    print(f"   Change PORT in .env or stop the application using port {port}")
else:
    print(f"   ✅ Port {port} is available")
print()

# Summary
print("="*60)
print("📊 DIAGNOSTIC SUMMARY")
print("="*60)

issues = []
warnings = []

if sys.version_info < (3, 8):
    issues.append("Python version too old")

if missing_packages:
    issues.append(f"Missing packages: {', '.join(missing_packages)}")

if not os.path.exists('.env'):
    issues.append(".env file missing")

if not os.path.exists('templates/index.html'):
    issues.append("templates/index.html missing")

try:
    from pymongo import MongoClient
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=3000)
    client.server_info()
except:
    issues.append("MongoDB not running")

if os.path.exists('chroma_db'):
    try:
        import chromadb
        client = chromadb.PersistentClient(path="./chroma_db")
        if len(client.list_collections()) == 0:
            warnings.append("ChromaDB empty - run setup_knowledge.py")
    except:
        warnings.append("ChromaDB error")
else:
    warnings.append("ChromaDB not initialized")

if issues:
    print("❌ CRITICAL ISSUES (Must fix):")
    for issue in issues:
        print(f"   - {issue}")
    print()

if warnings:
    print("⚠️  WARNINGS (Should fix):")
    for warning in warnings:
        print(f"   - {warning}")
    print()

if not issues and not warnings:
    print("✅ All checks passed! System is ready.")
    print()
    print("🚀 Start the application with:")
    print("   python app.py")
else:
    print("🔧 Fix the issues above and run this diagnostic again.")

print("="*60)