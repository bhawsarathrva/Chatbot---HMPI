from pymongo import MongoClient
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

load_dotenv()

MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
client = MongoClient(MONGODB_URI)
db = client['hmpi']
collection = db['HMPI_SIH']

collection.delete_many({})

cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 
          'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']

# WHO Standards for reference (µg/L)
standards = {
    'arsenic': 10, 'cadmium': 3, 'chromium': 50, 'copper': 2000,
    'lead': 10, 'mercury': 6, 'nickel': 70, 'zinc': 3000,
    'iron': 300, 'manganese': 400
}

def generate_concentration(metal, pollution_level='medium'):
    """Generate realistic metal concentration based on pollution level"""
    standard = standards[metal]
    
    if pollution_level == 'low':
        # 50-80% of standard
        return round(random.uniform(standard * 0.5, standard * 0.8), 2)
    elif pollution_level == 'medium':
        # 80-150% of standard
        return round(random.uniform(standard * 0.8, standard * 1.5), 2)
    elif pollution_level == 'high':
        # 150-300% of standard
        return round(random.uniform(standard * 1.5, standard * 3.0), 2)
    else:  # very_high
        # 300-500% of standard
        return round(random.uniform(standard * 3.0, standard * 5.0), 2)

# Generate 50 rows of data
data_records = []
pollution_levels = ['low', 'medium', 'high', 'very_high']

for i in range(50):
    city = random.choice(cities)
    
    # Assign pollution level (more medium and high for realistic distribution)
    level = random.choices(
        pollution_levels, 
        weights=[15, 40, 35, 10]  # Distribution weights
    )[0]
    
    # Generate sampling date (last 2 years)
    days_ago = random.randint(0, 730)
    sample_date = datetime.now() - timedelta(days=days_ago)
    
    # Location coordinates (approximate for Indian cities)
    city_coords = {
        'Mumbai': (19.0760, 72.8777),
        'Delhi': (28.6139, 77.2090),
        'Bangalore': (12.9716, 77.5946),
        'Chennai': (13.0827, 80.2707),
        'Kolkata': (22.5726, 88.3639),
        'Hyderabad': (17.3850, 78.4867),
        'Pune': (18.5204, 73.8567),
        'Ahmedabad': (23.0225, 72.5714),
        'Jaipur': (26.9124, 75.7873),
        'Lucknow': (26.8467, 80.9462)
    }
    
    base_lat, base_lon = city_coords[city]
    # Add random offset for different sampling locations
    latitude = round(base_lat + random.uniform(-0.5, 0.5), 4)
    longitude = round(base_lon + random.uniform(-0.5, 0.5), 4)
    
    record = {
        'sample_id': f'HMPI-{i+1:03d}',
        'city': city,
        'location': f'{city} Sector-{random.randint(1, 50)}',
        'latitude': latitude,
        'longitude': longitude,
        'sample_date': sample_date.strftime('%Y-%m-%d'),
        'depth_meters': random.choice([10, 15, 20, 25, 30, 35, 40]),
        'water_source': random.choice(['Borewell', 'Hand Pump', 'Tube Well', 'Public Well']),
        
        # Heavy metal concentrations (µg/L)
        'arsenic': generate_concentration('arsenic', level),
        'cadmium': generate_concentration('cadmium', level),
        'chromium': generate_concentration('chromium', level),
        'copper': generate_concentration('copper', level),
        'lead': generate_concentration('lead', level),
        'mercury': generate_concentration('mercury', level),
        'nickel': generate_concentration('nickel', level),
        'zinc': generate_concentration('zinc', level),
        'iron': generate_concentration('iron', level),
        'manganese': generate_concentration('manganese', level),
        
        # Additional parameters
        'ph': round(random.uniform(6.5, 8.5), 2),
        'tds': random.randint(300, 2000),  # Total Dissolved Solids (mg/L)
        'temperature': round(random.uniform(20, 35), 1),  # Celsius
        'conductivity': random.randint(400, 3000),  # µS/cm
        
        'pollution_level': level,
        'sampled_by': f'Researcher-{random.randint(1, 10)}',
        'lab_verified': random.choice([True, True, True, False]),  # Mostly verified
        'remarks': random.choice([
            'Normal sample',
            'High turbidity observed',
            'Clear water sample',
            'Slight odor detected',
            'Industrial area nearby',
            'Agricultural runoff suspected',
            'Urban residential area'
        ])
    }
    
    data_records.append(record)

# Insert data into MongoDB
result = collection.insert_many(data_records)

print(f"✅ Successfully inserted {len(result.inserted_ids)} records into MongoDB")
print(f"📊 Database: hmpi_database")
print(f"📦 Collection: heavy_metals_data")
print("\n📍 Cities with data:")
for city in cities:
    count = collection.count_documents({'city': city})
    print(f"  - {city}: {count} samples")

print("\n🔬 Sample record:")
sample = collection.find_one()
for key, value in sample.items():
    if key != '_id':
        print(f"  {key}: {value}")

# Create indexes for better query performance
collection.create_index([('city', 1)])
collection.create_index([('sample_date', -1)])
collection.create_index([('pollution_level', 1)])

print("\n✅ Indexes created for optimized queries")
print("\n🎉 Database setup complete!")