# Airtel Care and Retention Desk Capstone

## How to run

From the repository root, run these commands in order:

```text
python generate_data.py
python part_a_ingest.py
python part_a_clean.py
```

For Part B, run:

```text
python build_db.py
python run_queries.py
python part_b_reconcile.py
```

## Part A answers

### A-1

The three findings that would distort a churn model most are the 90 missing tenure values, the 60 missing monthly-charge values, and the 90 billing-total mismatches. Missing tenure or charges would either create arbitrary imputation bias or distort the model's numeric distributions. Billing mismatches could associate false charges with subscriber outcomes, and duplicate or stale-key issues could also overweight records. The cleaning code resolves these through deduplication, plan-level charge imputation, and mismatch flags rather than silently changing totals.

### A-2

The monthly-charge imputation experiment measured MAE of 194.38 INR for global mean, 187.15 INR for global median, and 50.25 INR for plan-median. I used plan-median charging for missing monthly charges because it had the lowest measured error. Compared with global mean, this choice saves 144.13 INR per subscriber in this experiment; compared with global median, it saves 136.90 INR. A global median could be preferable if the deployment population has no plan-specific charge structure or only a few observations per plan, where plan medians would become unstable.

## Part B answers

### B-1

On this small data set, I measured q07 at about 0.0086 s in SQLite, 0.0123 s in pandas, and 0.0093 s in DuckDB. q08 took about 0.0270 s in SQLite, 0.3018 s in pandas, and 0.0107 s in DuckDB. These are only small-table timings, not a benchmark for 100 million rows. For a nightly job at that scale, I would probably use DuckDB if the calculations can stay in SQL and the source is already in a suitable analytical store. It is built for larger scans and window functions. SQLite may still make sense if the job has to remain attached to an operational SQLite database and data movement is not worth it. I would avoid pandas for the full 100 million-row in-memory job unless the data is processed in partitions and memory use is controlled.

In q05, UNION ALL gives 1,501 because it keeps every row selected from the billing and router lists, including subscriber IDs that appear on both sides. UNION gives 1,261 because it removes duplicates and returns the distinct subscribers in the combined result. I would use UNION ALL for counts or source-row totals where multiplicity matters, and UNION when I need one result per distinct subscriber.

### B-2

- `fk_unknown_plan`: It prevented a subscriber from being assigned to plan P99, a plan that does not exist. Without it, subscriber-to-plan reporting and joins could contain orphan records.
- `pk_duplicate`: It prevented a second subscriber from using S0001. Without the primary-key check, subscriber records could be ambiguous and joins or updates could affect the wrong row.
- `unique_phone`: It prevented another subscriber from using an existing phone number. Without it, customer records could become indistinguishable and repeated outreach or account lookup could happen.
- `not_null_name`: It prevented an unnamed subscriber record. Downstream reports and care-team lists would contain blank or unusable customer names.
- `fk_unknown_subscriber`: It prevented a ticket for S9999, a subscriber not in the subscribers table. Without the foreign key, ticket records could reference customers that do not exist and related counts or joins would be incorrect.