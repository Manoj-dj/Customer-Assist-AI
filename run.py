import uvicorn
from app.utils import setup_logger

if __name__ == "__main__":
    # Setup logging
    logger = setup_logger()
    logger.info("Starting Smart Kiosk AI Backend...")
    
    # Run FastAPI application
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Set to False in production
        log_level="info"
    )


#uvicorn app.main:app --reload

#r"models\best (3).pt"