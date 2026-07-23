# Presentation Slide Content

**Project Title**: E-Commerce Product Data Extraction, Analysis, and Visualization Portal  
**Target Audience**: B.Tech Project Viva Board & Faculty Mentors  

---

## Slide 1: Title Slide
* **Title**: E-Commerce Product Data Extraction, Analysis, and Visualization
* **Subtitle**: A Modular Python Desktop System
* **Presenter**: B.Tech Computer Science & Engineering Student
* **Academic Year**: 2026

---

## Slide 2: Project Overview & Objectives
* **Objective**: Automate data collection from educational catalogs programmatically.
* **Core Goal**: Extract, parse, clean, persist, analyze, and visualize catalog product records.
* **Ethics First Approach**:
  * Respecting target site capacities.
  * Polite wait delays and session pools.
  * No access-control or captcha bypasses.

---

## Slide 3: High-Level System Architecture
* **Presentation Layer**: Responsive Tkinter Desktop UI Dashboard.
* **Business Logic Layer**: Asynchronous fetching, cleaning, and sanitizing.
* **Persistence Layer**: Structured SQLite tables preventing duplicate records.
* **Analysis & Visuals Layer**: Pandas dataframe analytics & Matplotlib distribution charts.

---

## Slide 4: HTTP Scraper & HTML Parser Modules
* **Ethical HTTP Client (`scraper.py`)**:
  * Employs standard web headers (User-Agent, languages).
  * Retries with exponential backoffs.
  * Connects using Requests session pooling.
* **HTML BeautifulSoup Parser (`parser.py`)**:
  * Extracts Titles, Prices, Ratings, and Availability details.
  * Cleans prices via Regular Expressions.
  * Maps star rating text labels to database integers.

---

## Slide 5: Persistent SQLite Storage
* **Relational Database Scheme (`database.py`)**:
  * Table schema for `products` with structured, typed columns.
  * `UNIQUE` constraint on product URLs to prevent duplication.
* **Upsert Optimization**:
  * Uses `INSERT OR REPLACE` conflict handling.
  * Updates existing book records if values change over time.
  * Provides search filters, price limits, and rating queries.

---

## Slide 6: Asynchronous Desktop GUI
* **Responsive Tkinter UI (`gui.py`)**:
  * Features a results grid showing columns, search bars, and sorting dropdowns.
  * Integrates real-time scrolling console logs.
* **Background Worker Threading**:
  * Scraping operations run on a background thread.
  * Threading prevents UI window freezes during HTTP calls.
  * Communicates completed tasks using `.after()` callbacks.

---

## Slide 7: Pandas Analysis & Visualizations
* **Pandas Analytics (`analyzer.py`)**:
  * Computes catalog average price, median, standard deviation, and totals.
  * Tracks stock distributions.
* **Matplotlib Graphical Exports**:
  * Exports high-resolution distribution graphs.
  * Price distribution histogram: Groups pricing frequencies.
  * Ratings bar chart: Visualizes catalog distribution counts.

---

## Slide 8: Spreadsheet Exporters
* **CSV Generation (`exporter.py`)**:
  * Writes structured fields.
  * Encoded with `utf-8-sig` to display currency tags correctly in MS Excel.
* **Excel Formatting**:
  * Auto-adjusts column widths dynamically.
  * Styles headers in Slate Blue with bold text.
  * Freezes the first row for easy table scrolling.

---

## Slide 9: Automated Testing & Validation
* **Unit Testing Suite (`test_project.py`)**:
  * Runs assertions checking parser parsing limits.
  * Sets up in-memory mock SQLite databases to run tests in isolation.
  * Validates calculations under the Pandas analyzer.

---

## Slide 10: Limitations & Future Enhancements
* **Current Limitations**:
  * Parses static HTML files only (no AJAX/React rendering).
  * Lacks automated proxy rotation helper.
* **Proposed Enhancements**:
  * Integration of Playwright/Selenium to scrape dynamically-rendered pages.
  * Automated email alert triggers when price drops are detected.
  * Cloud migration to store data in remote databases (e.g., MongoDB/PostgreSQL).

---

## Slide 11: Summary & Q&A
* **Key Achievements**:
  * Complete modular, object-oriented design.
  * Clean exception logs, input forms, and data exports.
  * Adherence to ethical guidelines.
* **Questions?**
  * Open for review board feedback and questions.
