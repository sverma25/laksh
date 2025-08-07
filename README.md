# Laksh Financial Agent

A personal finance application to help you track and categorize your spending from various credit card statements with budget tracking and beautiful visualizations.

## 🚀 Features

*   **AI-Powered CSV Processing**: Upload CSV statements from any bank with any column format. The AI automatically detects and maps columns like "Transaction Date", "Posted Date", "Payee", "Description", "Debit", "Amount", etc.
*   **🤖 LLM Transaction Categorization**: Advanced AI that dynamically understands merchant names and context to categorize transactions with confidence scoring and reasoning.
*   **📊 LLM Budget Analysis**: Intelligent budget recommendations based on spending patterns, with actionable insights and personalized advice.
*   **Universal Bank Support**: Works with American Express, Chase, Citi, and any other bank that exports CSV statements.
*   **Budget Tracking**: Set monthly budgets for each spending category and track your progress.
*   **Spend Overview**: Beautiful dashboard showing your total spend, budget, and remaining amounts with big, easy-to-read numbers.
*   **Fitbit-Style Charts**: Horizontal bar charts comparing your actual spend against budget targets, inspired by Fitbit's sleep tracking UI.
*   **Interactive Dashboard**: View your spending habits through a clean and intuitive interface with tabbed navigation.
*   **Dynamic Filtering**: Filter transactions by category, card type, date range, or search terms.
*   **Persistent Storage**: Transactions are saved locally in a SQLite database with AI processing metadata.

## 🛠️ Tech Stack

*   **Frontend**: Streamlit
*   **Backend**: Python
*   **Data Storage**: SQLite
*   **Visualization**: Plotly
*   **Data Processing**: Pandas
*   **AI/ML**: OpenAI GPT-4o-mini, Custom LLM Processors

## ⚙️ Setup & Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd laksh-financial-agent
    ```

2.  **Create and activate the Conda environment:**
    ```bash
    conda create -n laksh python=3.12 -y
    conda activate laksh
    ```

3.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up LLM features (optional):**
    ```bash
    # Get an OpenAI API key from https://platform.openai.com/api-keys
    export OPENAI_API_KEY="sk-your-api-key-here"
    ```
    
    See [LLM_SETUP.md](LLM_SETUP.md) for detailed setup instructions.

## ▶️ How to Run

Once you have completed the setup, you can run the Streamlit application with the following command:

```bash
conda activate laksh
streamlit run app.py
```

The application will open in your default web browser.

## 📋 How to Use

### Spend Overview Tab
1. **View Big Numbers**: See your total spend, budget, and remaining amount at the top of the dashboard.
2. **Category Breakdown**: Each spending category displays in a beautiful card with spend amount, budget, and percentage.
3. **Budget vs Spend Chart**: Fitbit-style horizontal bar charts show your spend compared to budget with color coding (green = under budget, orange = over budget).

### Transaction Details Tab
1.  **Upload any CSV statement**: Use the file uploader to select CSV files from any bank. The AI will automatically detect the column format and process your data.
2.  **AI-powered categorization**: Watch as the AI intelligently categorizes your transactions based on merchant names. You'll see a summary of how many transactions were successfully categorized.
3.  **View your data**: The dashboard will automatically update with your latest transactions. All transactions are displayed in the main table with their AI-assigned categories and confidence scores.
4.  **Filter your view**: Use the dropdown menus to filter the transactions by spending category, card type, date range, or search terms.
5.  **Download data**: Export filtered transaction data as CSV.

### AI Insights Tab
1.  **LLM Budget Analysis**: Get intelligent budget recommendations based on your spending patterns.
2.  **Spending Insights**: Discover patterns and anomalies in your financial behavior.
3.  **Action Items**: Receive personalized action items to improve your financial health.
4.  **AI Reasoning**: See how the LLM categorized your transactions with detailed reasoning.

## 🤖 AI Features

### Intelligent Column Detection
The AI processor automatically detects and maps CSV columns regardless of the bank's format:

- **Date columns**: "Transaction Date", "Posted Date", "Date", "Transaction Date"
- **Description columns**: "Description", "Payee", "Merchant", "Transaction Description"
- **Amount columns**: "Amount", "Debit", "Credit", "Transaction Amount"

### Smart Merchant Categorization
The AI analyzes merchant names and categorizes transactions using:

- **Keyword matching**: Recognizes common merchant names and chains
- **Confidence scoring**: Each categorization includes a confidence score (0.0-1.0)
- **Expanded vocabulary**: Includes synonyms and common variations (e.g., "Starbucks" → Coffee, "Shell" → Gas)

### Supported Merchant Types
The AI recognizes and categorizes transactions for:

- **Groceries**: Safeway, Trader Joe's, Whole Foods, Target, Costco
- **Coffee**: Starbucks, Peet's, Blue Bottle, Philz
- **Transportation**: Uber, Lyft, Shell, Chevron, public transit
- **Entertainment**: Netflix, Spotify, movie theaters
- **Utilities**: PG&E, Comcast, Verizon, AT&T
- **And many more** based on the categories in your configuration

## 🎯 Budget Configuration

Budgets are configured in `config/categories.json`. Each category has a `budget` field that sets the monthly spending target:

```json
{
    "Food": {
        "budget": 800,
        "subcategories": [
            "Groceries/Household",
            "Takeout",
            "Dine out",
            "Coffee"
        ]
    }
}
```

You can modify these budgets to match your financial goals.

## 📸 Screenshots

*(Screenshots will be added here once the UI is more developed)*

## 🛣️ Future Roadmap

*   **Enhanced AI Categorization**: Implement machine learning models for even more accurate transaction categorization.
*   **Manual Re-categorization**: Add the ability to manually edit transaction categories and train the AI from corrections.
*   **PDF Statement Support**: Develop parsers for PDF credit card statements.
*   **Historical Trends**: Add time-series analysis and spending trend visualization.
*   **Goal Setting**: Allow users to set and track financial goals beyond monthly budgets.
*   **Export Features**: Add support for exporting data to other financial applications.
*   **Deployment**: Deploy the application to a private domain for easy access.
*   **Multi-language Support**: Support for international banks and non-English merchant names.

## 🎨 UI Design Inspiration

The budget tracking interface is inspired by Fitbit's sleep tracking UI, featuring:
- Clean, minimalist design with big, readable numbers
- Color-coded progress indicators (green for healthy, orange for over-budget)
- Horizontal bar charts with clear budget reference lines
- Card-based layout for easy scanning of key metrics
