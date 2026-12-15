# Airtel Care and Retention Desk Capstone

## How to run

From the repository root, run these commands in order:

```text
python generate_data.py
python part_a_ingest.py
python part_a_clean.py
```

## Part A answers

### A-1

The three findings that would distort a churn model most are the 90 missing tenure values, the 60 missing monthly-charge values, and the 90 billing-total mismatches. Missing tenure or charges would either create arbitrary imputation bias or distort the model's numeric distributions. Billing mismatches could associate false charges with subscriber outcomes, and duplicate or stale-key issues could also overweight records. The cleaning code resolves these through deduplication, plan-level charge imputation, and mismatch flags rather than silently changing totals.

### A-2

The monthly-charge imputation experiment measured MAE of 194.38 INR for global mean, 187.15 INR for global median, and 50.25 INR for plan-median. I used plan-median charging for missing monthly charges because it had the lowest measured error. Compared with global mean, this choice saves 144.13 INR per subscriber in this experiment; compared with global median, it saves 136.90 INR. A global median could be preferable if the deployment population has no plan-specific charge structure or only a few observations per plan, where plan medians would become unstable.

Set-Location "C:\Users\dinde\OneDrive\Desktop\Airtel-Capstone"

