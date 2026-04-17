print("Script started excuting...")
import pandas as pd
import numpy as np
import os

# ---------------- SET PATHS ---------------- #
main_path = os.getcwd()



auditor_path = os.path.join(main_path, "Input", "auditor_data.xlsx")
team_path = os.path.join(main_path, "Support Folder", "team_list.xlsx")
output_path = os.path.join(main_path, "Output")


# ---------------- CREATE OUTPUT FOLDER ---------------- #
if not os.path.exists(output_path):
    os.makedirs(output_path)

print("Step 1: Extracting data...")

# ---------------- EXTRACT ---------------- #
try:
    auditor_df = pd.read_excel(auditor_path)
    team_df = pd.read_excel(team_path)
except Exception as e:
    print("Error loading files:", e)
    exit()

print("Auditor Data Shape:", auditor_df.shape)
print("Team Data Shape:", team_df.shape)

# ---------------- TRANSFORM ---------------- #
print("Step 2: Transforming data...")

# Convert date columns
auditor_df["Audit Date"] = pd.to_datetime(auditor_df["Audit Date"], errors='coerce')
auditor_df["From DOS"] = pd.to_datetime(auditor_df["From DOS"], errors='coerce')
auditor_df["Thru DOS"] = pd.to_datetime(auditor_df["Thru DOS"], errors='coerce')

# Handle missing values
auditor_df["Diagnosis Error Overcoding/Undercoding"] = auditor_df[
    "Diagnosis Error Overcoding/Undercoding"
].fillna("No Error")

# Create Dx Code column
auditor_df["Dx Code"] = auditor_df["Coder Coded ICD"].fillna(
    auditor_df["Auditor recommended ICD"]
)

# Merge with team list
merged_df = pd.merge(
    auditor_df,
    team_df,
    left_on="Coder Login",
    right_on="iCRA Display name",
    how="left"
)

print("Merged Data Shape:", merged_df.shape)

# Create KPI columns
merged_df["DPO Point"] = merged_df["Diagnosis Error Overcoding/Undercoding"].apply(
    lambda x: 1 if x == "No Error" else 0
)

merged_df["Pass/Fail"] = merged_df["DPO Point"].apply(
    lambda x: "Pass" if x == 1 else "Fail"
)

# Report Count
merged_df["Report Count"] = 1

# Duplicate detection
merged_df["Duplicate"] = merged_df.duplicated(
    subset=["Chase ID", "Dx Code", "From DOS", "Thru DOS"],
    keep="first"
)

# ---------------- LOAD ---------------- #
print("Step 3: Loading data...")

# Split datasets
quality_data = merged_df[merged_df["Pass/Fail"] == "Pass"]
rejected_data = merged_df[merged_df["Pass/Fail"] == "Fail"]
duplicate_data = merged_df[merged_df["Duplicate"] == True]

print("Quality Data:", quality_data.shape)
print("Rejected Data:", rejected_data.shape)
print("Duplicate Data:", duplicate_data.shape)

# Save outputs
quality_data.to_excel(os.path.join(output_path, "Quality_Data.xlsx"), index=False)
rejected_data.to_excel(os.path.join(output_path, "Rejected_Data.xlsx"), index=False)
duplicate_data.to_excel(os.path.join(output_path, "Duplicate_Data.xlsx"), index=False)

print("Files saved at:", output_path)
print("ETL Process Completed Successfully.")
