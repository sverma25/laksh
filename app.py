import json
from pathlib import Path

import pandas as pd
import streamlit as st

import database as db

# --- PATHS ---
BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "config" / "categories.json"
DATA_DIR = BASE_DIR / "data"

# --- PAGE CONFIG ---
st.set_page_config(page_title="Mercury", page_icon="💸", layout="wide")

# --- DATABASE INITIALIZATION ---
db.init_db()

# --- LOAD CONFIG ---
with open(CONFIG_FILE) as f:
    CATEGORIES = json.load(f)


# --- HELPER FUNCTIONS ---
def get_card_type(filename):
    """Identifies the card type from the filename."""
    filename_lower = filename.lower()
    if "amex" in filename_lower:
        return "Amex"
    elif "chase" in filename_lower:
        return "Chase"
    elif "citi" in filename_lower:
        return "Citi"
    return "Unknown"


def agentic_categorization(df):
    """
    Placeholder for the agentic workflow to categorize transactions.
    Currently uses a very simple rule-based approach.
    """
    # In the future, this will be a call to a more sophisticated agent (e.g., an LLM)
    df["Category"] = "Uncategorized"
    df["Subcategory"] = "N/A"

    # Simple keyword matching for now
    for category, subcategories in CATEGORIES.items():
        for subcategory in subcategories:
            keywords = subcategory.lower().split("/")
            for keyword in keywords:
                if keyword in ["gas", "pge", "uber", "lyft", "coffee", "groceries"]:
                    df.loc[
                        df["description"].str.contains(keyword, case=False, na=False),
                        ["Category", "Subcategory"],
                    ] = [category, subcategory]

    return df


# --- MAIN APP ---
st.title("Mercury Financial Agent")
st.markdown("Welcome to your personal finance dashboard.")

# Initialize session state for tracking file uploads
if "files_processed" not in st.session_state:
    st.session_state.files_processed = False

st.header("Upload Statements")
uploaded_files = st.file_uploader(
    "Upload your Amex, Chase, or Citi statements (CSV format for now)",
    type=["csv"],
    accept_multiple_files=True,
)

# Process uploaded files
if uploaded_files:
    files_processed_this_run = False

    for file in uploaded_files:
        card_type = get_card_type(file.name)
        if card_type == "Unknown":
            st.warning(f"Could not determine card type for {file.name}. Skipping.")
            continue

        raw_df = pd.read_csv(file)
        # This part will need to be customized based on the actual CSV structure of each card statement
        # For now, let's assume some common column names
        # We will need to create parsers for each card type
        # For this example, let's assume columns are 'Date', 'Description', 'Amount'
        if all(col in raw_df.columns for col in ["Date", "Description", "Amount"]):
            processed_df = raw_df[["Date", "Description", "Amount"]].copy()
            processed_df = processed_df.rename(
                columns={"Date": "date", "Description": "description", "Amount": "amount"}
            )
            processed_df["card"] = card_type
            processed_df["statement_name"] = file.name

            # Agentic Step
            categorized_df = agentic_categorization(processed_df)

            # Save to database
            db.add_transactions_from_df(categorized_df)
            st.success(f"Processed and saved transactions from {file.name}")
            files_processed_this_run = True
        else:
            st.error(
                "Could not find the required columns ('Date', 'Description', 'Amount') in "
                f"{file.name}. Please ensure the CSV is in the correct format."
            )

    # If files were successfully processed, trigger a rerun to refresh the dashboard
    if files_processed_this_run and not st.session_state.files_processed:
        st.session_state.files_processed = True
        st.rerun()

    # Reset the flag after processing
    if files_processed_this_run:
        st.session_state.files_processed = False


st.divider()

# --- DASHBOARD VIEW ---
st.header("Monthly & Yearly Spend")

# Load all transactions from the database
all_transactions_df = db.get_all_transactions()

if not all_transactions_df.empty:
    # Dynamic filtering
    st.subheader("Filters")

    # Create filter columns
    col1, col2 = st.columns(2)

    with col1:
        selected_category = st.selectbox("Filter by Category", ["All"] + list(CATEGORIES.keys()))

        # Date range filter
        if "date" in all_transactions_df.columns:
            try:
                all_transactions_df["date"] = pd.to_datetime(all_transactions_df["date"], errors="coerce")
                min_date = all_transactions_df["date"].min()
                max_date = all_transactions_df["date"].max()

                if pd.notna(min_date) and pd.notna(max_date):
                    date_range = st.date_input(
                        "Date Range",
                        value=(min_date.date(), max_date.date()),
                        min_value=min_date.date(),
                        max_value=max_date.date(),
                    )
                else:
                    date_range = None
            except Exception:
                date_range = None
        else:
            date_range = None

    with col2:
        selected_card = st.selectbox("Filter by Card", ["All"] + list(all_transactions_df["card"].unique()))

        # Search filter
        search_term = st.text_input("Search in descriptions", placeholder="Enter keywords...")

    # Apply filters to the dataframe
    filtered_df = all_transactions_df.copy()

    # Category filter
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df["category"] == selected_category]

    # Card filter
    if selected_card != "All":
        filtered_df = filtered_df[filtered_df["card"] == selected_card]

    # Date range filter
    if date_range is not None and len(date_range) == 2 and "date" in filtered_df.columns:
        start_date, end_date = date_range
        if start_date and end_date:
            try:
                filtered_df = filtered_df[
                    (filtered_df["date"].dt.date >= start_date) & (filtered_df["date"].dt.date <= end_date)
                ]
            except Exception:
                # If date filtering fails, continue without it
                pass

    # Search filter
    if search_term:
        filtered_df = filtered_df[filtered_df["description"].str.contains(search_term, case=False, na=False)]

    # Display summary statistics
    st.subheader("Summary")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Transactions", len(filtered_df))

    with col2:
        total_amount = filtered_df["amount"].sum()
        st.metric("Total Amount", f"${total_amount:,.2f}")

    with col3:
        avg_amount = filtered_df["amount"].mean() if len(filtered_df) > 0 else 0
        st.metric("Average Transaction", f"${avg_amount:.2f}")

    with col4:
        max_amount = filtered_df["amount"].max() if len(filtered_df) > 0 else 0
        st.metric("Largest Transaction", f"${max_amount:.2f}")

    st.subheader("Spend Breakdown")
    # Placeholder for the Fitbit-style bar charts

    st.subheader("Filtered Transactions")
    if len(filtered_df) > 0:
        # Add a download button for filtered data
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="Download filtered data as CSV",
            data=csv,
            file_name=f"filtered_transactions_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )

        st.dataframe(filtered_df, use_container_width=True)
    else:
        st.info("No transactions match the selected filters.")
else:
    st.info("No transactions found. Upload your statements to get started!")
