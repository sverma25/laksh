import json
import logging
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from llm_processor import LLMAICSVProcessor

# Configure logging
from utils.logger import get_logger
logger = get_logger(__name__)

# --- PATHS ---
BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "config" / "categories.json"
DATA_DIR = BASE_DIR / "data"

# --- PAGE CONFIG ---
st.set_page_config(page_title="Laksh", page_icon="💸", layout="wide", initial_sidebar_state="expanded")

# --- SESSION STATE INITIALIZATION ---
if "transactions" not in st.session_state:
    st.session_state.transactions = pd.DataFrame()
if "files_processed" not in st.session_state:
    st.session_state.files_processed = False

# --- LOAD CONFIG ---
with open(CONFIG_FILE) as f:
    CATEGORIES_CONFIG = json.load(f)

# Extract categories and subcategories for backward compatibility
CATEGORIES = {cat: config["subcategories"] for cat, config in CATEGORIES_CONFIG.items()}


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


# Initialize AI processors

# Initialize LLM processor (will be None if no API key)
llm_processor = None
try:
    llm_processor = LLMAICSVProcessor()
    st.session_state.llm_available = True
except ValueError as e:
    st.session_state.llm_available = False
    logger.warning(f"LLM processor not available: {e}")


def calculate_category_spend(df, category):
    """Calculate total spend for a specific category."""
    if df.empty:
        return 0
    category_df = df[df["category"] == category]
    # Ensure we're using the correct amount column (should be positive after normalization)
    total = category_df["amount"].sum()
    logger.info(f"Category '{category}': {len(category_df)} transactions, total: ${total:.2f}")
    return total


def create_fitbit_style_chart(category_spend_data):
    """Create Fitbit-style horizontal bar charts for budget vs spend."""
    fig = go.Figure()

    categories = list(category_spend_data.keys())
    spends = [data["spend"] for data in category_spend_data.values()]
    budgets = [data["budget"] for data in category_spend_data.values()]

    # Calculate percentages
    percentages = [(spend / budget * 100) if budget > 0 else 0 for spend, budget in zip(spends, budgets)]

    # Colors based on percentage (green for under budget, orange for over)
    colors = ["#00C851" if pct <= 100 else "#FF6B35" for pct in percentages]

    # Add horizontal bars
    fig.add_trace(
        go.Bar(
            y=categories,
            x=spends,
            orientation="h",
            name="Spend",
            marker_color=colors,
            text=[f"${spend:,.0f}" for spend in spends],
            textposition="auto",
            hovertemplate="<b>%{y}</b><br>Spend: $%{x:,.2f}<br>Budget: $%{customdata:,.2f}<br>%{text}<extra></extra>",
            customdata=budgets,
        )
    )

    # Add budget reference lines
    for i, (category, budget) in enumerate(zip(categories, budgets)):
        fig.add_shape(
            type="line",
            x0=budget,
            y0=i - 0.3,
            x1=budget,
            y1=i + 0.3,
            line=dict(color="#FF6B35", width=3, dash="dash"),
            name="Budget",
        )

    # Theme-aware styling
    fig.update_layout(
        title="Monthly Spend vs Budget",
        xaxis_title="Amount ($)",
        yaxis_title="Categories",
        height=400,
        showlegend=False,
        # Use transparent backgrounds to adapt to theme
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=40, b=20),
        # Use a color that works well in both light and dark themes
        font=dict(color="#1f1f1f"),
        # Style axes with subtle colors
        xaxis=dict(
            gridcolor="rgba(128,128,128,0.2)",
            zerolinecolor="rgba(128,128,128,0.3)",
            showgrid=True,
            gridwidth=1,
            color="#1f1f1f",
        ),
        yaxis=dict(
            gridcolor="rgba(128,128,128,0.2)",
            zerolinecolor="rgba(128,128,128,0.3)",
            showgrid=False,
            color="#1f1f1f",
        ),
    )

    return fig


# --- MAIN APP ---
st.title("Laksh Financial Agent")
st.markdown("Welcome to your personal finance dashboard.")

# Add custom CSS for better dark mode support
st.markdown(
    """
<style>
    /* Dark mode compatible category cards */
    .category-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Ensure text is visible in both light and dark modes */
    .category-card h3 {
        margin: 0;
        font-size: 16px;
        color: white !important;
    }
    
    .category-card h2 {
        margin: 10px 0;
        font-size: 28px;
        color: white !important;
    }
    
    .category-card p {
        margin: 0;
        font-size: 14px;
        color: white !important;
    }
    
    .category-card .percentage {
        margin: 5px 0;
        font-size: 12px;
        color: white !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Initialize session state for tracking file uploads
# if "files_processed" not in st.session_state: # Removed this line
#     st.session_state.files_processed = False # Removed this line

# Create tabs for different views
tab1, tab2, tab3 = st.tabs(["📊 Spend Overview", "📋 Transaction Details", "🤖 AI Insights"])

with tab1:
    st.header("Upload Statements")
    uploaded_files = st.file_uploader(
        "Upload your credit card statements in CSV format",
        type=["csv"],
        accept_multiple_files=True,
    )

    # Process uploaded files
    if uploaded_files:  # TODO: Remove this, add a message
        files_processed_this_run = False
        all_transactions = []  # Initialize an empty list to collect all transactions

        for file in uploaded_files:
            card_type = get_card_type(file.name)
            if card_type == "Unknown":
                st.warning(f"Could not determine card type for {file.name}. Skipping.")
                continue

            try:
                # Read the CSV file
                raw_df = pd.read_csv(file)

                # Use AI processor to handle any CSV format
                st.info(f"Processing {file.name} with AI column detection...")

                # TODO: Remove LLM option tag, directly use LLM processor
                # Use LLM processor if available, otherwise fall back to keyword-based
                if llm_processor and st.session_state.get("llm_available", False):
                    st.info("🤖 Using LLM for intelligent categorization...")
                    processed_df = llm_processor.categorize_transactions(raw_df)
                    if not processed_df.empty:
                        processed_df["card"] = card_type
                        processed_df["processing_method"] = "llm_processor"
                else:
                    st.info("🔍 Using keyword-based categorization...")

                if processed_df.empty:
                    st.error(f"❌ Failed to process {file.name}. Please check the file format.")
                    continue

                # Add statement name
                processed_df["statement_name"] = file.name

                # Replace session state transactions instead of appending to prevent duplication
                # st.session_state.transactions = processed_df
                all_transactions.append(processed_df)
                st.success(f"✅ Successfully processed {len(processed_df)} transactions from {file.name}")

                # Show categorization summary
                categorized_count = len(processed_df[processed_df["category"] != "Uncategorized"])
                total_count = len(processed_df)
                if categorized_count > 0:
                    percentage = categorized_count / total_count * 100
                    st.info(
                        f"🤖 AI categorized {categorized_count}/{total_count} transactions "
                        f"({percentage:.1f}%)"
                    )

                files_processed_this_run = True

            except Exception as e:
                st.error(f"❌ Error processing {file.name}: {str(e)}")
                logger.error(f"Error processing {file.name}: {e}")

        # If files were successfully processed, trigger a rerun to refresh the dashboard
        if files_processed_this_run and not st.session_state.files_processed:
            st.session_state.transactions = pd.concat(all_transactions, ignore_index=True)
            st.session_state.files_processed = True
            st.rerun()

        # Reset the flag after processing
        if files_processed_this_run:
            st.session_state.files_processed = False

    st.divider()

    # --- CLEAR DATABASE SECTION ---
    st.subheader("Database Management")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear All Transactions", type="secondary"):
            try:
                st.session_state.transactions = pd.DataFrame()  # Clear session state
                st.success("✅ All transactions cleared from session!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error clearing database: {str(e)}")

    with col2:
        st.metric("Total Transactions in Session", len(st.session_state.transactions))

    st.divider()

    # --- DASHBOARD VIEW ---
    st.header("Monthly & Yearly Spend")

    # Load all transactions from the database
    all_transactions_df = st.session_state.transactions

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
            selected_card = st.selectbox(
                "Filter by Card", ["All"] + list(all_transactions_df["card"].unique())
            )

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
                        (filtered_df["date"].dt.date >= start_date)
                        & (filtered_df["date"].dt.date <= end_date)
                    ]
                except Exception:
                    # If date filtering fails, continue without it
                    pass

        # Search filter
        if search_term:
            filtered_df = filtered_df[
                filtered_df["description"].str.contains(search_term, case=False, na=False)
            ]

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

    if not all_transactions_df.empty:
        # Calculate spend by category
        category_spend_data = {}
        total_spend = 0
        total_budget = 0

        for category, config in CATEGORIES_CONFIG.items():
            spend = calculate_category_spend(all_transactions_df, category)
            budget = config["budget"]
            category_spend_data[category] = {
                "spend": spend,
                "budget": budget,
                "percentage": (spend / budget * 100) if budget > 0 else 0,
            }
            total_spend += spend
            total_budget += budget

        # Display big numbers
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Spend", f"${total_spend:,.0f}", delta=f"${total_spend - total_budget:+,.0f} vs budget"
            )

        with col2:
            st.metric("Total Budget", f"${total_budget:,.0f}")

        with col3:
            remaining = total_budget - total_spend
            st.metric(
                "Remaining", f"${remaining:,.0f}", delta_color="normal" if remaining >= 0 else "inverse"
            )

        st.divider()

        # Display category breakdown with big numbers
        st.subheader("Category Breakdown")

        # Create 2x3 grid for categories
        cols = st.columns(3)
        for i, (category, data) in enumerate(category_spend_data.items()):
            col_idx = i % 3
            with cols[col_idx]:
                # Create a styled metric card using CSS classes
                st.markdown(
                    f"""
                <div class="category-card">
                    <h3>{category}</h3>
                    <h2>${data['spend']:,.0f}</h2>
                    <p>Budget: ${data['budget']:,.0f}</p>
                    <p class="percentage">
                        {data['percentage']:.1f}% of budget
                    </p>
                </div>
                """,
                    unsafe_allow_html=True,
                )

        st.divider()

        # Fitbit-style chart
        st.subheader("Budget vs Spend Visualization")
        fig = create_fitbit_style_chart(category_spend_data)
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No transactions found. Upload your statements to see your spend overview!")
