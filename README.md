# organic-mineral-fertlizer-yield-yield

Assessing the agronomic potential of biodigestate as an organic fertilizer compared to conventional mineral fertilizers. Includes data analysis on crop yield, nutrient efficiency.

## Analyze experimental data

The CSV analysis compares replicate crop yields and yield per unit of applied nutrient for each crop and treatment. It reports mean yield, mean nutrient application, and mean yield divided by mean nutrient application (partial factor productivity), plus yield relative to a mineral-fertilizer reference. The reference defaults to a treatment named `Mineral`; choose another name with `--reference`.

Prepare a CSV with one observation per row and these columns:

```csv
crop,treatment,yield_t_ha,n_kg_ha
wheat,Mineral,6.0,120
wheat,Biodigestate,5.8,100
```

Run the analysis using Python's standard library:

```sh
python biodigestate_analysis.py trial.csv
```

To assess another nutrient, provide its application-rate column with `--nutrient` (for example, `--nutrient p_kg_ha`) and include that column in the CSV. Results are written as CSV to standard output. Values are descriptive summaries of the supplied observations; this tool does not infer statistical significance or establish causality. A zero nutrient rate or zero reference yield is reported with a blank efficiency or relative-yield value where the ratio is undefined.

Run tests with:

```sh
python -m unittest
```
