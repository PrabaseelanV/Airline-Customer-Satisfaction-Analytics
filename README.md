# Airline Customer Satisfaction & Operational Performance Analytics

**Python | Exploratory data analysis | Customer segmentation | Service-quality analytics**

A portfolio presentation of a graduate group analytics project (Group 27, MBAI 5300G — Programming and Data Processing, Ontario Tech University). The study examines satisfaction, service ratings and recorded delays across 129,487 airline passenger survey records.

## Business question

Which cabin segments show the largest satisfaction gaps, which service ratings are most strongly associated with satisfaction, and how does satisfaction differ between passengers with and without recorded delays?

## Key findings

| Cabin | Survey records | Satisfied | Satisfaction rate |
| --- | ---: | ---: | ---: |
| All cabins | 129,487 | 56,262 | 43.45% |
| Business | 61,990 | 43,050 | 69.45% |
| Economy Plus | 9,380 | 2,310 | 24.63% |
| Economy | 58,117 | 10,902 | 18.76% |

![Satisfaction rates by cabin](figures/satisfaction_by_class.png)

- **Cabin disparity:** Business satisfaction exceeds Economy satisfaction by 50.69 percentage points.
- **Service differentiation:** Online boarding and inflight entertainment have the strongest positive Pearson associations among the measured services in Business. Wi-Fi has the strongest service-rating association in both Economy and Economy Plus.
- **Recorded delays:** Satisfaction is lower among delayed passengers in all three cabins. Economy Plus exhibits the largest observed gap (10.25 percentage points).
- **Data quality matters:** Excluding Wi-Fi score 0 (documented as not applicable) increases the measured Wi-Fi association substantially. This is a sensitivity analysis, not evidence of a causal effect.

![Service associations by class](figures/service_associations.png)

![Delay and satisfaction](figures/delay_satisfaction_by_class.png)

![Wi-Fi coding sensitivity](figures/wifi_zero_sensitivity.png)

## Data and analytical approach

- Combined 103,904 training and 25,976 test survey rows for descriptive analysis, rather than fitting a predictive model.
- Removed 393 rows with missing arrival delay; removed source ID and index fields; retained 129,487 complete observations.
- Reconstructed the binary satisfaction indicator, sum of recorded departure and arrival delays, and an any-positive-delay flag.
- Reconciled the reconstructed data, including derived fields, exactly with the supplied archived cleaned dataset.
- Profiled passenger segments, service-rating gaps and cabin-specific Pearson correlations with the binary outcome.
- Compared the main results retaining recorded service codes with a Wi-Fi-specific sensitivity analysis excluding score 0.

The underlying data are available from the [Airline Passenger Satisfaction dataset on Kaggle](https://www.kaggle.com/datasets/teejmahal20/airline-passenger-satisfaction). Row-level files and original group documents are not redistributed here; see [data access](data/README.md). The combined delay field is a descriptive sum of recorded departure and arrival delays, not total passenger waiting time.

## Operational implications

Prioritize investigation of boarding and entertainment experiences in Business, and Wi-Fi reliability or availability in Economy and Economy Plus. Investigate service recovery and communication for delayed Economy Plus passengers. Validate any proposed changes through controlled pilots and operational cost-benefit assessment before investment; survey associations alone do not establish causality or realized business impact.

## Reproduce the portfolio

Install dependencies and regenerate the figures from the included aggregate results:

```bash
python -m pip install -r requirements.txt
python src/airline_analysis.py --output reproduced
python -m unittest discover -s tests -v
```

For full reconstruction using the source CSVs obtained separately:

```bash
python src/airline_analysis.py --train data/train.csv --test data/test.csv --output reproduced
```

Optionally add `--cleaned path/to/airline_satisfaction_cleaned.xls` to compare the reconstruction against the archived cleaned file if you have authorized access. Despite its extension, that file is CSV-formatted.

### Repository contents

- [Analysis implementation](src/airline_analysis.py)
- [Methodology, verification and corrections](docs/Methodology_and_Audit.md)
- [Cabin satisfaction results](results/class_satisfaction.csv)
- [Delay subgroup results](results/delay_satisfaction.csv)
- [Service correlations](results/service_associations.csv)
- [Service rating gaps](results/service_rating_gaps.csv)
- [Passenger segment summaries](results/segment_satisfaction.csv)
- [Delay distributions](results/delay_distributions.csv)
- [Wi-Fi coding sensitivity](results/wifi_zero_sensitivity.csv)
- [Data cleaning audit](results/cleaning_audit.csv)

## Attribution and limitations

The original research and report were collaborative Group 27 work at Ontario Tech University. This portfolio is presented by **Prabaseelan Vettivelu**, Master of Financial Data Analytics student. His documented project contributions include methodology, correlation and service-gap analysis, Economy Plus segment analysis, and discussion. No claim of sole authorship is made.

The Python implementation here is a new reconstruction from the supplied raw and cleaned datasets; the original project notebook was not available for verification. This portfolio uses audited results rather than copying inconsistent figures from the original report. It is descriptive, cross-sectional research; service scores and delays are not isolated causal effects, and there is no predictive model or evidence of implemented business improvements.

[LinkedIn — Prabaseelan Vettivelu](https://www.linkedin.com/in/prabaseelan-vettivelu)
