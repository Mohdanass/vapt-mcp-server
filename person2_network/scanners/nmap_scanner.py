"""
Real Nmap Scanner Implementation
Person 2 - Network Reconnaissance
"""

import asyncio
import xml.etree.ElementTree as ET
from typing import Dict, List
from pathlib import Path
import tempfile
from loguru import logger
import shutil

class NmapScanner:
    """Production-ready Nmap scanner"""
    
    def __init__(self):
        self.nmap_path = self._find_nmap()
        self.timeout = 600  # 10 minutes
        logger.info("✅ Nmap scanner initialized")
    
    def _find_nmap(self) -> str:
        """Locate nmap binary"""
        nmap = shutil.which("nmap")
        if not nmap:
            raise RuntimeError("❌ Nmap not installed. Run: sudo apt install nmap")
        logger.info(f"Found nmap at: {nmap}")
        return nmap
    
    async def quick_scan(self, target: str) -> Dict:
        """
        Quick scan - Top 1000 ports
        Time: ~2-5 minutes
        """
        logger.info(f"🔍 Nmap quick scan: {target}")
        
        output_file = tempfile.mktemp(suffix=".xml")
        
        cmd = [
            self.nmap_path,
            "-sS",                    # SYN scan
            "-T4",                    # Aggressive timing
            "--top-ports", "1000",    # Top 1000 ports
            "-oX", output_file,       # XML output
            target
        ]
        
        try:
            await self._execute(cmd, timeout=300)
            result = self._parse_xml(output_file)
            
            logger.success(
                f"✅ Nmap complete: {target} - "
                f"Found {len(result.get('open_ports', []))} open ports"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Nmap scan failed: {e}")
            return {
                "status": "error",
                "error": str(e),
                "tool": "nmap"
            }
        finally:
            Path(output_file).unlink(missing_ok=True)
    
    async def run_scan(self, target: str) -> Dict:
        """Alias for quick_scan (compatibility)"""
        return await self.quick_scan(target)
    
    async def _execute(self, cmd: List[str], timeout: int) -> None:
        """Execute nmap command"""
        logger.debug(f"Executing: {' '.join(cmd)}")
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout
            )
            
            if process.returncode != 0:
                raise RuntimeError(f"Nmap failed: {stderr.decode()}")
                
        except asyncio.TimeoutError:
            process.kill()
            raise TimeoutError(f"Nmap timeout after {timeout}s")
    
    def _parse_xml(self, xml_file: str) -> Dict:
        """Parse Nmap XML output"""
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            result = {
                "tool": "nmap",
                "status": "success",
                "open_ports": [],
                "services": {}
            }
            
            # Parse host
            host = root.find(".//host")
            if host is None:
                logger.warning("No host found in Nmap output")
                return result
            
            # Parse ports
            for port in host.findall(".//port"):
                port_id = int(port.get("portid"))
                state_elem = port.find("state")
                
                if state_elem is None:
                    continue
                
                state = state_elem.get("state")
                
                if state == "open":
                    result["open_ports"].append(port_id)
                    
                    # Parse service info
                    service = port.find("service")
                    if service is not None:
                        result["services"][port_id] = {
                            "name": service.get("name", "unknown"),
                            "product": service.get("product", ""),
                            "version": service.get("version", "")
                        }
            
            return result
            
        except Exception as e:
            logger.error(f"XML parse error: {e}")
            return {
                "status": "error",
                "error": f"Parse error: {e}",
                "tool": "nmap"
            }

# Test function
async def test_nmap():
    """Test nmap scanner"""
    logger.info("🧪 Testing Real Nmap Scanner...")
    
    scanner = NmapScanner()
    
    # Test with official Nmap test server
    result = await scanner.quick_scan("scanme.nmap.org")
    
    print("\n" + "="*70)
    print("NMAP SCAN RESULTS")
    print("="*70)
    print(f"Status: {result.get('status')}")
    print(f"Open Ports: {result.get('open_ports')}")
    print(f"Services: {result.get('services')}")
    print("="*70)

if __name__ == "__main__":
    asyncio.run(test_nmap())
