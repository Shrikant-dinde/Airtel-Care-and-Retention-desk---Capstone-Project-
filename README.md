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

## Part C answers

### C-1

- **T1 — one-sample mean test:** H0: mean closed-ticket resolution time is 24 hours. H1: mean resolution time is not 24 hours. I used a one-sample t test because I have one numeric sample and am comparing its mean with a known value. Result: reject H0; the average resolution time is meaningfully different from 24 hours.
- **T2 — weekday/weekend test:** H0: weekday and weekend mean resolution times are equal. H1: they are not equal. I used a two-sample mean test because these are two independent groups; it is not paired. Result: fail to reject H0; the data does not give strong evidence of a weekday/weekend mean difference.
- **T3 — paired agent test:** H0: the mean of `hours_before - hours_after` is 0. H1: the mean difference is not 0. I used a paired test because the before and after observations belong to the same 30 agents. Result: reject H0; resolution time changed after the intervention.
- **T4 — one-way ANOVA:** H0: mean resolution time is the same in Bengaluru, Delhi, Hyderabad and Mumbai. H1: at least one city mean differs. I used one-way ANOVA because this is one numeric outcome across more than two independent city groups. Result: reject H0; at least one metro-city mean differs.
- **T5 — chi-square test of independence:** H0: channel mix is independent of city. H1: channel mix depends on city. I used chi-square independence because both variables are categorical/count based, rather than comparing numeric means. Result: reject H0; channel mix differs across the four metro cities.

In manager terms: Care is not resolving at exactly the promised 24-hour average, the weekday/weekend result is inconclusive for a mean difference, the 30-agent intervention had a measurable paired change, city averages differ, and the cities have different channel mixes.

### C-2

From `outputs/error_rates.csv`, the measured Type I error rate (true mean 24 hours) is 0.0685 at 40 tickets per study and 0.0555 at 160 tickets. At a true mean of 28 hours, power (1 − Type II error rate) is 0.26 with 40 tickets and 0.8915 with 160 tickets. Moving from 40 to 160 tickets adds 120 tickets to review per study. The larger study gives much better power, but requires 3 times as many tickets per study and the associated review effort.

### C-3

- **City bar chart:** Audience: care operations managers. Message: Hyderabad's closed tickets had the longest average resolution time, about 30.1 hours, compared with Bengaluru at 23.5, Delhi at 25.8 and Mumbai at 25.8 hours. Bars fit this comparison of one numeric summary across a small set of named cities.
- **Resolution histogram:** Audience: care analysts and team leads. Message: the 3,492 closed tickets are right-skewed rather than symmetrically distributed around a typical resolution time. A histogram fits a continuous distribution and shows shape, spread and concentration.
- **Correlation heatmap:** Audience: churn/analytics reviewers. Message: the numeric feature matrix is summarized by variables and their pairwise correlations, including stronger relationships that deserve investigation. A heatmap fits pairwise numeric relationships for more than two variables.

## Part D answers

### D-1

The two leak columns are `retention_offer_declined` and `cancellation_reason`. `retention_offer_declined` is 1 for subscribers who received or declined a retention offer, and `cancellation_reason` is filled for cancellation-related outcomes. Both can describe action taken after churn is already known or are effectively unavailable at the normal point when I would predict churn; my single-feature AUC values are 0.923 and 1.000. They should therefore not be in the clean model. A useful production check is to compare each candidate's availability timestamp with the prediction timestamp and fail/pause validation if the feature is generated on or after the outcome or only in post-churn records.

### D-2

I would ship logistic regression. Its CV AUC is 0.878 (2-SD range about 0.823–0.934), its CV accuracy is 0.898, and its train accuracy is 0.902, so it is the strongest tested discrimination with essentially no train/CV gap in this run. I rejected unlimited decision trees and the 100-tree forest, among others: both unlimited trees fit at 1.000 training accuracy but have CV accuracy below 0.90 (0.842 for entropy and 0.838 for gini), and the 100-tree forest fits at 1.000 while CV accuracy is 0.891. Those results show overfitting/unstable generalization relative to logistic regression. Logistic regression costs some nonlinear flexibility and may need assumed monotonic/linear effects, but it is fast, reasonably interpretable, and less prone to the severe fitting gap seen in the trees.

### D-3

For a retention call list I would use class-weight-balanced logistic regression rather than the uncorrected model. It raises recall from 0.348 to 0.758, while accuracy falls from 0.885 to 0.791 and precision falls from 0.657 to 0.373. SMOTE is close (0.742 recall and 0.793 accuracy), but class weighting is simpler and achieved the higher recall in this run. The cost is more false-positive calls and lower overall accuracy/precision, so the care team must have capacity for the extra outreach.

### D-4

The net-value optimum is 0.30 (INR 27,160 on the 478 test subscribers), while the F1 optimum is 0.25 (INR 26,700). Choosing F1 instead of net value therefore loses INR 460 on this test set. If contact cost doubles to INR 1,000, recomputing the same 13 thresholds gives the highest value at 0.70: INR 8,880. The tested grid only goes to 0.70, so this result suggests the true optimum may be 0.70 or higher rather than proving it.

### D-5

The negative coefficient for `usage_change_pct` (−0.94) suggests reviewing subscribers whose recent usage changed downward and offering the right plan or a usage review. The negative two-year contract coefficient (−0.56) suggests that longer commitments are associated with lower churn risk, so targeted renewal or extension offers may be worth testing for eligible customers. These are associations in a fitted model, not proof of causation; the coefficients do not prove that changing usage or contract length will cause churn to fall.

### C-4

I would use the 1.5 × IQR rule: it flags 160 closed tickets for manual review. It is a practical middle ground. The 3 × IQR rule is stricter and flags only 34 tickets, so it may miss 126 tickets that the 1.5 × IQR rule would send (if counts are compared directly), but it reduces review workload by 126 tickets. The 1.0 × IQR rule is looser and flags 254 tickets, so it adds 94 reviews compared with 1.5 × IQR and may create more false alerts by including less extreme slow tickets.