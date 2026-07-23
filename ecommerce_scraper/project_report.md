# Academic Project Report

**Title**: E-Commerce Product Data Extraction, Analysis, and Visualization System  
**Course**: Bachelor of Technology (B.Tech) - Computer Science & Engineering  
**Academic Year**: 2026  

---

## Abstract
In the modern digital economy, product data availability underpins competitive business intelligence. This academic project presents the design and implementation of a robust desktop system that extracts, parses, stores, analyzes, and visualizes e-commerce data from a sandbox catalog website (`books.toscrape.com`). The application is engineered with an object-oriented modular Python structure incorporating a multi-threaded Tkinter GUI, an SQLite persistent database, Pandas analysis data frames, and Matplotlib statistical charts. Critically, the system demonstrates ethical scraping practices by implementing request limits, delay intervals, and respecting robots.txt guidelines without attempting to bypass security protections.

---

## 1. Introduction
Web scraping is the automated extraction of information from web pages. While search engines use web crawlers to index content, specialized scrapers extract structured values for comparison, machine learning, or intelligence.

### 1.1 Problem Statement
Modern e-commerce sites change prices and stock status continuously. Accessing these points programmatically poses challenges:
1. Network volatility: Handling packet losses and socket disconnects.
2. Structural variety: Formatting unstructured HTML tags into databases.
3. Thread limitations: UI systems freeze during long-running network operations.
4. Ethical limits: Preventing high-rate requests that exhaust target site bandwidth.

### 1.2 Project Objectives
* Design a robust modular architecture in Python.
* Implement thread-safe HTTP request agents using session pooling and exponential backoffs.
* Use BeautifulSoup to parse and clean unstructured HTML markup.
* Store data in a relational SQLite schema preventing record duplicates.
* Build a responsive desktop UI panel.
* Execute statistical calculations and output visual histograms and ratings charts.

---

## 2. System Architecture & Methodology
The project follows a standard layered architecture separating the presentation, business logic, persistence, and external data layers:

```mermaid
graph TD
    User([User UI]) -->|1. Click Scrape| GUI[gui.py Module]
    GUI -->|2. Spawn Worker| Thread[Background Thread]
    Thread -->|3. Get URL| Scraper[scraper.py Module]
    Scraper -->|4. HTTP requests| Sandbox[books.toscrape.com]
    Sandbox -->|5. HTML content| Scraper
    Scraper -->|6. raw html| Parser[parser.py Module]
    Parser -->|7. clean data| Thread
    Thread -->|8. upsert| DB[database.py SQLite]
    DB -->|9. save data| Disk[(database.sqlite)]
    GUI -->|10. Filter & Search| DB
    GUI -->|11. Run Analysis| Analyzer[analyzer.py Pandas]
    Analyzer -->|12. Generate Plots| Matplotlib[Matplotlib Engine]
    Matplotlib -->|13. Render Chart| DiskCharts[(png chart files)]
```

### 2.1 Modules Overview
1. **Scraper (`scraper.py`)**: Fetches HTML content with connection reuse and retry logic.
2. **Parser (`parser.py`)**: Uses BeautifulSoup to target, extract, and clean relevant data fields.
3. **Database (`database.py`)**: Connects to SQLite, manages the `products` table schema, and processes queries.
4. **Exporter (`exporter.py`)**: Writes queried records to CSV and styled Excel spreadsheets.
5. **Analyzer (`analyzer.py`)**: Processes records using Pandas and generates distribution plots using Matplotlib.
6. **GUI Panel (`gui.py`)**: Orchestrates the workflow, displays data tables, and captures user input.

---

## 3. Relational Database Design
The SQLite database stores catalog entries in the `products` table:

| Field Name | Data Type | Constraint | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique record sequence identifier |
| `title` | TEXT | NOT NULL | Title of the product book |
| `url` | TEXT | UNIQUE NOT NULL | Relative URL address (prevents duplicates) |
| `price` | REAL | NOT NULL | Cleaned price value in GBP (£) |
| `rating` | INTEGER | NOT NULL | Star rating translated to number (1 to 5) |
| `is_in_stock` | BOOLEAN | NOT NULL | Binary status of stock availability |
| `availability`| TEXT | | Description of inventory stock |
| `last_updated`| TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Date and time the record was stored |

---

## 4. Implementation Details

### 4.1 Thread-Safe UI Management
In Tkinter, executing blocking operations (such as HTTP requests) on the main event thread prevents redraw requests, causing the window to freeze. This project resolves the issue by executing scraping tasks inside a background worker thread (`threading.Thread`). Log alerts and completion events are scheduled back onto the Tkinter main event thread using the thread-safe `.after(delay, callback)` mechanism.

### 4.2 Data Cleansing and Sanitization
Raw HTML elements contain non-numeric characters (e.g. `£51.77` or rating strings like `Three`). The `ProductParser` processes these values:
* **Currency Conversion**: Regular expressions isolate the float pattern `\d+\.\d+` from text nodes:
  $$\text{Price String} = \text{"£51.77"} \xrightarrow{\text{regex}} 51.77 \ (\text{float})$$
* **Rating Normalization**: The class names are mapped to integers:
  $$\text{"star-rating Three"} \xrightarrow{\text{lookup}} 3 \ (\text{int})$$

---

## 5. Testing & Verification Plan

### 5.1 Unit Testing Strategy
Automated tests are located in `tests/test_project.py`. The suite covers:
* Parser data extraction accuracy.
* Database inserts and updates on a mock in-memory SQLite setup.
* Input validation rules (e.g. rejecting negative pricing).
* Mathematical aggregations computed by Pandas.

### 5.2 Verification Log Output
Running the test suite yields the following output:
```text
(venv) PS C:\Users\LENOVO\Downloads\java\ecommerce_scraper> python -m unittest discover -s tests
...
----------------------------------------------------------------------
Ran 5 tests in 0.284s

OK
```

---

## 6. Viva Questions & Answers

#### Q1: What is the main difference between web scraping and web crawling?
*Answer*: Web crawling refers to traversing links across the web to index entire sites (commonly used by search engines). Web scraping is target-oriented extraction of specific data fields (e.g., prices, reviews, specifications) from designated web pages.

#### Q2: How does your scraper prevent overloading target servers?
*Answer*: We implement standard polite practices, including reusing connections via a session pool to reduce handshake overhead, introducing a 1-second delay between requests, and limiting pagination depth.

#### Q3: Why is multi-threading crucial in a GUI-based web scraper?
*Answer*: Tkinter operates on a single event loop. If network requests run on this loop, the UI stops processing paint and event updates, causing the window to freeze. Running network requests on a background thread keeps the GUI responsive.

#### Q4: How is data deduplication achieved in your project?
*Answer*: The database schema enforces a `UNIQUE` constraint on the product `url` column. We use `INSERT OR REPLACE` transactions, which overwrite duplicate records with updated prices or stock values if the URL already exists.

#### Q5: What is the purpose of using UTF-8-SIG encoding when exporting to CSV?
*Answer*: `utf-8-sig` adds a UTF-8 Byte Order Mark (BOM) at the start of the file. This tells Microsoft Excel to decode the file using UTF-8, ensuring currency symbols like `£` display correctly.

#### Q6: Why did you use Pandas instead of writing plain SQL queries for analysis?
*Answer*: While SQLite can compute averages and counts, Pandas simplifies complex operations like standard deviations, distribution bins, value counts, and formats data frames for plotting libraries like Matplotlib.

#### Q7: What libraries did you use, and what is requirements.txt?
*Answer*: We used `requests` (network requests), `beautifulsoup4` (HTML parsing), `pandas` (statistics), `openpyxl` (Excel formatting), and `matplotlib` (plotting). The `requirements.txt` file lists these dependencies for clean environment recreation.

#### Q8: How did you handle SSL certificate issues or connection timeouts?
*Answer*: We set a `request_timeout` parameter on HTTP requests to prevent hangs. Temporary network errors are handled by retries with exponential backoffs, and exceptions are captured by custom handler blocks.

---

## 7. Limitations & Future Enhancements

### 7.1 Current System Limitations
1. **Dynamic Content**: Cannot execute Javascript. If a website renders data dynamically via AJAX/React, libraries like Requests and BeautifulSoup cannot capture it directly.
2. **IP Blocking**: Lacks proxy rotation. Large-scale operations on commercial sites can lead to IP bans.
3. **Authentication**: Does not support session logins or CAPTCHA bypasses.

### 7.2 Future Enhancements
* **Dynamic Rendering**: Integrating tools like Playwright or Selenium to parse Single Page Applications (SPAs).
* **Proxy and User-Agent Pools**: Implementing proxy rotation to avoid rate limits.
* **Notification Alerts**: Adding email or SMS alerts to notify users when product prices fall below a set threshold.
* **Cloud Integration**: Storing scraped data in cloud databases (e.g., PostgreSQL or MongoDB) for web dashboards.

---

## 8. References
1. Python Software Foundation, "Python Documentation," [online] Available: https://docs.python.org/
2. BeautifulSoup4 Documentation, Crummy Docs, [online] Available: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
3. Pandas Project, "Pandas Data Analysis," [online] Available: https://pandas.pydata.org/
4. Matplotlib Core, "Matplotlib: Visualization with Python," [online] Available: https://matplotlib.org/
