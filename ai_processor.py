import json
import logging
import re
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Tuple

import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AICSVProcessor:
    """
    AI-powered CSV processor that can handle various bank statement formats
    and intelligently categorize transactions.
    """

    def __init__(self, categories_config_path: str = "config/categories.json"):
        """Initialize the AI processor with categories configuration."""
        self.categories_config = self._load_categories_config(categories_config_path)
        self.column_mapping = self._create_column_mapping()
        self.merchant_keywords = self._create_merchant_keywords()

    def _load_categories_config(self, config_path: str) -> Dict:
        """Load categories configuration from JSON file."""
        try:
            with open(config_path, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load categories config: {e}")
            return {}

    def _create_column_mapping(self) -> Dict[str, List[str]]:
        """Create mapping of expected columns to possible variations."""
        return {
            "date": [
                "date",
                "transaction_date",
                "post_date",
                "posted_date",
                "transaction date",
                "post date",
                "posted date",
            ],
            "description": [
                "description",
                "merchant",
                "payee",
                "transaction_description",
                "merchant name",
                "payee name",
            ],
            "amount": [
                "amount",
                "debit",
                "credit",
                "transaction_amount",
                "debit amount",
                "credit amount",
                "transaction amount",
            ],
            "category": ["category", "transaction_category", "merchant_category", "mcc"],
            "mcc": ["mcc", "merchant_category_code", "category_code"],
        }

    def _create_merchant_keywords(self) -> Dict[str, Dict[str, List[str]]]:
        """Create keyword mappings for merchant categorization."""
        keywords: Dict[str, Dict[str, List[str]]] = {}

        for category, config in self.categories_config.items():
            keywords[category] = {}
            for subcategory in config.get("subcategories", []):
                # Extract keywords from subcategory names
                subcategory_keywords = self._extract_keywords_from_subcategory(subcategory)
                keywords[category][subcategory] = subcategory_keywords

        return keywords

    def _extract_keywords_from_subcategory(self, subcategory: str) -> List[str]:
        """Extract relevant keywords from subcategory names."""
        # Split by common delimiters and clean up
        keywords = re.split(r"[\/\s\(\)]+", subcategory.lower())
        keywords = [kw.strip() for kw in keywords if kw.strip() and len(kw.strip()) > 2]

        # Add common variations and synonyms
        keyword_expansions = {
            "groceries": [
                "safeway",
                "trader joe",
                "whole foods",
                "sprouts",
                "kroger",
                "walmart",
                "target",
                "costco",
            ],
            "coffee": ["starbucks", "peets", "blue bottle", "philz", "dunkin", "coffee"],
            "gas": ["shell", "chevron", "exxon", "mobil", "76", "arco", "gas station"],
            "uber": ["uber", "lyft", "rideshare"],
            "lyft": ["uber", "lyft", "rideshare"],
            "rent": ["rent", "apartment", "housing"],
            "internet": ["comcast", "xfinity", "at&t", "verizon", "internet", "wifi"],
            "mobile": ["verizon", "at&t", "tmobile", "sprint", "phone", "mobile"],
            "subscriptions": ["netflix", "spotify", "hulu", "amazon prime", "youtube", "subscription"],
            "dine out": ["restaurant", "dining", "dine", "eat out"],
            "takeout": ["doordash", "ubereats", "grubhub", "postmates", "takeout", "delivery"],
            "movie": ["amc", "regal", "cinemark", "movie", "theater"],
            "alcohol": ["liquor", "wine", "beer", "bar", "pub", "alcohol"],
            "clothing": ["nike", "adidas", "gap", "old navy", "target", "amazon", "clothing", "apparel"],
            "fitness": ["gym", "fitness", "planet fitness", "24 hour fitness", "equinox", "peloton"],
            "medical": ["cvs", "walgreens", "pharmacy", "doctor", "medical", "healthcare"],
            "gifts": ["gift", "present", "amazon", "target", "walmart"],
            "travel": ["hotel", "airbnb", "airline", "delta", "united", "american", "southwest", "travel"],
            "utilities": ["pge", "pacific gas", "electric", "gas", "utility", "water", "sewer"],
        }

        # Add expanded keywords for matches
        expanded_keywords = []
        for keyword in keywords:
            expanded_keywords.append(keyword)
            if keyword in keyword_expansions:
                expanded_keywords.extend(keyword_expansions[keyword])

        return list(set(expanded_keywords))

    def detect_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Intelligently detect which columns correspond to required fields.

        Args:
            df: Input DataFrame with unknown column structure

        Returns:
            Dictionary mapping required fields to actual column names
        """
        logger.info("Starting column detection for CSV with columns: %s", list(df.columns))

        detected_columns = {}
        df_columns_lower = [col.lower().strip() for col in df.columns]

        for required_field, possible_names in self.column_mapping.items():
            detected_col = None

            # Try exact matches first
            for possible_name in possible_names:
                if possible_name in df_columns_lower:
                    detected_col = df.columns[df_columns_lower.index(possible_name)]
                    break

            # If no exact match, try fuzzy matching
            if not detected_col:
                best_match = self._fuzzy_match_column(required_field, df.columns)
                if best_match and best_match[1] > 0.6:  # Threshold for confidence
                    detected_col = best_match[0]

            if detected_col:
                detected_columns[required_field] = detected_col
                logger.info(f"Detected '{required_field}' -> '{detected_col}'")
            else:
                logger.warning(f"Could not detect column for '{required_field}'")

        return detected_columns

    def _fuzzy_match_column(self, target: str, columns: List[str]) -> Optional[Tuple[str, float]]:
        """Find the best fuzzy match for a target column name."""
        best_match = None
        best_score = 0

        for col in columns:
            score = SequenceMatcher(None, target.lower(), col.lower()).ratio()
            if score > best_score:
                best_score = score
                best_match = (col, score)

        return best_match

    def normalize_dataframe(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> pd.DataFrame:
        """
        Normalize DataFrame to standard schema using detected column mapping.

        Args:
            df: Original DataFrame
            column_mapping: Mapping of required fields to actual column names

        Returns:
            Normalized DataFrame with standard column names
        """
        logger.info("Normalizing DataFrame with column mapping: %s", column_mapping)

        normalized_df = pd.DataFrame()

        # Map required columns
        if "date" in column_mapping:
            normalized_df["date"] = df[column_mapping["date"]]
        else:
            logger.error("Date column not detected - cannot proceed")
            return pd.DataFrame()

        if "description" in column_mapping:
            normalized_df["description"] = df[column_mapping["description"]]
        else:
            logger.error("Description column not detected - cannot proceed")
            return pd.DataFrame()

        if "amount" in column_mapping:
            normalized_df["amount"] = df[column_mapping["amount"]]
        else:
            logger.error("Amount column not detected - cannot proceed")
            return pd.DataFrame()

        # Handle amount normalization (some banks use separate debit/credit columns)
        if "amount" in column_mapping and column_mapping["amount"].lower() in ["debit", "credit"]:
            # If we detected a debit or credit column, we need to handle the sign
            if column_mapping["amount"].lower() == "debit":
                normalized_df["amount"] = -abs(normalized_df["amount"])
            else:  # credit
                normalized_df["amount"] = abs(normalized_df["amount"])

        # Add optional columns if available
        if "category" in column_mapping:
            normalized_df["original_category"] = df[column_mapping["category"]]

        if "mcc" in column_mapping:
            normalized_df["mcc"] = df[column_mapping["mcc"]]

        # Initialize categorization columns
        normalized_df["category"] = "Uncategorized"
        normalized_df["subcategory"] = "N/A"
        normalized_df["confidence"] = 0.0

        logger.info("DataFrame normalized successfully. Shape: %s", normalized_df.shape)
        return normalized_df

    def categorize_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Intelligently categorize transactions based on merchant names and available data.

        Args:
            df: Normalized DataFrame with transactions

        Returns:
            DataFrame with added category and subcategory columns
        """
        logger.info("Starting transaction categorization for %d transactions", len(df))

        categorized_df = df.copy()

        for idx, row in categorized_df.iterrows():
            description = str(row["description"]).lower()

            # Try to categorize based on merchant name
            category, subcategory, confidence = self._categorize_merchant(description)

            if category and confidence > 0.3:  # Minimum confidence threshold
                categorized_df.at[idx, "category"] = category
                categorized_df.at[idx, "subcategory"] = subcategory
                categorized_df.at[idx, "confidence"] = confidence

                desc_preview = row["description"][:50]
                logger.info(
                    f"Transaction '{desc_preview}...' categorized as {category}/{subcategory} "
                    f"(confidence: {confidence:.2f})"
                )
            else:
                desc_preview = row["description"][:50]
                logger.info(
                    f"Transaction '{desc_preview}...' could not be categorized "
                    f"(confidence: {confidence:.2f})"
                )

        # Log categorization statistics
        categorized_count = len(categorized_df[categorized_df["category"] != "Uncategorized"])
        total_count = len(categorized_df)
        percentage = categorized_count / total_count * 100
        logger.info(
            f"Categorization complete: {categorized_count}/{total_count} transactions "
            f"categorized ({percentage:.1f}%)"
        )

        return categorized_df

    def _categorize_merchant(self, description: str) -> Tuple[Optional[str], Optional[str], float]:
        """
        Categorize a merchant based on description.

        Returns:
            Tuple of (category, subcategory, confidence_score)
        """
        best_category = None
        best_subcategory = None
        best_confidence = 0.0

        for category, subcategories in self.merchant_keywords.items():
            for subcategory, keywords in subcategories.items():
                for keyword in keywords:
                    # Check if keyword appears in description
                    if keyword in description:
                        # Calculate confidence based on keyword length and position
                        confidence = self._calculate_confidence(keyword, description)

                        if confidence > best_confidence:
                            best_confidence = confidence
                            best_category = category
                            best_subcategory = subcategory

        return best_category, best_subcategory, best_confidence

    def _calculate_confidence(self, keyword: str, description: str) -> float:
        """Calculate confidence score for a keyword match."""
        # Base confidence from keyword length (longer keywords are more specific)
        base_confidence = min(len(keyword) / 10.0, 0.8)

        # Bonus for exact word boundaries
        if re.search(r"\b" + re.escape(keyword) + r"\b", description):
            base_confidence += 0.2

        # Bonus for keyword appearing early in description
        keyword_pos = description.find(keyword)
        if keyword_pos >= 0:
            position_bonus = max(0, (len(description) - keyword_pos) / len(description)) * 0.1
            base_confidence += position_bonus

        return min(base_confidence, 1.0)

    def process_csv(self, df: pd.DataFrame, card_type: str = "Unknown") -> pd.DataFrame:
        """
        Complete CSV processing pipeline.

        Args:
            df: Raw DataFrame from CSV upload
            card_type: Type of card (Amex, Chase, etc.)

        Returns:
            Processed DataFrame ready for database insertion
        """
        logger.info(f"Starting AI processing for {card_type} statement with {len(df)} transactions")

        # Step 1: Detect columns
        column_mapping = self.detect_columns(df)

        if not column_mapping:
            logger.error("No columns could be detected - processing failed")
            return pd.DataFrame()

        # Step 2: Normalize DataFrame
        normalized_df = self.normalize_dataframe(df, column_mapping)

        if normalized_df.empty:
            logger.error("DataFrame normalization failed")
            return pd.DataFrame()

        # Step 3: Categorize transactions
        categorized_df = self.categorize_transactions(normalized_df)

        # Step 4: Add metadata
        categorized_df["card"] = card_type
        categorized_df["processing_method"] = "ai_processor"

        logger.info(f"AI processing complete. Final DataFrame shape: {categorized_df.shape}")

        return categorized_df
