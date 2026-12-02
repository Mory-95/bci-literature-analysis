# BCI Bibliometric and Knowledge Graph Analysis Dataset

This repository contains the raw Web of Science (WoS) retrieval records, the cleaned and 
term-retrospectively screened dataset, the network/plotting data, the analysis scripts, and the 
figures produced for the manuscript *"Global research landscape and frontier trends of 
brain-computer interface: a bibliometric and knowledge graph analysis (2022–2026)"*.

The dataset is provided to support reproducibility and to allow editors and reviewers to verify 
every statistic reported in the manuscript. Figures 1–6, 8 and 9 in `figures/` are exported at 
620 dpi directly from the submitted manuscript; Fig. 7 is the original CiteSpace export (see 
the note below).

## Directory Structure

| Directory | Contents |
|---|---|
| `wos/data/` | WoS retrieval records (`wos_savedrecs_part1–3.txt`), the cleaned 1015-record dataset (`wos_clean_1015_normalized.txt`), the graph/plotting workbooks (`graph_data_package.xlsx`, `summary_statistics.xlsx`), and VOSviewer thesaurus files (`thesaurus_*.txt`) for keyword, institution and country normalization. |
| `wos/scripts/` | Python scripts used to generate the thematic, burst, network and framework figures. |
| `figures/` | Final figures embedded in the manuscript (PNG, 620 dpi), named after their figure numbers. |

## Dataset Summary

| Item | Value |
|---|---|
| Data source | Web of Science Core Collection |
| Search field | Topic (`TS`) |
| Search query | `"brain-computer interface" OR "brain machine interface" OR BCI` (see note below) |
| Retrieval window | 2022–2026 (search executed October 2026) |
| Records retrieved | 1231 |
| Records excluded | 216 (term-retrospective cleaning, see note below) |
| Records analysed | 1015 |
| Cited-reference instances parsed | 60,231 |

> **Note on the retrieval query.** The bare acronym `BCI` was removed from the final screening 
> criteria because it is ambiguous in the WoS database (it also denotes *body mass index* and 
> *business model innovation*). Inclusion was determined by retrospective inspection of the full 
> topic string; records admitted only through the ambiguous acronym were excluded.

> **Note on the long-window background.** Figure 3 (`fig03_annual_trend.png`) shows a 
> background time series for 2016–2026 that is broader than the 2022–2026 analytical window of 
> the manuscript. The 2022–2026 window is the basis of all bibliometric statistics reported in 
> the text; the earlier years are contextual background only.

## File Descriptions

### `wos/data/`

| File | Description |
|---|---|
| `wos_savedrecs_part1.txt`, `part2.txt`, `part3.txt` | Original WoS plain-text exports (three batches). |
| `wos_clean_1015_normalized.txt` | Cleaned dataset in WoS tagged format; 1015 records after term-retrospective screening, with country and institution names normalized. This is the primary analysis dataset. |
| `graph_data_package.xlsx` | Node tables, edge tables and layout coordinates used to redraw the country, institution, author, keyword and co-citation networks. |
| `summary_statistics.xlsx` | Aggregated counts by year, country, institution, author and keyword used for the tables. |
| `thesaurus_keywords.txt` | VOSviewer thesaurus for keyword normalization (synonym merging). |
| `thesaurus_institutions.txt` | VOSviewer thesaurus for institution-name normalization. |
| `thesaurus_countries.txt` | VOSviewer thesaurus for country/region normalization (e.g. state-level US addresses mapped to `USA`). |

### `wos/scripts/`

| File | Description |
|---|---|
| `plot_keyword_timeline.py` | Keyword time-line / overlap map. |
| `plot_keyword_burst.py` | Kleinberg burst-detection chart. |
| `plot_country_chord.py` | Country collaboration chord diagram. |
| `plot_discipline_distribution.py` | Disciplinary distribution chart. |
| `plot_strategic_diagram.py` | Strategic-coordinate diagram. |
| `plot_journal_bubble.py` | Journal bubble chart. |
| `plot_framework.py` | Analytical framework diagram. |

### `figures/`

| File | Manuscript figure |
|---|---|
| `fig01_evolution_timeline.png` | Fig. 1 — Evolutionary trajectory of BCI research. |
| `fig02_prisma_screening.png` | Fig. 2 — Literature retrieval and term-retrospective cleaning procedure. |
| `fig03_annual_trend.png` | Fig. 3 — Annual and cumulative publication output, 2016–2026. |
| `fig04_country_network.png` | Fig. 4 — Country/region collaboration network. |
| `fig05a_institution_network.png`, `fig05b_author_network.png` | Fig. 5(a)(b) — Institutional and author collaboration networks. |
| `fig06_keyword_cooccurrence.png` | Fig. 6 — Keyword co-occurrence network. |
| `fig07_keyword_timeline.png` | Fig. 7 — Keyword clustering timeline (CiteSpace, 2022–2026). |
| `fig08_keyword_burst.png` | Fig. 8 — Top 25 keywords with the strongest citation bursts. |
| `fig09_cocitation_network.png` | Fig. 9 — Literature co-citation network. |

> **Note on Fig. 7.** The keyword clustering timeline was generated with CiteSpace 6.8.R2 from 
> the 1013 records dated 2022–2026, using g-index selection (k = 20), LLR cluster labels and a 
> one-year slice. The network contains 300 nodes and 1636 links (density 0.0365) with 
> modularity Q = 0.3998 and weighted mean silhouette S = 0.6911. The nine clusters span clinical 
> rehabilitation, motor imagery, fNIRS, learning and MRCP across the window, with network 
> meta-analysis and domain generalization appearing in later years. The file provided here is the 
> original unmodified export; all other figures are 620-dpi exports from the manuscript.

## Reproducibility Notes

1. Start from `wos/data/wos_clean_1015_normalized.txt`; all counts in the manuscript are derived 
   from this file.
2. Country statistics merge Hong Kong, China and Taiwan, China into China; administrative 
   entities (e.g. `Minist Educ`) are excluded from institution counts.
3. Co-citation nodes are disambiguated by the triple *first author + year + journal*; works cited 
   at least 45 times are retained.
4. Citation counts use the WoS Core Collection citation field (`Z9`), not the all-database 
   `TC` field.
5. Year-normalized citations are computed as citations divided by the number of complete years 
   after publication (`2026 - publication year`). The incomplete year 2026 is excluded from 
   trend inference.

## License and Citation

The files are provided for academic peer review and reproducibility of the associated manuscript. 
Please cite the manuscript when reusing the cleaned dataset or the figures.
