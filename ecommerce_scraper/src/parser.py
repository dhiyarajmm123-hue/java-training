"""
E-Commerce Product Data Extraction and Analysis
Parser Module (src/parser.py)

This module parses the raw HTML pages from the target site using BeautifulSoup.
It extracts specific product properties, converts text ratings into numbers, sanitizes currency values,
and verifies data integrity to prepare the output for database storage.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import re
import logging
from bs4 import BeautifulSoup
from src.utils import ParserException

logger = logging.getLogger("ScraperApp.Parser")

class ProductParser:
    """
    Parses e-commerce pages using BeautifulSoup.
    Transforms raw HTML tags into structured, typed data dictionaries.
    """
    
    # Dictionary to map textual star-rating class names to integers
    RATING_MAP = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5
    }

    @staticmethod
    def parse_products_page(html_content: str) -> list:
        """
        Parses a page containing a list of products.
        Looks for elements matching the class '.product_pod' and extracts book details.
        
        :param html_content: HTML document as a string.
        :return: A list of dicts, each representing a product.
        """
        if not html_content:
            logger.warning("Empty HTML content passed to parser.")
            return []
            
        soup = BeautifulSoup(html_content, "html.parser")
        product_pods = soup.select("article.product_pod")
        logger.info(f"Located {len(product_pods)} raw product containers on the page.")
        
        parsed_products = []
        for pod in product_pods:
            try:
                product_data = ProductParser.extract_single_product(pod)
                if ProductParser.validate_product(product_data):
                    parsed_products.append(product_data)
                else:
                    logger.warning(f"Product validation failed for data: {product_data}")
            except Exception as e:
                logger.error(f"Error parsing individual product block: {e}", exc_info=True)
                # Continue parsing other products on the page rather than raising error
                continue
                
        return parsed_products

    @staticmethod
    def extract_single_product(pod_element) -> dict:
        """
        Extracts details from a single BeautifulSoup product node (article.product_pod).
        
        :param pod_element: BeautifulSoup element for a single product.
        :return: Structured product dictionary.
        """
        # 1. Extract Title (located in the title attribute of the anchor tag inside the h3 header)
        title_anchor = pod_element.select_one("h3 > a")
        title = title_anchor["title"].strip() if title_anchor and title_anchor.has_attr("title") else None
        if not title and title_anchor:
            title = title_anchor.text.strip()
            
        # 2. Extract relative product link
        product_url = title_anchor["href"].strip() if title_anchor and title_anchor.has_attr("href") else None
        
        # 3. Extract Price and clean currency markers
        price_elem = pod_element.select_one("p.price_color")
        price_val = None
        if price_elem:
            price_text = price_elem.text.strip()
            # Regular expression to extract the numeric price (digits and decimals)
            numeric_match = re.search(r"\d+\.\d+", price_text)
            if numeric_match:
                price_val = float(numeric_match.group())
                
        # 4. Extract Rating from star-rating class name
        rating_elem = pod_element.select_one("p.star-rating")
        rating_val = 0
        if rating_elem:
            # The class name is e.g. ['star-rating', 'Three']
            classes = rating_elem.get("class", [])
            for cls in classes:
                cls_lower = cls.lower()
                if cls_lower in ProductParser.RATING_MAP:
                    rating_val = ProductParser.RATING_MAP[cls_lower]
                    break

        # 5. Extract stock availability status
        avail_elem = pod_element.select_one("p.instock.availability")
        is_in_stock = False
        availability_text = "Out of stock"
        if avail_elem:
            availability_text = avail_elem.text.strip()
            # If the text contains "In stock", mark as available
            if "in stock" in availability_text.lower():
                is_in_stock = True

        # Assemble and return the cleaned product record
        return {
            "title": title,
            "url": product_url,
            "price": price_val,
            "rating": rating_val,
            "is_in_stock": is_in_stock,
            "availability": availability_text
        }

    @staticmethod
    def validate_product(product: dict) -> bool:
        """
        Validates the parsed product dictionary.
        
        :param product: Dictionary containing product details.
        :return: True if the product is valid, False otherwise.
        """
        # Ensure name and price exist and are valid types
        if not product.get("title"):
            logger.debug("Validation Failed: Product title is missing.")
            return False
            
        if product.get("price") is None:
            logger.debug(f"Validation Failed: Price is missing for product: {product.get('title')}")
            return False
            
        if not isinstance(product.get("price"), (int, float)) or product["price"] < 0:
            logger.debug(f"Validation Failed: Invalid price value '{product.get('price')}'")
            return False
            
        if not isinstance(product.get("rating"), int) or not (0 <= product["rating"] <= 5):
            logger.debug(f"Validation Failed: Invalid rating '{product.get('rating')}'")
            return False
            
        return True

    @staticmethod
    def check_next_page(html_content: str) -> str:
        """
        Inspects the pagination bar to see if a 'Next' page button exists.
        
        :param html_content: HTML document as a string.
        :return: The relative URL of the next page if present, otherwise None.
        """
        if not html_content:
            return None
            
        soup = BeautifulSoup(html_content, "html.parser")
        next_button = soup.select_one("li.next > a")
        
        if next_button and next_button.has_attr("href"):
            next_url = next_button["href"].strip()
            logger.debug(f"Next page link located: {next_url}")
            return next_url
            
        logger.debug("No 'Next' page link found on this page.")
        return None
