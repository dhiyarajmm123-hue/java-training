"""
E-Commerce Product Data Extraction and Analysis
GUI Module (src/gui.py)

This module builds a multi-threaded desktop GUI using Tkinter.
It features a control dashboard, data search filters, sorting dropdowns,
an interactive table (Treeview), aggregate statistics, and charting actions.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import os
import logging
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from src.scraper import EthicalScraper
from src.parser import ProductParser
from src.database import DatabaseManager
from src.exporter import DataExporter
from src.analyzer import DataAnalyzer
from src.utils import NetworkException, DatabaseException

logger = logging.getLogger("ScraperApp.GUI")

class ScraperAppGUI:
    """
    Main Tkinter graphical window dashboard for managing the e-commerce scraper.
    """
    
    def __init__(self, config: dict, db_manager: DatabaseManager):
        self.config = config
        self.db = db_manager
        
        # Initialize Root Tkinter Window
        self.root = tk.Tk()
        self.root.title("E-Commerce Product Data Extractor & Analyzer")
        self.root.geometry("1100x700")
        self.root.minimum_width = 800
        self.root.minimum_height = 600
        
        # Apply standard system style layout
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Define layout variables linked to input entries
        self.search_var = tk.StringVar()
        self.min_price_var = tk.StringVar()
        self.max_price_var = tk.StringVar()
        self.rating_var = tk.StringVar(value="All Ratings")
        self.sort_by_var = tk.StringVar(value="id")
        self.sort_order_var = tk.StringVar(value="DESC")
        
        # Build components
        self._build_ui()
        
        # Load initial database data into table
        self.refresh_table_data()

    def _build_ui(self):
        """
        Builds the visual structure of the Tkinter dashboard.
        """
        # Outer Margin Frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 1. HEADER SECTION
        header = ttk.Label(
            main_frame, 
            text="E-Commerce Product Data Extraction & Analysis Portal",
            font=("Segoe UI", 16, "bold"),
            foreground="#1F4E79"
        )
        header.pack(anchor=tk.W, pady=(0, 10))
        
        # 2. CONTROL PANELS SPLIT
        top_frame = ttk.LabelFrame(main_frame, text=" Scraping Controls & Status ", padding="10")
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        btn_scrape = ttk.Button(top_frame, text="Start Scraper", command=self.start_scraping_thread)
        btn_scrape.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        btn_clear = ttk.Button(top_frame, text="Clear Database", command=self.clear_database)
        btn_clear.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        btn_csv = ttk.Button(top_frame, text="Export to CSV", command=self.export_csv)
        btn_csv.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        
        btn_excel = ttk.Button(top_frame, text="Export to Excel", command=self.export_excel)
        btn_excel.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        
        btn_charts = ttk.Button(top_frame, text="Generate & View Charts", command=self.generate_and_view_charts)
        btn_charts.grid(row=0, column=4, padx=5, pady=5, sticky="ew")
        
        # Status Label
        self.status_label = ttk.Label(
            top_frame, 
            text="Status: Ready", 
            font=("Segoe UI", 10, "italic"),
            foreground="#7F8C8D"
        )
        self.status_label.grid(row=0, column=5, padx=20, pady=5, sticky="w")
        
        # Configure columns inside header controls frame
        for i in range(5):
            top_frame.column_configure(i, weight=1)
            
        # 3. SEARCH & FILTER PANELS
        filter_frame = ttk.LabelFrame(main_frame, text=" Filter & Sort Records ", padding="10")
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Row 1 of Filters: Search & Ratings
        ttk.Label(filter_frame, text="Search Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        ent_search = ttk.Entry(filter_frame, textvariable=self.search_var)
        ent_search.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Label(filter_frame, text="Min Price (£):").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        ent_min_p = ttk.Entry(filter_frame, textvariable=self.min_price_var, width=10)
        ent_min_p.grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        ttk.Label(filter_frame, text="Max Price (£):").grid(row=0, column=4, padx=5, pady=5, sticky="e")
        ent_max_p = ttk.Entry(filter_frame, textvariable=self.max_price_var, width=10)
        ent_max_p.grid(row=0, column=5, padx=5, pady=5, sticky="w")
        
        # Row 2 of Filters: Rating, Sort Column, Sort Order
        ttk.Label(filter_frame, text="Rating:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        cb_rating = ttk.Combobox(
            filter_frame, 
            textvariable=self.rating_var, 
            values=["All Ratings", "1 Star & Up", "2 Stars & Up", "3 Stars & Up", "4 Stars & Up", "5 Stars Only"],
            state="readonly", 
            width=15
        )
        cb_rating.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(filter_frame, text="Sort By:").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        cb_sort_by = ttk.Combobox(
            filter_frame, 
            textvariable=self.sort_by_var, 
            values=["ID", "Title", "Price", "Rating"],
            state="readonly", 
            width=10
        )
        cb_sort_by.grid(row=1, column=3, padx=5, pady=5, sticky="w")
        
        ttk.Label(filter_frame, text="Order:").grid(row=1, column=4, padx=5, pady=5, sticky="e")
        cb_order = ttk.Combobox(
            filter_frame, 
            textvariable=self.sort_order_var, 
            values=["ASC", "DESC"],
            state="readonly", 
            width=10
        )
        cb_order.grid(row=1, column=5, padx=5, pady=5, sticky="w")
        
        # Action Buttons for Filters
        btn_apply_filter = ttk.Button(filter_frame, text="Apply Query", command=self.refresh_table_data)
        btn_apply_filter.grid(row=1, column=6, padx=10, pady=5, sticky="ew")
        
        btn_reset_filter = ttk.Button(filter_frame, text="Reset Filters", command=self.reset_filters)
        btn_reset_filter.grid(row=1, column=7, padx=5, pady=5, sticky="ew")
        
        filter_frame.column_configure(1, weight=2)
        
        # 4. RESULTS TABLE GRID (TREEVIEW)
        table_container = ttk.Frame(main_frame)
        table_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Columns definition
        cols = ("id", "title", "price", "rating", "is_in_stock", "availability", "last_updated")
        self.tree = ttk.Treeview(table_container, columns=cols, show="headings", selectmode="browse")
        
        # Define Headings and Alignments
        self.tree.heading("id", text="ID")
        self.tree.column("id", width=50, anchor=tk.CENTER)
        
        self.tree.heading("title", text="Book Title")
        self.tree.column("title", width=380, anchor=tk.W)
        
        self.tree.heading("price", text="Price")
        self.tree.column("price", width=80, anchor=tk.E)
        
        self.tree.heading("rating", text="Rating")
        self.tree.column("rating", width=70, anchor=tk.CENTER)
        
        self.tree.heading("is_in_stock", text="Stock State")
        self.tree.column("is_in_stock", width=90, anchor=tk.CENTER)
        
        self.tree.heading("availability", text="Stock Status")
        self.tree.column("availability", width=120, anchor=tk.W)
        
        self.tree.heading("last_updated", text="Last Updated")
        self.tree.column("last_updated", width=140, anchor=tk.CENTER)
        
        # Add Scrollbars to Table Grid
        vsb = ttk.Scrollbar(table_container, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(table_container, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 5. BOTTOM STATISTICS & CONSOLE LOGS SPLIT PANEL
        bottom_panel = ttk.Frame(main_frame)
        bottom_panel.pack(fill=tk.X)
        
        # Left statistics sub-panel
        self.stats_frame = ttk.LabelFrame(bottom_panel, text=" Aggregates Summary Dashboard ", padding="10")
        self.stats_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.lbl_total_cnt = ttk.Label(self.stats_frame, text="Total Records: 0", font=("Segoe UI", 10, "bold"))
        self.lbl_total_cnt.pack(anchor=tk.W, pady=2)
        
        self.lbl_avg_price = ttk.Label(self.stats_frame, text="Average Price: £0.00", font=("Segoe UI", 10))
        self.lbl_avg_price.pack(anchor=tk.W, pady=2)
        
        self.lbl_min_price = ttk.Label(self.stats_frame, text="Minimum Price: £0.00", font=("Segoe UI", 10))
        self.lbl_min_price.pack(anchor=tk.W, pady=2)
        
        self.lbl_max_price = ttk.Label(self.stats_frame, text="Maximum Price: £0.00", font=("Segoe UI", 10))
        self.lbl_max_price.pack(anchor=tk.W, pady=2)
        
        # Right console logs sub-panel
        log_panel = ttk.LabelFrame(bottom_panel, text=" Real-Time Logger Console ", padding="5")
        log_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.console = scrolledtext.ScrolledText(log_panel, height=6, font=("Consolas", 9), state=tk.DISABLED)
        self.console.pack(fill=tk.BOTH, expand=True)

    def write_to_console(self, message: str):
        """
        Appends a line of text to our visual logger console.
        """
        self.console.configure(state=tk.NORMAL)
        self.console.insert(tk.END, f"{message}\n")
        self.console.see(tk.END)
        self.console.configure(state=tk.DISABLED)

    def refresh_table_data(self):
        """
        Reads input controls, queries the database, updates the grid treeview,
        and recalculates dashboard aggregates.
        """
        # Parse inputs
        search = self.search_var.get()
        
        # Safe float casting for prices
        min_p = None
        if self.min_price_var.get().strip():
            try:
                min_p = float(self.min_price_var.get())
            except ValueError:
                messagebox.showerror("Validation Error", "Minimum price must be a valid number.")
                return
                
        max_p = None
        if self.max_price_var.get().strip():
            try:
                max_p = float(self.max_price_var.get())
            except ValueError:
                messagebox.showerror("Validation Error", "Maximum price must be a valid number.")
                return

        # Map rating dropdown options to database ranges
        rating_text = self.rating_var.get()
        rating_val = 0
        if "1" in rating_text: rating_val = 1
        elif "2" in rating_text: rating_val = 2
        elif "3" in rating_text: rating_val = 3
        elif "4" in rating_text: rating_val = 4
        elif "5" in rating_text: rating_val = 5
        
        # Map sort selection
        sort_col = self.sort_by_var.get().lower()
        if sort_col == "id": sort_col = "id"
        elif sort_col == "book title": sort_col = "title"
        
        order = self.sort_order_var.get()
        
        try:
            # Query Database
            products = self.db.query_products(
                search_query=search,
                min_price=min_p,
                max_price=max_p,
                min_rating=rating_val,
                sort_by=sort_col,
                sort_order=order
            )
            
            # Repopulate Grid Table
            # Remove previous rows
            for child in self.tree.get_children():
                self.tree.delete(child)
                
            # Insert matching rows
            for item in products:
                # Map rating numeric value to star characters
                stars = "★" * item["rating"] + "☆" * (5 - item["rating"])
                in_stock_label = "Yes" if item["is_in_stock"] else "No"
                price_label = f"£{item['price']:.2f}"
                
                self.tree.insert("", tk.END, values=(
                    item["id"],
                    item["title"],
                    price_label,
                    stars,
                    in_stock_label,
                    item["availability"],
                    item["last_updated"]
                ))
                
            # Recalculate dashboard aggregates based on current results
            if products:
                prices = [item["price"] for item in products]
                avg_p = sum(prices) / len(prices)
                min_price = min(prices)
                max_price = max(prices)
                
                self.lbl_total_cnt.config(text=f"Total Records: {len(products)}")
                self.lbl_avg_price.config(text=f"Average Price: £{avg_p:.2f}")
                self.lbl_min_price.config(text=f"Minimum Price: £{min_price:.2f}")
                self.lbl_max_price.config(text=f"Maximum Price: £{max_price:.2f}")
            else:
                self.lbl_total_cnt.config(text="Total Records: 0")
                self.lbl_avg_price.config(text="Average Price: £0.00")
                self.lbl_min_price.config(text="Minimum Price: £0.00")
                self.lbl_max_price.config(text="Maximum Price: £0.00")
                
        except DatabaseException as e:
            messagebox.showerror("Database Error", f"Failed to retrieve data: {e}")

    def reset_filters(self):
        """
        Clears all search, filter, and sorting input elements.
        """
        self.search_var.set("")
        self.min_price_var.set("")
        self.max_price_var.set("")
        self.rating_var.set("All Ratings")
        self.sort_by_var.set("ID")
        self.sort_order_var.set("DESC")
        self.refresh_table_data()

    def clear_database(self):
        """
        Confirms and deletes all data in the products SQLite table.
        """
        confirm = messagebox.askyesno(
            "Clear Database", 
            "Are you sure you want to delete all scraped products from the database?"
        )
        if confirm:
            try:
                self.db.clear_all()
                self.refresh_table_data()
                self.write_to_console("Database records cleared by user.")
                messagebox.showinfo("Success", "All products deleted successfully.")
            except DatabaseException as e:
                messagebox.showerror("Database Error", f"Failed to clear tables: {e}")

    def start_scraping_thread(self):
        """
        Launches scraping tasks inside a background worker thread to keep GUI responsive.
        """
        self.status_label.config(text="Status: Scraping...", foreground="#E67E22")
        self.write_to_console("Initializing web scraper connection...")
        
        # Start threading worker
        worker = threading.Thread(target=self._scrape_task)
        worker.daemon = True # Closes if application exits
        worker.start()

    def _scrape_task(self):
        """
        Worker thread function that scrapes book details and saves them to the DB.
        """
        scraper = None
        try:
            scraper = EthicalScraper(self.config)
            
            # Target first page
            current_page = "catalogue/page-1.html"
            total_saved = 0
            
            # Scrape 3 pages for demonstration purposes (to show pagination, catalog size is 50 pages)
            max_demo_pages = 3
            pages_processed = 0
            
            while current_page and pages_processed < max_demo_pages:
                pages_processed += 1
                self.write_to_console(f"Scraping catalog page {pages_processed} of {max_demo_pages}...")
                
                # Fetch HTML
                html = scraper.fetch_page_html(current_page)
                
                # Parse HTML products list
                products = ProductParser.parse_products_page(html)
                self.write_to_console(f"Found {len(products)} valid products on page {pages_processed}.")
                
                # Persist to database
                saved_count = self.db.insert_products(products)
                total_saved += len(products)
                
                # Check for next page
                next_page_link = ProductParser.check_next_page(html)
                if next_page_link:
                    # Books.toscrape pagination links vary depending on where you are.
                    # Relative link from base: catalogue/page-2.html.
                    # If page 1 links to "catalogue/page-2.html", resolve url properly.
                    if "catalogue/" in next_page_link:
                        current_page = next_page_link
                    else:
                        current_page = f"catalogue/{next_page_link}"
                else:
                    current_page = None
                    
                # Short polite delay between requests (educational best practice)
                time.sleep(1)
                
            self.write_to_console(f"Completed! Saved {total_saved} total products to database.")
            
            # Update GUI treeview table (must do safely in main thread)
            self.root.after(0, self._on_scraping_complete, total_saved)
            
        except NetworkException as net_err:
            self.root.after(0, self._on_scraping_error, f"Network Failure: {net_err}")
        except Exception as err:
            self.root.after(0, self._on_scraping_error, f"Parsing Failure: {err}")
        finally:
            if scraper:
                scraper.close()

    def _on_scraping_complete(self, count: int):
        """
        GUI event handler called on successful scrape completion.
        """
        self.status_label.config(text="Status: Scrape Completed", foreground="#2ECC71")
        self.refresh_table_data()
        messagebox.showinfo("Scraper Status", f"Web scraping completed! {count} products added/updated.")

    def _on_scraping_error(self, message: str):
        """
        GUI event handler called on scraper failures.
        """
        self.status_label.config(text="Status: Scrape Error", foreground="#E74C3C")
        self.write_to_console(message)
        messagebox.showerror("Scraper Error", message)

    def export_csv(self):
        """
        Exports the records currently visible in the Treeview to a CSV file.
        """
        # Fetch records matching current database filter settings
        products = self._get_current_query_data()
        if not products:
            messagebox.showwarning("Export Warn", "No data matches current filter criteria to export.")
            return
            
        csv_path = self.config.get("export", {}).get("csv_path", "data/products.csv")
        try:
            DataExporter.export_to_csv(products, csv_path)
            self.write_to_console(f"Exported data to CSV: {csv_path}")
            messagebox.showinfo("Export Success", f"Successfully exported records to CSV:\n{os.path.abspath(csv_path)}")
        except Exception as e:
            messagebox.showerror("Export Failure", f"Failed to export CSV: {e}")

    def export_excel(self):
        """
        Exports the records currently visible in the Treeview to an Excel file.
        """
        products = self._get_current_query_data()
        if not products:
            messagebox.showwarning("Export Warn", "No data matches current filter criteria to export.")
            return
            
        excel_path = self.config.get("export", {}).get("excel_path", "data/products.xlsx")
        try:
            DataExporter.export_to_excel(products, excel_path)
            self.write_to_console(f"Exported data to Excel: {excel_path}")
            messagebox.showinfo("Export Success", f"Successfully exported records to Excel:\n{os.path.abspath(excel_path)}")
        except Exception as e:
            messagebox.showerror("Export Failure", f"Failed to export Excel: {e}")

    def _get_current_query_data(self) -> list:
        """
        Helper method that runs database query matching current UI filters.
        """
        search = self.search_var.get()
        min_p = float(self.min_price_var.get()) if self.min_price_var.get().strip() else None
        max_p = float(self.max_price_var.get()) if self.max_price_var.get().strip() else None
        
        rating_text = self.rating_var.get()
        rating_val = 0
        if "1" in rating_text: rating_val = 1
        elif "2" in rating_text: rating_val = 2
        elif "3" in rating_text: rating_val = 3
        elif "4" in rating_text: rating_val = 4
        elif "5" in rating_text: rating_val = 5
        
        sort_col = self.sort_by_var.get().lower()
        if sort_col == "id": sort_col = "id"
        elif sort_col == "book title": sort_col = "title"
        
        order = self.sort_order_var.get()
        
        return self.db.query_products(
            search_query=search,
            min_price=min_p,
            max_price=max_p,
            min_rating=rating_val,
            sort_by=sort_col,
            sort_order=order
        )

    def generate_and_view_charts(self):
        """
        Runs analysis using Pandas, saves charts using Matplotlib,
        and prompts options to display them.
        """
        products = self.db.query_products() # Get all records in DB for full statistics
        if not products:
            messagebox.showwarning("Analysis Error", "The database is empty. Scrape data first before generating charts.")
            return
            
        try:
            # 1. Run Data Analyzer
            analyzer = DataAnalyzer(products)
            metrics = analyzer.run_full_analysis()
            
            # 2. Save Charts to disc
            charts_dir = self.config.get("export", {}).get("charts_dir", "data/charts")
            paths = analyzer.generate_charts(charts_dir)
            self.write_to_console(f"Matplotlib charts generated in: {charts_dir}")
            
            # 3. Create a popup window in Tkinter showing analysis statistics
            stats_window = tk.Toplevel(self.root)
            stats_window.title("Analytical Statistics Summary & Visualizations")
            stats_window.geometry("500x350")
            
            # Layout metrics in popup
            lbl_hdr = ttk.Label(stats_window, text="Pandas Statistical Analysis Results", font=("Segoe UI", 12, "bold"))
            lbl_hdr.pack(pady=10)
            
            metrics_txt = f"""
            Total catalog items analyzed: {metrics['total_records']}
            Average book price: £{metrics['price_mean']:.2f}
            Median book price: £{metrics['price_median']:.2f}
            Price standard deviation: £{metrics['price_std']:.2f}
            Total combined stock value: £{metrics['price_sum']:.2f}
            
            Average rating index: {metrics['rating_mean']:.2f} / 5.0
            In-Stock items count: {metrics['in_stock']}
            Out-of-Stock items count: {metrics['out_of_stock']}
            """
            
            lbl_metrics = ttk.Label(stats_window, text=metrics_txt, font=("Consolas", 10), justify=tk.LEFT)
            lbl_metrics.pack(pady=10, fill=tk.BOTH, padx=20)
            
            # Button triggers to open charts externally
            btn_view_price = ttk.Button(
                stats_window, 
                text="Open Price Distribution Chart", 
                command=lambda: os.startfile(os.path.abspath(paths["price_chart"])) if hasattr(os, 'startfile') else messagebox.showinfo("File Path", f"Saved at: {paths['price_chart']}")
            )
            btn_view_price.pack(pady=5)
            
            btn_view_rating = ttk.Button(
                stats_window, 
                text="Open Star Rating Breakdown Chart", 
                command=lambda: os.startfile(os.path.abspath(paths["rating_chart"])) if hasattr(os, 'startfile') else messagebox.showinfo("File Path", f"Saved at: {paths['rating_chart']}")
            )
            btn_view_rating.pack(pady=5)
            
            # Confirm notice
            messagebox.showinfo("Success", "Pandas analysis executed and Matplotlib charts generated!")
            
        except Exception as e:
            messagebox.showerror("Analysis Failure", f"An error occurred during plotting: {e}")

    def run(self):
        """
        Starts the Tkinter main event loop.
        """
        # Connect log warnings to show on visual console window
        handler = ScraperLogHandler(self)
        root_logger = logging.getLogger("ScraperApp")
        root_logger.addHandler(handler)
        
        self.root.mainloop()

class ScraperLogHandler(logging.Handler):
    """
    Custom logging Handler that feeds application log events
    directly into our Tkinter GUI visual scrolling textbox.
    """
    def __init__(self, gui_instance: ScraperAppGUI):
        super().__init__()
        self.gui = gui_instance

    def emit(self, record):
        try:
            # Format and forward the log message to GUI console
            msg = self.format(record)
            # Run safely in Tkinter UI main thread using after()
            self.gui.root.after(0, self.gui.write_to_console, msg)
        except Exception:
            self.handleError(record)
