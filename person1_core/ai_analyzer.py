"""
AI Security Analyzer using Google Gemini
Person 1
"""

import google.generativeai as genai
import os
from loguru import logger
from typing import Dict

class AIAnalyzer:
    """AI-powered security analysis"""
    
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY", "")
        
        if not api_key:
            logger.warning("GEMINI_API_KEY not set")
            logger.info("Get key from: https://makersuite.google.com/app/apikey")
            self.model = None
        else:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                logger.info("✅ AI Analyzer ready")
            except Exception as e:
                logger.error(f"Gemini init failed: {e}")
                self.model = None
    
    async def analyze(self, scan_results: Dict) -> Dict:
        """Generate security report"""
        
        if not self.model:
            return {
                "status": "error",
                "message": "Gemini API not configured"
            }
        
        target = scan_results.get('target', 'Unknown')
        
        prompt = f"""
Analyze this security scan for {target}:

Results: {scan_results}

Provide:
1. Risk Level (LOW/MEDIUM/HIGH/CRITICAL)
2. Top 3 findings
3. Recommendations

Keep it professional and concise.
"""
        
        try:
            logger.info(f"Analyzing {target}...")
            response = self.model.generate_content(prompt)
            
            logger.success(f"Analysis complete for {target}")
            return {
                "status": "success",
                "report": response.text,
                "model": "gemini-pro"
            }
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            return {
                "status": "error",
                "error": str(e)
            }

# Test
async def test():
    analyzer = AIAnalyzer()
    
    test_data = {
        "target": "example.com",
        "open_ports": [22, 80, 443, 3306]
    }
    
    result = await analyzer.analyze(test_data)
    print(result)

if __name__ == "__main__":
    import asyncio
    asyncio.run(test())
