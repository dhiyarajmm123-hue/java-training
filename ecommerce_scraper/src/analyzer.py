"""
E-Commerce Product Data Extraction and Analysis
Analyzer Module (src/analyzer.py)

This module implements data analysis using Pandas and generates visualizations using Matplotlib.
It reads raw product records, computes descriptive statistics, and renders clean plots.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import os
import logging
import pandas as pd
import matplotlib.pyplot as plt
from src.utils import AnalyzerException

logger = logging.getLogger("ScraperApp.Analyzer")

class DataAnalyzer:
    """
    Performs data science operations on the scraped catalog.
    Calculates summary statistics and exports high-quality analytical charts.
    """

    def __init__(self, products_data: list):
        """
        Initializes the analyzer with a list of product dictionaries.
        Converts the raw dataset into a Pandas DataFrame for analysis.
        """
        if not products_data:
            logger.warning("Empty dataset passed to analyzer.")
            self.df = pd.DataFrame()
        else:
            self.df = pd.DataFrame(products_data)
            logger.debug(f"DataFrame loaded with {len(self.df)} product rows.")

    def run_full_analysis(self) -> dict:
        """
        Runs descriptive analysis on the dataset.
        
        :return: A dictionary containing metrics like mean, median, standard deviation, count, etc.
        """
        if self.df.empty:
            logger.warning("Attempted to analyze empty dataset.")
            return {"status": "No data available"}
            
        try:
            # 1. Price analysis
            mean_price = self.df["price"].mean()
            median_price = self.df["price"].median()
            std_price = self.df["price"].std()
            total_value = self.df["price"].sum()
            
            # 2. Rating analysis
            mean_rating = self.df["rating"].mean()
            
            # 3. Stock analysis
            stock_counts = self.df["is_in_stock"].value_counts().to_dict()
            in_stock_count = stock_counts.get(True, 0)
            out_of_stock_count = stock_counts.get(False, 0)
            
            # 4. Rating distribution (e.g. how many books have 1 star, 2 stars, etc.)
            rating_counts = self.df["rating"].value_counts().sort_index().to_dict()
            
            metrics = {
                "total_records": len(self.df),
                "price_mean": round(mean_price, 2),
                "price_median": round(median_price, 2),
                "price_std": round(std_price, 2) if not pd.isna(std_price) else 0.0,
                "price_sum": round(total_value, 2),
                "rating_mean": round(mean_rating, 2),
                "in_stock": in_stock_count,
                "out_of_stock": out_of_stock_count,
                "rating_distribution": rating_counts
            }
            logger.info("Pandas data analysis completed successfully.")
            return metrics
            
        except Exception as e:
            logger.error(f"Error during analysis execution: {e}", exc_info=True)
            raise AnalyzerException(f"Pandas analysis execution failed: {e}")

    def generate_charts(self, output_dir: str) -> dict:
        """
        Generates and saves Matplotlib charts to the specified directory.
        Creates:
        1. price_distribution.png: Histogram of book prices.
        2. rating_distribution.png: Bar chart of star ratings.
        
        :param output_dir: Directory where the charts will be saved.
        :return: Dictionary containing the file paths of the saved charts.
        """
        if self.df.empty:
            logger.warning("Cannot generate charts. DataFrame is empty.")
            raise AnalyzerException("Cannot generate visualizations for an empty dataset.")
            
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # File paths
            price_chart_path = os.path.join(output_dir, "price_distribution.png")
            rating_chart_path = os.path.join(output_dir, "rating_distribution.png")
            
            # ----------------------------------------------------
            # Chart 1: Price Distribution (Histogram)
            # ----------------------------------------------------
            plt.figure(figsize=(8, 5))
            # Set background color style
            plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
            
            # Render histogram bins
            plt.hist(self.df["price"], bins=15, color="#4A90E2", edgecolor="#357ABD", alpha=0.85)
            
            plt.title("Distribution of Product Prices", fontsize=14, fontweight="bold", pad=15)
            plt.xlabel("Price (GBP £)", fontsize=11, labelpad=10)
            plt.ylabel("Number of Products", fontsize=11, labelpad=10)
            plt.tight_layout()
            
            # Save chart file
            plt.savefig(price_chart_path, dpi=150)
            plt.close() # Clean up memory
            logger.debug(f"Saved price histogram to {price_chart_path}")
            
            # ----------------------------------------------------
            # Chart 2: Rating Distribution (Bar Chart)
            # ----------------------------------------------------
            plt.figure(figsize=(8, 5))
            
            # Calculate counts for ratings 1-5 to guarantee they all appear in order
            ratings_series = self.df["rating"]
            rating_counts = [ratings_series.eq(i).sum() for i in range(1, 6)]
            rating_labels = ["1 Star", "2 Stars", "3 Stars", "4 Stars", "5 Stars"]
            
            colors = ["#E74C3C", "#E67E22", "#F1C40F", "#2ECC71", "#27AE60"] # Soft gradient from red to green
            
            plt.bar(rating_labels, rating_counts, color=colors, edgecolor="#7F8C8D", width=0.6, alpha=0.9)
            
            plt.title("Product Count by Star Rating", fontsize=14, fontweight="bold", pad=15)
            plt.xlabel("Star Rating", fontsize=11, labelpad=10)
            plt.ylabel("Number of Products", fontsize=11, labelpad=10)
            
            # Add text labels on top of bars
            for idx, val in enumerate(rating_counts):
                plt.text(idx, val + 0.2, str(val), ha="center", va="bottom", fontweight="bold", color="#2C3E50")
                
            plt.tight_layout()
            plt.savefig(rating_chart_path, dpi=150)
            plt.close()
            logger.debug(f"Saved rating distribution bar chart to {rating_chart_path}")
            
            return {
                "price_chart": price_chart_path,
                "rating_chart": rating_chart_path
            }
            
        except Exception as e:
            logger.error(f"Error generating charts via Matplotlib: {e}", exc_info=True)
            raise AnalyzerException(f"Matplotlib chart generation failed: {e}")
