import pandas as pd
import numpy as np
import os
from datetime import datetime

# ===== 1. LOAD DATA =====
# Make sure DATA ANALYTICS.xlsx is in the same folder as this.py file
file_name = "DATA ANALYTICS.xlsx.xlsx"

print("Current folder:", os.getcwd())
print("Files here:", os.listdir())

try:
    df = pd.read_excel(file_name)
    print("\n Data Loaded Successfully! Rows:", df.shape[0], "Columns:", df.shape[1])
except FileNotFoundError:
    print(f"ERROR: {file_name} not found. Please put the file in this folder.")
    exit()

# Create a copy to work on
df_clean = df.copy()
change_log = []

# ===== PHASE 1: STRATEGIC IMPUTATION - Handle Missing Values =====
print("\n--- PHASE 1: Handling Missing Values ---")
missing_before = df_clean.isnull().sum().sum()
print("Total missing values before:", missing_before)

for col in df_clean.columns:
    if df_clean[col].dtype in ['int64', 'float64']: # For numbers
        fill_value = df_clean[col].mean()
        df_clean[col].fillna(fill_value, inplace=True)
        change_log.append([f"C1_{col}", f"Filled missing {col} with Mean: {fill_value:.2f}", "Prevented data loss", "Resolved"])
    
    else: # For text/category
        fill_value = df_clean[col].mode()[0] if not df_clean[col].mode().empty else "Unknown"
        df_clean[col].fillna(fill_value, inplace=True)
        change_log.append([f"C1_{col}", f"Filled missing {col} with Mode: {fill_value}", "Prevented data loss", "Resolved"])

missing_after = df_clean.isnull().sum().sum()
print("Total missing values after:", missing_after)


# ===== PHASE 2: THE INTEGRITY AUDIT - Remove Duplicates =====
print("\n--- PHASE 2: Removing Duplicates ---")
duplicates_before = df_clean.duplicated().sum()
print("Duplicate rows before:", duplicates_before)

# IMPORTANT: Change 'Order ID' to your actual unique column name from the dataset
id_column = 'Order ID' # <-- CHANGE THIS if your ID column is different

if id_column in df_clean.columns:
    df_clean.drop_duplicates(subset=[id_column], keep='first', inplace=True)
    change_log.append(["C2_ID", f"Removed duplicates based on {id_column}", "Fixed inflated counts", "Resolved"])
else:
    df_clean.drop_duplicates(keep='first', inplace=True)
    change_log.append(["C2_ALL", "Removed duplicate rows", "Fixed inflated counts", "Resolved"])

duplicates_after = df_clean.duplicated().sum()
print("Duplicate rows after:", duplicates_after)


# ===== PHASE 3: SPEAK ONE LANGUAGE - Standardize Data =====
print("\n--- PHASE 3: Standardizing Data ---")

# 1. Standardize Dates to YYYY-MM-DD
for col in df_clean.select_dtypes(include=['datetime64', 'object']).columns:
    try:
        df_clean[col] = pd.to_datetime(df_clean[col], errors='ignore').dt.strftime('%Y-%m-%d')
        change_log.append([f"C3_{col}", f"Standardized {col} to YYYY-MM-DD", "Data consistency", "Resolved"])
    except:
        pass

# 2. Standardize Text: Trim spaces + Proper Case
text_cols = df_clean.select_dtypes(include=['object']).columns
for col in text_cols:
    df_clean[col] = df_clean[col].astype(str).str.strip().str.title()
change_log.append(["C3_TEXT", "Trimmed spaces and set Proper Case for all text", "Data consistency", "Resolved"])

# 3. Standardize Numbers: 2 decimal places
num_cols = df_clean.select_dtypes(include=['float64']).columns
df_clean[num_cols] = df_clean[num_cols].round(2)


# ===== 4. SAVE CLEANED DATA =====
output_file = "Cleaned_DATA_ANALYTICS.xlsx"
df_clean.to_excel(output_file, index=False)
print(f"\n Cleaned data saved as: {output_file}")


# ===== 5. CREATE CHANGE LOG PDF/EXCEL =====
log_df = pd.DataFrame(change_log, columns=["Change ID", "Description", "Impact", "Status"])
log_file = "Project1_ChangeLog.xlsx"
log_df.to_excel(log_file, index=False)
print(f" Change Log saved as: {log_file}")


# ===== 6. VERIFICATION GATE: 0% ERRORS =====
print("\n--- VERIFICATION GATE ---")
print("Final Duplicate Count:", df_clean.duplicated(subset=[id_column]).sum() if id_column in df_clean.columns else 0)
print("Final Missing Values:", df_clean.isnull().sum().sum())
print("\n Project 1 Complete! Ready for Submission")
