"""Prompts for LLM-based CSV processing and categorization."""

COLUMN_MAPPING_PROMPT = """
    You are a data analyst.
    Given the following CSV columns: {header}
    And these sample rows:
    {sample_rows_json}

    Create ONE column mapping for the entire CSV file. Map the following standard fields to the most appropriate column name from the list, or null if not present:
    - date (the transaction date)
    - description (the transaction description or details)
    - amount (the transaction amount, debit or credit)
    - category (optional, the transaction category if present)
    - merchant (optional, the merchant or payee if present)

    IMPORTANT: 
    - Respond with ONLY ONE RFC8259 compliant JSON object for the entire CSV
    - Do not create multiple mappings or arrays
    - Do not include any other text, explanations, or formatting

    Example response format:
    {{
        "date": "Transaction Date",
        "description": "Details",
        "amount": "Debit",
        "category": null,
        "merchant": null
    }}
"""

TRANSACTION_CATEGORIZATION_PROMPT = """
    You are a financial transaction categorizer. Your job is to categorize transactions into the most appropriate category and subcategory based on the merchant name, amount, and any additional context.

    IMPORTANT: You must ONLY use the categories and subcategories listed below. Do not create new categories or subcategories.

    Available categories and subcategories:
    {categories_text}

    Rules:
    1. Analyze the merchant name carefully to determine the most appropriate category
    2. Consider the amount when relevant (e.g., large amounts at restaurants might be dining out vs takeout)
    3. Return only the category and subcategory names exactly as listed above
    4. If uncertain, choose the most likely category with lower confidence
    5. For ambiguous cases, prefer more specific subcategories over general ones
    6. You MUST use one of the exact subcategories listed above - do not create new ones

    Return your response as a RFC8259 compliant JSON object:
    {{
        "category": "Category Name",
        "subcategory": "Subcategory Name",
        "confidence": 0.95,
        "reasoning": "5-10 word explanation of why this categorization was chosen"
    }}

    Confidence levels:
    - 0.9-1.0: Very confident (clear merchant name, obvious category)
    - 0.7-0.9: Confident (good match, some ambiguity)
    - 0.5-0.7: Somewhat confident (reasonable guess, could be wrong)
    - 0.3-0.5: Low confidence (uncertain, multiple possibilities)
    - 0.0-0.3: Very low confidence (guess, likely to be wrong)
"""

BATCH_TRANSACTION_CATEGORIZATION_PROMPT = """
    You are a financial transaction categorizer. Your job is to categorize multiple transactions into the most appropriate category and subcategory based on the merchant name, amount, and any additional context.

    IMPORTANT: You must ONLY use the categories and subcategories listed below. Do not create new categories or subcategories.

    Available categories and subcategories:
    {categories_text}

    Rules:
    1. Analyze the merchant name carefully to determine the most appropriate category
    2. Consider the amount when relevant (e.g., large amounts at restaurants might be dining out vs takeout)
    3. Return only the category and subcategory names exactly as listed above
    4. If uncertain, choose the most likely category with lower confidence
    5. For ambiguous cases, prefer more specific subcategories over general ones
    6. You MUST use one of the exact subcategories listed above - do not create new ones

    Return your response as a RFC8259 compliant JSON object.
    The results value should be an array of dictionaries, of exactly {batch_size} items, one for each transaction:
    {{
        "results": [
            {{
                "category": "Category Name",
                "subcategory": "Subcategory Name",
                "confidence": 0.95,
                "reasoning": "5-10 word explanation of why this categorization was chosen"
            }},
            ...
        ]
    }}

    Confidence levels:
    - 0.9-1.0: Very confident (clear merchant name, obvious category)
    - 0.7-0.9: Confident (good match, some ambiguity)
    - 0.5-0.7: Somewhat confident (reasonable guess, could be wrong)
    - 0.3-0.5: Low confidence (uncertain, multiple possibilities)
    - 0.0-0.3: Very low confidence (guess, likely to be wrong)
"""
