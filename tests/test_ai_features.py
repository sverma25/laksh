#!/usr/bin/env python3
"""
Test script for AI features in Laksh Financial Agent.
This script tests the AI CSV processor with sample data.
"""

import pandas as pd

from ai_processor import AICSVProcessor


def test_ai_processor():
    """Test the AI processor with sample CSV files."""

    # Initialize AI processor
    processor = AICSVProcessor()

    # Test with Amex sample
    print("=== Testing Amex CSV Processing ===")
    amex_df = pd.read_csv("data/sample_amex.csv")
    print(f"Original columns: {list(amex_df.columns)}")

    processed_amex = processor.process_csv(amex_df, "Amex")
    print(f"Processed shape: {processed_amex.shape}")
    print(f"Processed columns: {list(processed_amex.columns)}")

    # Show categorization results
    categorized = processed_amex[processed_amex["category"] != "Uncategorized"]
    print(f"Categorized transactions: {len(categorized)}/{len(processed_amex)}")

    if not categorized.empty:
        print("\nCategorization examples:")
        for _, row in categorized.head().iterrows():
            desc = row["description"]
            cat = row["category"]
            subcat = row["subcategory"]
            conf = row["confidence"]
            print(f"  {desc} -> {cat}/{subcat} (confidence: {conf:.2f})")

    print("\n" + "=" * 50 + "\n")

    # Test with Chase sample
    print("=== Testing Chase CSV Processing ===")
    chase_df = pd.read_csv("data/sample_chase.csv")
    print(f"Original columns: {list(chase_df.columns)}")

    processed_chase = processor.process_csv(chase_df, "Chase")
    print(f"Processed shape: {processed_chase.shape}")
    print(f"Processed columns: {list(processed_chase.columns)}")

    # Show categorization results
    if not processed_chase.empty:
        categorized = processed_chase[processed_chase["category"] != "Uncategorized"]
        print(f"Categorized transactions: {len(categorized)}/{len(processed_chase)}")
    else:
        print("❌ No transactions processed - column detection failed")
        categorized = pd.DataFrame()

    if not categorized.empty:
        print("\nCategorization examples:")
        for _, row in categorized.head().iterrows():
            desc = row["description"]
            cat = row["category"]
            subcat = row["subcategory"]
            conf = row["confidence"]
            print(f"  {desc} -> {cat}/{subcat} (confidence: {conf:.2f})")

    print("\n" + "=" * 50 + "\n")

    # Test column detection specifically
    print("=== Testing Column Detection ===")

    # Test with various column name variations
    test_cases = [
        {"date": "Transaction Date", "description": "Description", "amount": "Amount"},
        {"date": "Posted Date", "description": "Payee", "amount": "Debit"},
        {"date": "Date", "description": "Merchant", "amount": "Transaction Amount"},
    ]

    for i, test_case in enumerate(test_cases):
        print(f"\nTest case {i+1}:")
        test_df = pd.DataFrame(
            {
                test_case["date"]: ["2024-01-01"],
                test_case["description"]: ["TEST MERCHANT"],
                test_case["amount"]: [10.00],
            }
        )

        detected_columns = processor.detect_columns(test_df)
        print(f"  Original columns: {list(test_df.columns)}")
        print(f"  Detected mapping: {detected_columns}")

        if detected_columns:
            normalized = processor.normalize_dataframe(test_df, detected_columns)
            print(f"  Normalized columns: {list(normalized.columns)}")
        else:
            print("  ❌ Column detection failed")


if __name__ == "__main__":
    test_ai_processor()
