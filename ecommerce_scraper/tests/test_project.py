"""
E-Commerce Product Data Extraction and Analysis
Unit Test Suite (tests/test_project.py)

This module executes automated unit tests for the scraper, parser, database,
and analyzer modules using Python's unittest module and mock fixtures.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import unittest
from unittest.mock import patch, MagicMock
import sqlite3
import pandas as pd

# Import system modules under test
from src.parser import ProductParser
from src.database import DatabaseManager
from src.analyzer import DataAnalyzer
from src.utils import NetworkException, DatabaseException, AnalyzerException

class TestProductParser(unittest.TestCase):
    """
    Unit tests for checking ProductParser operations.
    """
    
    def setUp(self):
        # Sample HTML block representing a single book container from books.toscrape.com
        self.sample_html = """
        <article class="product_pod">
            <div class="image_container">
                <a href="catalogue/a-light-in-the-attic_1000/index.html">
                    <img src="media/cache/2c/da/2cdad67c44b002e7ede0d56117593E.jpg" alt="A Light in the Attic" class="thumbnail">
                </a>
            </div>
            <p class="star-rating Three"></p>
            <h3><a href="catalogue/a-light-in-the-attic_1000/index.html" title="A Light in the Attic">A Light in the ...</a></h3>
            <div class="product_price">
                <p class="price_color">£51.77</p>
                <p class="instock availability">
                    <i class="icon-ok"></i> In stock
                </p>
            </div>
        </article>
        """

    def test_parse_single_product_success(self):
        """Tests successful extraction of fields from standard product pod markup."""
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(self.sample_html, "html.parser")
        pod = soup.select_one("article.product_pod")
        
        data = ProductParser.extract_single_product(pod)
        
        self.assertEqual(data["title"], "A Light in the Attic")
        self.assertEqual(data["price"], 51.77)
        self.assertEqual(data["rating"], 3)
        self.assertTrue(data["is_in_stock"])
        self.assertEqual(data["url"], "catalogue/a-light-in-the-attic_1000/index.html")

    def test_product_validation(self):
        """Tests that validator identifies valid and invalid product details."""
        valid_prod = {"title": "Test Book", "price": 10.99, "rating": 4, "url": "test.html"}
        invalid_title = {"title": "", "price": 10.99, "rating": 4, "url": "test.html"}
        invalid_price = {"title": "Test Book", "price": -5.00, "rating": 4, "url": "test.html"}
        invalid_rating = {"title": "Test Book", "price": 10.99, "rating": 6, "url": "test.html"}
        
        self.assertTrue(ProductParser.validate_product(valid_prod))
        self.assertFalse(ProductParser.validate_product(invalid_title))
        self.assertFalse(ProductParser.validate_product(invalid_price))
        self.assertFalse(ProductParser.validate_product(invalid_rating))


class TestDatabaseManager(unittest.TestCase):
    """
    Unit tests for database persistence operations.
    Uses an SQLite in-memory database (:memory:) for isolated testing.
    """
    
    def setUp(self):
        # Create an in-memory database instance
        self.db = DatabaseManager(":memory:")
        self.db.initialize_db()
        
        self.sample_products = [
            {"title": "Book A", "price": 20.00, "rating": 5, "is_in_stock": True, "availability": "In stock", "url": "a.html"},
            {"title": "Book B", "price": 15.50, "rating": 2, "is_in_stock": False, "availability": "Out of stock", "url": "b.html"},
            {"title": "Book C", "price": 45.00, "rating": 4, "is_in_stock": True, "availability": "In stock", "url": "c.html"}
        ]

    def test_database_insert_and_query_all(self):
        """Tests that insertion and standard querying returns expected records."""
        self.db.insert_products(self.sample_products)
        results = self.db.query_products()
        
        # Verify count (default query orders newest/last-inserted first)
        self.assertEqual(len(results), 3)
        self.assertEqual(results[0]["title"], "Book C")

    def test_database_duplicate_conflict_resolution(self):
        """Tests that inserting product with same URL replaces/updates database record."""
        # Insert initial data
        self.db.insert_products(self.sample_products[:1]) # Book A
        
        # Insert book with matching URL but updated price and rating
        updated_book = [
            {"title": "Book A Updated", "price": 18.00, "rating": 4, "is_in_stock": True, "availability": "In stock", "url": "a.html"}
        ]
        self.db.insert_products(updated_book)
        
        results = self.db.query_products()
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["title"], "Book A Updated")
        self.assertEqual(results[0]["price"], 18.00)

    def test_database_filtering_and_sorting(self):
        """Tests SQL generation and query filters (price caps, keyword searches)."""
        self.db.insert_products(self.sample_products)
        
        # Test Price filtering (£10 to £25)
        filtered = self.db.query_products(min_price=10.00, max_price=25.00)
        self.assertEqual(len(filtered), 2)  # Book A (£20) and Book B (£15.5)
        
        # Test Search filtering
        searched = self.db.query_products(search_query="Book B")
        self.assertEqual(len(searched), 1)
        self.assertEqual(searched[0]["title"], "Book B")
        
        # Test rating filtering
        highly_rated = self.db.query_products(min_rating=4)
        self.assertEqual(len(highly_rated), 2)  # Book A (5) and Book C (4)


class TestDataAnalyzer(unittest.TestCase):
    """
    Unit tests for Pandas data analysis calculations.
    """
    
    def test_analysis_aggregations(self):
        """Tests calculation accuracy for averages, totals, and counts."""
        products = [
            {"price": 10.00, "rating": 3, "is_in_stock": True},
            {"price": 20.00, "rating": 5, "is_in_stock": True},
            {"price": 30.00, "rating": 1, "is_in_stock": False}
        ]
        
        analyzer = DataAnalyzer(products)
        metrics = analyzer.run_full_analysis()
        
        self.assertEqual(metrics["total_records"], 3)
        self.assertEqual(metrics["price_mean"], 20.00)
        self.assertEqual(metrics["price_median"], 20.00)
        self.assertEqual(metrics["price_std"], 10.00)
        self.assertEqual(metrics["price_sum"], 60.00)
        self.assertEqual(metrics["rating_mean"], 3.00)
        self.assertEqual(metrics["in_stock"], 2)
        self.assertEqual(metrics["out_of_stock"], 1)

if __name__ == "__main__":
    unittest.main()
