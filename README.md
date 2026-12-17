# International Migration Patterns of Female Scholars

**MSDA7005 · Group 5**

We study how often female scholars move across countries, where they move and how their share of international moves compares with their share of the research population. OpenAlex supplies the main estimates. RQ2 also compares the results with Scopus.

## Explore the project

| Part | Contributor | Notebook | Data and results |
| --- | --- | --- | --- |
| Data cleaning | Xiner Xu | [Prepare and validate the data](Xu_Xiner-Data-Cleaning/01_data_cleaning.ipynb) | [20 reference checks](Xu_Xiner-Data-Cleaning/cleaning_checks.csv) |
| RQ1 | Yichen Liu | [Annual trends and destinations](Liu_Yichen-RQ1/B_RQ1_analysis.ipynb) | [Country totals](Liu_Yichen-RQ1/country.csv) · [Bilateral flows](Liu_Yichen-RQ1/flows.csv) |
| RQ2 | Yajie Wang | [Differences across academic fields](Wang_Yajie-RQ2/MSDA7005_RQ2.ipynb) | [Tables](Wang_Yajie-RQ2/tables/) · [Figures](Wang_Yajie-RQ2/figures/) · [Checks](Wang_Yajie-RQ2/checks/) |
| RQ3 | Yiming Tian | [Women’s representation in international migration](Tian_Yiming-RQ3/RQ3.ipynb) | [Country counts](Tian_Yiming-RQ3/data/RQ3_counts.csv) · [Figures and maps](Tian_Yiming-RQ3/figures/) |

## Research questions

1. **How did female scholars’ migration rates and destinations change over time?** The flow series covers 1997–2022. The recorded researcher population is zero in 2022, so we retain that year's moves for destination shares and report annual rates through 2021.
2. **How do migration rates and destinations vary across academic fields?** We compare rates, leading destinations and destination concentration. The [RQ2 analysis settings](Wang_Yajie-RQ2/checks/analysis_scope.json) specify 1997–2021, with 1997–2001 and 2017–2021 as the comparison periods.
3. **Did women’s share of international moves keep pace with their share of the researcher population?** For 1997–2021, we compare those two shares among researchers classified as female or male. An index of 1 indicates parity.

## Run the notebooks

Use Python 3.12 in a fresh environment. From the repository root, run the following commands.

```bash
python -m pip install -r requirements.txt
python prepare_run.py
python -m jupyterlab local_run
```

The [preparation script](prepare_run.py) verifies the four Parquet files against the [supplied checksums](Wang_Yajie-RQ2/checks/input_files.csv). It creates a separate `local_run/` directory and leaves the four submitted folders intact. In that copy, it supplies the two OpenAlex inputs to the cleaning notebook and places both RQ1 CSVs in the `input/` subdirectory expected by the code. If `local_run/` already exists, reopen it or rename it before preparing a new copy.

In JupyterLab, open each notebook **inside its own folder under `local_run/`** and run the cells in order. Each research question uses its included inputs. You can run the three analyses independently after setup.

- **Cleaning.** Open `Xu_Xiner-Data-Cleaning/01_data_cleaning.ipynb`. This folder corresponds to the earlier name `A-Data-Cleaning` in the section notes. Check the 20 comparisons in Section 6. The last cell writes the working tables to `data/processed/`.
- **RQ1.** Run `Liu_Yichen-RQ1/B_RQ1_analysis.ipynb` to generate two CSV tables and two PNG figures. This notebook saves its results to disk.
- **RQ2.** Run the notebook or the equivalent [Python script](Wang_Yajie-RQ2/rq2_analysis.py) from the working copy of the RQ2 folder. Both generate tables, figures and validation results.
- **RQ3.** Run `Tian_Yiming-RQ3/RQ3.ipynb`. Exporting maps with Kaleido requires Chrome or Chromium. The [saved figures](Tian_Yiming-RQ3/figures/) can be viewed directly.

## Data and attribution

Theile, T., Akbaritabar, A., & Zagheni, E. (2026). *Bilateral flows and rates of subnational and international migration of scholars worldwide by gender and field* (replication data, v2). [Zenodo](https://doi.org/10.5281/zenodo.20487917) · [Scholarly Migration Database documentation](https://www.scholarlymigration.org/data.html)

The [four source tables](Wang_Yajie-RQ2/input/) contain country-level estimates. The OpenAlex working sample for 1997–2022 contains 88,874 country records and 1,482,438 bilateral flow records. Migration counts describe events. A researcher can contribute more than one event over time.

See the [data licence supplied with RQ2](Wang_Yajie-RQ2/input/DATA_LICENSE_CC_BY_4.md) and the [map asset licence supplied with RQ3](Tian_Yiming-RQ3/assets/LICENSE-topojson.txt).
