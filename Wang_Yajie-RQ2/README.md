# MSDA7005 RQ2

Updated 25 November 2026. The annual range and five-year windows now match RQ3. This package replaces the earlier group copy.

This package answers how female scholars' international migration rates and destination patterns differ across academic fields. It follows the supplied research workflow and the agreed year decision.

## Open the report

`MSDA7005_RQ2_Analysis.docx` contains the brief literature review, methods, English results, figures, comparison with Scopus, interpretation limits, references and a Chinese explanation. It is an analysis contribution for integration into the group project.

## Reproduce the analysis

Keep the folder structure intact. Open `MSDA7005_RQ2.ipynb` in Jupyter and run the cells in order, or run the following from the package folder.

```bash
python rq2_analysis.py
```

Required Python packages are listed in `requirements.txt`. The four original country-level input parquet files used by the analysis are in `input/`. The script reads local files and needs no internet access. It recreates `tables/`, `figures/` and the calculation checks.

The notebook's cells were executed sequentially in IPython, including the figure displays. All seven saved CSV tables exactly matched the script outputs. This environment prevented a separate Jupyter kernel from binding a socket, so a separate kernel session could not be verified here. The execution method and matching outputs are recorded in `checks/entry_point_verification.json`.

## Agreed definitions

- Main source is OpenAlex. Scopus is analysed separately for comparison.
- Country-level international migration, gender `f`, and fields `AgEnNat`, `HumSS` and `MhS` are used.
- Every main analysis uses 1997–2021. The comparison windows are 1997–2001 and 2017–2021.
- Annual outmigration rate is 100 × total female outmigration events / total female researcher population. The official population field is `padded_population_of_researchers`.
- Period outmigration rate pools events and yearly populations before division. Its denominator is researcher-year exposure. A period rate is not a five-year probability for distinct individuals.
- Destination share pools the field's female bilateral flows by `area_to`, divided by the total across all recorded destinations in that field and period.
- Destination HHI is the sum of squared shares on a 0–1 scale. All destinations enter the calculation. Period HHI uses pooled flows, rather than averaging annual HHIs.
- `all` rows are not added to their subgroups. Unknown gender remains separate and its coverage is reported.
- Original area identifiers are preserved. Where a country-name label is unavailable, the supplied area identifier is retained as the label.

## Results and evidence

| File or folder | Contents |
| --- | --- |
| `tables/annual_outmigration_rates.csv` | Numerators, population denominators, rates and recorded area coverage for every source, field and year |
| `tables/period_summary.csv` | Period event counts, researcher-year exposure, rates, HHI, leading destination, top-five share and destination count |
| `tables/destination_shares_all.csv` | Every destination's count, share and rank by field, period and source |
| `tables/top10_destinations.csv` | Top ten destinations from the complete destination table |
| `tables/annual_destination_hhi.csv` | Yearly destination HHI and destination counts |
| `tables/unknown_gender_coverage.csv` | Unknown shares of population exposure and outmigration events by comparison period |
| `tables/annual_unknown_gender_coverage.csv` | Annual unknown population and event counts and shares by field |
| `figures/` | Four actual computed figures, each in PNG and PDF formats |
| `presentation_code_screenshots/` | Actual analysis-source screenshots for the slides, with source and crop details |
| `checks/` | Input hashes, the original 70 uploaded files reviewed, reconciliation, zero-population origin rows and independent calculation checks |

The rate ordering differs between OpenAlex and Scopus. The report attributes the main rate findings specifically to OpenAlex. Both sources show lower HHI in each field between the early and late periods and the highest late-period HHI in medical and health sciences. The analysis does not establish the cause of differences between databases.

## Data checks and interpretation limits

The original 70 uploaded files were reviewed. `checks/all_70_uploaded_files_review.csv` records their roles, row counts where applicable, hashes and byte-identical duplicates. The four gender-and-field country tables are the analysis inputs. Subnational tables, legacy aggregate datasets, old code and old figures were inspected for context. They are outside the country-level gender-and-field analysis specified in the project workflow.

In both supplied country datasets, female population totals are zero from 2022 onward. The bilateral flow files cover 1997–2022. The agreed main scope ends in 2021. Later flow-only figures have not been added.

Within 1997–2021, a small number of origin-year-field records have zero female population and positive outgoing events. The aggregate formula retains official event counts. This involves 80 OpenAlex events and 118 Scopus events. The complete records are in `checks/zero_population_origin_rows.csv`. No local rate is computed for those rows. The diagnostic in `checks/zero_population_sensitivity.csv` confirms that excluding these events leaves all reported period rates unchanged at two decimal places. The main calculations retain official counts.

For each database, bilateral female flows reconcile exactly to every country-year-field incoming and outgoing total in the selected sample. Destination shares sum to one. Period rates and HHI were recalculated with explicit integer sums and a second HHI formula, sum(count²) / total². The script and all notebook cells produce identical table outputs.

Bibliometric coverage, name-inferred gender, unknown gender, changing country composition and migration-event definitions limit interpretation. Results describe observed aggregate patterns. They do not establish causal effects or individual motivations.

## Source attribution

Input data are supplied Scholarly Migration Database country-level estimates by gender and field, provided by the Max Planck Institute for Demographic Research. The supplied data licence is included as `input/DATA_LICENSE_CC_BY_4.md`. Input bytes are unchanged and can be checked against `checks/input_files.csv`.

The documentation describes the 2026 V2 release. Its filenames match the supplied gender-and-field input names. The analysis uses the contents and observed coverage of the supplied files. It does not assume that the general release coverage printed on the website overrides the actual file values.

- Data documentation https://www.scholarlymigration.org/data.html
- Dataset record https://doi.org/10.5281/zenodo.20487917
- Akbaritabar, Theile and Zagheni (2026) https://doi.org/10.4054/MPIDR-WP-2026-029
- Akbaritabar, Theile and Zagheni (2024) https://doi.org/10.1038/s41597-024-03655-9
- Zhao, Akbaritabar, Kashyap and Zagheni (2023) https://doi.org/10.1073/pnas.2214664120
- Momeni, Karimi, Mayr, Peters and Dietze (2022) https://arxiv.org/abs/2203.06995

## Review corrections

The review clarified that humanities and social sciences had the highest early-period HHI, while medical and health sciences had the highest late-period HHI. It added annual unknown-gender coverage, explicit sample record counts, a definition of percentage-point changes and a diagnostic for zero-population origin records. The current revision extends annual coverage to 1997 and aligns the early window with RQ3. All affected early-period and full-period results have been recalculated. The 2017–2021 results are identical to the previous package.
