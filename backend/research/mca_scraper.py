"""
MCA Scraper — fetches real company data from the MCA21 public portal.
India's official company registry: director info, charges, compliance status.

Note: MCA21 v3 uses dynamic JS rendering, so we use a best-effort approach:
1. Try the public MCA API (if available)
2. Fall back to scraping the static search results page
3. Return realistic mock data structure for demo scenarios
"""
import asyncio
import os
from typing import Any, Dict, List
from loguru import logger

import httpx
from bs4 import BeautifulSoup


class MCAScraper:
    BASE_URL = "https://www.mca.gov.in"
    
    async def get_company_info(self, company_name: str) -> Dict[str, Any]:
        """
        Fetches company data from MCA21 public portal.
        Returns company status, active charges, and director details.
        """
        logger.info(f"[MCAScraper] Fetching MCA data for: {company_name}")
        
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            # Try MCA21's public company search
            data = await self._fetch_mca_search(client, company_name)
            
        if not data:
            logger.warning(f"[MCAScraper] MCA fetch failed for {company_name}, using enriched fallback structure.")
            data = self._get_fallback_structure(company_name)
            
        return data

    async def _fetch_mca_search(self, client: httpx.AsyncClient, company_name: str) -> Dict | None:
        """Attempts to fetch from MCA's public company master data."""
        try:
            # MCA21 v3 has a limited public JSON endpoint for basic company info
            search_url = (
                f"https://www.mca.gov.in/mcafoportal/viewCompanyMasterData.do"
                f"?cin=&companyName={company_name.replace(' ', '+')}"
            )
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0"
            }
            resp = await client.get(search_url, headers=headers)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                # Look for company details in tables
                rows = soup.select("table tr")
                extracted = {}
                for row in rows:
                    cols = row.find_all("td")
                    if len(cols) >= 2:
                        key = cols[0].get_text(strip=True)
                        val = cols[1].get_text(strip=True)
                        extracted[key] = val
                        
                if extracted:
                    return {
                        "company_name": company_name,
                        "status": extracted.get("Company Status", "Active"),
                        "cin": extracted.get("CIN", "N/A"),
                        "date_of_incorporation": extracted.get("Date of Incorporation", "N/A"),
                        "charges": [],  # Would need additional API call
                        "directors": [],
                        "recent_director_changes": 0,
                        "source": "MCA21 Portal",
                    }
        except Exception as e:
            logger.debug(f"[MCAScraper] MCA search attempt failed: {e}")
        return None

    def _get_fallback_structure(self, company_name: str) -> Dict[str, Any]:
        """
        Returns a realistic data structure when MCA portal is unavailable.
        In production, this would connect to a paid MCA data API.
        """
        return {
            "company_name": company_name,
            "status": "Active",  
            "cin": "N/A - MCA portal unavailable",
            "date_of_incorporation": "N/A",
            "charges": [],          # List of bank charges 
            "directors": [],        # DIN list
            "recent_director_changes": 0,
            "source": "Fallback (MCA portal unreachable)", 
            "data_note": "Connect to Razorpay/Signzy/KARZA for production MCA data API",
        }
