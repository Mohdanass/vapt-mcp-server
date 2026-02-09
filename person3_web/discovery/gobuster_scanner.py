"""
Real Gobuster Scanner Implementation
Person 3 - Web Directory Discovery
"""

import asyncio
from typing import Dict, List
from pathlib import Path
import tempfile
from loguru import logger
import shutil

class GobusterScanner:
    """Production-ready Gobuster scanner"""
    
    def __init__(self):
        self.gobuster_path = self._find_gobuster()
        self.wordlist = self._find_wordlist()
        self.timeout = 600
        logger.info("✅ Gobuster scanner initialized")
    
    def _find_gobuster(self) -> str:
        """Locate gobuster binary"""
        gobuster = shutil.which("gobuster")
        if not gobuster:
            raise RuntimeError("❌ Gobuster not installed. Run: sudo apt install gobuster")
        logger.info(f"Found gobuster at: {gobuster}")
        return gobuster
    
    def _find_wordlist(self) -> str:
        """Find wordlist file"""
        wordlists = [
            "/usr/share/wordlists/dirb/common.txt",
            "/usr/share/seclists/Discovery/Web-Content/common.txt"
        ]
        
        for wl in wordlists:
            if Path(wl).exists():
                logger.info(f"Using wordlist: {wl}")
                return wl
        
        # Create minimal fallback
        fallback = "/tmp/minimal_wordlist.txt"
        with open(fallback, 'w') as f:
            f.write("\n".join([
                "admin", "api", "backup", "config", "login",
                "uploads", "images", "css", "js", "assets",
                "index.html", "robots.txt"
            ]))
        logger.warning(f"Using minimal wordlist: {fallback}")
        return fallback
    
    async def scan(self, target: str, threads: int = 50) -> Dict:
        """
        Directory enumeration scan
        Time: ~5-15 minutes
        """
        logger.info(f"🌐 Gobuster scan: {target}")
        
        # Ensure target has http://
        if not target.startswith(("http://", "https://")):
            target = f"http://{target}"
        
        output_file = tempfile.mktemp(suffix=".txt")
        
        cmd = [
            self.gobuster_path,
            "dir",
            "-u", target,
            "-w", self.wordlist,
            "-t", str(threads),
            "-q",                    # Quiet
            "-k",                    # Skip SSL
            "-e",                    # Expanded mode
            "--no-error",
            "-o", output_file
        ]
        
        try:
            await self._execute(cmd)
            result = self._parse_output(output_file)
            
            logger.success(
                f"✅ Gobuster complete: {target} - "
                f"Found {result.get('total_found', 0)} items"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Gobuster scan failed: {e}")
            return {
                "status": "error",
                "error": str(e),
                "tool": "gobuster"
            }
        finally:
            Path(output_file).unlink(missing_ok=True)
    
    async def run_scan(self, target: str) -> Dict:
        """Alias for scan (compatibility)"""
        return await self.scan(target)
    
    async def _execute(self, cmd: List[str]) -> None:
        """Execute gobuster command"""
        logger.debug(f"Executing: {' '.join(cmd)}")
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=self.timeout
            )
            
            # Gobuster returns 1 even on success with 404s
            if process.returncode not in [0, 1]:
                raise RuntimeError(f"Gobuster failed: {stderr.decode()}")
                
        except asyncio.TimeoutError:
            process.kill()
            raise TimeoutError(f"Gobuster timeout after {self.timeout}s")
    
    def _parse_output(self, output_file: str) -> Dict:
        """Parse gobuster output"""
        try:
            with open(output_file, 'r') as f:
                lines = f.readlines()
            
            directories = []
            files = []
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('='):
                    continue
                
                parts = line.split()
                if len(parts) < 2:
                    continue
                
                path = parts[0]
                status = parts[1].strip('()').replace('Status:', '')
                
                item = {
                    "path": path,
                    "status": int(status) if status.isdigit() else 0
                }
                
                if path.endswith('/'):
                    directories.append(item)
                else:
                    files.append(item)
            
            return {
                "tool": "gobuster",
                "status": "success",
                "directories": directories,
                "files": files,
                "total_found": len(directories) + len(files)
            }
            
        except Exception as e:
            logger.error(f"Parse error: {e}")
            return {
                "status": "error",
                "error": f"Parse error: {e}",
                "tool": "gobuster"
            }

# Test function
async def test_gobuster():
    """Test gobuster scanner"""
    logger.info("🧪 Testing Real Gobuster Scanner...")
    
    scanner = GobusterScanner()
    
    # Test with vulnerable test site
    result = await scanner.scan("http://testphp.vulnweb.com")
    
    print("\n" + "="*70)
    print("GOBUSTER SCAN RESULTS")
    print("="*70)
    print(f"Status: {result.get('status')}")
    print(f"Total Found: {result.get('total_found')}")
    print(f"Directories: {len(result.get('directories', []))}")
    print(f"Files: {len(result.get('files', []))}")
    print("="*70)

if __name__ == "__main__":
    asyncio.run(test_gobuster())
