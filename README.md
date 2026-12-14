# Assessing the Agronomic Potential of Biodigestate as an Organic Fertilizer Compared to Conventional Mineral Fertilizers

This repository contains the R data analysis pipeline for a 2024 open-field agronomic trial on cucumber (*Cucumis sativus*) conducted in northeastern Côte d'Ivoire. It evaluates crop yield, vegetative growth, and nutrient efficiency across varying concentrations of anaerobic digestate (methacompost), tested both alone and in combination with conventional mineral fertilizers.

## Repository Structure

To reproduce the analysis, run the scripts in sequential order:

* `01_data_cleaning.R`: Standardizes French/English headers, reshapes wide data to long format, and handles missing or out-of-range values.
* `02_exploratory_data_analysis.R`: Generates summary statistics, outlier diagnostics, and 4-week growth trend plots.
* `03_modeling.R`: Filters traits by phenological stage and runs ANOVAs, assumption checks, and non-parametric tests.


# Methods

## Trial Design

### Objective and Bio-Fertilizer Production

This open-field trial evaluates the effect of methacompost (anaerobic digestate produced from a continuous digester fed 50–100 kg of manure/day with a 5-day hydraulic retention time) on cucumber (*Cucumis sativus*) growth and yield, tested alone at various dilutions and in combination with synthetic mineral fertilizer. This experiment took place between May and July 2024 in northeastern Côte d'Ivoire.

1. **Field Setup and Crop Management (Experimental Units)**
   * **Plot structure:** 20 raised seedbeds (*planches*) prepared after manual clearing (without burning) and hoe tillage.
   * **Planting layout:** 8 planting holes per bed (2–3 seeds/hole), spaced 0.5 meters within rows and 1.0 meter between rows, giving 160 plants across the trial (equivalent to 10,000 plants/ha).
   * **Crop maintenance:** Supplemental manual watering (well water), a second tillage at 25 days after sowing (for weed control and root aeration), standard insecticide/fungicide protection, and harvesting 2–3 times per week starting at 6 weeks post-sowing.

### Fertilization Treatments

An amount of liquid digestate (~20 ml – 70 ml), fetched directly from the biogas plant, was applied every 10 days starting from the appearance of the first true leaves across 9 treatments:

* **Controls:** T0 (0% unfertilized control) and T1 (100% mineral fertilizer benchmark).
* **Pure and Diluted Methacompost:** T2 (100%), T6 (75% + 25% water), T4 (50% + 50% water), T7 (25% + 75% water).
* **Organo-Mineral Combinations:** T5 (75% methacompost + 25% mineral), T3 (50% + 50%), T8 (25% methacompost + 75% mineral).

### Data Collection and Yield Calculation

* **Sampling and frequency:** 5 representative plants per treatment (representing a 1 m² reference area) were monitored every 10 days.
* **Vegetative and floral parameters:** Number of leaves (`nleave`), leaf width (`wleave`), number of tendrils, and number of flowers.
* **Harvest and yield parameters:** Fruit diameter, fruit length, and total fruit weight per 1 m² sample, extrapolated to kg/ha (Akpan and Okamigbo, 2023):

$$\text{Yield (kg/ha)} = \left(\frac{\text{Fruit weight in kg}}{\text{Sampled area in m}^2}\right) \times 10,000$$

**Measured traits (per plant, weekly for 4 weeks) used for data analysis:**

                    "Nombre de feuilles par plantes"= "nleave",
                    "Largeur des feuille (cm)" = "wleave",
                    "Nombre de vrille (cm)" = "ntendril",
                    "Nombre de fleurs (cm)" = "nflower",
                    "Largeur des fruits(cm)" = "widthfruit",
                    "Diamètre des fruits (cm)" = "dfruit",
                    "poids moyens (cm)" = "wfruit",
                    "nombre de fruits par plantes"= "nfruit"
## Data Analysis

The data analysis pipeline is divided into three main sections, organized across three separate scripts.

### Data Cleaning (`01_data_cleaning.R`)

After importing the raw data, headers are standardized so columns can be reliably referenced, the data frame is reshaped before checking variable classes and types, and individual values are corrected. The cleaning script follows these sequential steps:

1. **Header correction:** Raw French/mixed-case column headers are mapped to clean English names via `header_settings$rename_map`.
2. **Reshape:** The nine treatment columns (wide format) are pivoted into a single `treatment` / `value` pair (long format), since treatment is an experimental factor rather than nine separate variables.
3. **Type correction:** Each column is checked against its expected type (`observation`: character, `week`: numeric, `treatment`: character) and corrected if it doesn’t match.
4. **Text standardization:** Trimming, space collapsing, lowercasing, accent removal, and mapping the long French trait descriptions to short codes (`nleave`, `wleave`, `nfruit`).
5. **Numeric standardization:** Thousand-separator and decimal-comma handling, plus range checks against `week ∈ [1, 4]`.
6. **Validation:** Missing-value handling, out-of-range clipping, and duplicate-row handling, each driven by an explicit strategy in `validation_settings`.

### Exploratory Analysis (`02_exploratory_data_analysis.R`)

Exploratory Data Analysis (EDA) addresses a foundational statistical question: *"What does the experimental data look like?"* Data distributions, central tendencies, variability, and potential anomalies were examined before formal modeling:

* Distribution and summary statistics for the numeric outcome (`value`).
* Categorical frequency tables for `treatment` and `observation`.
* Outlier detection (IQR method by default) with diagnostic plots, and an explicit per-variable correction strategy (cap / remove / set to `NA`).
* Time trend of each trait across the 4 weeks, optionally grouped by treatment, with a moving-average smoother.

### Modeling (`03_modeling.R`)

While exploration describes the data, modeling tests inferential questions such as *"How are the groups related, and which ones stand out?"*

* **Data Preparation (`prepare_model_data`):** Filters each trait to retain only the weeks in which it was actually measured (`prep_settings$trait_weeks`) and removes structural zeros representing *"no observation possible"* (`prep_settings$drop_zero_traits`). Both parameters remain empty by default so that these domain-specific filtering rules reflect explicit researcher decisions rather than hardcoded defaults.
* **ANOVA:** Run separately per trait (`by = "observation"`) rather than pooling leaf count, leaf width, and fruit count into one model, since they are on different scales and answer different questions. For each trait:
  * One-way ANOVA (`value ~ treatment`) and two-way ANOVA (`value ~ treatment * week`).
  * Shapiro-Wilk test on model residuals (normality assumption).
  * Brown-Forsythe test for homogeneity of variance across treatment groups.
  * If either assumption is violated, a Kruskal-Wallis test is run as a non-parametric alternative, and that result (rather than the ANOVA p-value) is reported.
  * Tukey HSD post-hoc comparisons when the ANOVA is significant, to identify which specific treatment pairs differ.
  * Eta-squared ($\eta^2$) as an effect-size measure alongside the p-value.

## Limitations

* **Single plot per treatment:** Each treatment was applied to one plot, so treatment and plot are confounded and plants within a plot are pseudoreplicates. The ANOVA p-values therefore cannot establish that treatments caused differences.
* **Plants not tracked across weeks:** Some plants died (snail damage) and were replaced, and plant identity was not recorded, so weekly measurements are not repeated measures on the same individuals.
* **Zeros are a convention, not always a measurement:** A `0` was entered to mean “no observation possible” (e.g., no leaves to count).
* **Traits depend on phenological stage:** Leaves: weeks 1–3; tendrils: weeks 2–3; flowers: week 3; fruit traits: week 4 only. Tests should be run on the weeks where a trait actually exists.
