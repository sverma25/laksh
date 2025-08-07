# LLM Features Setup Guide

## Overview

The Laksh Financial Agent now includes advanced LLM (Large Language Model) features for intelligent transaction categorization and budget analysis. These features use OpenAI's GPT models to provide more accurate and context-aware financial insights.

## Features

### 🤖 LLM Transaction Categorization
- **Dynamic Understanding**: LLM analyzes merchant names and context to categorize transactions
- **Confidence Scoring**: Each categorization includes a confidence score and reasoning
- **Context Awareness**: Considers transaction amounts, original categories, and MCC codes
- **Fallback Safety**: Falls back to keyword-based categorization if LLM fails

### 📊 LLM Budget Analysis
- **Intelligent Recommendations**: AI analyzes spending patterns and suggests budget improvements
- **Actionable Insights**: Provides specific action items and spending insights
- **Personalized Advice**: Considers your lifestyle and spending habits

## Setup Instructions

### 1. Get an OpenAI API Key

1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign up or log in to your account
3. Create a new API key
4. Copy the API key (it starts with `sk-`)

### 2. Set Environment Variable

#### Option A: Export in Terminal
```bash
export OPENAI_API_KEY="sk-your-api-key-here"
```

#### Option B: Create .env File
Create a `.env` file in the project root:
```
OPENAI_API_KEY=sk-your-api-key-here
```

#### Option C: Set in Streamlit
When running the app, you can set the environment variable:
```bash
OPENAI_API_KEY=sk-your-api-key-here streamlit run app.py
```

### 3. Install Dependencies

The required packages are already in `requirements.txt`:
```bash
pip install openai python-dotenv
```

### 4. Test LLM Features

Run the test script to verify everything works:
```bash
python test_llm_features.py
```

## Usage

### In the Web App

1. **Upload Statements**: Use the "Transaction Details" tab to upload CSV files
2. **LLM Categorization**: The app will automatically use LLM if API key is available
3. **AI Insights**: Visit the "🤖 AI Insights" tab for budget recommendations

### API Costs

- **Model**: Uses `gpt-4o-mini` for cost efficiency
- **Cost**: Approximately $0.00015 per 1K input tokens + $0.0006 per 1K output tokens
- **Typical Cost**: ~$0.01-0.05 per 100 transactions
- **Batch Processing**: Transactions are processed in batches to manage costs

### Configuration

You can customize LLM settings by modifying the `LLMAICSVProcessor` class:

```python
# In llm_processor.py
response = self.client.chat.completions.create(
    model="gpt-4o-mini",  # Change model here
    temperature=0.1,      # Adjust creativity (0.0-1.0)
    max_tokens=200,       # Adjust response length
)
```

## Troubleshooting

### Common Issues

1. **"LLM processor not available"**
   - Check that `OPENAI_API_KEY` is set correctly
   - Verify the API key is valid and has credits

2. **"Failed to parse AI analysis response"**
   - This is usually a temporary API issue
   - Try again or check your internet connection

3. **High API costs**
   - Reduce batch size in `LLMAICSVProcessor`
   - Use keyword-based categorization for bulk processing

### Fallback Behavior

If LLM features are unavailable, the app automatically falls back to:
- Keyword-based transaction categorization
- Basic budget tracking
- All other features remain functional

## Security Notes

- **API Key**: Never commit your API key to version control
- **Data Privacy**: Transaction data is sent to OpenAI for processing
- **Local Storage**: All processed data is stored locally in SQLite

## Support

If you encounter issues:
1. Check the console logs for error messages
2. Verify your API key and internet connection
3. Try the test script to isolate issues
4. Check OpenAI's service status at [status.openai.com](https://status.openai.com) 