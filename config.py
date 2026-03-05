
# Configuration module for AI Code Review Agent to manage API keys, model settings, and constants

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    
    # Gemini API Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "models/gemini-2.5-flash")
    
    # Generation Configuration
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))  
    MAX_OUTPUT_TOKENS = int(os.getenv("MAX_OUTPUT_TOKENS", "2048"))
    
    # Input size guard
    MAX_INPUT_CHARS = int(os.getenv("MAX_INPUT_CHARS", "50000")) 
    MAX_INPUT_LINES = int(os.getenv("MAX_INPUT_LINES", "2000"))

    # Google docs configuration
    GOOGLE_SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json")
    GOOGLE_DOC_ID               = os.getenv("GOOGLE_DOC_ID", "")


    @classmethod
    def validate_config(cls):

        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY not found in environment variables.\n"
                "Please create a .env file with: GEMINI_API_KEY=your_key_here"
            )
        return True

