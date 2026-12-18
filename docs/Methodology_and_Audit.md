# Methodology and verification

## Scope and provenance

Graduate group project, Group 27, Ontario Tech University, MBAI 5300G (Programming and Data Processing). The portfolio implementation independently reconstructs the reported exploratory analysis from the supplied train/test CSVs and verifies it against the archived cleaned data. The original notebook was not supplied, so this audit verifies the dataset and newly implemented calculations, not the original code. Neither original group documents nor passenger-level files are included.

## Cleaning reconciliation

| Check | Verified result |
| --- | ---: |
| Training rows | 103,904 |
| Test rows | 25,976 |
| Combined rows | 129,880 |
| Duplicate source IDs | 0 |
| Missing satisfaction labels | 0 |
| Missing arrival delays | 393 |
| Missing service scores | 0 |
| Rows retained | 129,487 |

Combining the two input files and removing the 393 records with missing arrival delay reproduces all 23 archived base columns in order once source IDs and index fields are removed. The three derived columns also match exactly. No service-score imputation was needed, and extreme delay observations remain in the supplied cleaned data (max departure delay 1,592 minutes; arrival delay 1,584 minutes; summed delay 3,176 minutes). Therefore, the portfolio does not claim that extreme delays were removed or that service-score missingness was imputed.

## Derived variables

- Binary satisfaction: 1 for "satisfied"; 0 for "neutral or dissatisfied".
- Total_Delay: departure delay plus arrival delay in recorded minutes. These can represent overlapping aspects of one flight disruption; their sum is not a measure of elapsed extra passenger waiting time.
- Delay_Flag: 1 when summed delay is positive, otherwise 0. This is an any-positive-recorded-delay definition, not a 15-minute on-time-performance threshold.
- Age groups: under 25, 25–39, 40–59, 60 or older. Bounds are explicitly defined to avoid overlap.
- Distance groups: under 1,000; 1,000–2,499; 2,500 or greater in the dataset's native distance units. These are new, transparent analytical cutoffs because the original report did not establish them precisely.

## Corrections to the original reporting

| Measure | Statement in original project materials | Verified portfolio result |
| --- | --- | --- |
| Overall satisfaction | 43.5% | 43.45% |
| Business satisfaction | 69.5% | 69.45% |
| Economy Plus satisfaction | Inconsistent 24.8% / 24.6% | 24.63% |
| Economy satisfaction | 18.8% | 18.76% |
| Delay association | Described as negligible | Lower satisfaction in every delayed subgroup; greatest gap in Economy Plus |
| Extreme delays | Treatment described as removal | Observed extreme delays retained |
| Service-score missing values | Discussed as needing treatment | No missing ratings in supplied raw files |
| Economy online booking | Described as weak | Third-highest service association by Pearson r |

Rates were calculated directly from exact counts and displayed to two decimal places without intermediate rounding.

### Delay subgroup comparison

| Cabin | No recorded delay | Any recorded delay | Gap (percentage points) |
| --- | ---: | ---: | ---: |
| Overall | 47.19% | 40.29% | 6.90 |
| Business | 72.62% | 66.75% | 5.87 |
| Economy Plus | 30.29% | 20.04% | 10.25 |
| Economy | 22.64% | 15.48% | 7.16 |

Gaps use unrounded underlying rates. The flag's Pearson correlations with satisfaction are modest (overall −0.069, Business −0.063, Economy Plus −0.118, Economy −0.091), but 'no association' is not a defensible interpretation of the subgroup comparisons. Travel characteristics and other differences could influence both outcomes.

## Methods

- Descriptive frequencies and rates: satisfied count divided by group sample size.
- Service gaps: mean service rating for satisfied passengers minus mean rating for passengers classified as neutral or dissatisfied; the original coded scores are retained in the main summary.
- Service associations: Pearson correlation between each recorded service rating and binary satisfaction, equivalent to a point-biserial correlation with the binary outcome under this numeric coding. This treats ordinal ratings as numeric and provides unadjusted descriptive comparisons, not causal estimates.
- Delay distributions: mean, median, 95th/99th percentiles, maximum and zero-delay fraction by class.
- Segment summaries: cabin, age, gender, customer type, travel type and explicitly defined flight-distance bands.

## Wi-Fi rating sensitivity

The [dataset description](https://www.kaggle.com/datasets/teejmahal20/airline-passenger-satisfaction) identifies Wi-Fi score 0 as not applicable. There are 3,908 such observations; 99.74% of them are satisfied, so the treatment of this code materially affects the measured correlation. The main reconstruction retains the archived coding for comparability, while the sensitivity analysis excludes Wi-Fi-zero records only for Wi-Fi correlations.

| Cabin | Retaining score 0 | Excluding score 0 |
| --- | ---: | ---: |
| Overall | 0.283 | 0.390 |
| Business | 0.174 | 0.251 |
| Economy Plus | 0.488 | 0.660 |
| Economy | 0.470 | 0.621 |

Restriction to nonzero scores changes the analyzed population; a larger correlation does not mean a stronger causal effect. No general semantic assumption is made about zeros in other service fields. Check the data dictionary and rating design before interpreting them.

## Limitations

This observational cross-section cannot establish causation, validate forecasting or classification performance, or quantify financial returns. No machine-learning model was fitted. Rating scales are ordinal; correlations may be sensitive to coding and confounding, missing arrival-delay records may introduce selection effects, and the survey's generalizability to other airlines or periods is not established. The findings generate operational hypotheses rather than validated investment recommendations.

## Verification

The reconstructed file matched the supplied archived data exactly, and automated checks verify cleaned counts, exact class totals and delay-group reconciliation. Unit tests exercise derived variables, invalid ratings, duplicates and missingness handling, and validate selected aggregate outputs. The public figure workflow does not require any raw records; a full re-run requires independently acquired source data.
