# SSYK Translation Utility

<p align="left">
  <img src="logos/lab.svg" alt="AI-Econ Lab logo" width="200" height="">
</p>

```mermaid
flowchart TB
    accTitle: How the DAIOE files are translated and used
    accDescr: The original DAIOE Excel files and the English SSYK titles go into main.py, which matches the codes and replaces the Swedish titles. The translated Parquet files are read by the years and regions explorers. The months explorer uses the dataset of the years explorer.

    original["01_original_data/<br/>DAIOE scores, Swedish titles"]:::data
    titles["02_translation_files/<br/>English SSYK titles"]:::data

    subgraph script["main.py, run by hand"]
        direction LR
        match["match the SSYK codes<br/>at levels 1 to 4"]:::step --> replace["replace the<br/>Swedish titles"]:::step
    end

    translated["03_translated_files/<br/>DAIOE scores, English titles"]:::data
    years["Years explorer"]:::result
    regions["Regions explorer"]:::result
    months["Months explorer"]:::result

    original --> script
    titles --> script
    script --> translated
    translated -->|SSYK 2012| years
    translated -->|SSYK 2012| regions
    years -->|its dataset| months

    classDef data fill:#e4e4e4,stroke:#4e4e4e,color:#1a1a1a
    classDef step fill:#ffffff,stroke:#4e4e4e,color:#1a1a1a
    classDef result fill:#dccfe9,stroke:#6a408d,color:#1a1a1a
    style script fill:none,stroke:#7e7e7e
    linkStyle default stroke:#7e7e7e
```

Gray boxes are data, white boxes are steps, and purple boxes are the apps that use the result: [years](https://github.com/ai-econ-lab/AI_Econ_daioe_years_v2), [regions](https://github.com/ai-econ-lab/AI_Econ_daioe_years_regions) and [months](https://github.com/ai-econ-lab/AI_Econ_daioe_months_v2).

This repository contains the script and lookup files used to translate Swedish
SSYK occupation classification labels in DAIOE data into English.

The utility supports both SSYK 96 and SSYK 2012. It reads the original Excel
workbooks, matches SSYK codes at levels 1-4 against English translation tables,
and writes translated Parquet files.

## Repository Structure

```text
.
├── 01_original_data/
│   ├── daioe_ssyk96.xlsx
│   └── daioe_ssyk2012.xlsx
├── 02_translation_files/
│   ├── ssyk96_en.xlsx
│   └── ssyk2012_en.xlsx
├── 03_translated_files/
│   ├── daioe_ssyk96_translated.parquet
│   └── daioe_ssyk2012_translated.parquet
├── src/daioe_translations/
│   ├── excel.py
│   ├── taxonomy.py
│   ├── lookup.py
│   └── translate.py
├── tests/
├── main.py
├── pyproject.toml
└── uv.lock
```

## Requirements

- Python 3.14 or newer
- [uv](https://docs.astral.sh/uv/) for dependency management

Project dependencies are managed in `pyproject.toml` and `uv.lock`.

## Usage

Install dependencies:

```bash
uv sync
```

Run the translation script:

```bash
uv run python main.py
```

Translated outputs are written to:

- `03_translated_files/daioe_ssyk96_translated.parquet`
- `03_translated_files/daioe_ssyk2012_translated.parquet`

The script also prints match statistics for each SSYK level so unmatched codes
can be checked after running.

Run the tests:

```bash
uv run pytest
```

The tests also check that the original data still produces the exact files in
`03_translated_files/`. If you update the data or the translation tables on
purpose, run `main.py` first to refresh those files.

## Input Files

The script expects the original DAIOE Excel files to be stored in
`01_original_data/`:

- `daioe_ssyk96.xlsx`
- `daioe_ssyk2012.xlsx`

It expects English SSYK translation lookup workbooks in
`02_translation_files/`:

- `ssyk96_en.xlsx`
- `ssyk2012_en.xlsx`

## Translation Behavior

For each taxonomy, the script processes SSYK columns named by taxonomy and
level:

- `ssyk96_1`, `ssyk96_2`, `ssyk96_3`, `ssyk96_4`
- `ssyk2012_1`, `ssyk2012_2`, `ssyk2012_3`, `ssyk2012_4`

Each value is normalized by extracting the leading numeric code, trimming
whitespace, and zero-padding it to the expected level length. When a matching
English title is found, the original cell is replaced with:

```text
{code} {English title}
```

Extra spaces around the English titles are removed. If no matching translation is
found, or its title is blank, the original value is preserved. This keeps
the data complete while still enriching all matched SSYK labels.

## Translation Sources

- SSYK 2012: [Statistics Sweden SSYK documentation](https://www.scb.se/dokumentation/klassifikationer-och-standarder/standard-for-svensk-yrkesklassificering-ssyk/)
- SSYK 96: [Statistics Sweden archive PDF](https://share.scb.se/ov9993/data/publikationer/statistik/_publikationer/ov9999_1998a01_br_x70%C3%B6p9803.pdf)

## Notes

- Existing files in `03_translated_files/` are overwritten when the script is
  run.
- Missing input files are reported in the terminal and skipped.
- Missing scores are stored as null in the Parquet files.
