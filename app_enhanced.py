from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import google.generativeai as genai
import chromadb
from chromadb.utils import embedding_functions
import numpy as np
from datetime import datetime
import os
from dotenv import load_dotenv
import logging

load_dotenv()

logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.getenv('LOG_FILE', 'app.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 16)) * 1024 * 1024

cors_origins = os.getenv('CORS_ORIGINS', 'http://localhost:5000').split(',')
CORS(app, origins=cors_origins)

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
DB_NAME = os.getenv('DB_NAME', 'hmpi')
CHROMA_DB_PATH = os.getenv('CHROMA_DB_PATH', './chroma_db')
CHROMA_COLLECTION_NAME = os.getenv('CHROMA_COLLECTION_NAME', 'HMPI_SIH')

if not GEMINI_API_KEY:
    logger.error("GEMINI_API_KEY not found in environment variables!")
    raise ValueError("Please set GEMINI_API_KEY in .env file")

try:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-pro')
    logger.info("Gemini API initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Gemini API: {e}")
    raise

try:
    chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    gemini_ef = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
        api_key=GEMINI_API_KEY
    )
    
    try:
        collection = chroma_client.get_collection(
            name=CHROMA_COLLECTION_NAME,
            embedding_function=gemini_ef
        )
        logger.info(f"ChromaDB collection '{CHROMA_COLLECTION_NAME}' loaded")
    except:
        collection = chroma_client.create_collection(
            name=CHROMA_COLLECTION_NAME,
            embedding_function=gemini_ef
        )
        logger.info(f"ChromaDB collection '{CHROMA_COLLECTION_NAME}' created")
except Exception as e:
    logger.error(f"Failed to initialize ChromaDB: {e}")
    raise

try:
    mongo_client = MongoClient(MONGODB_URI)
    db = mongo_client[DB_NAME]
    heavy_metals_collection = db['HMPI_SIH']
    reports_collection = db['analysis_reports']
    
    # Test connection
    mongo_client.server_info()
    logger.info(f"MongoDB connected to database '{DB_NAME}'")
except Exception as e:
    logger.error(f"Failed to connect to MongoDB: {e}")
    raise

def calculate_hmpi(metal_concentrations, weights=None):
    """
    Calculate Heavy Metal Pollution Index
    metal_concentrations: dict with metal names and their concentrations
    weights: dict with metal names and their weights (default equal weights)
    """
    try:
        if weights is None:
            weights = {metal: 1 for metal in metal_concentrations.keys()}
        
        # Standard permissible limits (WHO guidelines in µg/L)
        standards = {
            'arsenic': 10, 'cadmium': 3, 'chromium': 50, 'copper': 2000,
            'lead': 10, 'mercury': 6, 'nickel': 70, 'zinc': 3000,
            'iron': 300, 'manganese': 400
        }
        
        hmpi = 0
        total_weight = sum(weights.values())
        
        for metal, conc in metal_concentrations.items():
            metal_lower = metal.lower()
            if metal_lower in standards:
                Wi = weights.get(metal, 1)
                Si = standards[metal_lower]
                Qi = (conc / Si) * 100
                Hi = Wi * Qi
                hmpi += Hi
        
        hmpi = hmpi / total_weight if total_weight > 0 else 0
        
        # Classification
        if hmpi < 100:
            classification = "Low pollution"
        elif hmpi < 200:
            classification = "Medium pollution"
        elif hmpi < 300:
            classification = "High pollution"
        else:
            classification = "Very high pollution"
        
        return {
            'hmpi_value': round(hmpi, 2),
            'classification': classification,
            'individual_indices': {
                metal: round((conc / standards[metal.lower()]) * 100, 2)
                for metal, conc in metal_concentrations.items()
                if metal.lower() in standards
            }
        }
    except Exception as e:
        logger.error(f"Error calculating HMPI: {e}")
        raise

def calculate_hei(metal_concentrations):
    """Calculate Heavy Metal Evaluation Index"""
    try:
        standards = {
            'arsenic': 10, 'cadmium': 3, 'chromium': 50, 'copper': 2000,
            'lead': 10, 'mercury': 6, 'nickel': 70, 'zinc': 3000
        }
        
        hei = sum(
            metal_concentrations[metal] / standards[metal.lower()]
            for metal in metal_concentrations
            if metal.lower() in standards
        )
        
        return round(hei, 2)
    except Exception as e:
        logger.error(f"Error calculating HEI: {e}")
        raise

def calculate_cd(metal_concentrations):
    """Calculate Contamination Degree"""
    try:
        standards = {
            'arsenic': 10, 'cadmium': 3, 'chromium': 50, 'copper': 2000,
            'lead': 10, 'mercury': 6, 'nickel': 70, 'zinc': 3000
        }
        
        cf_sum = sum(
            (metal_concentrations[metal] / standards[metal.lower()]) - 1
            for metal in metal_concentrations
            if metal.lower() in standards
        )
        
        return round(cf_sum, 2)
    except Exception as e:
        logger.error(f"Error calculating CD: {e}")
        raise

# RAG System for PDF Knowledge
def query_knowledge_base(query, n_results=3):
    """Query ChromaDB for relevant information"""
    try:
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        if results['documents'] and results['documents'][0]:
            context = "\n\n".join(results['documents'][0])
            logger.info(f"Knowledge base query successful for: {query[:50]}...")
            return context
        return None
    except Exception as e:
        logger.error(f"Error querying knowledge base: {e}")
        return None

def generate_ai_response(user_query, context=None):
    """Generate response using Gemini with RAG context"""
    try:
        if context:
            prompt = f"""You are an expert assistant for Heavy Metal Pollution Index (HMPI) analysis.
            
Context from knowledge base:
{context}

User Question: {user_query}

Provide a clear, accurate, and helpful response based on the context and your knowledge of HMPI, groundwater contamination, and heavy metal analysis. If the context doesn't contain relevant information, use your general knowledge but mention that."""
        else:
            prompt = f"""You are an expert assistant for Heavy Metal Pollution Index (HMPI) analysis.

User Question: {user_query}

Provide a clear, accurate, and helpful response about HMPI, groundwater contamination, heavy metal analysis, or related topics."""
        
        response = model.generate_content(prompt)
        logger.info(f"AI response generated for query: {user_query[:50]}...")
        return response.text
    except Exception as e:
        logger.error(f"Error generating AI response: {e}")
        return f"I encountered an error processing your question. Please try again or rephrase your query."

# Routes
@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Check MongoDB
        mongo_client.server_info()
        mongo_status = "connected"
    except:
        mongo_status = "disconnected"
    
    return jsonify({
        'status': 'healthy',
        'mongodb': mongo_status,
        'chromadb': 'initialized',
        'gemini_api': 'configured'
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chatbot queries"""
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({
                'success': False,
                'error': 'Message is required'
            }), 400
        
        logger.info(f"Chat query received: {user_message[:100]}...")
        
        # Query knowledge base
        context = query_knowledge_base(user_message)
        
        # Generate response
        response = generate_ai_response(user_message, context)
        
        return jsonify({
            'success': True,
            'response': response,
            'has_context': context is not None
        })
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        return jsonify({
            'success': False,
            'error': 'An error occurred processing your request'
        }), 500

@app.route('/api/cities', methods=['GET'])
def get_cities():
    """Get list of available cities"""
    try:
        cities = heavy_metals_collection.distinct('city')
        logger.info(f"Retrieved {len(cities)} cities")
        return jsonify({
            'success': True,
            'cities': sorted(cities)
        })
    except Exception as e:
        logger.error(f"Error fetching cities: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to fetch cities'
        }), 500

@app.route('/api/city-data/<city>', methods=['GET'])
def get_city_data(city):
    """Get heavy metal data for a specific city"""
    try:
        data = list(heavy_metals_collection.find(
            {'city': city},
            {'_id': 0}
        ))
        
        logger.info(f"Retrieved {len(data)} records for city: {city}")
        
        return jsonify({
            'success': True,
            'data': data,
            'count': len(data)
        })
    except Exception as e:
        logger.error(f"Error fetching city data for {city}: {e}")
        return jsonify({
            'success': False,
            'error': f'Failed to fetch data for {city}'
        }), 500

@app.route('/api/calculate-hmpi', methods=['POST'])
def calculate_hmpi_endpoint():
    """Calculate HMPI from provided data"""
    try:
        data = request.json
        metal_concentrations = data.get('concentrations', {})
        weights = data.get('weights', None)
        
        if not metal_concentrations:
            return jsonify({
                'success': False,
                'error': 'Metal concentrations are required'
            }), 400
        
        logger.info(f"Calculating HMPI for {len(metal_concentrations)} metals")
        
        result = calculate_hmpi(metal_concentrations, weights)
        hei = calculate_hei(metal_concentrations)
        cd = calculate_cd(metal_concentrations)
        
        return jsonify({
            'success': True,
            'hmpi': result,
            'hei': hei,
            'cd': cd
        })
    except Exception as e:
        logger.error(f"Error calculating HMPI: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to calculate HMPI'
        }), 500

@app.route('/api/generate-report', methods=['POST'])
def generate_report():
    """Generate AI-based decision support report"""
    try:
        data = request.json
        city = data.get('city', '')
        
        if not city:
            return jsonify({
                'success': False,
                'error': 'City name is required'
            }), 400
        
        logger.info(f"Generating report for city: {city}")
        
        # Get city data
        city_data = list(heavy_metals_collection.find(
            {'city': city},
            {'_id': 0}
        ))
        
        if not city_data:
            logger.warning(f"No data found for city: {city}")
            return jsonify({
                'success': False,
                'error': 'No data found for this city'
            }), 404
        
        # Calculate statistics
        metals = ['arsenic', 'cadmium', 'chromium', 'copper', 'lead', 
                  'mercury', 'nickel', 'zinc', 'iron', 'manganese']
        
        stats = {}
        for metal in metals:
            values = [d[metal] for d in city_data if metal in d]
            if values:
                stats[metal] = {
                    'mean': round(np.mean(values), 2),
                    'max': round(max(values), 2),
                    'min': round(min(values), 2),
                    'std': round(np.std(values), 2)
                }
        
        # Calculate average HMPI
        hmpi_values = []
        for record in city_data:
            concentrations = {m: record[m] for m in metals if m in record}
            hmpi_result = calculate_hmpi(concentrations)
            hmpi_values.append(hmpi_result['hmpi_value'])
        
        avg_hmpi = round(np.mean(hmpi_values), 2)
        
        # Generate AI summary
        prompt = f"""Generate a comprehensive analytical report for groundwater heavy metal pollution in {city}.

Data Summary:
- Number of sampling locations: {len(city_data)}
- Average HMPI: {avg_hmpi}
- Metal concentrations (mean values in µg/L):
{chr(10).join([f'  - {metal.capitalize()}: {stats[metal]["mean"]} (range: {stats[metal]["min"]}-{stats[metal]["max"]})' for metal in stats])}

Provide:
1. Overall pollution assessment
2. Key heavy metals of concern
3. Health risk implications
4. Recommended actions and interventions
5. Areas requiring immediate attention

Be specific, actionable, and evidence-based."""
        
        summary = model.generate_content(prompt).text
        
        # Save report to database
        report = {
            'city': city,
            'generated_date': datetime.now(),
            'statistics': stats,
            'average_hmpi': avg_hmpi,
            'sample_count': len(city_data),
            'ai_summary': summary
        }
        
        reports_collection.insert_one(report)
        logger.info(f"Report generated and saved for city: {city}")
        
        return jsonify({
            'success': True,
            'report': {
                'city': city,
                'statistics': stats,
                'average_hmpi': avg_hmpi,
                'sample_count': len(city_data),
                'summary': summary
            }
        })
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to generate report'
        }), 500

@app.route('/api/add-knowledge', methods=['POST'])
def add_knowledge():
    """Add documents to ChromaDB knowledge base"""
    try:
        data = request.json
        documents = data.get('documents', [])
        
        if not documents:
            return jsonify({
                'success': False,
                'error': 'No documents provided'
            }), 400
        
        ids = [f"doc_{i}_{datetime.now().timestamp()}" for i in range(len(documents))]
        
        collection.add(
            documents=documents,
            ids=ids
        )
        
        logger.info(f"Added {len(documents)} documents to knowledge base")
        
        return jsonify({
            'success': True,
            'message': f'Added {len(documents)} documents to knowledge base'
        })
    except Exception as e:
        logger.error(f"Error adding knowledge: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to add documents'
        }), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get overall database statistics"""
    try:
        total_samples = heavy_metals_collection.count_documents({})
        cities = heavy_metals_collection.distinct('city')
        total_reports = reports_collection.count_documents({})
        
        # Get pollution level distribution
        pollution_levels = {}
        for level in ['low', 'medium', 'high', 'very_high']:
            count = heavy_metals_collection.count_documents({'pollution_level': level})
            pollution_levels[level] = count
        
        return jsonify({
            'success': True,
            'statistics': {
                'total_samples': total_samples,
                'total_cities': len(cities),
                'total_reports': total_reports,
                'pollution_distribution': pollution_levels,
                'cities': cities
            }
        })
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to fetch statistics'
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    logger.info(f"Starting Flask server on {host}:{port}")
    logger.info(f"Debug mode: {debug}")
    
    app.run(host=host, port=port, debug=debug)