#!/usr/bin/env python3
"""
VAPT MCP Server - Main Entry Point
Person 1 - MCP Core
Repository: github.com/Mohdanass/vapt-mcp-server
"""

import sys
import os
from pathlib import Path
from typing import Dict

# Ensure project root is in path for imports
sys.path.append(str(Path(__file__).parent.parent))

from fastmcp import FastMCP
from loguru import logger
from person1_core.orchestrator import VAPTOrchestrator

# Configure logging
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>",
    level="INFO"
)
logger.add("logs/server_{time}.log", rotation="10 MB")

# Initialize MCP server
mcp = FastMCP("VAPT-MCP-Server")

@mcp.tool()
async def auto_scan(target: str, scan_type: str = "standard") -> Dict:
    """
    🚀 Automated Security Scan with Full Orchestration
    
    Args:
        target: IP or domain (e.g., "scanme.nmap.org")
        scan_type: quick/standard/full/stealth
    
    Returns:
        Complete security assessment including Network, Web, and AI Analysis
    """
    logger.info(f"Starting orchestrated scan for {target} ({scan_type})")
    
    # Initialize the orchestrator
    orchestrator = VAPTOrchestrator()
    
    # Run the full pipeline
    results = await orchestrator.run_full_scan(target, scan_type)
    
    logger.success(f"Orchestrated scan completed for {target}")
    return results

@mcp.tool()
async def list_tools() -> Dict:
    """🔧 List available security tools planned for the project"""
    return {
        "network_tools": ["nmap", "masscan", "amass", "dnsenum"],
        "web_tools": ["gobuster", "nikto", "nuclei", "wpscan"],
        "auth_tools": ["hydra", "john", "hashcat"],
        "total_planned": 45,
        "week_1_target": 12
    }

@mcp.tool()
async def health_check() -> Dict:
    """❤️ Server health check and API environment verification"""
    api_status = "Connected" if os.getenv("GEMINI_API_KEY") else "Missing API Key"
    
    return {
        "status": "healthy",
        "gemini_api": api_status,
        "version": "1.0.0-dev",
        "team_size": 4,
        "repository": "github.com/Mohdanass/vapt-mcp-server"
    }

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🚀 VAPT MCP Server Starting...")
    logger.info("=" * 60)
    logger.info("Repository: github.com/Mohdanass/vapt-mcp-server")
    logger.info("Team: 4 Developers | Timeline: 3 weeks")
    logger.info("=" * 60)
    
    try:
        mcp.run()
    except KeyboardInterrupt:
        logger.warning("Server stopped by user")
    except Exception as e:
        logger.critical(f"Server crashed: {e}")
        sys.exit(1)
