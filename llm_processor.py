import json
import os
import time
from typing import Dict, List, Optional

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from prompts.prompts import (
    BATCH_TRANSACTION_CATEGORIZATION_PROMPT,
    COLUMN_MAPPING_PROMPT,
    TRANSACTION_CATEGORIZATION_PROMPT,
)
from utils.logger import get_logger

# Load environment variables
load_dotenv()

logger = get_logger(__name__)


class LLMAICSVProcessor:
    """Enhanced AI processor that uses LLM for categorization and budget analysis, including LLM-powered column detection."""

    REQUIRED_FIELDS = ["date", "description", "amount"]
    OPTIONAL_FIELDS = ["category", "mcc"]

    def __init__(self, categories_config_path: str = "config/categories.json", api_key: Optional[str] = None):
        # Load categories config
        with open(categories_config_path, "r") as f:
            self.categories_config = json.load(f)

        # Initialize LLM components
        self.client = self._connect_to_llm(api_key)
        # self.llm_categorizer = LLMTransactionCategorizer(self.categories_config, self.client)
        # self.llm_budget_analyzer = LLMBudgetAnalyzer(self.client)
        self.use_llm = True
        self.batch_size = 10  # Process transactions in batches to manage API costs

    def _connect_to_llm(self, api_key: Optional[str]) -> OpenAI:
        """Validate the API key."""
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

        if not self.api_key:
            raise ValueError(
                "OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter."
            )

        conn = OpenAI(api_key=self.api_key)

        if not conn:
            raise ValueError("Failed to connect to LLM API!")

        return conn

    def _llm_column_mapping(self, df: pd.DataFrame) -> Dict[str, Optional[str]]:
        """
        Use LLM to map standard fields to actual column names in the DataFrame.
        Returns a mapping from standard field to actual column name (or None if missing).
        """
        client = self.client
        header = list(df.columns)
        sample_rows = df.head(3).to_dict(orient="records")
        sample_rows_json = json.dumps(sample_rows, indent=2)
        prompt = COLUMN_MAPPING_PROMPT.format(header=header, sample_rows_json=sample_rows_json)

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant for CSV column mapping. Always respond with valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                max_tokens=300,
            )
            content = response.choices[0].message.content
            if content is None:
                logger.error("LLM did not return a column mapping response.")
                raise ValueError("LLM did not return a column mapping response.")

            # logger.info(f"LLM column mapping response: {content}")

            # Try to parse JSON
            try:
                mapping = json.loads(content)

                # Handle case where LLM returns a list instead of single object
                if isinstance(mapping, list) and len(mapping) > 0:
                    logger.warning("LLM returned a list, using first item")
                    mapping = mapping[0]

                logger.info(f"Successfully parsed column mapping: {mapping}")
                return mapping
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM JSON response: {e}")
                logger.error(f"Raw response content: {content}")

                # Try to extract JSON from the response if it's wrapped in other text
                import re

                json_match = re.search(r"\{.*\}", content, re.DOTALL)
                if json_match:
                    try:
                        extracted_json = json_match.group(0)
                        mapping = json.loads(extracted_json)
                        logger.info(f"Successfully extracted and parsed JSON: {mapping}")
                        return mapping
                    except json.JSONDecodeError:
                        pass

                # Fallback: try to create a basic mapping based on common patterns
                logger.warning("Using fallback column mapping based on common patterns")
                return self._fallback_column_mapping(header)

        except Exception as e:
            logger.error(f"LLM API call failed: {e}")
            # Fallback to basic mapping
            return self._fallback_column_mapping(header)

    def _fallback_column_mapping(self, header: List[str]) -> Dict[str, Optional[str]]:
        """
        Fallback column mapping using common patterns when LLM fails.
        """
        header_lower = [col.lower() for col in header]
        mapping: Dict[str, Optional[str]] = {
            "date": None,
            "description": None,
            "amount": None,
            "category": None,
            "merchant": None,
        }

        # Common patterns for date columns
        date_patterns = ["date", "transaction date", "post date", "posted date"]
        for pattern in date_patterns:
            for i, col in enumerate(header_lower):
                if pattern in col:
                    mapping["date"] = header[i]
                    break
            if mapping["date"]:
                break

        # Common patterns for description columns
        desc_patterns = ["description", "details", "payee", "merchant", "transaction description"]
        for pattern in desc_patterns:
            for i, col in enumerate(header_lower):
                if pattern in col:
                    mapping["description"] = header[i]
                    break
            if mapping["description"]:
                break

        # Common patterns for amount columns
        amount_patterns = ["amount", "debit", "credit", "transaction amount"]
        for pattern in amount_patterns:
            for i, col in enumerate(header_lower):
                if pattern in col:
                    mapping["amount"] = header[i]
                    break
            if mapping["amount"]:
                break

        # Common patterns for category columns
        category_patterns = ["category", "transaction category", "merchant category"]
        for pattern in category_patterns:
            for i, col in enumerate(header_lower):
                if pattern in col:
                    mapping["category"] = header[i]
                    break
            if mapping["category"]:
                break

        logger.info(f"Fallback column mapping: {mapping}")
        return mapping

    def _cleanup_name(self, col: str) -> str:
        # Normalize column name: lowercase, replace spaces/special chars with underscores
        normalized_col = col.lower().replace(" ", "_").replace("-", "_")
        # Remove special characters except underscores
        import re

        normalized_col = re.sub(r"[^a-z0-9_]", "", normalized_col)
        # Remove multiple consecutive underscores
        normalized_col = re.sub(r"_+", "_", normalized_col)
        # Remove leading/trailing underscores
        normalized_col = normalized_col.strip("_")

        return normalized_col

    def categorize_transactions_flexible(
        self, transactions: List[Dict], use_batching: bool = True, batch_size: int = 8
    ) -> List[Dict]:
        """
        Categorize transactions using LLM with flexible single/batch processing.

        Args:
            transactions: List of transaction dicts with 'description', 'amount', 'date'
            use_batching: Whether to use batch processing (faster) or single processing
            batch_size: Number of transactions per batch (only used if use_batching=True)

        Returns:
            List of categorization results with category, subcategory, confidence, reasoning
        """
        if not transactions:
            return []

        # Create categories text for the prompt
        categories_text = []
        for category, config in self.categories_config.items():
            budget = config.get("budget", "No budget set")
            subcategories = ", ".join(config["subcategories"])
            categories_text.append(f"- {category} (Budget: ${budget}): {subcategories}")

        if use_batching and len(transactions) > 1:
            return self._categorize_batch_flexible(transactions, categories_text, batch_size)
        else:
            return self._categorize_single_flexible(transactions, categories_text)

    def _categorize_single_flexible(self, transactions: List[Dict], categories_text: List[str]) -> List[Dict]:
        """Process transactions one by one."""
        results = []
        prompt = TRANSACTION_CATEGORIZATION_PROMPT.format(categories_text="\n".join(categories_text))

        for transaction in transactions:
            # Build context for the LLM
            context_parts = [f"Merchant: {transaction['description']}"]
            if transaction.get("amount") is not None:
                context_parts.append(f"Amount: ${abs(transaction['amount']):.2f}")
            if transaction.get("date"):
                context_parts.append(f"Date: {transaction['date']}")

            context = "\n".join(context_parts)

            try:
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": prompt},
                        {"role": "user", "content": f"Please categorize this transaction:\n{context}"},
                    ],
                    temperature=0.1,
                    max_tokens=200,
                )

                content = response.choices[0].message.content
                logger.info(f"LLM response content: {content}")
                if content is None:
                    results.append(self._fallback_categorization(transaction["description"]))
                    continue

                result = json.loads(content)
                logger.info(f"LLM response for '{transaction['description']}': {result}")
                if self._validate_categorization(result):
                    results.append(result)
                else:
                    logger.warning(f"Invalid LLM response for '{transaction['description']}': {result}")
                    results.append(self._fallback_categorization(transaction["description"]))

            except Exception as e:
                logger.error(f"LLM categorization failed for '{transaction['description']}': {e}")
                results.append(self._fallback_categorization(transaction["description"]))

            time.sleep(0.1)  # Rate limiting

        return results

    def _categorize_batch_flexible(
        self, transactions: List[Dict], categories_text: List[str], batch_size: int
    ) -> List[Dict]:
        """Process transactions in batches."""
        all_results = []

        for i in range(0, len(transactions), batch_size):
            batch = transactions[i : i + batch_size]
            batch_results = self._process_single_batch(batch, categories_text, batch_size)
            all_results.extend(batch_results)
            time.sleep(0.1)  # Rate limiting between batches

        return all_results

    def _process_single_batch(
        self, batch: List[Dict], categories_text: List[str], batch_size: int
    ) -> List[Dict]:
        """Process a single batch of transactions."""
        # Create batch prompt
        batch_prompt = "Please categorize the following transactions:\n\n"
        for i, transaction in enumerate(batch):
            batch_prompt += f"Transaction {i+1}:\n"
            batch_prompt += f"  Description: {transaction['description']}\n"
            if transaction.get("amount") is not None:
                batch_prompt += f"  Amount: ${transaction['amount']:.2f}\n"
            if transaction.get("date"):
                batch_prompt += f"  Date: {transaction['date']}\n"
            batch_prompt += "\n"

        # Format the prompt with categories and batch size
        prompt = BATCH_TRANSACTION_CATEGORIZATION_PROMPT.format(
            categories_text="\n".join(categories_text), batch_size=len(batch)
        )

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": batch_prompt},
                ],
                temperature=0.1,
                max_tokens=800,  # Increased for batch processing
            )

            content = response.choices[0].message.content
            logger.info(f"Getting batch content: {content}")
            if content is None:
                return [self._fallback_categorization("") for _ in batch]

            # Parse and validate JSON response
            try:
                results = json.loads(content)
                results = results["results"]

                # Validate response format and size
                if isinstance(results, list) and len(results) == len(batch):
                    # Validate each result
                    valid_results = []
                    for i, result in enumerate(results):
                        if self._validate_categorization(result):
                            valid_results.append(result)
                        else:
                            logger.warning(f"Invalid result for transaction {i+1}: {result}")
                            valid_results.append(self._fallback_categorization(batch[i]["description"]))
                    return valid_results
                else:
                    logger.warning(
                        f"Invalid response format. Expected list of {len(batch)} items, got: {type(results)}"
                    )
                    return [self._fallback_categorization("") for _ in batch]

            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse batch JSON response: {e}")
                return [self._fallback_categorization("") for _ in batch]

        except Exception as e:
            logger.error(f"Batch LLM categorization failed: {e}")
            return [self._fallback_categorization("") for _ in batch]

    def _validate_categorization(self, result: Dict) -> bool:
        """Validate that the LLM response contains valid categories."""
        if not all(key in result for key in ["category", "subcategory", "confidence"]):
            return False

        # Check if category exists in config
        if result["category"] not in self.categories_config:
            return False

        # Check if subcategory exists in the category
        if result["subcategory"] not in self.categories_config[result["category"]]["subcategories"]:
            return False

        # Validate confidence score
        if not (0 <= result["confidence"] <= 1):
            return False

        return True

    def _fallback_categorization(self, description: str) -> Dict:
        """Fallback categorization when LLM fails."""
        return {
            "category": "Uncategorized",
            "subcategory": "N/A",
            "confidence": 0.0,
            "reasoning": "LLM categorization failed, using fallback",
        }

    def _rename_columns(self, df: pd.DataFrame, mapping: Dict[str, Optional[str]]) -> pd.DataFrame:
        """
        Create a simplified DataFrame with only essential columns:
        - Original data (key columns)
        - Transformed data (normalized amounts, dates)
        - LLM outputs (category, confidence, reasoning)
        """
        simplified_df = pd.DataFrame()

        # Add normalized columns based on mapping
        for standard_field, actual_col in mapping.items():
            if actual_col and actual_col in df.columns:
                simplified_df[standard_field] = df[actual_col]

        logger.info(f"Simplified df columns: {simplified_df.columns}")
        logger.info(f"Original df columns: {df.columns}")
        # Add all other columns from original DataFrame
        for col in df.columns:
            normalized_col = self._cleanup_name(col)
            if normalized_col not in simplified_df.columns:
                simplified_df[f"original_{normalized_col}"] = df[col]

        return simplified_df

    def categorize_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detect and map columns using LLM, rename columns, normalize, then categorize transactions using LLM in batches.
        """
        if df.empty:
            return df

        logger.info(f"Starting LLM column mapping, renaming, and categorization for {len(df)} transactions")

        # 1. LLM column mapping
        mapping = self._llm_column_mapping(df)
        logger.info(f"LLM column mapping: {mapping}")

        # 2. Rename columns to standard schema
        df_renamed = self._rename_columns(df, mapping)
        logger.info(f"LLM renamed columns: {df_renamed.columns}")
        logger.info(f"LLM new dataframe: {df_renamed.head(10)}")

        # 3. Check for required fields
        for field in self.REQUIRED_FIELDS:
            if field not in df_renamed.columns:
                logger.error(f"Required field '{field}' not found after renaming.")
                return pd.DataFrame()  # Fail gracefully

        # 4. Normalize DataFrame (ensure optional columns and init categorization columns)
        normalized_df = df_renamed.copy()

        # Initialize categorization columns
        normalized_df["category"] = "Uncategorized"
        normalized_df["subcategory"] = "N/A"
        normalized_df["confidence"] = 0.0
        normalized_df["ai_reasoning"] = ""

        # 4.5. Handle amount normalization - filter payments and make purchases positive
        if "amount" in normalized_df.columns:
            # Convert to numeric, handling any non-numeric values
            normalized_df["amount"] = pd.to_numeric(normalized_df["amount"], errors="coerce")

            # Filter out payments (positive amounts) - these are credits/refunds
            # Keep only purchases (negative amounts) and make them positive
            purchase_mask = (
                normalized_df["amount"] < 0
            )  # TODO: Can re-add this if its not payments but item refund
            normalized_df = normalized_df[purchase_mask].copy()

            # Make purchases positive (remove negative sign)
            if not normalized_df.empty:
                normalized_df["amount"] = np.abs(normalized_df["amount"])

            removed_count = len(df_renamed) - len(normalized_df)
            logger.info(
                f"Filtered to {len(normalized_df)} purchase transactions "
                f"(removed {removed_count} payments)"
            )

        # 5. LLM categorization using flexible approach
        categorized_df = normalized_df.copy()

        # Prepare transaction data for categorization
        transactions = []
        for idx, row in categorized_df.iterrows():
            transactions.append(
                {
                    "description": str(row["description"]),
                    "amount": float(row["amount"]) if pd.notna(row["amount"]) else None,
                    "date": str(row["date"]) if pd.notna(row["date"]) else None,
                }
            )

        # Use flexible categorization (batching by default)
        results = self.categorize_transactions_flexible(transactions, use_batching=False, batch_size=8)

        # Update DataFrame with results
        for idx, result in enumerate(results):
            if idx < len(categorized_df):
                categorized_df.at[categorized_df.index[idx], "category"] = result["category"]
                categorized_df.at[categorized_df.index[idx], "subcategory"] = result["subcategory"]
                categorized_df.at[categorized_df.index[idx], "confidence"] = result["confidence"]
                categorized_df.at[categorized_df.index[idx], "ai_reasoning"] = result.get("reasoning", "")

                logger.info(
                    f"Categorized '{transactions[idx]['description'][:50]}...' as "
                    f"{result['category']}/{result['subcategory']} "
                    f"(confidence: {result['confidence']:.2f})"
                )

        return categorized_df
