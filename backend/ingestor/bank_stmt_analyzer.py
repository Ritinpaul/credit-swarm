"""
Bank Statement Analyzer.
Focuses on round-tripping detection, bouncy cheque tracking, and UPI ID clustering.
"""
from typing import Dict, Any, List
import pandas as pd
from loguru import logger

class BankStatementAnalyzer:
    def __init__(self, round_trip_time_window_days: int = 3, round_trip_amount_tolerance: float = 0.05):
        self.time_window = round_trip_time_window_days
        self.amt_tolerance = round_trip_amount_tolerance
        
    def analyze_transactions(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze a dataframe of bank transactions.
        Requires columns: ['date', 'description', 'withdrawal', 'deposit', 'balance', 'upi_id']
        """
        logger.info(f"[BankAnalyzer] Analyzing {len(df)} transactions.")
        
        # 1. basic summary
        total_deposits = df['deposit'].sum()
        total_withdrawals = df['withdrawal'].sum()
        ending_balance = df['balance'].iloc[-1] if not df.empty else 0
        
        # 2. Bounce tracking (simple keyword heuristic)
        bounces = df[df['description'].str.contains('bounce|return|insufficient', case=False, na=False)]
        
        # 3. UPI Clustering (find highly active counter-parties via UPI IDs)
        if 'upi_id' in df.columns:
            upi_counts = df[df['upi_id'].notna()]['upi_id'].value_counts()
            top_upis = upi_counts.head(5).to_dict()
        else:
            top_upis = {}
            
        # 4. Round-Tripping Detection (Money comes in, similar money goes out shortly after)
        # Sort by date for time-window checks
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
        round_trips = self._detect_round_trips(df)
        
        return {
            "total_deposits": float(total_deposits),
            "total_withdrawals": float(total_withdrawals),
            "ending_balance": float(ending_balance),
            "bounce_count": int(len(bounces)),
            "top_upi_counterparties": top_upis,
            "suspected_round_trips": round_trips,
            "risk_level": "RED" if len(bounces) > 3 or round_trips else "GREEN"
        }

    def _detect_round_trips(self, df: pd.DataFrame) -> List[Dict]:
        """Looks for paired deposits and withdrawals of similar size within a short time window."""
        suspicious_pairs = []
        
        deposits = df[df['deposit'] > 0]
        withdrawals = df[df['withdrawal'] > 0]
        
        for _, dep in deposits.iterrows():
            dep_amt = dep['deposit']
            dep_date = dep['date']
            
            # Find withdrawals within time window
            window_end = dep_date + pd.Timedelta(days=self.time_window)
            recent_with = withdrawals[(withdrawals['date'] >= dep_date) & (withdrawals['date'] <= window_end)]
            
            for _, wd in recent_with.iterrows():
                wd_amt = wd['withdrawal']
                # Check if amounts match within tolerance
                if abs(dep_amt - wd_amt) / dep_amt <= self.amt_tolerance:
                    suspicious_pairs.append({
                        "deposit_date": str(dep_date),
                        "deposit_amt": dep_amt,
                        "deposit_desc": dep['description'],
                        "withdrawal_date": str(wd['date']),
                        "withdrawal_amt": wd_amt,
                        "withdrawal_desc": wd['description']
                    })
                    # prevent matching the same withdrawal multiple times (simple implementation)
                    break
                    
        return suspicious_pairs
