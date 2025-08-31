import requests
import requests_cache
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential
from typing import List
import logging
from ipolens.models import IPO
from ipolens.config import (
    CACHE_DURATION, DEFAULT_HEADERS, REQUEST_TIMEOUT, MAX_RETRIES,
    NSE_IPO_API, BSE_IPO_URL, CHITTORGARH_IPO_URL, LOG_LEVEL
)

# Configure logging
logging.basicConfig(level=getattr(logging, LOG_LEVEL))
logger = logging.getLogger(__name__)

requests_cache.install_cache('ipo_cache', expire_after=CACHE_DURATION)

@retry(stop=stop_after_attempt(MAX_RETRIES), wait=wait_exponential(multiplier=1, min=2, max=10))
def fetch_nse_ipos() -> List[IPO]:
    headers = {**DEFAULT_HEADERS, "Referer": "https://www.nseindia.com/"}
    r = requests.get(NSE_IPO_API, headers=headers, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    data = r.json().get("data", [])
    ipos = []
    for item in data:
        ipos.append(IPO(
            name=item.get("symbol") or item.get("companyName", "Unknown"),
            exchange="NSE",
            open_date=item.get("openDate", ""),
            close_date=item.get("closeDate", ""),
            price_band=item.get("priceBand", None),
            lot_size=str(item.get("marketLot")) if item.get("marketLot") else None,
            issue_size=item.get("issueSize", None),
        ))
    return ipos

@retry(stop=stop_after_attempt(MAX_RETRIES), wait=wait_exponential(multiplier=1, min=2, max=10))
def fetch_bse_ipos() -> List[IPO]:
    r = requests.get(BSE_IPO_URL, headers=DEFAULT_HEADERS, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    ipos = []
    rows = soup.select("table tr")
    for row in rows[1:]:
        cols = [c.get_text(strip=True) for c in row.find_all("td")]
        if len(cols) >= 4:
            ipos.append(IPO(
                name=cols[0],
                exchange="BSE",
                open_date=cols[1],
                close_date=cols[2],
                price_band=cols[3] if len(cols) > 3 else None,
            ))
    return ipos

@retry(stop=stop_after_attempt(MAX_RETRIES), wait=wait_exponential(multiplier=1, min=2, max=10))
def fetch_chittorgarh_ipos() -> List[IPO]:
    r = requests.get(CHITTORGARH_IPO_URL, headers=DEFAULT_HEADERS, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    table = soup.find("table")
    ipos = []
    if not table:
        return ipos
    for row in table.find_all("tr")[1:]:
        cols = [c.get_text(strip=True) for c in row.find_all("td")]
        if len(cols) >= 6:
            ipos.append(IPO(
                name=cols[0],
                exchange="NSE/BSE",
                open_date=cols[2],
                close_date=cols[3],
                price_band=cols[4],
                issue_size=cols[5]
            ))
    return ipos

def get_ipos(source: str = "all") -> List[IPO]:
    results = []
    
    if source in ("nse", "all"):
        try:
            nse_ipos = fetch_nse_ipos()
            results.extend(nse_ipos)
            logger.info(f"Fetched {len(nse_ipos)} IPOs from NSE")
        except Exception as e:
            logger.warning(f"Failed to fetch NSE IPOs: {e}")
    
    if source in ("bse", "all"):
        try:
            bse_ipos = fetch_bse_ipos()
            results.extend(bse_ipos)
            logger.info(f"Fetched {len(bse_ipos)} IPOs from BSE")
        except Exception as e:
            logger.warning(f"Failed to fetch BSE IPOs: {e}")
    
    if source in ("chittorgarh", "all"):
        try:
            chittorgarh_ipos = fetch_chittorgarh_ipos()
            results.extend(chittorgarh_ipos)
            logger.info(f"Fetched {len(chittorgarh_ipos)} IPOs from Chittorgarh")
        except Exception as e:
            logger.warning(f"Failed to fetch Chittorgarh IPOs: {e}")
    
    logger.info(f"Total IPOs fetched: {len(results)}")
    return results
