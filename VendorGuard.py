import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime, date

# 1. Connect to Database (or create it if it doesn't exist)
# I'm using SQLite because it's built into Python and easy to use.
conn = sqlite3.connect("vendor_risk.db")
c = conn.cursor()

# Create tables if they don't exist yet
# Table for basic vendor info
c.execute('''CREATE TABLE IF NOT EXISTS vendors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                industry TEXT,
                contact TEXT
            )''')

# Table for the security data.
# 'vendor_id' links this to the first table.
c.execute('''CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_id INTEGER,
                iso_27001 BOOLEAN,
                encryption TEXT,
                audit_date TEXT,
                score INTEGER,
                tier TEXT,
                FOREIGN KEY(vendor_id) REFERENCES vendors(id)
            )''')
conn.commit()


# 2. Risk Calculation Logic
# This calculates a score from 0-100 based on the inputs
def get_risk_score(iso, encryption, last_audit_str):
    risk_points = 0

    # Penalty for no ISO certification
    if not iso:
        risk_points += 30

    # Penalty for weak encryption
    if encryption == "None":
        risk_points += 50
    elif encryption == "AES-128":
        risk_points += 10

    # Check if the audit is too old (more than 1 year)
    audit_date_obj = datetime.strptime(last_audit_str, "%Y-%m-%d").date()
    days_passed = (date.today() - audit_date_obj).days

    if days_passed > 365:
        risk_points += 20

    # Cap the score at 100
    final_score = min(risk_points, 100)

    # Decide the risk tier
    if final_score >= 75:
        tier = "CRITICAL"
    elif final_score >= 40:
        tier = "HIGH"
    elif final_score >= 20:
        tier = "MEDIUM"
    else:
        tier = "LOW"

    return final_score, tier


# 3. Main App Layout
st.title("VendorGuard: Risk Management System")

# Using Tabs is easier than a sidebar
tab1, tab2, tab3 = st.tabs(["Dashboard", "Add Vendor", "Audit Check"])

# --- TAB 1: DASHBOARD ---
with tab1:
    st.header("Risk Overview")

    # Simple SQL join to get the data I need
    query = """
    SELECT v.name, v.industry, a.score, a.tier 
    FROM vendors v 
    JOIN assessments a ON v.id = a.vendor_id
    """
    df = pd.read_sql(query, conn)

    if not df.empty:
        # Show key metrics
        col1, col2 = st.columns(2)
        col1.metric("Total Vendors", len(df))
        col2.metric("High/Critical Risks", len(df[df['score'] >= 40]))

        # Show the raw data
        st.dataframe(df)

        # Built-in Streamlit chart (Simpler than Matplotlib)
        st.subheader("Risk Distribution")
        st.bar_chart(df['tier'].value_counts())

    else:
        st.info("No data yet. Go to 'Add Vendor' tab.")

# --- TAB 2: ADD DATA ---
with tab2:
    st.header("Onboard New Vendor")

    # Using a form so the page doesn't reload on every click
    with st.form("entry_form"):
        name = st.text_input("Vendor Name")
        industry = st.selectbox("Industry", ["Tech", "Finance", "Consulting"])
        contact = st.text_input("Contact Email")

        st.markdown("---")
        st.write("Security Details")
        iso_cert = st.checkbox("Has ISO 27001?")
        enc_type = st.selectbox("Encryption", ["AES-256", "AES-128", "None"])
        audit_dt = st.date_input("Last Audit Date")

        submitted = st.form_submit_button("Save Vendor")

        if submitted:
            # Calculate score using the function
            score, tier = get_risk_score(iso_cert, enc_type, str(audit_dt))

            # Save to DB
            c.execute("INSERT INTO vendors (name, industry, contact) VALUES (?, ?, ?)",
                      (name, industry, contact))
            v_id = c.lastrowid

            c.execute(
                "INSERT INTO assessments (vendor_id, iso_27001, encryption, audit_date, score, tier) VALUES (?, ?, ?, ?, ?, ?)",
                (v_id, iso_cert, enc_type, str(audit_dt), score, tier))
            conn.commit()

            st.success(f"Saved! Risk Score: {score} ({tier})")

# --- TAB 3: AUTOMATION ---
with tab3:
    st.header("Compliance Audit Script")
    st.write("Checks for vendors with expired audits (> 1 year).")

    if st.button("Run Audit Scan"):
        # Get dates from DB
        df_audit = pd.read_sql("SELECT v.name, a.audit_date FROM vendors v JOIN assessments a ON v.id = a.vendor_id",
                               conn)

        flagged_vendors = []
        today = date.today()

        # Loop through and check dates
        for index, row in df_audit.iterrows():
            audit_obj = datetime.strptime(row['audit_date'], "%Y-%m-%d").date()
            if (today - audit_obj).days > 365:
                flagged_vendors.append(row['name'])

        if len(flagged_vendors) > 0:
            st.error(f"Found {len(flagged_vendors)} non-compliant vendors!")
            st.write(flagged_vendors)
        else:
            st.success("All vendors are compliant.")