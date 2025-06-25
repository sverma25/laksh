# Mercury Financial Agent

A personal finance application to help you track and categorize your spending from various credit card statements.

## 🚀 Features

*   **Statement Processing**: Upload your credit card statements in CSV format from American Express, Chase, and Citi.
*   **Automatic Categorization**: An agentic workflow helps categorize each transaction into predefined categories and subcategories.
*   **Interactive Dashboard**: View your spending habits through a clean and intuitive interface.
*   **Dynamic Filtering**: Filter transactions by category or card type.
*   **Persistent Storage**: Transactions are saved locally in a SQLite database.

## 🛠️ Tech Stack

*   **Frontend**: Streamlit
*   **Backend**: Python
*   **Data Storage**: SQLite
*   **Libraries**: Pandas, Plotly

## ⚙️ Setup & Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd mercury-financial-agent
    ```

2.  **Create and activate the Conda environment:**
    ```bash
    conda create -n mercury python=3.9 -y
    conda activate mercury
    ```

3.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

## ▶️ How to Run

Once you have completed the setup, you can run the Streamlit application with the following command:

```bash
conda activate mercury
streamlit run app.py
```

The application will open in your default web browser.

## 📋 How to Use

1.  **Launch the application** as described above.
2.  **Upload your statements**: Use the file uploader to select one or more CSV files for your Amex, Chase, or Citi cards.
3.  **View your data**: The dashboard will automatically update with your latest transactions. The agent will attempt to categorize them, and you can see all transactions in the main table.
4.  **Filter your view**: Use the dropdown menus to filter the transactions by spending category or by the credit card used.

## 📸 Screenshots

*(Screenshots will be added here once the UI is more developed)*

## 🛣️ Future Roadmap

*   Implement advanced "Fitbit-style" data visualizations for spending breakdowns.
*   Enhance the agent's categorization abilities using a more powerful model (e.g., a local LLM).
*   Add the ability to manually re-categorize transactions.
*   Develop parsers for PDF statements.
*   Deploy the application to a private domain.
