#!/usr/bin/env python3
"""
Marketplace AI Agent - Main entry point
"""

import sys
import os
import argparse
import asyncio
import logging
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.config import settings
from app.main import app
import uvicorn

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('marketplace_ai.log')
        ]
    )

def run_api_server(host="0.0.0.0", port=8000, reload=False):
    """Run the FastAPI server"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info(f"Starting Marketplace AI Agent API server on {host}:{port}")
    logger.info(f"Debug mode: {settings.debug}")
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload and settings.debug,
        log_level=settings.log_level.lower()
    )

def run_streamlit_app():
    """Run the Streamlit web interface"""
    import subprocess
    import sys
    
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("Starting Streamlit web interface")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ])
    except KeyboardInterrupt:
        logger.info("Streamlit app stopped by user")
    except Exception as e:
        logger.error(f"Error running Streamlit app: {e}")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Marketplace AI Agent")
    parser.add_argument(
        "command",
        choices=["api", "web", "both"],
        help="Command to run: api (FastAPI server), web (Streamlit app), or both"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind to (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for API server (default: 8000)"
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development"
    )
    
    args = parser.parse_args()
    
    # Create necessary directories
    os.makedirs("data/vector_db", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    
    if args.command == "api":
        run_api_server(args.host, args.port, args.reload)
    elif args.command == "web":
        run_streamlit_app()
    elif args.command == "both":
        import threading
        
        # Start API server in a separate thread
        api_thread = threading.Thread(
            target=run_api_server,
            args=(args.host, args.port, args.reload)
        )
        api_thread.daemon = True
        api_thread.start()
        
        # Start Streamlit app in main thread
        run_streamlit_app()

if __name__ == "__main__":
    main()
