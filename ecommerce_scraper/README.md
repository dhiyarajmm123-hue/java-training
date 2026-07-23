# E-Commerce Product Data Extraction and Analysis

A production-quality Python college project demonstrating web scraping, relational database integration, numerical data analysis, graphical visualizations, and a modern desktop user interface—built strictly in compliance with ethical web harvesting guidelines.

---

## 🌟 Key Features
* **Ethical Web Scraping**: Polites retries and session pooling targeting the scraping sandbox `books.toscrape.com`.
* **HTML Parsing**: Robust extraction of book titles, URLs, prices, ratings, and stock status using `BeautifulSoup`.
* **SQLite Relational DB**: Dedicated database engine supporting transactional saves, record updates, and complex queries.
* **Search & Filters**: User search filters for keywords, ratings, price ranges, and sorting rules (highest/lowest price, etc.).
* **Data Exporters**: Dynamic generation of CSV and formatted, styled Microsoft Excel spreadsheets.
* **Pandas Analytics & Charts**: Aggregated descriptive statistics with Pandas and customized Matplotlib graphs.
* **Desktop UI Dashboard**: Resilient multi-threaded Tkinter desktop GUI preventing application freezing.
* **Unit Testing**: Automated testing coverage via `unittest` and mock objects.

---

## 📂 Folder Structure
```text
ecommerce_scraper/
├── config/
│   └── config.json           # Application configurations (URLs, files, logging)
├── data/                     # Generated files directory (Auto-created at boot)
│   ├── database.sqlite       # Relational SQLite database file
│   ├── products.csv          # Exported flat CSV catalog
│   ├── products.xlsx         # Exported, styled Excel file
│   ├── scraper.log           # Text log logging script execution details
│   └── charts/               # Directory for analytical chart image renders
│       ├── price_distribution.png
│       └── rating_distribution.png
├── src/                      # Source Code Package
│   ├── __init__.py
│   ├── analyzer.py           # Pandas computation & Matplotlib plotting
│   ├── config_manager.py     # JSON configurations parser
│   ├── database.py           # SQLite connection pools and query parameters
│   ├── exporter.py           # Styled Excel and UTF-8 CSV writers
│   ├── gui.py                # Threaded Tkinter application dashboard
│   ├── parser.py             # BeautifulSoup parsing helper
│   ├── scraper.py            # HTTP Requests agent with backoffs
│   └── utils.py              # Log configurations & custom exceptions
├── tests/                    # Automated testing suite
│   ├── __init__.py
│   └── test_project.py       # Core unit tests
├── main.py                   # System entry point
└── requirements.txt          # Python package dependency list
```

---

## 🛠️ Step-by-Step Installation & Setup (VS Code)

Follow these directions to boot the project inside **Visual Studio Code** on **Windows**:

### Step 1: Open Project in VS Code
1. Launch VS Code.
2. Go to **File > Open Folder...** and choose the `ecommerce_scraper` root folder.
3. Open the VS Code integrated terminal (`Ctrl + ~`).

### Step 2: Initialize Virtual Environment
Run the following commands in the PowerShell terminal to create a localized virtual environment (isolates dependencies from your main system):
```powershell
# Create the virtual environment folder named 'venv'
python -m venv venv

# Bypass execution policy limits (necessary on some Windows versions to activate environments)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force

# Activate the virtual environment
.\venv\Scripts\Activate.ps1
```
*When activated, your terminal command line will be prefixed with `(venv)`.*

### Step 3: Install Required Dependencies
Run pip installer to retrieve required external libraries:
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Run the Application
Start the system by executing:
```powershell
python main.py
```
This automatically boots directories, initiates the SQLite database schemas, and triggers the Tkinter dashboard portal.

### Step 5: Execute Automated Unit Tests
To run the verification suite, execute:
```powershell
python -m unittest discover -s tests
```

---

## ⚖️ Scraping Ethics & Compliance
This software has been constructed for academic purposes:
* **Target Sandbox**: Uses `books.toscrape.com`, a publicly hosted sandbox environment designed for testing web scraping routines.
* **Politeness Constraints**: Enforces a minimum 1-second delay between consecutive requests to prevent heavy server load.
* **Rate Limits**: Restricts pagination depth within GUI settings to prevent rapid hits.
* **Access Compliance**: Does not bypass login panels, paywalls, cookies, captchas, or user check gates.
