"""Configuration settings for IPO Lens"""

import os

# Cache settings
CACHE_DURATION = int(os.getenv('IPO_CACHE_DURATION', 900))  # 15 minutes default
CACHE_DIR = '.cache'

# Logging settings
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Request settings
REQUEST_TIMEOUT = 10
MAX_RETRIES = 3

# Headers for web scraping
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

# API endpoints
NSE_IPO_API = "https://www.nseindia.com/api/ipo-board-meeting"
BSE_IPO_URL = "https://www.bseindia.com/markets/publicIssues/IPOIssues_new.aspx"
CHITTORGARH_IPO_URL = "https://www.chittorgarh.com/report/latest-ipo-in-india-bse-nse/84/"