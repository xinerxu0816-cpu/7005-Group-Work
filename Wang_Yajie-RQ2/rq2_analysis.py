# %%
# RQ2  Female scholars' international migration by academic field
# Run with Python, or run the accompanying notebook from this folder.
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
INPUT = ROOT / 'input'
TABLES = ROOT / 'tables'
FIGURES = ROOT / 'figures'
CHECKS = ROOT / 'checks'
for folder in [TABLES, FIGURES, CHECKS]:
    folder.mkdir(exist_ok=True)

START, END = 1997, 2021
FIELDS = ['AgEnNat', 'HumSS', 'MhS']
NAMES = {
    'AgEnNat': 'Natural sciences, engineering and agriculture',
    'HumSS': 'Humanities and social sciences',
    'MhS': 'Medical and health sciences',
}
SHORT_NAMES = {
    'AgEnNat': 'Natural sciences, engineering\nand agriculture',
    'HumSS': 'Humanities and\nsocial sciences',
    'MhS': 'Medical and\nhealth sciences',
}
PERIODS = {'1997–2001': (1997, 2001), '2017–2021': (2017, 2021), '1997–2021': (1997, 2021)}
COLORS = {'AgEnNat': '#227C86', 'HumSS': '#AB5A29', 'MhS': '#6B5BA8'}
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.labelcolor': '#283443', 'text.color': '#283443',
    'axes.edgecolor': '#AAB4BE', 'savefig.facecolor': 'white',
})

# %%
# Load the two country-level tables from each database.
country_tables, flow_tables = {}, {}
input_checks, reconciliation, unknown_coverage, zero_population = [], [], [], []
annual_unknown_coverage = []
for source in ['openalex', 'scopus']:
    country_path = INPUT / f'{source}_scholarlymigration_country_gender_and_field.parquet'
    flow_path = INPUT / f'{source}_scholarlymigration_country_flows_gender_and_field.parquet'
    country = pd.read_parquet(country_path)
    flows = pd.read_parquet(flow_path)
    country_key = ['area', 'year', 'gender', 'field']
    flow_key = ['area_from', 'area_to', 'year', 'gender', 'field']
    assert not country.duplicated(country_key).any(), 'Duplicate country keys'
    assert not flows.duplicated(flow_key).any(), 'Duplicate flow keys'
    assert not country[country_key].isna().any().any(), 'Missing country keys'
    assert not flows[flow_key].isna().any().any(), 'Missing flow keys'
    assert country['padded_population_of_researchers'].ge(0).all()
    assert country['number_of_outmigrations'].ge(0).all()
    assert flows['n_migrations'].gt(0).all()
    assert flows['area_from'].ne(flows['area_to']).all()
    assert country['netmigration'].eq(country['number_of_inmigrations'] - country['number_of_outmigrations']).all()

    for path, frame in [(country_path, country), (flow_path, flows)]:
        input_checks.append({
            'source': source, 'file': path.name, 'rows': len(frame),
            'year_min': int(frame['year'].min()), 'year_max': int(frame['year'].max()),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        })

    female = country.loc[country['gender'].eq('f') & country['field'].isin(FIELDS) & country['year'].between(START, END)].copy()
    female_flows = flows.loc[flows['gender'].eq('f') & flows['field'].isin(FIELDS) & flows['year'].between(START, END)].copy()
    expected = pd.MultiIndex.from_product([range(START, END + 1), FIELDS], names=['year', 'field'])
    population = female.groupby(['year', 'field'])['padded_population_of_researchers'].sum().reindex(expected)
    assert population.notna().all() and population.gt(0).all(), 'Unavailable aggregate population denominator'
    assert female_flows.groupby(['year', 'field']).size().reindex(expected).gt(0).all()

    # Check all female country-year-field outgoing and incoming totals.
    for direction, area_column, number_column in [
        ('out', 'area_from', 'number_of_outmigrations'),
        ('in', 'area_to', 'number_of_inmigrations'),
    ]:
        totals = female_flows.groupby([area_column, 'year', 'field'])['n_migrations'].sum()
        totals.index.names = ['area', 'year', 'field']
        comparison = female.set_index(['area', 'year', 'field'])[[number_column]].join(totals.rename('bilateral_total'), how='outer')
        assert comparison[number_column].notna().all(), 'Flow area absent from country table'
        # An absent bilateral group is zero only after checking the complete positive-flow table.
        comparison['bilateral_total'] = comparison['bilateral_total'].fillna(0)
        comparison['difference'] = comparison[number_column] - comparison['bilateral_total']
        assert comparison['difference'].eq(0).all(), 'Country and flow totals disagree'
        reconciliation.append({'source': source, 'direction': direction, 'groups_checked': len(comparison), 'max_absolute_difference': comparison['difference'].abs().max()})

    # Keep official event counts even when a small origin-year has zero population.
    # Report these records. They contribute to aggregate event/population ratios.
    flagged = female.loc[female['padded_population_of_researchers'].eq(0) & female['number_of_outmigrations'].gt(0)].copy()
    flagged.insert(0, 'source', source)
    zero_population.append(flagged)

    coverage = country.loc[country['field'].isin(FIELDS) & country['year'].between(START, END)]
    yearly_gender_totals = coverage.groupby(['year', 'field', 'gender'])[
        ['padded_population_of_researchers', 'number_of_outmigrations']
    ].sum()
    for year in range(START, END + 1):
        for field in FIELDS:
            all_gender = yearly_gender_totals.loc[(year, field, 'all')]
            unknown = yearly_gender_totals.loc[(year, field, 'u')]
            annual_unknown_coverage.append({
                'source': source, 'year': year, 'field': field,
                'all_gender_population': int(all_gender['padded_population_of_researchers']),
                'unknown_population': int(unknown['padded_population_of_researchers']),
                'unknown_population_share': unknown['padded_population_of_researchers'] / all_gender['padded_population_of_researchers'],
                'all_gender_outmigration_events': int(all_gender['number_of_outmigrations']),
                'unknown_outmigration_events': int(unknown['number_of_outmigrations']),
                'unknown_outmigration_share': unknown['number_of_outmigrations'] / all_gender['number_of_outmigrations'],
            })
    for period, (first, last) in PERIODS.items():
        subset = coverage.loc[coverage['year'].between(first, last)]
        gender_totals = subset.groupby(['field', 'gender'])[['padded_population_of_researchers', 'number_of_outmigrations']].sum()
        for field in FIELDS:
            all_gender = gender_totals.loc[(field, 'all')]
            unknown = gender_totals.loc[(field, 'u')]
            unknown_coverage.append({
                'source': source, 'period': period, 'field': field,
                'unknown_population_share': unknown['padded_population_of_researchers'] / all_gender['padded_population_of_researchers'],
                'unknown_outmigration_share': unknown['number_of_outmigrations'] / all_gender['number_of_outmigrations'],
            })
    country_tables[source] = female
    flow_tables[source] = female_flows

pd.DataFrame(input_checks).to_csv(CHECKS / 'input_files.csv', index=False)
pd.DataFrame(reconciliation).to_csv(CHECKS / 'country_flow_reconciliation.csv', index=False)
pd.concat(zero_population, ignore_index=True).to_csv(CHECKS / 'zero_population_origin_rows.csv', index=False)
pd.DataFrame(unknown_coverage).to_csv(TABLES / 'unknown_gender_coverage.csv', index=False)
pd.DataFrame(annual_unknown_coverage).to_csv(TABLES / 'annual_unknown_gender_coverage.csv', index=False)
print(pd.DataFrame(reconciliation).to_string(index=False))

# %%
# Annual rates use total outmigration events / total female researcher population.
# Country rates are not averaged. Each database is analysed separately.
annual_tables, period_tables, destination_tables, annual_hhi_tables = [], [], [], []
for source in ['openalex', 'scopus']:
    country, flows = country_tables[source], flow_tables[source]
    annual = country.groupby(['year', 'field']).agg(
        female_population=('padded_population_of_researchers', 'sum'),
        outmigration_events=('number_of_outmigrations', 'sum'),
        recorded_areas=('area', 'nunique'),
        positive_population_areas=('padded_population_of_researchers', lambda values: values.gt(0).sum()),
    ).reset_index()
    annual['outmigration_rate_pct'] = 100 * annual['outmigration_events'] / annual['female_population']
    annual.insert(0, 'source', source)
    annual_tables.append(annual)

    yearly_destinations = flows.groupby(['year', 'field', 'area_to'])['n_migrations'].sum().reset_index()
    yearly_destinations['share'] = yearly_destinations['n_migrations'] / yearly_destinations.groupby(['year', 'field'])['n_migrations'].transform('sum')
    yearly_destinations['share_squared'] = yearly_destinations['share'] ** 2
    annual_hhi = yearly_destinations.groupby(['year', 'field']).agg(hhi=('share_squared', 'sum'), destinations=('area_to', 'nunique')).reset_index()
    annual_hhi.insert(0, 'source', source)
    annual_hhi_tables.append(annual_hhi)

    name_map = pd.read_parquet(INPUT / f'{source}_scholarlymigration_country_gender_and_field.parquet')[['area', 'countryname']].drop_duplicates('area').set_index('area')['countryname']
    for period, (first, last) in PERIODS.items():
        selected_country = country.loc[country['year'].between(first, last)]
        selected_flows = flows.loc[flows['year'].between(first, last)]
        # Pool counts first. Period HHI is calculated from pooled destination shares.
        destinations = selected_flows.groupby(['field', 'area_to'])['n_migrations'].sum().reset_index()
        destinations['share'] = destinations['n_migrations'] / destinations.groupby('field')['n_migrations'].transform('sum')
        destinations['destination'] = destinations['area_to'].map(name_map).fillna(destinations['area_to'])
        destinations = destinations.sort_values(['field', 'n_migrations', 'area_to'], ascending=[True, False, True])
        destinations['rank'] = destinations.groupby('field').cumcount() + 1
        destinations.insert(0, 'period', period)
        destinations.insert(0, 'source', source)
        destination_tables.append(destinations)
        for field in FIELDS:
            field_country = selected_country.loc[selected_country['field'].eq(field)]
            field_destinations = destinations.loc[destinations['field'].eq(field)]
            events = int(field_country['number_of_outmigrations'].sum())
            exposure = int(field_country['padded_population_of_researchers'].sum())
            assert events == field_destinations['n_migrations'].sum()
            assert np.isclose(field_destinations['share'].sum(), 1)
            hhi = (field_destinations['share'] ** 2).sum()
            assert 0 < hhi <= 1
            period_tables.append({
                'source': source, 'period': period, 'first_year': first, 'last_year': last,
                'field': field, 'field_name': NAMES[field], 'outmigration_events': events,
                'female_population_exposure': exposure, 'outmigration_rate_pct': 100 * events / exposure,
                'hhi': hhi, 'top1_destination': field_destinations.iloc[0]['destination'],
                'top1_share_pct': 100 * field_destinations.iloc[0]['share'],
                'top5_share_pct': 100 * field_destinations.head(5)['share'].sum(),
                'destinations': len(field_destinations),
            })

annual = pd.concat(annual_tables, ignore_index=True)
periods = pd.DataFrame(period_tables)
destinations = pd.concat(destination_tables, ignore_index=True)
annual_hhi = pd.concat(annual_hhi_tables, ignore_index=True)
annual.to_csv(TABLES / 'annual_outmigration_rates.csv', index=False)
periods.to_csv(TABLES / 'period_summary.csv', index=False)
destinations.to_csv(TABLES / 'destination_shares_all.csv', index=False)
destinations.loc[destinations['rank'].le(10)].to_csv(TABLES / 'top10_destinations.csv', index=False)
annual_hhi.to_csv(TABLES / 'annual_destination_hhi.csv', index=False)
print(periods[['source', 'period', 'field', 'outmigration_rate_pct', 'hhi', 'top1_destination', 'top1_share_pct']].round(4).to_string(index=False))

# %%
# Check calculations independently with explicit sums and the count-based HHI formula.
# sum(count_i^2) / total^2 must equal sum(share_i^2).
verified = []
for row in periods.itertuples(index=False):
    country = country_tables[row.source]
    flows = flow_tables[row.source]
    country_subset = country.loc[country['field'].eq(row.field) & country['year'].between(row.first_year, row.last_year)]
    flow_subset = flows.loc[flows['field'].eq(row.field) & flows['year'].between(row.first_year, row.last_year)]
    event_sum = sum(int(value) for value in country_subset['number_of_outmigrations'])
    exposure_sum = sum(int(value) for value in country_subset['padded_population_of_researchers'])
    destination_counts = {}
    for destination, count in zip(flow_subset['area_to'], flow_subset['n_migrations']):
        destination_counts[destination] = destination_counts.get(destination, 0) + int(count)
    hhi_from_counts = sum(count ** 2 for count in destination_counts.values()) / sum(destination_counts.values()) ** 2
    assert event_sum == row.outmigration_events
    assert exposure_sum == row.female_population_exposure
    assert np.isclose(100 * event_sum / exposure_sum, row.outmigration_rate_pct, atol=1e-12)
    assert np.isclose(hhi_from_counts, row.hhi, atol=1e-12)
    verified.append({'source': row.source, 'period': row.period, 'field': row.field, 'events_match': True, 'population_match': True, 'rate_match': True, 'hhi_match': True})
pd.DataFrame(verified).to_csv(CHECKS / 'independent_calculation_checks.csv', index=False)

# %%
# Main figures use OpenAlex. Scopus is a separate comparison.
def save_figure(fig, name):
    fig.savefig(FIGURES / f'{name}.png', dpi=300, bbox_inches='tight')
    fig.savefig(FIGURES / f'{name}.pdf', bbox_inches='tight')
    plt.close(fig)

fig, ax = plt.subplots(figsize=(10.4, 5.7))
for field in FIELDS:
    series = annual.loc[annual['source'].eq('openalex') & annual['field'].eq(field)]
    ax.plot(series['year'], series['outmigration_rate_pct'], color=COLORS[field], label=NAMES[field], linewidth=2.3)
ax.set(title='Female scholars’ international outmigration rates by field', xlabel='Year', ylabel='Outmigration events per 100 female researchers')
ax.set_xlim(START, END)
ax.set_ylim(1.8, 3.9)
ax.grid(axis='y', alpha=0.18)
ax.legend(frameon=False, fontsize=9.5, loc='upper left')
fig.text(0.125, -0.015, 'OpenAlex | 1997–2021 | Annual rate = total outmigration events / total female researcher population × 100.', fontsize=9)
save_figure(fig, '01_openalex_outmigration_rates')

fig, ax = plt.subplots(figsize=(9.8, 5.1))
main = periods.loc[periods['source'].eq('openalex')]
for i, field in enumerate(FIELDS):
    early = main.loc[main['field'].eq(field) & main['period'].eq('1997–2001'), 'hhi'].iloc[0]
    late = main.loc[main['field'].eq(field) & main['period'].eq('2017–2021'), 'hhi'].iloc[0]
    ax.plot([early, late], [i, i], color=COLORS[field], linewidth=3, alpha=0.55)
    ax.scatter(early, i, color='white', edgecolor=COLORS[field], linewidth=2, s=100, zorder=3)
    ax.scatter(late, i, color=COLORS[field], s=90, zorder=3)
    ax.annotate(f'{early:.4f}', (early, i), xytext=(0, 14), textcoords='offset points', ha='center', fontsize=10)
    ax.annotate(f'{late:.4f}', (late, i), xytext=(0, -22), textcoords='offset points', ha='center', fontsize=10)
ax.set_yticks(range(3), [SHORT_NAMES[field] for field in FIELDS])
ax.set_ylim(-0.6, 2.6)
ax.set_xlim(0, max(main['hhi']) * 1.18)
ax.set(title='Concentration of female migration across destinations', xlabel='Destination HHI  (higher values indicate greater concentration)')
ax.grid(axis='x', alpha=0.18)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([0], [0], marker='o', color='none', markeredgecolor='#526171', markerfacecolor='white', label='1997–2001', markersize=8), Line2D([0], [0], marker='o', color='none', markerfacecolor='#526171', label='2017–2021', markersize=8)], frameon=False, loc='upper center', bbox_to_anchor=(0.5, -0.19), ncol=2)
fig.text(0.125, -0.13, 'OpenAlex | Female migration events pooled within each five-year period | All recorded destinations enter HHI.', fontsize=9)
save_figure(fig, '02_openalex_destination_concentration')

fig, axes = plt.subplots(1, 3, figsize=(13.3, 6.0), sharex=True)
main_dest = destinations.loc[destinations['source'].eq('openalex')]
for ax, field in zip(axes, FIELDS):
    late = main_dest.loc[main_dest['field'].eq(field) & main_dest['period'].eq('2017–2021')].head(5)
    early = main_dest.loc[main_dest['field'].eq(field) & main_dest['period'].eq('1997–2001')].set_index('area_to')['share']
    y = np.arange(len(late))
    ax.barh(y - 0.17, 100 * late['area_to'].map(early).fillna(0), height=0.30, color='#CAD1D8', label='1997–2001')
    ax.barh(y + 0.17, 100 * late['share'], height=0.30, color=COLORS[field], label='2017–2021')
    ax.set_yticks(y, late['destination'].replace({'United States': 'USA', 'United Kingdom': 'UK'}))
    ax.invert_yaxis()
    ax.set_title(SHORT_NAMES[field], fontsize=11, pad=14)
    ax.set_xlabel('Share of female migration events (%)')
    ax.grid(axis='x', alpha=0.15)
    ax.set_axisbelow(True)
    for position, value in zip(y, 100 * late['share']):
        ax.text(value + 0.35, position + 0.17, f'{value:.1f}', va='center', fontsize=9)
axes[0].legend(handles=[Line2D([0], [0], color='#CAD1D8', linewidth=7, label='1997–2001'), Line2D([0], [0], color='#526171', linewidth=7, label='2017–2021')], frameon=False, loc='lower right', fontsize=9)
fig.suptitle('Leading destinations across three fields', fontsize=15, y=1.02)
fig.tight_layout(w_pad=2.5)
fig.text(0.02, -0.045, 'OpenAlex | The five leading destinations in 2017–2021 are shown for each field. Denominators include all destinations.', fontsize=9)
save_figure(fig, '03_openalex_destination_shares')

fig, axes = plt.subplots(1, 2, figsize=(12, 5.1), sharey=True)
for ax, source in zip(axes, ['openalex', 'scopus']):
    for field in FIELDS:
        series = annual.loc[annual['source'].eq(source) & annual['field'].eq(field)]
        ax.plot(series['year'], series['outmigration_rate_pct'], color=COLORS[field], label=NAMES[field], linewidth=2)
    ax.set_title('OpenAlex' if source == 'openalex' else 'Scopus')
    ax.set_xlabel('Year')
    ax.set_xlim(START, END)
    ax.set_ylim(bottom=0)
    ax.grid(axis='y', alpha=0.18)
axes[0].set_ylabel('Outmigration events per 100 female researchers')
fig.legend(*axes[0].get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, -0.13), frameon=False, fontsize=10)
fig.suptitle('Comparison across bibliometric databases', fontsize=14)
fig.tight_layout(rect=(0, 0.02, 1, 0.96))
save_figure(fig, '04_database_comparison')

# %%
# Record the agreed scope alongside the completed calculation checks.
summary = {
    'question': 'How do female scholars’ international migration rates and destination patterns differ across academic fields?',
    'primary_source': 'OpenAlex', 'comparison_source': 'Scopus',
    'years': [START, END], 'early_period': [1997, 2001], 'late_period': [2017, 2021],
    'gender_filter': 'f', 'field_filters': FIELDS,
    'population_denominator': 'padded_population_of_researchers',
    'outmigration_numerator': 'number_of_outmigrations',
    'destination_flow': 'n_migrations grouped by area_to',
    'period_rate': '100 * sum(outmigration events) / sum(annual female researcher population)',
    'period_hhi': 'sum((pooled destination events / pooled total events) ** 2)',
    'excluded_years_reason': 'Country population is zero from 2022 onward in the supplied files. Main analyses use a common period through 2021.',
    'checks': 'Country keys, flow keys, nonnegative counts, international flows, yearly coverage, in/out reconciliation, destination shares, and independent period calculations passed.',
}
(CHECKS / 'analysis_scope.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print('Completed RQ2 analysis. Tables, figures and verification records were saved.')
