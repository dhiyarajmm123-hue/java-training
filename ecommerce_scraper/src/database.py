"""
E-Commerce Product Data Extraction and Analysis
Database Module (src/database.py)

This module handles connection and SQL operations for the SQLite database.
It defines database tables, runs migrations, handles data persistence with duplicate prevention,
and provides robust search, filtering, and sorting query operations.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import sqlite3
import logging
from datetime import datetime
from src.utils import DatabaseException

logger = logging.getLogger("ScraperApp.Database")

class DatabaseManager:
    """
    Manages SQLite database connections, table creation, inserting data,
    and querying records with search, filter, and sort capabilities.
    """
    
    def __init__(self, db_path: str):
        """
        Initializes the database manager with a target database file path.
        """
        self.db_path = db_path

    def _get_connection(self):
        """
        Establishes and returns an active connection to the SQLite database.
        Returns rows mapped as SQLite Row objects (allows dictionary-like access).
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enables column access by name
            return conn
        except sqlite3.Error as e:
            logger.error(f"Failed to connect to database at {self.db_path}: {e}")
            raise DatabaseException(f"Database connection error: {e}")

    def initialize_db(self):
        """
        Creates the products table if it does not already exist.
        Ensures the 'url' column is marked as UNIQUE to act as our deduplication key.
        """
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            price REAL NOT NULL,
            rating INTEGER NOT NULL,
            is_in_stock BOOLEAN NOT NULL,
            availability TEXT,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        # Create an index on price and rating for optimized search speeds
        create_index_price = "CREATE INDEX IF NOT EXISTS idx_products_price ON products(price);"
        create_index_rating = "CREATE INDEX IF NOT EXISTS idx_products_rating ON products(rating);"
        
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Execute database structures
            cursor.execute(create_table_sql)
            cursor.execute(create_index_price)
            cursor.execute(create_index_rating)
            conn.commit()
            logger.info("Database schema initialized successfully.")
            
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize database tables: {e}", exc_info=True)
            raise DatabaseException(f"Schema migration failed: {e}")
        finally:
            if conn:
                conn.close()

    def insert_products(self, products: list) -> int:
        """
        Inserts multiple product records into the database.
        Uses INSERT OR REPLACE to update prices or details if the product URL is already present.
        
        :param products: A list of product dictionaries.
        :return: The total number of rows inserted or updated.
        """
        if not products:
            logger.debug("No products provided for insertion.")
            return 0
            
        insert_sql = """
        INSERT OR REPLACE INTO products (title, url, price, rating, is_in_stock, availability, last_updated)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """
        
        conn = None
        rows_inserted = 0
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Prepare batch data structure
            batch_data = []
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for p in products:
                batch_data.append((
                    p["title"],
                    p["url"],
                    p["price"],
                    p["rating"],
                    1 if p["is_in_stock"] else 0,
                    p["availability"],
                    now_str
                ))
            
            # Execute database operation in batch
            cursor.executemany(insert_sql, batch_data)
            conn.commit()
            rows_inserted = cursor.rowcount
            logger.info(f"Database persist completed. {len(batch_data)} records processed (inserted/replaced).")
            return len(batch_data)
            
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Failed to batch insert records into the database: {e}", exc_info=True)
            raise DatabaseException(f"Write operation failed: {e}")
        finally:
            if conn:
                conn.close()

    def query_products(self, search_query: str = None, min_price: float = None, 
                       max_price: float = None, min_rating: int = None, 
                       sort_by: str = None, sort_order: str = "ASC") -> list:
        """
        Queries products from the database with dynamic filters and sorting.
        
        :param search_query: Case-insensitive search keyword for product titles.
        :param min_price: Minimum price filter limit.
        :param max_price: Maximum price filter limit.
        :param min_rating: Minimum star-rating (1 to 5).
        :param sort_by: Column to sort by ('price', 'rating', 'title').
        :param sort_order: Ordering direction ('ASC' or 'DESC').
        :return: List of sqlite3.Row objects representing matching records.
        """
        # Base SQL query
        sql = "SELECT id, title, url, price, rating, is_in_stock, availability, last_updated FROM products WHERE 1=1"
        params = []
        
        # 1. Apply Search Filter
        if search_query and search_query.strip():
            sql += " AND title LIKE ?"
            params.append(f"%{search_query.strip()}%")
            
        # 2. Apply Price Filters
        if min_price is not None:
            sql += " AND price >= ?"
            params.append(min_price)
        if max_price is not None:
            sql += " AND price <= ?"
            params.append(max_price)
            
        # 3. Apply Rating Filter
        if min_rating is not None and min_rating > 0:
            sql += " AND rating >= ?"
            params.append(min_rating)
            
        # 4. Apply Dynamic Sorting (preventing SQL Injection by validating allowed columns)
        allowed_sort_columns = {"price", "rating", "title"}
        allowed_sort_orders = {"ASC", "DESC"}
        
        if sort_by and sort_by.lower() in allowed_sort_columns:
            order = sort_order.upper() if sort_order.upper() in allowed_sort_orders else "ASC"
            sql += f" ORDER BY {sort_by.lower()} {order}"
        else:
            # Default sorting: newest records first
            sql += " ORDER BY id DESC"
            
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            
            # Convert SQLite rows into simple dictionary lists
            products_list = []
            for row in rows:
                products_list.append({
                    "id": row["id"],
                    "title": row["title"],
                    "url": row["url"],
                    "price": row["price"],
                    "rating": row["rating"],
                    "is_in_stock": bool(row["is_in_stock"]),
                    "availability": row["availability"],
                    "last_updated": row["last_updated"]
                })
            
            logger.debug(f"Query returned {len(products_list)} matches.")
            return products_list
            
        except sqlite3.Error as e:
            logger.error(f"Failed to query records from database: {e}", exc_info=True)
            raise DatabaseException(f"Read operation failed: {e}")
        finally:
            if conn:
                conn.close()

    def get_statistics(self) -> dict:
        """
        Computes fast summary statistics using direct SQL aggregation.
        
        :return: Dictionary containing min_price, max_price, avg_price, and total_count.
        """
        sql = "SELECT COUNT(*) as cnt, MIN(price) as min_p, MAX(price) as max_p, AVG(price) as avg_p FROM products;"
        
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(sql)
            row = cursor.fetchone()
            
            stats = {
                "total_count": row["cnt"] or 0,
                "min_price": round(row["min_p"], 2) if row["min_p"] is not None else 0.0,
                "max_price": round(row["max_p"], 2) if row["max_p"] is not None else 0.0,
                "avg_price": round(row["avg_p"], 2) if row["avg_p"] is not None else 0.0
            }
            logger.info(f"Database statistics computed: {stats}")
            return stats
            
        except sqlite3.Error as e:
            logger.error(f"Failed to query database summary statistics: {e}", exc_info=True)
            raise DatabaseException(f"Statistics aggregation failed: {e}")
        finally:
            if conn:
                conn.close()

    def clear_all(self):
        """
        Clears all records from the products table (useful for reset operations).
        """
        sql = "DELETE FROM products;"
        
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(sql)
            conn.commit()
            logger.info("Cleared all records from database table 'products'.")
        except sqlite3.Error as e:
            logger.error(f"Failed to clear products table: {e}", exc_info=True)
            raise DatabaseException(f"Delete operation failed: {e}")
        finally:
            if conn:
                conn.close()
