"""
RBI Circular Parser — fetches and parses regulatory circulars from the RBI website.
Used by the Conditions Agent to identify sector-level regulatory risks.
"""
import asyncio
import re
from typing import Any, Dict, List
from loguru import logger
import httpx
from bs4 import BeautifulSoup


RBI_NOTIFICATIONS_URL = "https://www.rbi.org.in/Scripts/NotificationUser.aspx"
RBI_BASE = "https://www.rbi.org.in"


class RBICircularParser:
    
    async def get_recent_circulars(self, keyword: str = "", max_results: int = 10) -> List[Dict[str, Any]]:
        """
        Fetches recent RBI circulars, optionally filtered by keyword.
        Returns list of {title, url, date, summary}
        """
        logger.info(f"[RBIParser] Fetching RBI circulars. Keyword: '{keyword}'")
        
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
            circulars = await self._scrape_rbi_notifications(client, keyword, max_results)
            
        logger.info(f"[RBIParser] Found {len(circulars)} circulars matching '{keyword}'")
        return circulars

    async def _scrape_rbi_notifications(self, client: httpx.AsyncClient, keyword: str, max_results: int) -> List[Dict]:
        """Scrapes RBI's notifications page (real public data)."""
        circulars = []
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            resp = await client.get(RBI_NOTIFICATIONS_URL, headers=headers)
            soup = BeautifulSoup(resp.text, "html.parser")
            
            # RBI lists circulars in a table — find all rows with links
            rows = soup.select("table tr")
            for row in rows:
                cells = row.find_all("td")
                if len(cells) >= 2:
                    link_tag = cells[0].find("a") or cells[1].find("a")
                    if link_tag:
                        title = link_tag.get_text(strip=True)
                        href  = link_tag.get("href", "")
                        
                        # Filter by keyword if provided
                        if keyword and keyword.lower() not in title.lower():
                            continue
                            
                        if not href.startswith("http"):
                            href = RBI_BASE + href
                            
                        date_text = ""
                        for cell in cells:
                            text = cell.get_text(strip=True)
                            if re.match(r'\d{2}[- /]\d{2}[- /]\d{4}', text):
                                date_text = text
                                break
                                
                        circulars.append({
                            "title": title,
                            "url": href,
                            "date": date_text,
                            "source": "RBI"
                        })
                        
                        if len(circulars) >= max_results:
                            break
                            
        except Exception as e:
            logger.warning(f"[RBIParser] Scraping failed: {e}")
            
        return circulars
