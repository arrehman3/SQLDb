"""
Example configuration file for SQLDBAgent
Copy this file to config.py and fill in your values
"""

# Google Gemini API Key
# Get your API key from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"

# Default database path (optional)
DEFAULT_DATABASE_PATH = "database.db"

# Model configuration
GEMINI_MODEL = "gemini-1.5-pro"  # Options: gemini-1.5-pro, gemini-1.5-flash, gemini-pro

# Safety settings (can be adjusted based on your needs)
SAFETY_SETTINGS = {
    "harassment": "BLOCK_NONE",
    "hate_speech": "BLOCK_NONE",
    "sexually_explicit": "BLOCK_NONE",
    "dangerous_content": "BLOCK_NONE"
}

