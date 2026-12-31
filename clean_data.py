"""Clean the public HRDataset_v14.csv and write hr_cleaned.csv."""
import pandas as pd

raw = pd.read_csv("HRDataset_v14.csv")
df = raw.copy()
log = {"rows": len(df), "cols": df.shape[1], "duplicates": int(df.duplicated().sum()),
       "dup_ids": int(df["EmpID"].duplicated().sum())}

# 1. Remove extra spaces from all text columns
text_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
log["spaces"] = {}
for c in text_cols:
    fixed = df[c].str.strip().str.replace(r"\s+", " ", regex=True)
    n = int((df[c].notna() & (df[c] != fixed)).sum())
    if n: log["spaces"][c] = n
    df[c] = fixed

# 2. Make Yes/No capitalisation consistent
log["case"] = int(df["HispanicLatino"].isin(["yes", "no"]).sum())
df["HispanicLatino"] = df["HispanicLatino"].str.title()

# 3. Convert text dates to real dates
for c in ["DOB", "DateofHire", "DateofTermination", "LastPerformanceReview_Date"]:
    df[c] = pd.to_datetime(df[c], format="mixed")

# 4. Fill missing ManagerID from the same manager's other records
log["mgr_missing"] = int(df["ManagerID"].isna().sum())
lookup = df.dropna(subset=["ManagerID"]).groupby("ManagerName")["ManagerID"].agg(
    lambda s: s.iloc[0] if s.nunique() == 1 else None)
df["ManagerID"] = df["ManagerID"].fillna(df["ManagerName"].map(lookup))
log["mgr_left"] = int(df["ManagerID"].isna().sum())

# 5. A blank termination date is valid only for employees who have not left
log["term_blank"] = int(df["DateofTermination"].isna().sum())
log["term_mismatch"] = int((df["DateofTermination"].isna() != (df["Termd"] == 0)).sum())

# 6. New columns: age and years of service
ref = df["LastPerformanceReview_Date"].max()
df["Age"] = ((ref - df["DOB"]).dt.days // 365.25).astype(int)
end = df["DateofTermination"].fillna(ref)
df["TenureYears"] = ((end - df["DateofHire"]).dt.days / 365.25).round(1)

# 7. Flag (do not delete) unusual salaries using the IQR rule
q1, q3 = df["Salary"].quantile([0.25, 0.75])
df["SalaryOutlier"] = df["Salary"] > q3 + 1.5 * (q3 - q1)
log["outliers"] = int(df["SalaryOutlier"].sum())

# 8. Drop personal details that this analysis does not need
df = df.drop(columns=["Employee_Name", "ManagerName", "Zip", "DOB", "RaceDesc"])

# 9. Validate and export
assert df["EmpID"].is_unique
assert df["Age"].between(18, 80).all()
assert (df["TenureYears"] >= 0).all()
assert (df["Salary"] > 0).all()
log.update(clean_rows=len(df), clean_cols=df.shape[1], ref=ref.strftime("%d %B %Y"))
df.to_csv("hr_cleaned.csv", index=False, date_format="%Y-%m-%d")
