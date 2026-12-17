# OpenAlex data cleaning

**MSDA7005 · Group 5 · Part A**  
International Migration Patterns of Female Scholars

[View the notebook](01_data_cleaning.ipynb) · [View the 20 reference checks](cleaning_checks.csv) · [Data documentation](https://www.scholarlymigration.org/data.html)

The notebook prepares two tables for the group’s analyses. The country table supplies researcher populations and migration counts. The bilateral table records moves between origins and destinations. The tables stay separate so a country’s population is counted only once for each year, gender and field.

## Run the notebook

1. Download the project and open the `A-Data-Cleaning` directory. Use a Python 3 environment with Jupyter. To install the dependencies and start JupyterLab from this directory, run the commands below.
2. Open `01_data_cleaning.ipynb` and run the cells in order. The first code cell looks in `data/input/` and requests missing files from the 2026 V2 release. For an offline run, copy the two inputs listed below into that directory and set `DOWNLOAD_MISSING = False`.
3. Check the **matches** column in Section 6. Investigate any differences before using the tables. The final cell writes the three files in `data/processed/`. Running it again replaces those outputs.

```bash
python -m pip install -r requirements.txt
python -m jupyterlab
```

The saved notebook displays the original group’s results. The input and working datasets are separate from this code package. The CSV of reference checks contains summary counts only.

## Source files

Theile, T., Akbaritabar, A., & Zagheni, E. (2026). *Replication data for bilateral flows and rates of subnational and international migration of scholars worldwide by gender and field* (v2). [Zenodo record](https://doi.org/10.5281/zenodo.20487917) · [MPIDR release](https://github.com/MPIDR/Global-flows-and-rates-of-international-migration-of-scholars/releases/tag/2026_V2)

For manual setup, extract the release archive and copy these files from `data_input/2026_V2/` into `data/input/`.

- `openalex_scholarlymigration_country_gender_and_field.parquet`
- `openalex_scholarlymigration_country_flows_gender_and_field.parquet`

This step covers the OpenAlex country estimates. RQ2 handles the Scopus comparison separately.

## Validation and cleaning decisions

| Check | Original group result |
| --- | ---: |
| Country records before year selection | 107,860 |
| Bilateral records before year selection | 1,482,438 |
| Duplicate keys in either table | 0 |
| Country records in 1997–2022 | 88,874 |
| Bilateral records in 1997–2022 | 1,482,438 |
| Matched origin–year–gender–field groups | 73,831 |
| Differences in matched outward counts | 0 |
| Country records without a bilateral match | 15,043 |
| Unmatched country records with positive outward counts | 0 |

We summed bilateral counts across destinations and checked them against reported outmigration by origin, year, gender and field. All matched totals agreed. We kept rows that lacked a country label and used the area code as a fallback for display.

During 1997–2022, 3,736 country records had a zero researcher population. Of these, 3,670 still recorded inward or outward moves. We kept their event counts and flagged the zero denominators. For RQ1, the 2022 flows inform destination shares, while the annual rate series ends in 2021. RQ2 compares fields over 1998–2021. RQ3 uses 1997–2021 for the representation index. Select aggregate categories separately from their subgroups to avoid double counting.

## Working files

| File in `data/processed/` | Contents |
| --- | --- |
| `openalex_country_common_years_working.parquet` | 88,874 rows, 19 columns, including four flags and a display label |
| `openalex_country_common_years_working.csv` | The same country records in CSV format |
| `openalex_flows_common_years_working.parquet` | 1,482,438 bilateral records, 6 columns |

Use one format of the country table. Both formats contain the same observations.
