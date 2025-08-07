#!/usr/bin/env python3
"""
Test script for LLM features in Laksh Financial Agent.
This script tests the LLM-based transaction categorization and budget analysis.
"""

import os

import pandas as pd

from llm_processor import (
    LLMAICSVProcessor,
    LLMBudgetAnalyzer,
    LLMTransactionCategorizer,
)


def test_llm_features():
    """Test the LLM features with sample data."""

    # Check if API key is available
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment variables")
        print("💡 Set your OpenAI API key to test LLM features:")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        return

    print("✅ OpenAI API key found")

    try:
        # Test LLM Transaction Categorizer
        print("\n=== Testing LLM Transaction Categorizer ===")

        # Load categories config
        import json

        with open("config/categories.json", "r") as f:
            categories_config = json.load(f)

        categorizer = LLMTransactionCategorizer(categories_config, api_key)

        # Test some sample transactions
        test_transactions = [
            "STARBUCKS COFFEE",
            "SHELL GAS STATION",
            "SAFEWAY GROCERIES",
            "UBER RIDE",
            "NETFLIX SUBSCRIPTION",
            "AMAZON.COM",
            "PG&E UTILITIES",
            "PEETS COFFEE",
            "TARGET STORE",
            "LYFT RIDE",
        ]

        for transaction in test_transactions:
            print(f"\nCategorizing: {transaction}")
            result = categorizer.categorize_transaction(transaction, amount=25.0)
            print(
                f"  Result: {result['category']}/{result['subcategory']} (confidence: {result['confidence']:.2f})"
            )
            print(f"  Reasoning: {result.get('reasoning', 'N/A')}")

        # Test LLM Budget Analyzer
        print("\n=== Testing LLM Budget Analyzer ===")

        # Create sample transaction data
        sample_data = {
            "date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"],
            "description": ["STARBUCKS", "SAFEWAY", "UBER", "NETFLIX", "SHELL"],
            "amount": [-5.50, -75.30, -15.20, -15.99, -45.00],
            "category": ["Food", "Food", "Transportation", "Fixed Costs", "Fixed Costs"],
            "subcategory": [
                "Coffee",
                "Groceries/Household",
                "Rideshare (Uber, Lyft)",
                "Subscriptions",
                "Gas and Electric (PG&E)",
            ],
        }

        transactions_df = pd.DataFrame(sample_data)

        # Create sample budgets
        current_budgets = {
            "Fixed Costs": 2000,
            "Food": 800,
            "Transportation": 300,
            "Entertainment": 200,
            "Wants": 500,
            "Misc": 100,
        }

        analyzer = LLMBudgetAnalyzer(api_key)
        recommendations = analyzer.analyze_spending_and_budget(transactions_df, current_budgets)

        if "error" not in recommendations:
            print("✅ Budget analysis successful!")
            print(f"Overall Assessment: {recommendations.get('overall_assessment', 'N/A')}")

            if "budget_recommendations" in recommendations:
                print("\nBudget Recommendations:")
                for rec in recommendations["budget_recommendations"]:
                    print(f"  {rec['category']}: ${rec['current_budget']} → ${rec['recommended_budget']}")
                    print(f"    Reasoning: {rec['reasoning']}")

            if "spending_insights" in recommendations:
                print("\nSpending Insights:")
                for insight in recommendations["spending_insights"]:
                    print(f"  • {insight}")

            if "action_items" in recommendations:
                print("\nAction Items:")
                for action in recommendations["action_items"]:
                    print(f"  • {action}")
        else:
            print(f"❌ Budget analysis failed: {recommendations['error']}")

        # Test LLM AI CSV Processor
        print("\n=== Testing LLM AI CSV Processor ===")

        processor = LLMAICSVProcessor(api_key=api_key)

        # Test with sample CSV data
        sample_csv_data = {
            "Transaction Date": ["2024-01-01", "2024-01-02"],
            "Description": ["STARBUCKS COFFEE", "SHELL GAS STATION"],
            "Amount": [4.50, 45.23],
        }

        sample_df = pd.DataFrame(sample_csv_data)
        processed_df = processor.categorize_transactions(sample_df)

        print(f"Processed {len(processed_df)} transactions")
        for _, row in processed_df.iterrows():
            print(
                f"  {row['description']} → {row['category']}/{row['subcategory']} (confidence: {row['confidence']:.2f})"
            )

        print("\n✅ All LLM tests completed successfully!")

    except Exception as e:
        print(f"❌ Error during LLM testing: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    test_llm_features()
