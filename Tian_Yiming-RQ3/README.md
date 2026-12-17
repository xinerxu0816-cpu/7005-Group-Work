# RQ3. Women's representation in international scholarly migration

MSDA7005 · Group 5 · 1997–2021

[View the executed Python notebook](RQ3.ipynb) or scroll down to see Figures 6–11 from the group report.

## Research question

As women's share of researchers grew, did their share of international outmigration events keep pace? How did the pattern vary across academic fields?

We divide women's share of outmigration events by their share of the researcher population. Both shares use only records classified as female or male. An index of 1 means that the shares match. The index describes representation at the group level. It cannot establish why an individual moved or stayed.

## Results

### Figure 6. Overall representation

The index rose from 0.836 in 1997 to 0.920 in 2021 and remained below 1 in every year. Pooling the counts across all 25 years gives an index of 0.910.

![Annual representation index for all fields](figures/Figure_06_overall_representation.png)

### Figure 7. Trends by field

Women were underrepresented in all three fields throughout the study period. Medical and health sciences (MhS) came closest to parity in 2021.

![Annual representation in AgEnNat, HumSS and MhS](figures/Figure_07_representation_by_field.png)

### Figure 8. Early and late periods

We pooled counts separately for 1997–2001 and 2017–2021 before calculating each index. Humanities and social sciences (HumSS) saw the largest gain (+0.100), followed by medical and health sciences (+0.065) and natural sciences, engineering and agriculture (AgEnNat, +0.008). Changes use unrounded estimates.

![Change in representation across the two five-year windows](figures/Figure_08_early_late_comparison.png)

### Figure 9. Comparisons within countries

Of the 13,695 eligible country-year-field observations, about two-thirds had an index below 1. A country can contribute multiple observations across years and fields.

![Share below parity by field, ranging from 65.24% to 69.72%](figures/Figure_09_within_country_representation.png)

### Figure 10. Countries and areas relative to parity

Of 224 countries and areas with a valid index, 158 were below parity and 66 were above it.

![Countries and areas below parity in peach and above parity in green](figures/Figure_10_country_parity.png)

### Figure 11. Country-level representation indices

Darker shades indicate higher values. The two maps are exploratory. They do not establish statistical clustering or explain country differences.

![Pooled representation by country or area on a graduated brown scale](figures/Figure_11_country_representation.png)

## Reproduce the figures

Use Python 3.12 in a fresh environment. From the folder containing this README, run the following commands.

```bash
python -m pip install -r requirements.txt
python -m jupyter lab RQ3.ipynb
```

Select **Run All Cells** in JupyterLab. Kaleido uses Chrome or Chromium to export the maps. If neither is installed, run `plotly_get_chrome` after installing the dependencies. The notebook reads local files and writes the six PNGs to [figures](figures/). Viewing the existing results requires no installation.

## Data and attribution

- [RQ3 counts](data/RQ3_counts.csv) contain 42,694 country-level records from Tom Theile, Aliakbar Akbaritabar and Emilio Zagheni (2026), [Scholarly Migration Database 2.0 replication data, version 2](https://doi.org/10.5281/zenodo.20487917), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected seven columns from `openalex_scholarlymigration_country_gender_and_field.parquet`, retained 1997–2021 and gender codes `f` and `m`, and converted the extract to CSV. The official `all` category supplies the overall series. Population sums across years count researcher-years, and outmigration counts refer to events.
- [World boundaries](assets/world_110m.json) use the Plotly 1:110m TopoJSON format. See [sane-topojson](https://github.com/etpinard/sane-topojson) and its [MIT license](assets/LICENSE-topojson.txt). Gray indicates no mapped value.
