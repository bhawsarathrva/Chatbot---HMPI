import chromadb
from chromadb.utils import embedding_functions
import google.generativeai as genai
from dotenv import load_dotenv
import os
from datetime import datetime
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") 
genai.configure(api_key=GEMINI_API_KEY)

chroma_client = chromadb.PersistentClient(path="./chroma_db")

gemini_ef = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
    api_key=GEMINI_API_KEY
)

try:
    chroma_client.delete_collection("hmpi_knowledge")
except:
    pass

collection = chroma_client.create_collection(
    name="hmpi_knowledge",
    embedding_function=gemini_ef
)

documents = [
    # Basic HMPI Information
    """Heavy Metal Pollution Index (HMPI) is a comprehensive method for assessing the overall quality of groundwater 
    with respect to heavy metal contamination. HMPI is calculated using the formula: HMPI = Σ(Wi × Qi) / ΣWi, 
    where Wi is the weight of the ith parameter and Qi is the sub-index of the ith parameter. The sub-index Qi 
    is calculated as Qi = (Ci/Si) × 100, where Ci is the concentration of the ith heavy metal and Si is the 
    standard permissible limit.""",

    # Classification Standards
    """HMPI Classification: Values less than 100 indicate low pollution level and water is suitable for drinking. 
    Values between 100-200 indicate medium pollution level requiring treatment. Values between 200-300 indicate 
    high pollution level and water is unsuitable for drinking without extensive treatment. Values above 300 indicate 
    very high pollution and water should not be used for any purpose without comprehensive treatment.""",

    # Heavy Metals and Health Effects
    """Arsenic (As): WHO guideline value is 10 µg/L. Long-term exposure causes skin lesions, cancer, cardiovascular 
    disease, and neurotoxicity. Arsenic contamination in groundwater is primarily from natural sources like 
    rock weathering and industrial discharge. Acute arsenic poisoning can be fatal.""",

    """Cadmium (Cd): WHO guideline value is 3 µg/L. Cadmium accumulates in kidneys causing renal dysfunction. 
    It also affects bone metabolism leading to osteoporosis and bone fractures. Sources include industrial 
    effluents, battery manufacturing, and mining activities. Cadmium is classified as a Group 1 carcinogen.""",

    """Lead (Pb): WHO guideline value is 10 µg/L. Lead exposure affects children's neurological development, 
    causing reduced IQ and behavioral problems. In adults, it causes hypertension, kidney damage, and 
    reproductive issues. Sources include old plumbing, industrial discharge, and leaded gasoline residues.""",

    """Chromium (Cr): WHO guideline value is 50 µg/L for total chromium. Hexavalent chromium (Cr-VI) is highly 
    toxic and carcinogenic. It causes skin irritation, respiratory problems, and kidney damage. Sources include 
    tanning industries, electroplating, and textile manufacturing.""",

    """Mercury (Hg): WHO guideline value is 6 µg/L for inorganic mercury. Mercury exposure affects the nervous 
    system, kidneys, and developing fetus. It causes tremors, memory problems, and neurological damage. 
    Methylmercury is particularly dangerous and bioaccumulates in the food chain.""",

    # Calculation Methods
    """Heavy Metal Evaluation Index (HEI) is calculated as: HEI = Σ(Ci/Si), where Ci is the measured concentration 
    and Si is the standard limit. HEI values less than 10 indicate low pollution, 10-20 indicate medium pollution, 
    and greater than 20 indicate high pollution requiring immediate attention.""",

    """Contamination Degree (CD) is calculated as: CD = Σ(Ci/Si - 1). CD values less than 1 indicate low contamination, 
    1-3 indicate moderate contamination, and greater than 3 indicate high contamination. Negative values indicate 
    concentrations below standard limits.""",

    """Pollution Load Index (PLI) provides a comparative assessment of heavy metal pollution. It is calculated 
    as the nth root of the product of contamination factors: PLI = (CF1 × CF2 × ... × CFn)^(1/n), where CF is 
    the contamination factor for each metal. PLI > 1 indicates pollution.""",

    # Sampling and Testing
    """Groundwater sampling for heavy metal analysis should follow standard protocols. Samples should be collected 
    in acid-washed polyethylene bottles. Immediate acidification with nitric acid to pH < 2 is required to prevent 
    metal precipitation. Samples should be filtered through 0.45 µm membrane filters. Store at 4°C and analyze 
    within 7 days for accurate results.""",

    """Laboratory analysis methods for heavy metals include Atomic Absorption Spectroscopy (AAS), Inductively 
    Coupled Plasma Mass Spectrometry (ICP-MS), and Inductively Coupled Plasma Optical Emission Spectrometry 
    (ICP-OES). ICP-MS provides the highest sensitivity with detection limits in parts per trillion. Quality 
    control includes blank samples, duplicate analysis, and certified reference materials.""",

    # Treatment Methods
    """Treatment methods for heavy metal contaminated water include coagulation-flocculation, ion exchange, 
    reverse osmosis, activated carbon adsorption, and membrane filtration. Reverse osmosis is highly effective 
    removing 95-99% of heavy metals. Ion exchange is specific for certain metals. Activated carbon works well 
    for organic-bound metals. Selection depends on water quality, metal types, and economic considerations.""",

    """Phytoremediation uses plants to remove heavy metals from contaminated water and soil. Hyperaccumulator 
    plants can absorb metals into their tissues at concentrations far exceeding soil levels. Examples include 
    water hyacinth for cadmium and lead, and Indian mustard for chromium. This method is cost-effective but 
    requires longer treatment times.""",

    # Indian Context
    """In India, groundwater contamination by heavy metals is a significant problem affecting millions. Arsenic 
    contamination is severe in West Bengal, Bihar, and Uttar Pradesh. Fluoride and nitrate contamination coexist 
    with heavy metals in many regions. The Bureau of Indian Standards (BIS) and Central Pollution Control Board 
    (CPCB) provide guidelines for water quality monitoring.""",

    """Industrial areas in India face severe heavy metal pollution from tanneries, textile units, electroplating 
    industries, and mining activities. Cities like Kanpur, Tiruppur, Vellore, and parts of Maharashtra and Gujarat 
    show elevated heavy metal levels. Regular monitoring and implementation of zero liquid discharge policies are 
    essential for pollution control.""",

    # Risk Assessment
    """Health risk assessment for heavy metal exposure includes calculating Average Daily Dose (ADD), Hazard Quotient 
    (HQ), and Hazard Index (HI). ADD = (C × IR × EF × ED) / (BW × AT), where C is concentration, IR is ingestion 
    rate, EF is exposure frequency, ED is exposure duration, BW is body weight, and AT is averaging time.""",

    """Carcinogenic risk is assessed using the formula: CR = ADD × CSF, where CSF is the cancer slope factor. 
    Acceptable carcinogenic risk is typically 10^-6 to 10^-4. For non-carcinogenic effects, Hazard Index (HI) 
    greater than 1 indicates potential health risks requiring intervention.""",

    # Quality Control
    """Quality assurance in heavy metal analysis includes proper calibration using multi-point calibration curves, 
    analysis of certified reference materials, regular blank analysis, duplicate sample analysis for precision 
    assessment, and spike recovery tests. Relative Standard Deviation (RSD) should be less than 5% for acceptable 
    precision. Recovery rates should be between 85-115%.""",

    # Spatial Analysis
    """Geographic Information System (GIS) mapping of heavy metal distribution helps identify contamination hotspots 
    and sources. Kriging interpolation provides spatial distribution patterns. Isopleth maps show concentration 
    gradients. Overlay analysis with industrial locations, agricultural areas, and population density reveals 
    pollution sources and vulnerable populations.""",

    # Remediation Strategies
    """In-situ remediation techniques include soil washing, stabilization/solidification, and permeable reactive 
    barriers. Ex-situ methods involve excavation and treatment. Bioremediation using microorganisms is emerging 
    as cost-effective option. Selection depends on contamination extent, site characteristics, and regulatory 
    requirements. Combination of methods often provides best results.""",

    # Regulatory Framework
    """WHO guidelines for drinking water quality provide health-based targets for heavy metals. Indian standards 
    (IS 10500:2012) specify acceptable limits for water quality parameters. The Environment Protection Act, 1986 
    and Water (Prevention and Control of Pollution) Act, 1974 provide legal framework for water quality management 
    in India. State Pollution Control Boards enforce compliance.""",

    # Monitoring Programs
    """Effective groundwater monitoring programs require establishing baseline conditions, selecting representative 
    sampling locations, determining appropriate sampling frequency, and using validated analytical methods. 
    Monitoring should include wet and dry seasons to capture seasonal variations. Data should be stored in 
    centralized databases for trend analysis and reporting.""",

    # Data Interpretation
    """Interpreting heavy metal data requires comparison with standards, statistical analysis including mean, median, 
    standard deviation, and correlation analysis between metals. Box plots show distribution and outliers. Time 
    series analysis reveals temporal trends. Multivariate analysis including Principal Component Analysis (PCA) 
    helps identify pollution sources.""",

    # Public Health Implications
    """Chronic heavy metal exposure through contaminated water causes systemic health effects. Vulnerable populations 
    include pregnant women, children, elderly, and people with pre-existing health conditions. Public health 
    interventions include water quality surveillance, health education, provision of safe water alternatives, 
    and regular health screening in affected areas.""",

    # Emerging Technologies
    """Nanotechnology offers innovative solutions for heavy metal removal. Nanomaterials like carbon nanotubes, 
    graphene oxide, and magnetic nanoparticles show high adsorption capacity and selectivity. Biosensors enable 
    rapid on-site detection of heavy metals. Smart monitoring systems with IoT sensors provide real-time water 
    quality data and early warning of contamination events."""
]

ids = [f"doc_{i}" for i in range(len(documents))]

collection.add(
    documents=documents,
    ids=ids
)

print(f"✅ Successfully added {len(documents)} documents to ChromaDB knowledge base")
print(f"📚 Collection: hmpi_knowledge")
print(f"💾 Storage path: ./chroma_db")

print("\n🔍 Testing knowledge base with sample query...")
test_results = collection.query(
    query_texts=["What is HMPI and how is it calculated?"],
    n_results=2
)

print("\n📄 Retrieved documents:")
for i, doc in enumerate(test_results['documents'][0], 1):
    print(f"\n{i}. {doc[:200]}...")

print("\n🎉 Knowledge base setup complete!")