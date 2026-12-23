# Where the city's data stops

*Last updated December 7, 2026.*

STARCITY uses only data that public agencies already publish. This page lists the places where that data stops: where it is missing, out of date, or published in a form that cannot be mapped. For each one it says what the map does in the meantime and what would fill the gap. Every item is something an agency could fix, and take credit for.

## How to read this

- A gap marked Confirmed is one we hit while building the map or its papers.
- A gap marked To confirm is one we looked for and did not find. The data may exist somewhere we did not look. If you know where, tell us.
- Where the map fills a gap with an estimate, the estimate is labeled as one, with its method.
- Where a gap cannot be filled honestly, the map shows nothing. It does not show placeholders.

## The gaps

| Data | Who holds it | Where it stops | What the map does now | What would fill it | Status |
|---|---|---|---|---|---|
| City Council and County Board votes | City Clerk; County Clerk | Votes are recorded inside PDF minutes, one meeting at a time. There is no table of item, member and vote. | The map shows meeting dates, agendas and planning cases, not how anyone voted. | A table with one row per member per vote, published with each meeting's minutes. | Confirmed |
| Traffic crashes | Lincoln Police Department | Tables for 2024, 2025 and the first half of 2026 are public, with no map coordinates. The 2026 table stops at June 30. Each crash is a line of text such as "S 40 at A". | STARCITY matches the street text to the map's street network and placed 92.9% of 18,273 records. 1,289 could not be placed. | Latitude and longitude on each record, and the 2026 table kept current. | Confirmed |
| Police incident reports | Lincoln Police Department | Published through 2026 with a block address and no coordinates. | Shown as yearly citywide counts and totals by area, never as single reports at an address. | Block-level coordinates published with each record. | Confirmed |
| Fire and ambulance incidents | Lincoln Fire and Rescue | The public tables stop at 2019. | Response times by ZIP code are shown for 2013 to 2019 only, labeled with those years. | The yearly tables for 2020 onward, with response times. | Confirmed |
| Ground elevation and building heights (LIDAR) | USGS 3D Elevation Program (2016); Lancaster County survey (2022) | The newest public survey was flown in 2022. Ground elevation on the map uses it. Building heights still come from the 2016 survey until the 2022 points are processed. | Buildings put up since 2016 keep an estimated height, labeled as an estimate. | Nothing from the city. The 2022 survey is public and is being processed. | Confirmed |
| Creek and lake water quality | Nebraska Department of Water, Energy and Environment | The newest Integrated Report is the 2022 edition, published June 2023. | Each creek card names that report and its date. | The next Integrated Report, and the sample results behind it as data. | Confirmed |
| What each TIF project paid for | City Urban Development Department | The county publishes each project's base and excess value. What the money bought is in separate redevelopment agreements, as PDFs. | The TIF paper totals value and tax and says it cannot show spending. | One table: project, year, amount, purpose. | Confirmed |
| Update dates and licenses on city map layers | City and County GIS | Most layers do not say when they were last updated, and the open data catalog lists no license. | Every figure carries the date STARCITY retrieved it. | A last-updated date and a license statement on every layer. | Confirmed |
| One clear city-limits boundary | City and County GIS | The city limits layer holds 70 shapes all named Lincoln, including the three-mile zoning jurisdiction. | STARCITY picks the corporate limit by area and says so in each paper. | A single labeled corporate-limit layer. | Confirmed |
| Construction year for non-residential buildings | County Assessor | Year built is published for homes. About 51,000 of the 132,822 buildings on the map have no year. | The growing-city view shows those buildings in grey for every year. | Year built for commercial, public and exempt buildings. | Confirmed |
| Taxable value and exemption status by parcel | County Assessor | The parcel layer publishes assessed value and leaves taxable value blank. | The property value paper totals assessed value and compares it with the state's taxable total. | The taxable value and exemption code on each parcel. | Confirmed |
| Residential building permits | City Building and Safety | The open data layer for residential permits did not answer when queried on November 21, 2026. | The map reads this year's permits from a different city layer. | A working, dated permits layer. | Confirmed |
| The city budget and spending as data | City Finance Department | The adopted budget is a long PDF. | The map shows the main pieces of the tax-funded budget, typed in from the city's documents. It cannot show spending by line or vendor. | A table by department, fund and line, and a list of payments to vendors. | To confirm |
| Stormwater complaints and basement flooding reports | City Watershed Management | Not found in the public catalog. | The flood paper relies on federal insurance claims, which exist only where someone held a policy. | Complaint counts by block and year. | To confirm |
| Lead service line inventory | Lincoln Water System | The city publishes a service line map. 2,998 lines are still listed as unknown. | Lead and galvanized lines are on the map, read from the city service line map in November 2026. | The material of the lines still listed as unknown. | Confirmed |
| Drinking water test results by sampling site | Lincoln Water System | Annual summary reports are public. Site-level results as data were not found. | Not on the map. | Results by site and date. | To confirm |
| Street condition ratings | City Transportation and Utilities | Not found in the public catalog. | Not on the map. | The pavement rating for each street segment, with the year rated. | To confirm |
| Rental registrations and housing code cases | City Building and Safety | Not found in the public catalog. | Not on the map. | Counts by block and year, without tenant or owner names. | To confirm |
| Election results by precinct for every election | Lancaster County Election Commissioner | Precinct reports are posted for 2019 and earlier, November 2022, the 2025 city elections and November 2026. For the May 2023 city election and the November 2024 general election the county's pages have totals and turnout only. The office sent both reports, as PDFs, after a records request. | The votes paper uses them, and the map's vote history shows the eight general elections and the 2023 mayor's race. The 2023 and 2024 results are in the project's repository as spreadsheets, checked against the reports' own totals. | The official precinct results report for every election, posted with the canvass, as a spreadsheet as well as a PDF. | Filled here for 2023 and 2024 by request. Not posted by the county as of December 23, 2026. |
| Early votes counted in their home precinct | Lancaster County Election Commissioner | Through 2019 early votes are one citywide line. In 2018 that line was 34,497 of 117,836 ballots. Every precinct report since November 2022 counts them in the voter's precinct. | Precinct tables for 2011 to 2019 show election-day voters only, and say so. Tables from 2022 on count every ballot. | Older reports with early ballots placed in the voter's precinct, if the county still holds them. | Filled from 2022 on. Confirmed for 2011 to 2019. |
| Where campaign mail and advertising was aimed | Nebraska Accountability and Disclosure Commission | Independent expenditure reports give a date, an amount, a candidate, support or oppose, and a short description such as mailing. They do not say which districts, precincts or ZIP codes received it, or how many pieces. | Outside spending is set beside results by candidate. It cannot be set beside results by precinct. | For each mailing or ad buy: the piece count and the districts or ZIP codes targeted, on the same report. | Confirmed |
| Who funds groups that spend on local elections | Nebraska Accountability and Disclosure Commission | Three of the eight groups that spent on Lincoln's 2023 and 2025 city races have no funder list on file. | The money view shows those groups as a black block labeled no funders on file. | Funders above a set amount for any group that spends on a candidate or ballot question, filed before the election. | Confirmed |
| Vehicle impounds under the nuisance vehicle ordinance | Lincoln Police Department | Police have released totals and the share on O Street in news updates. No table of impounds was found. | Not on the map. | One row per impound: date, block and the offense cited. | To confirm |

## When money is spent on a public vote

A campaign for an office or a ballot question asks the public for something. When outside money is spent on that ask, these are the records that would let anyone follow it from the check to the result. Each line is a question a resident could answer in a minute if the record existed.

1. **Who paid.** Funders of every group that spends, filed before the vote. Today three of eight groups in Lincoln's last two city elections list none.
2. **What it bought.** Mail, broadcast, digital or canvassing, in set categories. Today a third of the spending is described only as advertising.
3. **Where it was aimed.** Districts or ZIP codes and piece counts for each mailing or ad buy. Today this is not collected.
4. **What the vote was, precinct by precinct.** The official precinct report for every election, with early votes in their home precinct, as a spreadsheet. Today it is posted for some elections and not others.
5. **Who turned out.** Turnout by precinct, which the county already posts.

With all five, the map could show a dollar leaving a funder, landing as mail in a set of precincts, and the vote in those precincts beside it. With what exists today it can show the first step for five groups, the second in part, and the fourth for some elections. See the [votes paper](votes.html) and the [campaign money paper](campaign.html).

## How to ask for it

- Ask the agency named in the table. Most of these are a records question, not a budget question.
- Bring the specific row. "Publish crash coordinates" is easier to say yes to than "more open data".
- Lincoln's City Council adopted an open data resolution on August 8, 2016, committing the city to publish machine-readable data in a central place. Each row here is a way to meet it.
- If an agency publishes one of these, report it on the project's issues page and the map will use it.

Report a filled gap or a missing row at the project's [issues page](https://github.com/RobotWhiteBread/STARCITY/issues). See also [how the papers are checked](https://starcitylincoln.org/verification.html) and the [process](PROCESS.md) behind the map.
