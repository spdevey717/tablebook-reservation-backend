"""
Environment configuration module for Neo Sandbox
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for Tablebook.me middleware"""

    # Site Information
    SITE_ID: str = os.environ.get('SITE_ID', 'b4af62b5-f15c-48a5-8bd5-18ff5747e2bf')
    LIVERES_API: str = os.environ.get('LIVERES_API', 'https://events-widget.liveres.co.uk/api')

    # Database Access Information
    DB_HOST: str = os.environ.get('DB_HOST', 'localhost')
    DB_NAME: str = os.environ.get('DB_NAME', 'tablebook_db')
    
    # File Access Security
    MAX_FILE_SIZE_MB: int = int(os.environ.get('MAX_FILE_SIZE_MB', '10'))
    ALLOWED_PATHS: str = os.environ.get('ALLOWED_PATHS', '/tmp,/app,/data')
    BLOCKED_PATHS: str = os.environ.get('BLOCKED_PATHS', '/etc,/root,/home,/sys,/proc')
    
    # Logging
    DEBUG: bool = os.environ.get('DEBUG', 'false').lower() in ('true', '1', 'yes')

# Global config instance
config = Config()
