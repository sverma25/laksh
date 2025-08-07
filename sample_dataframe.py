import pandas as pd

# Create DataFrame from the table data
data = {
    "Transaction Date": ["06/29/2025", "06/29/2025", "06/28/2025"],
    "Post Date": ["", "", ""],
    "Description": ["", "", ""],
    "Category": ["", "", ""],
    "Type": ["", "", ""],
    "Amount": ["", "", ""],
    "Memo": ["", "", ""],
}

# Create the DataFrame
df = pd.DataFrame(data)

# Display the DataFrame
print("Created DataFrame:")
print(df)

# Show DataFrame info
print("\nDataFrame Info:")
print(df.info())

# Show DataFrame shape
print(f"\nDataFrame Shape: {df.shape}")
