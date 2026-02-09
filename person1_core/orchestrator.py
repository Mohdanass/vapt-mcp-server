"""
VAPT Orchestrator - Coordinates All Security Tools
Person 1 - Core Logic
"""

import sys
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict
from loguru import logger

# Fix pathing
sys.path.append(str(Path(__file__).parent.parent))

# Import the shells/classes
from person2_network.scanners.nmap_scanner import NmapScanner
from person3_web.discovery.gobuster_scanner import GobusterScanner
from person1_core.ai_analyzer import AIAnalyzer

class VAPTOrchestrator:
    """Coordinates the scan workflow between network, web, and AI phases"""
    
    def __init__(self):
        self.nmap = NmapScanner()
        self.gobuster = GobusterScanner()
        self.ai = AIAnalyzer()
        logger.info("🎯 Orchestrator initialized")

    async def run_full_scan(self, target: str, scan_type: str = "standard") -> Dict:
        """
        Runs the full VAPT pipeline:
        1. Network Scan (Person 2)
        2. Web Scan (Person 3)
        3. AI Analysis (Person 1)
        """
        start_time = datetime.now()
        logger.info(f"--- 🚀 Starting Full Scan for {target} ---")

        # Phase 1: Network Reconnaissance
        logger.info("Phase 1: Running Network Discovery...")
        network_results = await self.nmap.run_scan(target)

        # Phase 2: Web Application Enumeration
        logger.info("Phase 2: Running Web Enumeration...")
        web_results = await self.gobuster.run_scan(target)

        # Phase 3: Consolidate data for AI
        combined_data = {
            "target": target,
            "scan_metadata": {
                "scan_type": scan_type,
                "timestamp": start_time.isoformat()
            },
            "network_results": network_results,
            "web_results": web_results
        }

        # Phase 4: AI Security Analysis
        logger.info("Phase 3: Generating AI Security Report via Gemini...")
        ai_report = await self.ai.analyze_scan_results(combined_data)

        # Calculate Duration
        duration = (datetime.now() - start_time).total_seconds()
        logger.success(f"✅ Full scan completed in {duration:.1f} seconds")

        return {
            "summary": {
                "target": target,
                "duration": f"{duration:.1f}s",
                "status": "completed"
            },
            "detailed_analysis": ai_report,
            "raw_data": combined_data
        }

if __name__ == "__main__":
    # Test Orchestrator flow directly
    async def test():
        orch = VAPTOrchestrator()
        result = await orch.run_full_scan("example.com")
        print(result)

    asyncio.run(test())
