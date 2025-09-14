import logging
import sys
from datetime import datetime

def setup_logger(name: str = "smart_kiosk", level: int = logging.INFO):
    """Setup logging configuration"""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    
    # Add handler if not already added
    if not logger.handlers:
        logger.addHandler(console_handler)
    
    return logger

def get_timestamp():
    """Get current timestamp in ISO format"""
    return datetime.now().isoformat()

def validate_esp32_url(url: str) -> bool:
    """Validate ESP32-CAM URL format"""
    return url.startswith(('http://', 'https://')) and '/stream' in url
