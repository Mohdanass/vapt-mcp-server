"""
Shared Data Models
All 4 team members use this file
DO NOT EDIT without team discussion
"""

from pydantic import BaseModel, Field, validator
from typing import Dict, List, Optional
from datetime import datetime
from enum import Enum

class ScanType(str, Enum):
    """Scan intensity levels"""
    QUICK = "quick"
    STANDARD = "standard"
    FULL = "full"
    STEALTH = "stealth"

class ToolStatus(str, Enum):
    """Tool execution status"""
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    SKIPPED = "skipped"

class ScanTarget(BaseModel):
    """Target specification"""
    target: str = Field(..., min_length=4, max_length=255)
    scan_type: ScanType = ScanType.STANDARD
    ports: Optional[str] = None
    exclude_tools: List[str] = Field(default_factory=list)
    
    @validator('target')
    def validate_target(cls, v):
        """Validate IP or domain"""
        import re
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        domain_pattern = r'^([a-zA-Z0-9-]+\.)*[a-zA-Z0-9-]+\.[a-zA-Z]{2,}$'
        
        if not (re.match(ip_pattern, v) or re.match(domain_pattern, v)):
            raise ValueError(f"Invalid target: {v}")
        return v
    
    class Config:
        use_enum_values = True

class ToolResult(BaseModel):
    """Result from individual tool"""
    tool: str
    status: ToolStatus
    findings: Dict = Field(default_factory=dict)
    execution_time: float = 0.0
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        use_enum_values = True

class ScanResult(BaseModel):
    """Complete scan results"""
    scan_id: str
    target: str
    scan_type: ScanType
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_seconds: float = 0.0
    
    # Results by category
    network_results: Dict = Field(default_factory=dict)
    web_results: Dict = Field(default_factory=dict)
    
    # Analysis
    vulnerabilities: List[Dict] = Field(default_factory=list)
    risk_score: int = 0
    risk_level: str = "UNKNOWN"
    
    # Status
    status: str = "running"
    tools_executed: List[str] = Field(default_factory=list)
    tools_failed: List[str] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True
