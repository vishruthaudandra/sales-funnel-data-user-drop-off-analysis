E-Commerce Funnel Drop-off Analysis
Overview

Analysis of a 90,400-user e-commerce funnel (Home Page → Search Page → Payment Page → Payment Confirmation) to identify where users drop off and whether device or gender affects conversion.

Dataset

Source: Kaggle — Sales Funnel Data: User Drop-off Analysis

Five tables: home_page_table.csv, search_page_table.csv, payment_page_table.csv, payment_confirmation_table.csv, and user_table.csv (user attributes: date, device, sex).

Approach
Loaded and joined the five tables on user_id to reconstruct each user's funnel journey.
Computed stage-wise user counts, conversion rates, and drop-off percentages across the funnel.
Segmented conversion by device (Desktop/Mobile) and sex to find where behavior diverges.
Tracked daily payment→confirmation conversion rate over time to check for trend or volatility.
Ran a two-proportion z-test to confirm the device gap is statistically significant.
Key Findings
Overall funnel: Only 0.5% of users (452 of 90,400) complete a purchase. The largest single drop-off is between Search Page and Payment Page (86.66%).
Device gap at checkout: Desktop and Mobile users reach the payment page at nearly identical rates, but Mobile users are roughly 2x more likely to complete the purchase once there — 10.00% (Mobile) vs. 4.98% (Desktop) payment→confirmation conversion.
Statistical significance: z = 7.397, p < 0.0001 — the device gap is not due to chance.
Gender: No meaningful difference in funnel performance (0.53% Female vs. 0.47% Male overall conversion).
Time trend: Desktop underperforms Mobile most consistently in the earlier months of the dataset, with more day-to-day volatility (but no sustained reversal) later on.
```

The script validates the source data and writes the user-level funnel table, summary tables, and charts to `outputs/`.

## Recommendations

1. Audit search relevance, product availability, and pricing because search-to-payment conversion is only 13.34%.
2. Compare mobile and desktop payment flows, including page speed, form errors, and available payment methods.
3. Add event-level tracking for payment errors, back navigation, coupon use, and abandonment reasons.
4. Run an A/B test on checkout layout or trust messaging and measure payment completion as the primary outcome.

Tools
Python, pandas, Plotly, statsmodels

## Limitations

The data contains user IDs, dates, device, gender, and page membership, but no timestamps, order value, traffic source, product, payment error, or experiment assignment. The analysis identifies patterns and testable hypotheses; it cannot establish why users dropped off or prove causality.
