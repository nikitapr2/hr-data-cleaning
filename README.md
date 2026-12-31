# HR Data Collection and Preparation

Week 1 task: cleaning and validating an HR dataset using Python and pandas.

## Dataset
Human Resources Data Set (HRDataset_v14) by Dr. Rich Huebner and Dr. Carla Patalano.
It is synthetic data made for teaching, not real employee records.

Source: https://www.kaggle.com/datasets/rhuebner/human-resources-data-set

## Cleaning steps
- Removed extra spaces and fixed capitalisation
- Converted text dates into date format
- Filled missing manager IDs
- Added age, years of service and salary outlier columns
- Removed personal details not needed for analysis
- Validated the cleaned data

## Files
| File | Description |
|------|-------------|
| `HRDataset_v14.csv` | Original dataset |
| `clean_data.py` | Cleaning code |
| `hr_cleaned.csv` | Cleaned dataset |

## How to run
```
pip install pandas
python clean_data.py
```

## Author
Nikita Prajapati
