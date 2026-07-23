"""
E-Commerce Product Data Extraction and Analysis
Exporter Module (src/exporter.py)

This module handles exporting scraped product records into user-friendly formats: CSV and Microsoft Excel.
It applies clean styling patterns, handles character encodings, and adjusts worksheet spacing automatically.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import os
import csv
import logging
import pandas as pd
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from src.utils import ExporterException

logger = logging.getLogger("ScraperApp.Exporter")

class DataExporter:
    """
    Exports product records to CSV and Excel spreadsheet files.
    """
    
    @staticmethod
    def export_to_csv(products_data: list, file_path: str):
        """
        Exports a list of product dictionaries to a CSV file.
        
        :param products_data: List of product dictionaries.
        :param file_path: Target path for the output CSV.
        """
        if not products_data:
            logger.warning("No data provided to export to CSV.")
            raise ExporterException("Cannot export empty product data to CSV.")
            
        try:
            # Create target folder if it doesn't exist
            dir_name = os.path.dirname(file_path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
                
            # UTF-8-SIG encoding is used to add a Byte Order Mark (BOM).
            # This ensures Excel displays special characters (like currency symbols or quotes) correctly in CSV.
            with open(file_path, mode="w", newline="", encoding="utf-8-sig") as csv_file:
                # Use headers from the first dictionary keys
                fieldnames = ["title", "price", "rating", "is_in_stock", "availability", "url"]
                
                writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
                writer.writeheader()
                
                for product in products_data:
                    # Filter keys to match our standard fieldnames
                    filtered_product = {key: product.get(key, "") for key in fieldnames}
                    writer.writerow(filtered_product)
                    
            logger.info(f"Successfully exported {len(products_data)} records to CSV at: {file_path}")
            
        except Exception as e:
            logger.error(f"Error exporting data to CSV: {e}", exc_info=True)
            raise ExporterException(f"Failed to generate CSV export: {e}")

    @staticmethod
    def export_to_excel(products_data: list, file_path: str):
        """
        Exports a list of product dictionaries to an Excel spreadsheet (.xlsx).
        Applies aesthetic formatting and auto-fits columns.
        
        :param products_data: List of product dictionaries.
        :param file_path: Target path for the output Excel file.
        """
        if not products_data:
            logger.warning("No data provided to export to Excel.")
            raise ExporterException("Cannot export empty product data to Excel.")
            
        try:
            # Create target folder if it doesn't exist
            dir_name = os.path.dirname(file_path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
                
            # 1. Convert data to a Pandas DataFrame
            df = pd.DataFrame(products_data)
            
            # Reorder columns for logical representation
            column_order = ["title", "price", "rating", "is_in_stock", "availability", "url"]
            # Keep only the columns that actually exist in the data
            column_order = [col for col in column_order if col in df.columns]
            df = df[column_order]
            
            # Capitalize column names for presentation
            df.columns = [col.replace("_", " ").title() for col in df.columns]
            
            # 2. Write to Excel using openpyxl writer engine
            with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Product Catalog")
                
                # Get the active worksheet to apply styling
                workbook = writer.book
                worksheet = writer.sheets["Product Catalog"]
                
                # 3. Apply professional styles
                # Soft slate blue header fill, bold white text
                header_fill = PatternFill(start_color="3B5998", end_color="3B5998", fill_type="solid")
                header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
                header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                
                # Format headers
                for col_idx in range(1, len(df.columns) + 1):
                    cell = worksheet.cell(row=1, column=col_idx)
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = header_alignment
                
                # Freeze the first row so headers remain visible when scrolling
                worksheet.freeze_panes = "A2"
                
                # Format Price column (assuming column name is 'Price')
                # Let's locate the 'Price' column index (1-based)
                price_col_idx = None
                for idx, col_name in enumerate(df.columns, start=1):
                    if col_name == "Price":
                        price_col_idx = idx
                        break
                
                if price_col_idx:
                    # Format prices as currency (e.g. £0.00)
                    for row in range(2, len(df) + 2):
                        cell = worksheet.cell(row=row, column=price_col_idx)
                        cell.number_format = '"£"#,##0.00'
                        
                # 4. Auto-fit column widths according to content length
                for col in worksheet.columns:
                    # Calculate max length of values in this column
                    max_len = 0
                    col_letter = get_column_letter(col[0].column)
                    for cell in col:
                        val_str = str(cell.value or "")
                        if len(val_str) > max_len:
                            max_len = len(val_str)
                    # Limit column width to 50 characters to avoid extremely wide columns
                    worksheet.column_dimensions[col_letter].width = min(max(max_len + 3, 10), 50)
            
            logger.info(f"Successfully exported {len(products_data)} records to Excel at: {file_path}")
            
        except Exception as e:
            logger.error(f"Error exporting data to Excel: {e}", exc_info=True)
            raise ExporterException(f"Failed to generate Excel export: {e}")
