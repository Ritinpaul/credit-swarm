"""
ITR Data Parser.
Parses Income Tax Returns (JSON/PDF) focusing on Schedule BP, ICDS adjustments, and Tax Audit defaults.
"""
from typing import Dict, Any
from loguru import logger
import json
from pathlib import Path

class ITRParser:
    def __init__(self):
        # We can add validation schemas here later (e.g. Pydantic models for ITR parts)
        pass
        
    def parse_itr_json(self, file_path: str | Path) -> Dict[str, Any]:
        """
        Parses a raw ITR JSON (typically ITR-6 for companies) to extract key schedules.
        """
        file_path = Path(file_path)
        logger.info(f"[ITRParser] Parsing ITR: {file_path.name}")
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
            
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            # Extract standard Company Info
            company_info = data.get("ITR", {}).get("ITR6", {}).get("PartA_GEN1", {}).get("OrgFirmInfo", {})
            
            # Extract Schedule BP (Business/Profession)
            schedule_bp = data.get("ITR", {}).get("ITR6", {}).get("ScheduleBP", {})
            profit_loss = schedule_bp.get("NPFromBusinessOrProfession", 0)
            
            # Extract Tax Audit Info (Form 3CD markers)
            audit_info = data.get("ITR", {}).get("ITR6", {}).get("PartA_GEN2", {}).get("AuditInfo", {})
            is_audited = audit_info.get("IsSec44ABApplicable", "N") == "Y"
            
            # Identify ICDS (Income Computation and Disclosure Standards) adjustments
            schedule_icds = data.get("ITR", {}).get("ITR6", {}).get("ScheduleICDS", {})
            total_icds_effect = schedule_icds.get("NetEffect", 0)
            
            extracted = {
                "pan": company_info.get("PAN"),
                "assessment_year": data.get("ITR", {}).get("ITR6", {}).get("Form_ITR6", {}).get("AssessmentYear"),
                "net_profit_declared_inr": profit_loss,
                "is_tax_audited": is_audited,
                "icds_adjustment_inr": total_icds_effect,
                "risk_flags": []
            }
            
            if total_icds_effect > (profit_loss * 0.1): # If ICDS adjustment > 10% of profit
                extracted["risk_flags"].append("High ICDS adjustment detected (potential profit management)")
                
            return extracted
            
        except Exception as e:
            logger.error(f"[ITRParser] Failed to parse ITR JSON: {e}")
            return {"error": str(e)}
