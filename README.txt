PROJECT: VENDORGUARD
Automated Third-Party Risk Management System

OVERVIEW

VendorGuard is an internal tool designed to automate the assessment
and scoring of third-party vendor security risks. It replaces
manual spreadsheet tracking with a centralized SQLite database
and an interactive dashboard.

The system calculates a quantitative Risk Score (0-100) based on:

ISO 27001 Certification Status

Data Encryption Standards (AES-256 vs. None)

Audit Recency (Flags audits older than 365 days)

FEATURES

Risk Dashboard: Visualizes vendor risk distribution (High/Critical).

Automated Scoring: Python logic converts text data into risk tiers.

Compliance Audit: Scans database for expired assessments.

Database: Uses SQLite with normalized tables (Vendors + Assessments).

TECH STACK

Language: Python 3.10+

Frontend: Streamlit

Database: SQLite3

Data Processing: Pandas

INSTALLATION & SETUP

Install Dependencies
Open your terminal/command prompt and run:
pip install -r requirements.txt

Run the Application
Run the following command in the project folder:
streamlit run vendor_guard.py

USAGE GUIDE

Dashboard: View the charts and risk metrics.

Add Vendor: Input new vendor details to auto-calculate risk.

Audit Check: Run the script to find non-compliant vendors.

PROJECT FILES

vendor_guard.py   - The main application code
requirements.txt  - List of libraries needed
README.txt        - This documentation file
vendor_risk.db    - The database (created automatically on first run)