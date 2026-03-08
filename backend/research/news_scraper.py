"""
News Scraper — pulls real articles from Economic Times, Mint, and Business Standard.
Used by Optimist and Pessimist agents to ground their findings in real news.
"""
import asyncio
import os
from typing import Any, Dict, List, Optional
from loguru import logger

import httpx
from bs4 import BeautifulSoup


class NewsScraper:
    """Fetches real news from public Indian business news outlets."""

    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )

    SOURCES = {
        "economictimes": {
            "search_url": "https://economictimes.indiatimes.com/searchresult.cms?query={query}&starttime=&endtime=&type=2",
            "article_selector": "article.eachStory",
            "title_selector": "h3.eachStory__title",
            "link_selector": "a",
        },
        "livemint": {
            "search_url": "https://www.livemint.com/Search/Link/Keyword/{query}",
            "article_selector": "div.listingNew li",
            "title_selector": "h2",
            "link_selector": "a",
        }
    }

    async def search_news(
        self, company_name: str, sentiment: Optional[str] = None, max_results: int = 8
    ) -> List[Dict[str, Any]]:
        """
        Fetches genuine news articles about a company from multiple Indian business news sites.
        :param sentiment: 'positive' adds growth/profit keywords, 'negative' adds fraud/loss keywords
        """
        query = company_name.replace(" ", "+")
        if sentiment == "positive":
            query += "+revenue+growth+profit"
        elif sentiment == "negative":
            query += "+fraud+loss+litigation+NPA+default"

        all_articles = []
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            tasks = [
                self._scrape_et(client, company_name, sentiment),
                self._google_news_fallback(client, company_name, sentiment),
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for result in results:
                if isinstance(result, list):
                    all_articles.extend(result)

        deduplicated = {a["title"]: a for a in all_articles}.values()
        ordered = list(deduplicated)[:max_results]
        logger.info(f"[NewsScraper] Found {len(ordered)} articles for '{company_name}'")
        return ordered

    async def _scrape_et(self, client: httpx.AsyncClient, company: str, sentiment: str) -> List[Dict]:
        """Scrape Economic Times search results."""
        query = f"{company} {'+fraud+default' if sentiment == 'negative' else '+growth+profit'}"
        url = f"https://economictimes.indiatimes.com/searchresult.cms?query={query.replace(' ', '+')}"
        articles = []
        try:
            headers = {"User-Agent": self.USER_AGENT}
            resp = await client.get(url, headers=headers)
            soup = BeautifulSoup(resp.text, "html.parser")
            stories = soup.select("div.eachStory")[:5]
            for s in stories:
                title_tag = s.select_one("h3") or s.select_one("h2")
                link_tag  = s.select_one("a")
                if title_tag and link_tag:
                    href = link_tag.get("href", "")
                    if not href.startswith("http"):
                        href = "https://economictimes.indiatimes.com" + href
                    articles.append({"title": title_tag.get_text(strip=True), "url": href, "source": "Economic Times"})
        except Exception as e:
            logger.warning(f"[NewsScraper] ET scrape failed: {e}")
        return articles

    async def _google_news_fallback(self, client: httpx.AsyncClient, company: str, sentiment: str) -> List[Dict]:
        """Uses Google News RSS feed as a reliable fallback for real articles."""
        query = f"{company} India {'+fraud' if sentiment == 'negative' else '+growth'}"
        rss_url = f"https://news.google.com/rss/search?q={query.replace(' ', '+')}&hl=en-IN&gl=IN&ceid=IN:en"
        articles = []
        try:
            resp = await client.get(rss_url, headers={"User-Agent": self.USER_AGENT})
            soup = BeautifulSoup(resp.content, "xml")
            items = soup.find_all("item")[:5]
            for item in items:
                title = item.find("title")
                link  = item.find("link")
                if title and link:
                    articles.append({
                        "title": title.get_text(strip=True),
                        "url": link.get_text(strip=True),
                        "source": "Google News"
                    })
        except Exception as e:
            logger.warning(f"[NewsScraper] Google News fallback failed: {e}")
        return articles
