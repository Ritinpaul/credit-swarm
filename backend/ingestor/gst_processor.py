"""
GST Reconciliation Engine.
Cross-verifies GSTR-2A/2B against GSTR-3B to find mismatches and tax evasion signals.
"""
from typing import Dict, Any, List
import pandas as pd
from loguru import logger

class GSTProcessor:
    def __init__(self, mismatch_threshold_pct: float = 10.0, mismatch_threshold_abs: float = 100000.0):
        self.thresh_pct = mismatch_threshold_pct
        self.thresh_abs = mismatch_threshold_abs

    def reconcile_2a_3b(self, gstr_2a_data: List[Dict[str, Any]], gstr_3b_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compares input tax credit (ITC) claimed in 3B vs what is automatically populated in 2A.
        Returns a list of flagged mismatches.
        """
        logger.info("[GSTProcessor] Starting GSTR-2A vs 3B reconciliation")
        
        df_2a = pd.DataFrame(gstr_2a_data) # Expected columns: month, itc_available
        df_3b = pd.DataFrame(gstr_3b_data) # Expected columns: month, itc_claimed
        
        if df_2a.empty or df_3b.empty:
            logger.warning("[GSTProcessor] Missing GST data for reconciliation.")
            return {"status": "missing_data", "flags": []}
            
        merged = pd.merge(df_2a, df_3b, on="month", how="outer").fillna(0)
        
        flags = []
        total_mismatch = 0.0
        
        for _, row in merged.iterrows():
            month = row.get("month", "Unknown")
            available = float(row.get("itc_available", 0))
            claimed = float(row.get("itc_claimed", 0))
            
            diff_abs = claimed - available
            # If claimed > available, there is a risk of false ITC claim
            if diff_abs > 0:
                diff_pct = (diff_abs / available * 100) if available > 0 else 100.0
                
                if diff_pct >= self.thresh_pct or diff_abs >= self.thresh_abs:
                    flags.append({
                        "month": month,
                        "itc_claimed": claimed,
                        "gstr2a_available": available,
                        "excess_claim": diff_abs,
                        "variance_pct": round(diff_pct, 2)
                    })
                    total_mismatch += diff_abs
                    
        logger.info(f"[GSTProcessor] Found {len(flags)} months with mismatched ITC.")
        
        return {
            "status": "reconciled",
            "total_mismatch_inr": total_mismatch,
            "flags": flags,
            "risk_level": "RED" if len(flags) > 0 else "GREEN"
        }
        
    def extract_b2b_invoices(self, raw_gstr_data: Dict) -> List[Dict[str, str]]:
        """Parses B2B invoice arrays into a standard edge format for the knowledge graph."""
        edges = []
        # Mock logic. Real logic would traverse nested JSON.
        b2b = raw_gstr_data.get("b2b", [])
        for entry in b2b:
            supplier = entry.get("ctin") # Counter party TIN
            for inv in entry.get("inv", []):
                edges.append({
                    "supplier_gstin": supplier,
                    "buyer_gstin": raw_gstr_data.get("gstin"),
                    "invoice_val": float(inv.get("val", 0)),
                    "date": inv.get("idt")
                })
        return edges
