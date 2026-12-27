---
title: "Cleaning and preparing data"
course: machine-learning-essentials
topic: preparing-data
order: 1
video: {type: presenter, youtube: null}
sources:
  - School/Machine Learning Essentials/lectures/lec3_datapreprocessingAndleakge.pptx (slides 6 to 20)
  - School/Machine Learning Essentials/lectures/01_Introduction to Machine Learning.pptx (slides 50 to 58)
  - github.com/ASU-MICS-2028/mle-group-1-capstone knowledge/ (dirty-data.md, missing-value-imputation.md, smoothing-by-binning.md, data-integration.md, feature-scaling-for-distance-based-methods.md, categorical-encoding.md, feature-engineering.md), to confirm what was taught
  - github.com/ASU-MICS-2028/mle-group-1-prosit-1 notebooks/prosit1.ipynb (sections 5 and 6)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-1 README (Methods, Table 3)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-1 README (data notes 6 and 7)
  - github.com/ASU-MICS-2028/mle-group-1-capstone (README, docs/decisions/0003-region-week-table-contract.md)
  - github.com/ASU-MICS-2028/mle-group-2-capstone (README, docs/decision_log.md D-6, D-9, D-26)
  - github.com/ASU-MICS-2028/mle-group-3-capstone README (Cleaning rules)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (docs/datasheet.md section 4, knowledge/dataset/quality_checks_log.md QC-02)
---

# Cleaning and preparing data

## What you'll learn

Why raw data almost never goes straight into a model, and the usual fixes: filling gaps, dealing with odd values, making names agree, rescaling numbers, turning words into numbers and building new columns. Often the biggest part of a project.

## Before you start

Nothing is needed. You'll meet the idea of a training set and a test set: you train a model on one part of the data and check it on another part it hasn't seen. It helps to have read [What machine learning is](../01-foundations/01-what-is-machine-learning.md).

## A spreadsheet you can't use yet

A district health office sends you last year's malaria cases from its clinics. These rows are made up for this lesson, but every problem in them is a real one:

| Clinic | Town | Month | Cases |
|---|---|---|---|
| Kalpohin | Tamale | March | 41 |
| Kalpohin | Tamale | April | |
| Zogbeli | tamale | March | 4,000 |
| Bolga Central | Bolga | March | 38 |
| Soe | Bolgatanga | March | 0 |

April at Kalpohin is blank. Zogbeli's 4,000 is probably 40 with extra zeros. "Tamale" and "tamale" look the same to you, but a computer sees two towns, and the same goes for "Bolga" and "Bolgatanga". And Soe's 0 might be a quiet month, or a month nobody sent a report.

You could hand this straight to a model, and it would learn from every mistake: it has no idea that 4,000 is a typo. So you clean the data first.

The table shows the three usual ways data goes wrong. Kalpohin's missing April makes it incomplete. Zogbeli's 4,000 makes it noisy, with a value that's wrong or strange. Bolga next to Bolgatanga makes it inconsistent, with one thing written two ways.

```mermaid
flowchart LR
    A["Raw data"] --> B["Fill or drop<br/>missing values"]
    B --> C["Deal with odd<br/>values"]
    C --> D["Make names and<br/>codes agree"]
    D --> E["Build new<br/>columns"]
    E --> F["Encode and<br/>rescale"]
    F --> G["Model"]
```

## Missing values

### The wrong way: fill with zero

The quickest fix for Kalpohin's blank April is to type 0. Don't. A 0 says no one at that clinic had malaria that month, which is almost certainly false. Worse, a clinic that stops reporting is often one that's short of staff or cut off by rain, so the zeros land on exactly the places that need help most.

### Three reasonable fixes

Drop the row. If only a handful of rows out of thousands have a gap, and the gaps look random, dropping them costs you little. If the gaps cluster in one place (all the rural clinics, say), dropping them quietly removes that place from your data.

Fill with the mean or the median. The mean is the ordinary average. The median is the middle value when you sort them. Use the median when a few huge values would drag the mean up: case counts, incomes and prices are usually like this. Filling Kalpohin's April with Kalpohin's own median month is much more honest than 0.

Keep a "was missing" flag. Add a new column that's 1 where the value was blank and 0 where it wasn't, then fill the gap. If missing reports go with busy or struggling clinics, the flag lets the model learn that.

You can do the last two together, and often should.

If most of a column is missing, filling it means inventing most of it. Then it's usually better to drop the column, or go back and collect the data again.

## Noisy values and outliers

An **outlier** is a value far from the rest. Before you touch one, ask whether it's impossible or just unusual.

- Impossible: a patient aged 290, Zogbeli's 4,000 cases at a clinic that usually sees 40. These are mistakes. Fix them if you can find the right value, or treat them as missing.
- Unusual but real: a 98-year-old patient, or a genuine outbreak month with five times the usual cases. These are true, and often the most important rows you have. Keep them.

To spot outliers, one simple rule flags anything more than three standard deviations from the mean (the standard deviation measures how spread out the values are). Then look at each flagged value yourself.

### Smoothing by binning

Some data is a little bit wrong everywhere, rather than badly wrong in one place. Readings jump up and down for no real reason. **Binning** smooths this out: sort the values, split them into groups of equal size (bins), and replace each value with its bin's average.

Say you time how many minutes nine trotros wait at a station before they fill up and leave:

| Sorted waits (minutes) | 4, 6, 8 | 11, 13, 15 | 27, 30, 33 |
|---|---|---|---|
| Bin average | 6 | 13 | 30 |

After smoothing, the nine values become 6, 6, 6, 13, 13, 13, 30, 30, 30. The small wobbles inside each bin are gone, but you can still see three kinds of wait: quick, normal and long. Sorting first matters. If 33 landed in a bin with 4 and 6, it would be replaced by about 14, which is nothing like what happened.

## Making the data agree with itself

Inconsistent data means one real thing recorded more than one way. You've seen it with names. It happens most when data comes from different people or different systems:

- Codes: one form records sex as "M" and "F", another as 1 and 2.
- Units: one form has height in centimetres, another in metres.

The fix is boring but simple. Pick one spelling, one code and one unit, and convert everything to it before you train. Tidy the text first (same capitals, no extra spaces), then write a small lookup table for the nicknames and old names. Keep that table in your project, so anyone can see exactly what you changed.

If one record ends up in your data twice, remove the copy.

## Rescaling numbers

Say your columns are monthly income, from GH₵ 500 to GH₵ 8,500, and age, from 18 to 70. Some models work by measuring distances between rows. To them, a difference of GH₵ 40 in income looks bigger than a difference of 39 years in age, purely because of the units. Rescaling puts every column on a similar range.

**Min-max scaling** squeezes a column into the range 0 to 1:

$$x_{\text{new}} = \frac{x - \text{min}}{\text{max} - \text{min}}$$

An income of GH₵ 2,500 becomes \( (2500 - 500) / (8500 - 500) = 0.25 \).

**Standardising** shifts and stretches a column so its mean is 0 and its standard deviation is 1:

$$z = \frac{x - \text{mean}}{\text{standard deviation}}$$

A value of 1.5 then means "one and a half standard deviations above average", whatever the original units were.

Models that care include k-nearest neighbours (which predicts from the closest rows) and models that learn by nudging their numbers a little at a time, such as logistic regression and neural networks. Decision trees don't care: they split one column at a time, so the units never get compared. One extreme value throws off both kinds of rescaling, so deal with outliers first. Standardising is the usual default.

## Turning categories into numbers

Most models only take numbers, so words like "Tamale" or "severe" need converting.

If the categories have no order, use **one-hot encoding**: one new column per category, holding 1 if the row is that category and 0 if not. Town becomes three columns, Bolgatanga, Tamale and Wa, and a Tamale row reads 0, 1, 0.

If the categories have a real order, use **ordinal encoding**: number them in that order. Fever of none, mild and severe becomes 0, 1 and 2.

The mistake to avoid is numbering categories that have no order. Code Bolgatanga as 1, Tamale as 2 and Wa as 3, and a model may decide Wa is "more" than Tamale, or that Tamale sits halfway between the other two. One-hot has one cost: 200 categories means 200 new columns.

## Building new columns

Sometimes the most useful column isn't in the data yet. You build it from the ones you have. This is called **feature engineering** (a feature is any column the model learns from).

Combine columns. A clinic in a big town will report more cases than one in a village just because more people live there. Divide cases by population and you get cases per 1,000 people, which you can compare across clinics.

Cut a number into groups. Age as a number is fine for many models, but malaria hits young children hardest, so you might cut age into under 5, 5 to 14, and 15 and over. This is called **discretising**. It helps when the groups match something real, and throws away detail when they don't.

A doctor will tell you which age groups matter for malaria.

## All of it in code

Here are six made-up clinic visits with most of the problems above, cleaned step by step with pandas and scikit-learn, two free Python libraries. Run it with `uv run --with pandas --with scikit-learn python3 clean.py`.

```python
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler, StandardScaler

# Six clinic visits, typed in by two different nurses
df = pd.DataFrame({
    "town":    ["Tamale", "tamale ", "Bolga", "Bolgatanga", "Wa", "Tamale"],
    "age":     [34, np.nan, 27, 290, 4, 52],
    "fever":   ["mild", "severe", "none", "mild", "severe", "none"],
    "temp_c":  [37.9, 39.6, 36.8, 38.1, 40.2, 36.5],
})

# 1. Same town written three ways: tidy the text, then map nicknames
df["town"] = df["town"].str.strip().str.title().replace({"Bolga": "Bolgatanga"})

# 2. An age of 290 is impossible, so treat it as missing
df.loc[df["age"] > 110, "age"] = np.nan

# 3. Keep a flag, then fill the gaps with the median age
df["age_missing"] = df["age"].isna().astype(int)
df["age"] = df["age"].fillna(df["age"].median())

# 4. Cut age into groups
df["age_group"] = pd.cut(df["age"], bins=[0, 4, 14, 120], labels=["under 5", "5 to 14", "15 and over"])

# 5. Ordinal for fever (it has an order), one-hot for town (it doesn't)
df["fever_level"] = df["fever"].map({"none": 0, "mild": 1, "severe": 2})
df = pd.get_dummies(df, columns=["town"], dtype=int)

# 6. Two ways to rescale temperature
df["temp_minmax"] = MinMaxScaler().fit_transform(df[["temp_c"]]).round(2).ravel()
df["temp_z"] = StandardScaler().fit_transform(df[["temp_c"]]).round(2).ravel()

print(df[["age", "age_missing", "age_group", "fever_level"]].to_string(index=False))
print(df.filter(like="town_").to_string(index=False))
print(df[["temp_minmax", "temp_z"]].to_string(index=False))
```

It prints:

```text
 age  age_missing   age_group  fever_level
34.0            0 15 and over            1
30.5            1 15 and over            2
27.0            0 15 and over            0
30.5            1 15 and over            1
 4.0            0     under 5            2
52.0            0 15 and over            0
 town_Bolgatanga  town_Tamale  town_Wa
               0            1        0
               0            1        0
               1            0        0
               1            0        0
               0            0        1
               0            1        0
 temp_minmax  temp_z
        0.38   -0.21
        0.84    1.05
        0.08   -1.03
        0.43   -0.06
        1.00    1.50
        0.00   -1.25
```

The blank age and the impossible 290 both became 30.5, the median of the four real ages (4, 27, 34 and 52), and both are flagged. Five spellings collapsed into three towns. The hottest patient, at 40.2 °C, gets a 1.00 on the min-max scale and sits 1.50 standard deviations above average.

## One rule before you split

Several of those steps learn a number from the data: the median, the min and max, the list of towns. Learn them from the training rows only, and the next lesson, [Data leakage](02-data-leakage.md), shows why.

## In the course

In the bed-nets problem, each group had to decide how to share out bed nets across districts using clinic malaria counts and a national household survey. Both had gaps, so cleaning came first.

- Group 1 found that monthly clinic records covered only 5 of Ghana's 16 regions (50 districts as they were in 2014 to 17), and seven district-months were blank. They filled each with that district's own median month. North Gonja, with three missing months, moved most: its four-year case rate rose by 4.8%. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-1)
- Group 2 checked their data for missing values and duplicate rows before modelling. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-1)
- Group 3 tried to join the clinic districts to a 2021 map. After tidying the names, 43 of 50 matched. The other 7 were mostly older combined districts that have since been split, plus two spelling differences. They also found eleven districts coded as Northern Region that now sit in Savannah or North East, and correcting that moved 3,740 nets. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-1)
- Group 4's work on this problem isn't public.

In the capstone, each group built a model from raw public data, and every one of them had to clean it first.

- Group 1 joined news reports of floods, rain and soil moisture data, and land and terrain data into one table with one row per region per week (Monday to Sunday), 9,184 rows in all. A week counts as a flood week once. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 2 found yam prices recorded per 100 tubers in some rows and per kilogram in others. They estimated a tuber's weight as the median over the market-months priced both ways (2.39 kg) and flagged every row that depends on that guess. Missing months are flagged too, and never filled. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 dropped missing, negative and non-numeric air quality readings, and any reading above 500 µg/m³, the top of the sensor's range. A day only gets an average if readings cover at least 18 different hours of it. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 set impossible power readings to missing instead of deleting rows: voltages outside 0 to 300 V (they found values like −162 V and 214,748 V) and battery levels outside 0 to 100%. They kept low voltage (150 to 200 V, 11.6% of powered readings) because it's a real grid condition, and removed duplicate readings from the same device at the same time. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- Don't fill missing values with zero. Drop a few rows, fill with the median, and add a "was missing" flag when the gaps might mean something.
- Treat impossible values as mistakes and unusual real values as data; binning smooths small noise everywhere.
- Pick one spelling, code and unit for each thing, and convert everything to it before training.
- One-hot encode categories with no order, number them only when they have a real order, and rescale numbers for distance-based models.
- Build new columns from what you know about the problem: ratios and groups.

**Definitions**

- **Outlier**: a value far from the rest, which may be a mistake or a rare real case.
- **Binning**: sorting values into groups of equal size and replacing each with its group's average, to smooth out noise.
- **Min-max scaling**: rescaling a column so its smallest value is 0 and its largest is 1.
- **Standardising**: rescaling a column so its mean is 0 and its standard deviation is 1.
- **One-hot encoding**: turning a category column into one 0/1 column per category.
- **Ordinal encoding**: numbering categories in their real order.
- **Feature engineering**: building new columns for the model from the ones you have.
- **Discretising**: cutting a number into labelled ranges, such as age groups.

**Practice questions**

1. A survey of chop bar owners asks for monthly profit, and 30 of 400 owners leave it blank. A colleague fills the blanks with the mean profit. What would you do differently, and why?

    ??? note "Answer"
        Profits are usually skewed: a few owners make far more than the rest, which drags the mean up. The median is a better fill. Also add a "profit was missing" flag, because owners who skip the question may differ from those who answer (they may be doing badly, or doing very well and not want to say).

2. Sort these eight values into two bins of four and smooth them by the bin average: 12, 3, 9, 20, 5, 18, 22, 7.

    ??? note "Answer"
        Sorted: 3, 5, 7, 9, 12, 18, 20, 22. Bin 1 is 3, 5, 7, 9, with an average of 6. Bin 2 is 12, 18, 20, 22, with an average of 18. The smoothed values are 6, 6, 6, 6, 18, 18, 18, 18.

3. A column records each customer's mobile network: MTN, Telecel or AirtelTigo. Someone codes them 1, 2 and 3 and feeds them to a k-nearest neighbours model. What's the problem, and what should they do?

    ??? note "Answer"
        The numbers invent an order and a distance: the model now thinks MTN and Telecel are closer to each other than MTN and AirtelTigo, which means nothing. Use one-hot encoding instead: three 0/1 columns, one per network. Since k-nearest neighbours works on distances, any number columns in the data should be rescaled too.

## Further reading

- [Preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html), scikit-learn's guide to scaling and encoding, with code
- [Imputation of missing values](https://scikit-learn.org/stable/modules/impute.html), scikit-learn's guide to filling gaps, including missing flags
- [Data cleaning](https://www.kaggle.com/learn/data-cleaning), a short free Kaggle Learn course
