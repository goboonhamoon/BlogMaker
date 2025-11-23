import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # API Keys
    MISTRAL_API_KEY = os.getenv('MISTRAL_API_KEY', '')
    TAVILY_API_KEY = os.getenv('TAVILY_API_KEY', 'tvly-dev-')
    
    # Default settings
    DEFAULT_LANGUAGE = 'ko'
    OUTPUT_DIR = 'output'
    MAX_SEARCH_RESULTS = 5
    
    # Search engines (fallback when Tavily is exhausted)
    SEARCH_ENGINES = [
        'https://www.google.com/search?q=',
        'https://search.brave.com/search?q=',
        'https://duckduckgo.com/?q='
    ]
