import os
import json
from pathlib import Path
from typing import Optional

class Config:
    
    OLLAMA_BASE_URL = "http://localhost:11434"
    OLLAMA_MODEL = "codellama:7b"
    
    
    USER_HOME = Path.home()
    CONFIG_DIR = USER_HOME / ".config" / "code-partner"
    CONFIG_FILE = CONFIG_DIR / "config.json"
    
    
    MAX_RESPONSE_LENGTH = 4000
    DEFAULT_TEMPERATURE = 0.2
    
    
    CURRENT_WORKING_DIR: Optional[Path] = None
    
    @classmethod
    def load_config(cls):
        """Loads configuration from user's config file"""
        if cls.CONFIG_FILE.exists():
            try:
                with open(cls.CONFIG_FILE, 'r') as f:
                    user_config = json.load(f)
                    cls.OLLAMA_MODEL = user_config.get('model', cls.OLLAMA_MODEL)
                    cls.OLLAMA_BASE_URL = user_config.get('base_url', cls.OLLAMA_BASE_URL)
            except Exception as e:
                print(f"⚠️  Error loading configuration: {e}")
    
    @classmethod
    def save_config(cls, **kwargs):
        """Saves configuration to user's file"""
        cls.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        
        config_data = {
            'model': kwargs.get('model', cls.OLLAMA_MODEL),
            'base_url': kwargs.get('base_url', cls.OLLAMA_BASE_URL)
        }
        
        with open(cls.CONFIG_FILE, 'w') as f:
            json.dump(config_data, f, indent=2)
    
    @classmethod
    def set_working_directory(cls, directory: str = None):
        """Sets the current working directory"""
        if directory:
            cls.CURRENT_WORKING_DIR = Path(directory).resolve()
        else:
            cls.CURRENT_WORKING_DIR = Path.cwd()


Config.load_config()