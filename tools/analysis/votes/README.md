# Votes and the ground they come from: how the numbers are made

Everything in [votes.html](https://starcitylincoln.org/votes.html) that starts from a precinct count is made here. Python 3, nothing to install, except for step 1.

```
python votes.py tables.json        every table in the paper, from the files in data_public/
python build_page.py tables.json   fills votes.html from those tables
```

## What Lincoln leaves blank

[blanks.html](https://starcitylincoln.org/blanks.html) counts the contests voters left blank. It is made from the same files.

```
python blanks.py blanks.json              every table in that paper
python build_blanks_page.py blanks.json   fills blanks.html from those tables
```

For May 2023 and November 2024 a blank is an undervote as the county's report counts it. For 2022, 2025 and 2026 it is ballots cast less counted votes. Every figure was worked out a second time with separate code, starting from the county's reports.

## The files

| File in `data_public/` | What it holds |
|---|---|
| `precinct_results_2023_city_general.csv` | May 2, 2023 Lincoln city general election: every contest, choice and precinct, with the report's own totals |
| `precinct_results_2024_general.csv` | November 5, 2024 general election: every contest, choice and precinct, with the report's own totals |
| `precinct_votes_2012_2026.csv` | One row per precinct: the contests the paper uses, 2012 to 2026, with registered voters and ballots cast from 2022 on |
| `turnout_by_age_2023_2024.csv` | Registered voters and voters in five age groups, added up over 175 Lincoln precincts |
| `city_votes_2011_2019_by_quarter.csv` | Nine older rows, already averaged (see below) |
| `precinct_attributes.csv` | Median home value and year built, homes, registration by party, and residents at the 2020 census |

The 2023 and 2024 reports are not posted on the county's site. The Lancaster County Election Commissioner's office released them on December 23, 2026 after a records request.

## The steps

1. `parse_precinct_report.py` reads the 2023 and 2024 reports, which are PDF tables with the candidates' names turned on their side, into plain rows. It needs `pdfplumber`. It checks every column against the report's own Totals row: 10 tables in 2023 and 85 in 2024, no differences.
2. `read_posted_reports.js` reads the reports the county posts for 2022, 2025 and 2026. It runs in an ordinary web browser, on the county's own page. If the county's site asks you to show you are a person, that is yours to answer; the script does not go around it.
3. `make_public_tables.py` checks those against the county's totals again and writes the tables in `data_public/`.
4. `votes.py` works out the paper's tables.
5. `build_page.py` writes them into the page, with the charts.

## What was checked

- Lancaster County's totals for the top race match the state's certified canvass in 2012, 2014, 2016, 2018, 2020, 2022 and 2024. So do the president, both Senate seats and the House seat in 2024, and ten statewide questions from 2016 to 2024.
- The 2025 and 2026 sums match the county's official final reports.
- The 2022 and 2025 rows were worked out twice, the second time from scratch, and agree to within 0.3 points. Corrections to the paper are listed on the [verification page](https://starcitylincoln.org/verification.html).
- The comparison of the mayor's race with party races, the count of questions that went one way everywhere, and the spring and November ballot counts were worked out again with separate code, the last time starting from the county's own reports, and came out the same.

## What cannot be remade here

Nine rows for 2011 to 2019 were worked out in a web browser from the county's older files, and only the averages were kept. The results in those rows are the official totals. The averages by home value have not been redone.

## Small numbers

Any contest with fewer than 10 ballots in a precinct is left out of the public tables. That drops 24 cells for 2023 and 308 for 2024. North Bluff, which never has more than 24 ballots, is left out of `precinct_votes_2012_2026.csv`.
