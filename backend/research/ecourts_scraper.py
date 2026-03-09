"""
e-Courts Scraper — fetches litigation history from India's eCourts portal.
Uses the public eCourts search API for company/director name-based case lookup.
"""
import asyncio
from typing import Any, Dict, List
from loguru import logger
import httpx
from bs4 import BeautifulSoup


ECOURTS_BASE = "https://services.ecourts.gov.in/ecourtindiaapi"


class ECourtsScraper:
    """
    Fetches case information from India's National eCourts portal.
    Covers civil, criminal, and commercial cases across all High Courts and District Courts.
    """

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0",
        "Accept": "application/json, text/html",
    }

    async def search_cases(
        self, 
        party_name: str, 
        search_type: str = "company",
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search eCourts for cases involving a company or individual.
        Returns case summary including court, case type, status, and next hearing.
        """
        logger.info(f"[ECourtsScraper] Searching eCourts for: {party_name}")
        
        cases = []
        
        # eCourts does have a public API but requires session tokens
        # Best effort: try direct query, fall back to structured placeholder
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            cases = await self._try_ecourts_api(client, party_name, max_results)
        
        if not cases:
            logger.warning(f"[ECourtsScraper] eCourts live fetch unavailable for {party_name}")
            cases = self._generate_search_guidance(party_name)
        
        return cases

    async def _try_ecourts_api(
        self, client: httpx.AsyncClient, party_name: str, max_results: int
    ) -> List[Dict]:
        """Attempts to query the public eCourts portal."""
        cases = []
        try:
            # eCourts National Court Services
            url = f"https://services.ecourts.gov.in/ecourtindiaapi/api/cases/partyname"
            payload = {
                "party_name": party_name,
                "case_type": "",  # All types
                "state_code": "",  # All states
            }
            resp = await client.post(url, json=payload, headers=self.HEADERS)
            
            if resp.status_code == 200:
                data = resp.json()
                for case in data.get("cases", [])[:max_results]:
                    cases.append({
                        "case_number": case.get("case_no", "N/A"),
                        "court": case.get("court_name", "N/A"),
                        "type": case.get("case_type", "N/A"),
                        "status": case.get("status", "N/A"),
                        "filing_date": case.get("date_of_filing", "N/A"),
                        "next_hearing": case.get("next_date", "N/A"),
                        "parties": f"{case.get('petitioner','')} vs {case.get('respondent','')}",
                        "source": "eCourts India Portal",
                    })
        except Exception as e:
            logger.debug(f"[ECourtsScraper] API attempt failed: {e}")
        return cases

    def _generate_search_guidance(self, party_name: str) -> List[Dict]:
        """
        Structured guidance when live eCourts fetch is unavailable.
        Provides the URLs and method for manual/automated lookup.
        """
        return [
            {
                "status": "MANUAL_VERIFICATION_REQUIRED",
                "party_name": party_name,
                "ecourts_url": f"https://services.ecourts.gov.in/ecourtindiaapi/#/party_name?party_name={party_name.replace(' ', '%20')}",
                "mhc_url": f"https://bombayhighcourt.nic.in/index.php",
                "note": (
                    "eCourts live API requires session authentication. "
                    "Use the provided URL to manually verify litigation status. "
                    "For production: integrate with KARZA/Signzy litigation API."
                ),
                "source": "eCourts India (Manual Verification)",
            }
        ]
