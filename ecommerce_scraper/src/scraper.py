"""
E-Commerce Product Data Extraction and Analysis
Scraper Module (src/scraper.py)

This module handles ethical HTTP requests to the target educational web scraping sandbox.
It is built with resilient features, including request retries, custom headers, connection pooling,
and polite delays to mimic human browsing behavior and prevent overloading the host server.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import time
import logging
import requests
from urllib.parse import urljoin
from src.utils import NetworkException

logger = logging.getLogger("ScraperApp.Scraper")

class EthicalScraper:
    """
    Handles robust and polite HTTP requests to retrieve HTML content.
    Uses connection pooling via requests.Session and respects server bounds.
    """
    
    def __init__(self, config: dict):
        """
        Initializes the scraper with settings from the config file.
        """
        scraper_config = config.get("scraper", {})
        self.base_url = scraper_config.get("base_url", "http://books.toscrape.com/")
        self.timeout = scraper_config.get("request_timeout", 15)
        self.max_retries = scraper_config.get("max_retries", 3)
        self.backoff_factor = scraper_config.get("backoff_factor", 2)
        
        # Initialize a requests session for connection reuse (performance enhancement)
        self.session = requests.Session()
        
        # Configure standard headers to look like a standard web browser
        self.session.headers.update({
            "User-Agent": scraper_config.get("user_agent", "Mozilla/5.0"),
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
        })

    def fetch_page_html(self, url: str) -> str:
        """
        Fetches the HTML content of a specific URL.
        Includes retry logic with exponential backoff for resilience.
        
        :param url: The absolute or relative target URL.
        :return: String containing the raw HTML response.
        :raises NetworkException: If page cannot be fetched after maximum retries.
        """
        # Resolve relative URLs to absolute URLs relative to the base website URL
        absolute_url = urljoin(self.base_url, url)
        logger.info(f"Initiating HTTP GET request: {absolute_url}")
        
        retries = 0
        while retries < self.max_retries:
            try:
                # Perform the HTTP GET request
                response = self.session.get(absolute_url, timeout=self.timeout)
                
                # Check if the server returned an error code (4xx or 5xx)
                response.raise_for_status()
                
                logger.debug(f"Successfully retrieved content from {absolute_url} (HTTP {response.status_code})")
                return response.text
                
            except requests.exceptions.HTTPError as http_err:
                logger.warning(f"HTTP error occurred: {http_err} - Status Code: {response.status_code}")
                # 404 is a client error, retrying won't help. Raise immediately.
                if response.status_code == 404:
                    raise NetworkException(f"Resource not found (404) at URL: {absolute_url}")
                
            except requests.exceptions.ConnectionError as conn_err:
                logger.warning(f"Connection error occurred: {conn_err} on attempt {retries + 1}")
                
            except requests.exceptions.Timeout as timeout_err:
                logger.warning(f"Request timeout occurred: {timeout_err} on attempt {retries + 1}")
                
            except requests.exceptions.RequestException as general_err:
                logger.warning(f"An unexpected request error occurred: {general_err} on attempt {retries + 1}")
            
            # Increment retry counter
            retries += 1
            if retries < self.max_retries:
                # Wait before retrying (exponential backoff)
                sleep_time = self.backoff_factor ** retries
                logger.info(f"Retrying in {sleep_time} seconds...")
                time.sleep(sleep_time)
                
        # If execution reaches here, all retries have failed
        logger.error(f"Failed to fetch page HTML after {self.max_retries} attempts for: {absolute_url}")
        raise NetworkException(f"Failed to fetch content from {absolute_url} after {self.max_retries} retries.")

    def close(self):
        """
        Properly closes the requests session resources.
        """
        self.session.close()
        logger.debug("Scraper session closed.")
