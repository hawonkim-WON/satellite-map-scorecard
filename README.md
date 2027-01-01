# Public satellite map scorecard

Public satellite maps, each scored once against government records that were made without satellites.
Thirty-three rows so far: two burned-area rows, one flood row, one land cover row, two tree height rows, one forest loss row, one forest baseline row, two biomass rows, two crop rows, two surface water rows, one elevation row, one wetland row, one forest type row, one tree cover row, one row that repeats the cropland and grassland test with a 100 m map, one buildings row, three rows on the year a forest loss map gives, three rows on what land cover maps say about a clearcut as years pass, one row on subtracting two yearly land cover maps, one row on a yearly land cover series made with one method, three forest age rows, one row on growth, and one row on tall shrubs.

**By kind of claim:** [`CLAIM_CHECK.md`](CLAIM_CHECK.md) regroups the rows by the statement a project makes (forest or not, when it was cut, how old, how much carbon, fire and water, crops and land) and says for each what the tested map could and could not confirm. No new numbers; the verdicts are our judgement.
The scoring rules were fixed and committed before the test data was scored.

This is a research note. It is not a product claim, and the numbers describe these maps in the regions tested only.

## Method

1. Pick a public map and a government record of the same thing (burned area, flooded area, land cover, tree height, logging).
2. Use only records that were not derived from satellite images (GPS-tracked fire perimeters; flood outlines from aerial photos and ground survey; a field survey of land cover; airborne lidar; GPS-surveyed harvest boundaries).
3. Write the scoring code on earlier years ("development years"), then freeze code and settings (file hashes are in `freeze/`).
4. Score the test years once. No pass/fail threshold was set.

In rows 1–3, "captured" means the map marks more than 10% of the recorded area.
This measures whether the map found the event. How much of the area it marked is reported separately.
In row 4, "agrees" means the map's class at the pixel of a surveyed point equals the class recorded in the field, on a common legend of seven classes.

## Scorecard

| Row | Public map | Government record | Test years | Records | Captured / agrees | 95% interval |
|---|---|---|---|---|---|---|
| 1 | MODIS burned area MCD64A1 v061 (500 m), as listed on Planetary Computer | British Columbia fire perimeters, GPS-tracked, 100 ha or more | 2021–2024 | 388 | 219 (56.4%) | 52.6–60.3% |
| 1b | Same map, with three missing months added from the NASA original | same | same | 388 | 257 (66.2%) | 62.1–70.1% |
| 2a | GABAM annual burned area (30 m, Landsat) | same | 2021 | 116 | 94 (81.0%) | 75.0–87.1% |
| 2b | Canada 2023 burned area (30 m, Landsat + Sentinel-2) | same | 2023 | 145 | 98 (67.6%) | 60.7–74.5% |
| 3 | NOAA VIIRS flood map, 5-day composite (375 m) | England Recorded Flood Outlines, non-satellite sources, 100 ha or more | 2019, 2020, 2023, 2024 | 59 | 53 (89.8%) | 80.0–95.0% |
| 6 | Hansen Global Forest Change v1.12 loss year (30 m) – **partial cuts** | Quebec RATF harvest records, GPS-surveyed boundaries, 1 ha or more | 2021-22, 2022-23 | 320 | 224 (70.0%) | 57.6–83.3% |
| 6 ref | same map – clearcuts | same | same | 3,450 | 3,347 (97.0%) | 94.2–98.6% |
| 4a | ESA WorldCover 2021 (10 m) | EU LUCAS 2022 field survey (Copernicus module), random 10,000 plots | 2022 | 9,998 | 6,916 (69.2%) | 68.3–70.1% |
| 4b | Impact Observatory annual land cover 2022 (10 m) | same | 2022 | 9,999 | 5,940 (59.4%) | 58.4–60.4% |

**Row 1 and row 1b.** The frozen result is 56.4%. After scoring, we found that the Planetary Computer catalogue
did not list MCD64A1 for September 2023, July 2024 and November 2024. July is the peak fire month in British Columbia.
Row 1b adds those months from the NASA LP DAAC files and scores again with the same code. It was not pre-registered,
so both numbers are shown. The low figure in row 1 reflects a gap in one distribution copy, not the MODIS product itself.

For reference, on the same 388 fires the Hansen Global Forest Change loss-year map marks 367 (94.6%).
That map shows tree cover loss of any cause, including logging, so it is not a like-for-like burned-area map.

## Row 33: do the maps call tall shrubs trees

Maps: GLAD land cover 2020 (30 m, height carried by its tree classes), Hansen tree cover 2000 (30 m), ESA WorldCover 2021 v200 (10 m, most frequent class of 3 × 3 cells), Meta / WRI canopy height (about 1 m, 95th percentile in a 30 m square).
Record: British Columbia Vegetation Resources Inventory 2025, rank 1 layer (Open Government Licence – British Columbia). People read air photos and give each polygon a cover class: tall shrub (2 m or more), low shrub, or trees.
Kept: photo year 2010–2020, 5 ha or more, first cover at least 80% of the polygon, no harvest or disturbance recorded. 1,000 random 20 km tiles; up to 10 polygons per class and tile; one random point per polygon, 40 m or more inside. 25% of the tiles for development, 75% for the test.
The topic was chosen knowing rows 5 and 28. Rules were written before the development result was seen; after it we added two breakdowns (shrub height up to 4 m, and the separation column), not the headline.

**Headline: of 655 points in tall shrub, GLAD 2020 gives a tree height of 5 m or more at 76.0% (95% interval 70.8–80.7, resampled by tile).** Development: 77.3%.

| Map (what counts as tree) | Tall shrub (655) | Low shrub (827) | Trees of 5 m or more (2,580) | Separation (0.5 = coin) |
|---|---|---|---|---|
| GLAD 2020 height, 5 m or more | 76.0% (70.8–80.7) | 43.1% | 91.3% | 0.58 |
| Hansen tree cover 2000, 30% or more | 81.1% (76.9–85.1) | 43.9% | 93.4% | 0.56 |
| Both of these | 70.0% (64.8–75.1) | 30.3% | 88.1% | 0.59 |
| ESA WorldCover 2021, tree class | 68.1% (62.4–73.4) | 34.7% | 95.7% | 0.64 |
| Meta height, 5 m or more | **34.5%** (29.0–40.1) | 9.3% | 86.1% | **0.76** |

Separation = mean of the share of trees called tree and the share of tall shrub not called tree.

- WorldCover has a shrubland class; it was not given to any of the 655 tall shrub points (68% tree, 30% grassland).
- GLAD and Hansen agree on "tree" at 70% of tall shrub points. They come from the same laboratory and the same satellites: their agreement is not a confirmation.
- **The shrub polygons are not pure.** They may hold some trees, and 500 of the 655 points lie in polygons with a tree cover value. In the 155 without one, GLAD still says tree at 63.2% (Meta 20.7%). With shrub height read as 4 m or less: 70.6% (Meta 26.9%).
- Photo years and map years differ, so some shrub may have grown into trees; for photos from 2015–2020 the GLAD share is 73.5%.
- The error of the photo reading is not measured, and the class of a polygon is applied to one point in it. Shares are not area-weighted. British Columbia only; shrubs elsewhere may behave differently. We did not check whether any map used this inventory in training.

## Row 32: does the change of a biomass map follow growth measured on the ground

Map: ESA CCI Biomass v7.0 (100 m, yearly 2015–2024; the files of rows 8 and 9), read in two years and subtracted.
Record: Quebec permanent sample plots (Placette-échantillon permanente, CC BY 4.0): the same 400 m² circle is measured again about every ten years.
**The record has no biomass. We use the basal area of live trees (DBH over 9 cm, m²/ha), so the row compares direction and rank, not amounts.**
Kept: plots whose last two measurements overlap the map period by 5 years or more (4,360). Ground rate = change of basal area per year between the two measurements. Map rate = (map at min(year 2, 2024) − map at max(year 1, 2015)) / years, in the cell of the plot centre.
Blocks of map sheets were split at random: 975 development plots, 3,385 test plots (35 blocks; 3,381 read in both years). Rules were set before the development result was seen.

**Headline: Spearman rank correlation between ground rate and map rate: 0.18 (95% interval 0.12–0.26).** With the mean of 3 × 3 cells: 0.20. Development: 0.09.

| On the ground | Plots | Ground rate (m²/ha/yr) | Map rate (Mg/ha/yr) | Map says it rose | 3 × 3 cells: rate / rose |
|---|---|---|---|---|---|
| Grew (+0.2 or more) | 1,127 | +0.62 | +2.20 | 70.5% | +2.15 / 79.5% |
| Steady | 1,406 | +0.02 | +2.47 | 69.7% | +2.38 / 79.9% |
| Lost (−0.2 or less) | 848 | −0.93 | −0.36 | 48.1% | −0.08 / 56.1% |
| All | 3,381 | −0.02 | +1.67 | 64.5% | |

- The map does not separate stands that grew from stands that stayed the same: same rate, same share rising.
- The map leans towards "rose" everywhere: the ground average is near zero while the map adds 1.67 Mg/ha a year, and it says "rose" for half of the stands that lost basal area. Of the plots that lost 1 m²/ha a year or more (284), the map falls in 57.8%.
- The difference of the map rate between "grew" and "lost" is 2.56 Mg/ha/yr (1.71–3.54): the losing side is seen a little, as in row 9.
- **The periods differ**: the two ground measurements are mostly 9–17 years apart, the two map years 5–9. We assume the ground change was even over its interval; a harvest or die-off before 2015 enters the ground side only.
- **Units differ** (basal area against biomass). That does not explain why "steady" looks like "grew".
- A 400 m² plot against a 1 ha cell. Managed forest of southern Quebec: almost no newly planted ground, where the result may differ. We did not re-read what the producer recommends for reading change from the yearly maps.

## Row 31: a forest age map against the year of recorded fires

The same map and tiles as rows 29 and 30, against the British Columbia historical fire perimeters (the record of row 1): fire year 1990–2022, 50 ha or more, without the circles drawn around a point (`Buffered_Point`); 1,887 fires. Blocks of 1° were split at random: 422 development fires, 1,465 test fires (104 blocks). Inside each perimeter 30 random points; the map age of a point is the age of its cell.
A point matches when map age + fire year is 2024 or 2025 (the rule of row 29). Headline: the share of matching points, averaged over fires. Rules were set before the development result was seen.

**These numbers are not an error rate of the map.** A fire perimeter is the outer outline of a fire: it contains unburned islands, lightly burned stands where the trees survived, and land that is not forest. At such points "39 or more" or "no age" is the right answer. The province's burn severity record is not openly licensed, so we could not separate them.

| Fire year | Fires | **Age matches the fire** | 95% interval | Sum 2023–2026 | Map age 39 or more | Dated before the fire | After | No age | Development |
|---|---|---|---|---|---|---|---|---|---|
| **All** | 1,465 | **19.8%** | 18.2–21.6 | 27.0% | 14.7% | 17.1% | 3.0% | 38.2% | 20.8% |
| 2018–2022 | 427 | 36.0% | 32.7–39.4 | 46.5% | 15.5% | 9.3% | 3.9% | 24.9% | 38.4% |
| 2010–2017 | 385 | 14.8% | 13.0–17.0 | 21.8% | 13.5% | 16.7% | 3.8% | 44.2% | 14.5% |
| 2000–2009 | 449 | 13.7% | 11.9–15.8 | 19.2% | 10.8% | 19.0% | 2.2% | 48.8% | 10.5% |
| 1990–1999 | 204 | 8.7% | 7.4–10.5 | 13.5% | 23.7% | 29.6% | 1.8% | 31.4% | 11.9% |

| Group | Fires | Matches | 39 or more | No age |
|---|---|---|---|---|
| Perimeters of 2022 | 69 | 53.9% | 21.8% | 18.7% |
| Perimeters of 2021 | 124 | 49.1% | 14.9% | 17.0% |
| Perimeters of 2018 | 203 | 23.9% | 13.9% | 28.4% |
| Source `OZIX` | 347 | 12.8% | 13.6% | 46.2% |
| Source `LANDSAT5` (outline drawn from satellite images) | 228 | 14.2% | 7.3% | 53.7% |
| 50–200 ha | 601 | 15.2% | 16.5% | 43.3% |
| 200–1,000 ha | 455 | 20.5% | 14.3% | 37.6% |
| 1,000 ha and more | 409 | 25.9% | 12.5% | 31.4% |

- Inside clearcut outlines the same rule gave 57% (row 29). Even for the fires of 2021 and 2022 it is about half here.
- The most frequent answer is "no age" (38%): 7 to 24 years after a fire, 44–49% of the points are not forest in the map.
- **Some outlines were drawn from satellite images** (source `LANDSAT5`, 228 fires): the fire year is independent of satellites, the outline is not. That group does no better than the others.
- Places that burned twice, or were cut after the fire, were not separated. Every fire has the same weight; weighting by area would give other numbers.

## Row 30: a forest age map against tree ages measured on the ground

The other side of row 29: the same map (same tiles) at places without a clearcut record.
Record: the ground plots of row 28 (British Columbia Forest Inventory Ground Plots – Public Access), **age of the leading species**. Kept: age present, position taken with a GPS unit, last measured 2015–2024 (1,172 sites). Age in 2024 = recorded age + (2024 − year of the last measurement). Same 0.5° blocks and seed as row 28: 283 development plots, 889 test plots (159 blocks).
Map age of a plot = the most frequent age among the cells with an age in a 3 × 3 window (about 90 m). The map's series starts in 1985, so a stand that stood before then should have the map's top ages.
**Headline: among plots 45 years or older on the ground, the share the map gives 39 years or more.** The thresholds and the window were set before the development result was seen.

| Age on the ground in 2024 | Plots (blocks) | **Map age 39 or more** | 95% interval | Map says younger | No age | Centre cell only | Development |
|---|---|---|---|---|---|---|---|
| **45 years or more, all** | 841 (156) | **79.3%** | 73.9–84.3 | 17.8% | 2.9% | 76.1% | 77.0% |
| 45–80 | 220 | 75.5% | 66.4–83.4 | 22.7% | 1.8% | 70.0% | 78.7% |
| 80–120 | 372 | 80.9% | 75.1–86.1 | 15.9% | 3.2% | 79.6% | 73.0% |
| 120–200 | 227 | 81.1% | 71.8–88.5 | 15.9% | 3.1% | 77.5% | 80.2% |
| 200 and more | 22 | 72.7% | 50.0–91.7 | 22.7% | 4.5% | 63.6% | 83.3% |

- The 150 plots the map calls younger have a median map age of 17 years. For 21 of them the map's change falls after the last measurement (the stand may really have been cut or burned since); counting all 21 for the map leaves 15.3%.
- **"Younger" is not always the map's error.** Trees can be old while the stand had a partial cut, insects or a light fire, which a Landsat series sees as a change. Tree age at a plot and years since the last disturbance are different things. Used for carbon, the age map would give such stands the uptake of a young forest.
- **We did not read how "age of the leading species" is measured.** The threshold of 45 years leaves 6 years of margin to 1985.
- Reading "39 or more" as "forest since before 1985" comes from the development result of row 29, not from the map's description.
- Plots under 45 years on the ground (48): the map says 39 or more for 18.8%; within 5 years of the ground age for 43.8%. Too few to score the young ages.
- The plots are mostly permanent sample plots, not an even sample of the forest. Many were read with height maps in row 28.

## Row 29: a forest age map against the recorded year of clearcuts

Map: The Global 30m Forest Age Map (Natural vs. Planted Forest), 1985–2024 (Zenodo record 17636330, CC BY 4.0), made from change points in Landsat time series. Values 1–40 years; cells without a forest age are empty. Natural-forest and planted-forest tiles are separate files; a cell takes the natural value if present, else the planted one.
Record: the clearcut openings of row 26 (British Columbia RESULTS, cut 2002–2022; 840 development and 6,300 test outlines, 300 per year, 16 districts).
Map age of an outline = the most frequent age among its cells that have an age. **Headline: share of outlines where map age + year of the cut is 2024 or 2025.**
**The sums 2024 and 2025 were chosen from the development result** (the description of the map does not state the reference year of the age).

| Year of the cut | Outlines | **Age matches the cut** | 95% interval | Sum 2023–2026 | Map age 39 or more | Dated before the cut | After | No age | Development |
|---|---|---|---|---|---|---|---|---|---|
| **All** | 6,300 | **56.8%** | 52.5–60.8 | 61.2% | 19.2% | 14.0% | 3.2% | 2.4% | 63.1% |
| 2021–2022 | 600 | 91.5% | 87.1–95.1 | 94.7% | 3.8% | 0.3% | 0.7% | 0.5% | 90.0% |
| 2017–2020 | 1,200 | 56.0% | 50.8–61.6 | 61.6% | 25.4% | 7.6% | 3.3% | 2.1% | 56.9% |
| 2012–2016 | 1,500 | 47.5% | 38.8–54.8 | 50.6% | 30.7% | 9.7% | 6.8% | 2.3% | 61.0% |
| 2007–2011 | 1,500 | 50.7% | 46.2–54.7 | 56.5% | 21.1% | 15.7% | 3.5% | 3.3% | 55.5% |
| 2002–2006 | 1,500 | 58.9% | 55.3–62.6 | 62.9% | 6.9% | 27.3% | 0.3% | 2.6% | 67.0% |

| Year of the cut | Mean share of cells with an age | Outlines with an age in under half of their cells | Planted-forest file among cells with an age |
|---|---|---|---|
| 2021–2022 | 91% | 7.7% | 27% |
| 2017–2020 | 42% | 64.4% | 40% |
| 2012–2016 | 35% | 73.5% | 45% |
| 2007–2011 | 45% | 59.9% | 54% |
| 2002–2006 | 69% | 29.3% | 70% |

- Cuts of the last two or three years are dated right; older cuts about half of the time. One outline in five is given an age of 39 years or more (no change seen since the start of the series); most other misses start the age before the recorded cut.
- In outlines cut 4 to 17 years before, more than half of the cells have no age: the map does not count them as forest. This is the same period in which land cover maps called such ground grassland (rows 22 and 26).
- Where the map saw the cut (age under 39; 4,941 outlines) the error of the age is 1 year at the median and 2.3 years on average.
- **A fix after the freeze:** the first test run stopped at the edge of a map tile before any result was written. One guard was added to the reader (`ae07776`) and the run repeated; the development table is byte-identical before and after.
- The most frequent age can come from a few old-forest cells left at the edge of an outline; we did not separate those cases. The meaning of the value 40 (40 years or more?) was not confirmed and the paper was not read.
- Only places with a recorded clearcut are scored: this row says nothing about the age of forest that was not cut, or of forest after fire. Recorded dates can themselves be late (row 25).
- The outlines are those of row 26 (`freeze/row26_test_sample.csv`); they were scored with other maps in rows 26 and 27. The map tiles were taken out of the two North America archives with `code/forest_age/tools/` (range requests; needs `py7zr`).

## Row 28: tree height maps against heights measured on the ground

The two maps of row 5, in another region and against another kind of record: heights measured by field crews, not airborne lidar.
Maps: the Meta / WRI global canopy height map (about 1 m; 95th percentile in a 30 m square, image year within 2 years of the measurement) and the class height of the University of Maryland GLAD 2020 land cover (30 m; plots measured 2018–2022).
Record: British Columbia Forest Inventory Ground Plots – Public Access (Open Government Licence – British Columbia): for each site the year of the last measurement and the **height of the leading species**.
Kept: height present, position taken with a GPS unit, last measured 2007–2022 (1,222 of 12,238 sites). Blocks of 0.5° were split at random: 279 development plots, 943 test plots (146 blocks; both maps read at all 943).

| Map | Plots scored (blocks) | **Mean absolute error** | 95% interval | Bias (map − ground) | Within 5 m | Correlation | Development | Writing the mean everywhere* |
|---|---|---|---|---|---|---|---|---|
| Meta, 95th percentile of the square | 312 (77) | **6.03 m** | 5.38–6.71 | −2.34 m | 51.6% | 0.40 | 6.55 m | 5.62 m |
| GLAD 2020 class height | 531 (117) | **6.94 m** | 6.37–7.49 | +2.52 m | 43.5% | 0.31 | 6.08 m | 5.94 m |

\* Computed after the freeze, not a registered rule: the error of writing the mean ground height of the scored plots (16–17 m) at every plot.

| Height measured on the ground | Meta plots | Meta error / bias | GLAD plots | GLAD error / bias |
|---|---|---|---|---|
| Under 10 m | 54 | 5.2 / +4.0 m | 89 | 9.8 / +9.0 m |
| 10–20 m | 174 | 5.1 / −1.7 m | 288 | 6.4 / +4.5 m |
| 20–30 m | 70 | 7.5 / −6.6 m | 119 | 5.2 / −3.4 m |
| 30 m and more | 14 | 13.9 / −13.7 m | 35 | 9.7 / −9.7 m |

- At these plots neither map does better than writing the same height everywhere; both pull towards the middle (low stands too high, tall stands too low).
- **We did not read how "height of the leading species" is measured** (which trees, how averaged), nor the size and shape of the plots; the 30 m square is the one of row 5. A difference of definition goes into the bias; it does not easily explain the low correlation.
- **The plots span a narrow range of heights** (mostly mature stands of 10–25 m, standard deviation 7 m), which lowers any correlation, and they come from several programmes, not from an even sample of the forest.
- Row 5 (Quebec, lidar) gave 5.65 m for the Meta map. Region and kind of record differ together, so the two rows cannot say which one matters.
- GPS positions under canopy are off by metres; the 304 plots with differential GPS alone give 5.89 m. Meta mean of the square instead of the 95th percentile: 7.53 m, bias −5.76 m. Plots with an image more than 2 years from the measurement (631): 6.75 m.
- The maps are read with `code/height/sample_height.py` (maps mode).

## Row 27: a yearly land cover series made with one method

Chosen after rows 21 to 26 were known. Row 24 subtracted two map versions made with different algorithms; this row follows the same places through a yearly series made with one method, with dated records.
Impact Observatory / Esri 10 m annual land use land cover, 2017–2023, class "trees", read in every year inside the British Columbia openings of the row 26 sample whose year of cutting is 2018–2022 (1,500 test openings, 300 per year, 16 districts; all read in all seven years).
**Drop**: the share of tree cells inside the outline is 0.25 or more below the year before (the threshold of row 24). **First drop**: the first drop from the year before the cut onwards.

| | Openings | **First drop in the year of the cut** | 95% interval | Year after | Later | Never | Year before | Development (year of the cut) |
|---|---|---|---|---|---|---|---|---|
| All | 1,500 | **51.5%** | 46.1–57.2 | 36.1% | 0.5% | 9.1% | 2.9% | 59.5% |
| Cut January–June | 776 | **80.4%** | 73.3–87.6 | 3.0% | | 11.9% | | 84.4% |
| Cut July–December | 724 | **20.4%** | 16.0–25.5 | 71.7% | | 6.1% | | 20.5% |

- Year of the cut or the year after: 87.6% (82.1–92.1). By year of cutting: 93%, 82%, 82%, 89%, 91% (2018–2022).
- False alarms: 2.3% of openings (0.9–4.3; 900 openings with earlier years) show a drop more than a year before the cut; 1.2% per opening and year.

The same places through time (year of the cut = 0):

| Years from the cut | −4 | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|---|---|---|---|
| Openings | 600 | 900 | 1,200 | 1,500 | 1,500 | 1,500 | 1,200 | 900 | 600 | 300 |
| Mean share of tree cells | 98% | 98% | 97% | 95% | 59% | 30% | 32% | 32% | 32% | 28% |
| Openings more than half trees | 99% | 98% | 98% | 96% | 55% | 17% | 19% | 21% | 21% | 15% |

- The series takes a clearcut out of the tree class in the year of the cut or the next one; cuts of the first half-year show in their year, cuts of the second half-year the year after: the same seasonal rule as the loss map (rows 21, 25).
- Compared after the freeze, not a registered rule: on the same test openings cut in 2020, ESA WorldCover 2021 calls 62.7% tree cover (row 26) and this series' 2021 map has 16.3% more than half trees (cut in 2019: 64.3% and 23.3%; cut in 2018: 44.0% and 17.0%). Calling fresh clearcuts tree cover belongs to that map, not to land cover maps in general.
- **We did not check the version history of the series.** If the producer remade several years together and used later years to correct earlier ones, the files measured here look better than what could be known in each year.
- A clearcut is the easiest change to see; nothing here carries to thinning or small cuts (row 6). The 9.1% never shown were not examined (missed, a slow decline under the threshold, or errors in the record).
- British Columbia only; row 24 used another region and record, so the two rows are not directly comparable. Reported dates not checked against felling dates; capture method of the outlines unknown. The 0.25 threshold is ours.
- `sample_series.py` reads the outlines written by `code/regrowth_bc/frame_bc_years.py`.

## Row 26: years after a clearcut until the map says tree cover again, second region

Row 22 repeated with dated records, after rows 22 to 25 were known. Row 22 could not tell whether a fiscal-year label explained why fresh clearcuts were still called tree cover; the British Columbia record carries dates.
ESA WorldCover 2021 v200 (10 m) inside British Columbia RESULTS openings chosen as in row 25 (one disturbance, logging, clearcut or clearcut with reserves, work inside one calendar year and no more than 62 days long, 1 ha or more), years 2002–2022 (48,127 openings).
Districts: the 6 development and 16 test districts of row 25. Sample: 300 test openings per year of cutting (6,300; all read). Rules and code of row 22, plus a table by half-year for recent cuts. **No right or wrong in this row.**

| Years since the cut (2021 minus the year) | Openings | **Called tree cover** | 95% interval | Development | Quebec (row 22) |
|---|---|---|---|---|---|
| Cut after the map (2022) | 300 | 99.7% | 99.2–100 | 100% | 99.3% |
| 0 (2021) | 300 | 91.7% | 84.9–96.9 | 85.0% | 100% |
| 1–3 | 900 | **57.0%** | 48.0–63.7 | 30.0% | 80.7% |
| 4–6 | 900 | **31.3%** | 26.2–38.8 | 21.7% | 52.2% |
| 7–9 | 900 | **35.7%** | 28.7–47.3 | 23.3% | 43.1% |
| 10–12 | 900 | **39.9%** | 28.7–51.8 | 51.7% | 69.3% |
| 13–15 | 900 | **54.6%** | 47.4–65.3 | 65.8% | 78.4% |
| 16–19 | 1,200 | **78.7%** | 71.2–85.9 | 80.6% | 83.8% |

| Years | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Tree cover (%) | 63 | 64 | 44 | 34 | 36 | 24 | 32 | 37 | 37 | 41 | 36 | 42 | 50 | 55 | 59 | 70 | 79 | 82 | 84 |

| Time of the cut | Openings | Called tree cover in the 2021 map | 95% interval |
|---|---|---|---|
| July–December 2021 (mostly after the summer images) | 153 | 99.3% | 97.6–100 |
| January–June 2021 | 147 | **83.7%** | 73.1–93.1 |
| July–December 2020 | 155 | **62.6%** | 46.0–79.3 |
| January–June 2020 | 145 | **62.8%** | 51.5–73.3 |
| July–December 2019 | 102 | 60.8% | 48.9–72.6 |
| January–June 2019 | 198 | 66.2% | 55.9–74.2 |

- The shape of row 22 appears in a second region, to a lesser degree: 63–64% of clearcuts one to two years old are still tree cover, the lowest point is six years after the cut (24%), and it takes more than 16 years to get near 80%.
- **A fiscal-year label is not the reason.** Cuts dated to the first half of 2020, more than a year before the 2021 map, are still tree cover 63% of the time. Cuts of the first half of 2021 are tree cover in the 2021 map 84% of the time.
- Return to tree cover takes longer here than in Quebec (40% at 10–12 years against 69%).
- When not tree cover the map says grassland (2,670 of 6,300) or moss and lichen (146, mostly in the first nine years). Shrubland was never the most frequent class.
- **Development and test differ widely** (30.0% and 57.0% at 1–3 years; 120 development openings in 6 districts): the result varies by district and the test intervals are 15 to 25 points wide.
- **We cannot say where the difference between the two regions comes from** (harvest method, forest type, slash treatment, the records). Why the map drops late is still open: older imagery in the map, or remaining trees and slash read as trees; not tested.
- One map year laid on cuts of many years. Reported dates not checked against felling dates; capture method of the outlines unknown. Some test openings were read with another map in row 25.
- `frame_bc_years.py` writes the sample from the attribute pages of `code/loss_month_bc/fetch_openings.py` (years 2002–2023); it is read with `code/regrowth/sample_cuts_wc.py` and summarised with `code/regrowth/summarise_regrowth.py` and `summarise_halfyear.py`.

## Row 25: the season of a clearcut and the year on the map, second region

Row 21 repeated in another province with the same rules, after its result was known.
Hansen Global Forest Change v1.12, loss year, against the openings of the British Columbia RESULTS layer (reported by licensees to the ministry; Open Government Licence – British Columbia).
Kept: one disturbance only, logging, clearcut or clearcut with reserves, 1 ha or more, disturbance start and end **inside one calendar year and no more than 62 days apart** (20,217 openings, 2014–2023).
Forest districts were split at random, 6 for development and 16 for test. Sample: 250 test openings for each month of the middle day of the work (3,000; all read; loss found in 2,982).
Unlike row 21 the months are equally filled, so the overall share is not a real-world proportion and is not given as a headline.

| Season of the cut | Openings | **Map year equals calendar year of the cut** | 95% interval | Dated the year after | Development | Quebec (row 21) |
|---|---|---|---|---|---|---|
| January–March | 745 | **89.1%** | 82.4–93.9 | 1.2% | 93.3% | 95.9% |
| April–June | 744 | **92.6%** | 86.0–97.4 | 0.4% | 96.7% | 86.1% |
| July–September | 748 | **72.2%** | 67.7–76.2 | 19.9% | 73.5% | 74.7% |
| October–December | 745 | **4.3%** | 2.3–6.6 | 89.9% | 11.8% | 7.8% |

| Month | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Openings | 248 | 248 | 249 | 250 | 246 | 248 | 250 | 249 | 249 | 245 | 250 | 250 |
| Same year | 90% | 90% | 88% | 96% | 89% | 93% | 88% | 79% | 49% | 8% | 4% | 2% |
| Year after | 1% | 1% | 2% | 0% | 0% | 1% | 4% | 12% | 44% | 86% | 91% | 93% |

- The pattern of row 21 repeats: cuts up to August are dated in their own year, cuts from October to December the year after, September is the turning point. Same year or the next: 92.4% (88.7–95.7).
- Different from Quebec: the map year is earlier than the record in 7.5% of openings (224; 125 of them by three years or more) against 2% in Quebec. We did not find out why; earlier loss on the same ground (fire, insects) or errors in the record are candidates.
- **How the outlines were captured is unknown**: the field for the capture method is empty for every opening. Row 21 used GPS boundaries only.
- **The reported dates were not checked against felling dates.** They cluster on the 1st, the 15th and the last day of the month, so some are approximate.
- Only openings with short dated work are used (about half of the clearcut openings). Two snowy regions; not to be carried to tropical wet and dry seasons.
- The record is a live layer, downloaded on 2026-12-29. `fetch_openings.py` and `frame_bc.py` write the sample; it is read with `code/loss_year/score_year.py` and summarised with `code/loss_month/summarise_month.py`.

## Row 24: subtracting two yearly land cover maps

Chosen after rows 22 and 23 were known. Rows 22 and 23 looked at one map of one year; this row looks at the same places in two map years.
ESA WorldCover 2020 (v100) minus ESA WorldCover 2021 (v200), inside the same Quebec clearcut outlines (3,150 test outlines, 150 per recorded year 2002–2022; all read). The 2021 values are the table of row 22; only the 2020 map was read anew.
Per outline: share of tree cells in each map. **Shown as a cut**: the share falls by 0.25 or more from 2020 to 2021 (threshold written before the development table was made). Shown as regrowth: it rises by 0.25 or more.
**The two versions were made with different algorithms.** We understand the producer advises against reading their difference as change, but did not check that wording at the source. This row measures what happens if one subtracts them anyway.

| Recorded year of the cut | Outlines | **Shown as a cut** | 95% interval | Shown as regrowth | Tree share 2020 → 2021 | Development |
|---|---|---|---|---|---|---|
| 2022 (cut after both maps) | 150 | 2.0% | 0–4.1 | 0% | 99 → 99% | 0% |
| 2021 | 150 | 1.3% | 0–3.0 | 0% | 99 → 98% | 5.0% |
| **2020 (closest to "between the maps")** | 150 | **24.0%** | 14.4–35.1 | 1.3% | 97 → 81% | 25.0% |
| 2019 | 150 | 19.3% | 10.4–27.3 | 12.0% | 72 → 67% | 27.5% |
| 2016–2018 | 450 | **30.2%** | 23.9–36.1 | 6.0% | 72 → 59% | 20.8% |
| 2011–2015 | 750 | **22.7%** | 16.9–30.4 | 4.5% | 60 → 49% | 8.5% |
| 2002–2010 | 1,350 | 3.6% | 2.4–5.5 | 7.9% | 73 → 76% | 3.6% |

| Recorded year | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Shown as a cut (%) | 12 | 7 | 13 | 27 | 34 | 32 | 31 | 37 | 22 | 19 | 24 | 1 | 2 |
| Tree share 2020 (%) | 63 | 65 | 58 | 60 | 60 | 60 | 67 | 74 | 75 | 72 | 97 | 99 | 99 |
| Tree share 2021 (%) | 63 | 64 | 54 | 45 | 41 | 42 | 52 | 59 | 67 | 67 | 81 | 98 | 99 |

- A quarter of the cuts recorded for 2020 show up; the rest are still tree cover in the 2021 map (the late drop of row 22).
- Places cut 3 to 8 years earlier (2013–2017) show up as a new cut more often (27–37%) than the cuts of 2020, although the record has no cut there between the maps. The 2020 version calls 60–74% of those places tree cover; the 2021 version 41–59%. We cannot tell whether that comes from the algorithm or from the images used.
- False alarms on forest not yet cut are low (1–2%). The errors sit on regrowing ground, not on standing forest.
- In this sample 425 outlines are shown as a cut and 36 of them are recorded for 2020; the sample takes the same number per year, so this is not a real-world proportion.
- "Recorded 2020 = between the maps" is approximate: the recorded year may be a fiscal year and autumn cuts appear late in images (rows 20, 21).
- 150 outlines per year, intervals 10 to 20 points wide; development and test differ for 2011–2015 (8.5% and 22.7%). Quebec boreal clearcuts only. The 2021 values were known when this row was designed.

## Row 23: tree cover fraction after a clearcut

Chosen after the result of row 22 was known, to see whether that pattern belongs to one map only.
Copernicus Global Land Cover (CGLS-LC100) v3.0.1, 2019, tree cover fraction (100 m; the file of row 17, clipped again with wider bounds), read inside the same Quebec clearcut outlines as rows 20 and 22 (3,150 test outlines, 188 management territories; all read).
Per outline: the mean fraction of the cells whose centre is inside; 220 small outlines hold no cell centre and were read as the one cell under a point inside.
Years since the cut: 2019 minus the recorded year. Cuts recorded 2020–2022 were made after the map and stand for the forest before cutting. **No right or wrong in this row.**

| Years since the cut | Outlines | **Mean tree cover** | 95% interval | Outlines at 30% or more | Development (mean) |
|---|---|---|---|---|---|
| Before the cut (recorded 2020–22) | 450 | 86.9% | 84.2–90.5 | 100% | 87.8% |
| 0 (2019) | 150 | 75.6% | 74.1–77.2 | 100% | 78.7% |
| 1–3 | 450 | **70.2%** | 68.3–72.1 | 97.8% | 68.9% |
| 4–6 | 450 | **44.8%** | 41.8–47.6 | 83.1% | 37.4% |
| 7–9 | 450 | **50.9%** | 44.7–57.8 | 87.1% | 43.1% |
| 10–12 | 450 | **57.2%** | 49.0–65.0 | 91.8% | 50.1% |
| 13–17 | 750 | **60.8%** | 52.7–68.3 | 94.8% | 56.4% |

| Years | −3 | −2 | −1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mean cover (%) | 89 | 87 | 85 | 76 | 75 | 73 | 63 | 49 | 42 | 44 | 48 | 54 | 51 | 57 | 57 | 58 | 61 | 57 | 60 | 65 | 63 |

- The shape of row 22 appears again with another map and another year: little drop in the first two years, lowest at 5 to 6 years, slow return.
- Even at the lowest point the map gives 42–44%; 82% of clearcuts five years old are at 30% or more. On this map "tree cover of 30% or more" does not mean "not cut".
- After 17 years the fraction has not returned to the level before cutting (63% against 87%).
- Looked at after the freeze, not a registered rule: outlines over 30 ha also read 74% at 1–3 years (30 outlines), so neighbouring forest inside the 100 m cells is not the whole reason.
- **We do not know why the drop is late and small.** Candidates: the map uses images of several years (the 2015–2019 series is produced as one stream; we did not check how much earlier imagery enters the 2019 value); the harvest method leaves regeneration; slash or young shrubs read as trees. None tested.
- **The true tree cover on the clearcuts was not measured**, so a high map value and real remaining trees cannot be told apart. One map year is laid on cuts of many years; no place was followed through time.
- The recorded year may be a fiscal year (rows 20, 21). Quebec boreal clearcuts only; planted and naturally regrown cuts are not separated. The test outlines had been read with other maps in rows 20 and 22.
- The clip is written with `code/tree_cover/clip_map.py` (bounds −80, 44.5, −62.5, 52).

## Row 22: years after a clearcut until the map says tree cover again

ESA WorldCover 2021 v200 (10 m), read inside the same Quebec clearcut outlines as row 20 (government records of stand-replacing harvest, recorded year 2002–2022, GPS boundary, 1 ha or more; 3,150 test outlines, 150 per year, 188 management territories; all read).
What the map calls the place: the most frequent class inside the outline. Years since the cut: 2021 minus the recorded year.
**This row has no right or wrong**: when a regrowing clearcut should count as tree cover depends on a definition. The row measures what the map does.

| Years since the cut | Outlines | **Called tree cover** | 95% interval | Mean share of tree cells | Development |
|---|---|---|---|---|---|
| Cut after the map (2022) | 150 | 99.3% | 98.6–100 | 99% | 100% |
| 0 (2021) | 150 | 100% | | 98% | 100% |
| 1–3 | 450 | **80.7%** | 70.6–88.8 | 72% | 80.0% |
| 4–6 | 450 | **52.2%** | 44.6–58.6 | 51% | 39.2% |
| 7–9 | 450 | **43.1%** | 32.0–54.7 | 47% | 36.7% |
| 10–12 | 450 | **69.3%** | 52.5–83.0 | 66% | 61.7% |
| 13–15 | 450 | **78.4%** | 66.1–87.8 | 77% | 56.7% |
| 16–19 | 600 | **83.8%** | 74.2–91.5 | 81% | 91.9% |

| Years | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Tree cover (%) | 92 | 73 | 77 | 61 | 53 | 42 | 36 | 39 | 55 | 67 | 65 | 77 | 73 | 74 | 88 | 77 | 83 | 88 | 87 |

- When not tree cover, the map says grassland (888 of 3,150; moss 2, bare 1). Shrubland was never the most frequent class.
- The lowest point is 6 to 8 years after the cut, not right after it.
- **We do not know why clearcuts 1 to 3 years old are still called tree cover.** The 30 m loss map found loss in 96% of the same outlines (row 20), so outlines and years are not off. A fiscal-year label could explain part of years 0 and 1 (row 21) but not years 2 and 3. Regeneration left standing by this harvest method, or older imagery in the map, are candidates we did not test.
- **One map of one year is laid on cuts of many years**; no place was followed through time. Harvest methods and regions that changed over the years are mixed in.
- Intervals are 20 to 30 points wide; development and test differ at 13–15 years (56.7% and 78.4%).
- Quebec boreal forest; growth rates differ elsewhere. Planted and naturally regrown cuts are not separated. Tree height and cover on the ground were not measured.
- The test outlines had been read with another map in row 20; their receipt is `freeze/row20_freeze_receipt.json`, and `freeze/row22_freeze_receipt.json` carries the same outline hash.

## Row 21: the season of a clearcut and the year on the map

Row 20 left one question open: is the map late, or is the record's year a fiscal year? This row uses records with dates.
Hansen Global Forest Change v1.12, loss year, against clearcut sectors of the Quebec yearly reports of work on public forest (RATF, ten yearly files from 2014-15 to 2024-25).
Kept: clearcut family, every polygon surveyed by GPS, 1 ha or more, start and end dates **inside one calendar year and no more than 62 days apart** (1,230 sectors, 2014–2023).
Management units were split at random, 13 for development and 39 for test; all 1,041 test sectors were read and loss was found in 1,037.
Map year: the loss year carried by most loss cells (the code of row 20, unchanged). Season: the quarter of the middle day of the work.

| Season of the cut | Sectors | **Map year equals calendar year of the cut** | 95% interval | Dated the year after | Development |
|---|---|---|---|---|---|
| January–March | 459 | **95.9%** | 93.2–99.4 | 0.4% | 90.6% |
| April–June | 101 | **86.1%** | 71.9–97.3 | 13.9% | 96.3% |
| July–September | 285 | **74.7%** | 65.0–83.1 | 22.5% | 81.8% |
| October–December | 192 | **7.8%** | 1.6–14.2 | 91.7% | 23.8% |
| All | 1,037 | 72.8% | 66.4–80.0 | | 81.4% |

| Month | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sectors | 67 | 334 | 58 | 22 | 28 | 51 | 85 | 77 | 123 | 49 | 72 | 71 |
| Same year | 97% | 95% | 98% | 73% | 82% | 94% | 93% | 81% | 59% | 10% | 0% | 14% |
| Year after | 0% | 1% | 0% | 27% | 18% | 6% | 6% | 14% | 39% | 88% | 100% | 86% |

- Cuts up to August are dated in their own year; cuts from October to December are dated the year after; September is the turning point. The map year behaves like "the year the cut was first seen in summer images".
- For a 31 December cut-off: loss the map dates to the following year includes cuts made in the autumn before the cut-off. The map is earlier than the true year in 2% of sectors.
- Read with row 20: its "+1 year" is consistent with a fiscal-year label (January–March cuts) plus late dating of autumn cuts. We still have not confirmed that the row 20 record uses fiscal years.
- **Only sectors with short dated work are used.** Most dated sectors give the whole fiscal year as their span and were left out; the 1,230 kept may lean towards operators who record dates carefully. February holds a third of the test sectors. We did not check that the reported dates are the felling dates.
- Quebec public forest, snowy boreal conditions; not to be carried to tropical wet and dry seasons. Development and test differ for the autumn quarter (23.8% and 7.8%; 21 development sectors).
- Two yearly files (2013-14, 2020-21) have other fields and were left out; the 2017-18 file has no dates. Rows 6 and 9 read maps on some of these sectors for other questions.
- `frame_month.py` writes the units; they are then read with `code/loss_year/score_year.py`.

## Row 20: the year of a clearcut

Hansen Global Forest Change v1.12, loss year (30 m, 2001–2024), against the year of harvest in the Quebec government layer of harvest and other forest interventions (since 1976).
Kept from the record: stand-replacing harvest (codes CT, CPR, CRS, CPRS_U), recorded year 2002–2022, 1 ha or more, boundary produced by a GPS method, so that outlines drawn on screen from imagery are left out (99,395 polygons).
Management territories were split at random, 65 for development and 262 for test; 150 test clearcuts were drawn for each recorded year (3,150, all read).
A clearcut is found when at least 10% of its cells carry a loss year; its map year is the loss year carried by most of its loss cells.

| | Test | 95% interval | Development |
|---|---|---|---|
| Loss found | 3,024 / 3,150 (96.0%) | 91.5–99.1 | 99.4% |
| **Map year equals recorded year** | 1,059 / 3,024 (**35.0%**) | 31.8–38.0 | 26.6% |
| **Map year is the recorded year or the year after** | 2,747 / 3,024 (**90.8%**) | 87.8–93.7 | 95.0% |
| Within one year either way | 94.1% | | 96.4% |
| Within two years | 97.8% | | 98.7% |

| Map year minus recorded year | −4 or less | −3 | −2 | −1 | **0** | **+1** | +2 | +3 | +4 or more |
|---|---|---|---|---|---|---|---|---|---|
| Clearcuts | 20 | 9 | 28 | 99 | **1,059** | **1,688** | 83 | 15 | 23 |

- The map most often gives the year after the record (56%); mean difference +0.59 years. It holds for every recorded year from 2002 to 2022.
- Clearcuts recorded in 2020 (150): same year 29%, same or next year 97%. About two thirds are dated 2021 on the map.
- For a decision with a cut-off date, the map year taken at face value moves most of the cut-off year's harvest past the date. The other direction is rare: the map is earlier than the record in 5% of cases.
- **We could not confirm whether the recorded year is a calendar year or a fiscal year starting in April.** It equals the fiscal-year field in every row. If fiscal, a January–March cut belongs to the next calendar year and part of the "+1" is the record's labelling, not a late map. A winter cut first seen in the next summer's images also gives +1. This row cannot separate the two; either way the map year and the recorded year do not match to the year.
- Stand-replacing harvest in Quebec only, a snowy boreal forest; do not carry this to the tropics. The headline gives every year the same weight, while the record has far more GPS-surveyed polygons after 2013.
- Row 6 read the same map on other records of 2021–23 and did not look at the year.

## Row 19: buildings

ESA WorldCover 2021 v200 (10 m), built-up class, against the buildings of the British Columbia government base map (TRIM Enhanced Base Map, 433,681 buildings; the catalogue says the data were first collected in the 1990s and are no longer maintained).
The record has two kinds: about 33,000 buildings drawn by their own outline, and about 400,000 small buildings drawn as a standard square of about 145 m² at their position ("symbol").
Blocks of 0.5° were split at random, 102 for development and 406 for test; 3,363 test buildings were drawn by stratum and all were read.
A building is captured when more than 10% of the 10 m cells its outline touches are built-up on the map (the threshold of row 11).

| | Test | 95% interval | Development |
|---|---|---|---|
| **Outlined buildings** (29,950 in the frame, size classes weighted) | **86.4%** | 81.3–88.9 | 88.1% |
| **Symbol buildings** (317,449 in the frame) | 216 / 600 (**36.0%**) | 27.6–43.3 | 31.7% |

| Stratum | Buildings | Captured | More than half built-up | Built-up in the ring 90–180 m away |
|---|---|---|---|---|
| Symbol (about 145 m²) | 600 | 36.0% | 20.2% | 13.2% |
| Outline under 500 m² | 600 | 72.2% | 49.7% | 29.6% |
| Outline 500–1,000 m² | 600 | 86.8% | 72.2% | 41.0% |
| Outline 1,000–2,500 m² | 600 | 92.3% | 81.0% | 48.1% |
| Outline 2,500–10,000 m² | 600 | 94.8% | 89.7% | 55.8% |
| Outline 10,000 m² or more | 363 | 94.2% | 88.2% | 55.7% |

| Built-up share of the ring | Outlined captured | Symbol captured |
|---|---|---|
| Under 1% (isolated) | 108 / 216 (50.0%) | 20 / 193 (10.4%) |
| 1–10% | 70.1% | 29.4% |
| 10–30% | 84.7% | 51.9% |
| Over 30% | 97.0% | 82.7% |

- The map sees built-up areas rather than buildings: the same size of building is found in town and missed when it stands alone.
- Of 384 missed symbol buildings the map calls 249 tree cover and 129 grassland.
- **Misses only.** Buildings put up after the base map are not in the record, so false alarms cannot be measured.
- **The record is old.** A building demolished since is counted as a miss although the map is right; we do not know how many. This pushes the capture rate down.
- The map class includes roads and paved surfaces; a car park beside the building counts as capture. This pushes the capture rate up. The 10% threshold is lenient: with "more than half", outlined 72.3% and symbol 20.2%.
- A symbol is not the building's shape or exact position.
- **The building records are not in this repository.** The province lists this dataset as "Access Only", not under its open licence, so we publish the code, the counts and the summary, and no table with one row per building. `fetch_buildings.py` downloads the records from the province's public service.

## Row 18: cropland and grassland on a 100 m map

Copernicus Global Land Service LC100 2019 (100 m), discrete classification, against the same EuroCrops 2021 declared parcels as row 14 (seven test files, 25,747 parcels of 1 ha or more, all read).
The map is read at the one cell that holds the parcel's centre point. Forest classes are folded into "tree cover". Declared groups and headline are those of row 14.

| | 100 m map (this row) | 95% interval | Development | 10 m map (row 14, same parcels) |
|---|---|---|---|---|
| **Annual crop called cropland** | 11,206 / 12,396 (**90.4%**) | 89.4–91.4 | 86.7% | 96.3% |
| **Grassland called herbaceous vegetation** | 941 / 11,171 (**8.4%**) | 7.2–9.7 | 18.1% | 85.6% |

| What the map calls declared grassland | Parcels | Share |
|---|---|---|
| Cropland | 6,310 | 56.5% |
| Tree cover (all forest classes) | 3,812 | 34.1% |
| – of which "open forest, unknown type" | 1,811 | 16.2% |
| Herbaceous vegetation | 941 | 8.4% |
| Other | 108 | 1.0% |

| Same parcels, both maps | Both right | Only 10 m | Only 100 m | Neither |
|---|---|---|---|---|
| Annual crop 12,396 | 10,923 | 1,020 | 283 | 170 |
| Grassland 11,171 | 858 | 8,701 | 83 | 1,529 |

- Grassland is low in all seven files (2% to 17%) and does not improve with parcel size (under 2 ha 6.7%, 5 ha or more 10.9%), so cell size alone does not explain it.
- For annual crops cell size shows: under 2 ha 84.3%, 5 ha or more 95.1%. Of 1,190 misses, 943 are called tree cover.
- **We did not check whether the map's cropland definition includes managed grassland.** If it does, the 56% called cropland is not an error by the map's own legend. Grassland area still cannot be counted from this map.
- **Map year 2019, declarations 2021.** The comparison with the 10 m map (2021) includes two years of change; we did not measure how much.
- One cell per parcel; a 1 ha parcel is the size of one cell. We did not count centre points that fall outside their parcel.
- Development and test differ for grassland (18.1% and 8.4%); it varies by country.
- `pair_maps.py` imports `summarise_cg.py` by its path in our working layout; in this repository that file is `code/crop_grass/summarise_cg.py`.

## Row 17: tree cover fraction

Copernicus Global Land Service LC100 2019 (100 m), tree cover fraction layer (0–100%), against the crown density class of the stand at each sample plot of the Quebec fifth forest inventory.
Same plots and blocks as rows 8 and 16. Density classes as we know them from Quebec forest mapping: A over 80%, B 60–80%, C 40–60%, D 25–40%. **We could not confirm these ranges from a document.**
The map value at the plot's cell is put in the same ranges. All 34,328 test plots were read.

| | Test | 95% interval | Development |
|---|---|---|---|
| **Same class** | 14,026 / 34,328 (**40.9%**) | 37.1–44.3 | 34.8% |
| Guessing the most common class (B) | 46.2% | | 48.9% |
| Within one class | 30,143 / 34,328 (87.8%) | 85.2–89.8 | 84.1% |
| Map value 30% or more | 34,260 / 34,328 (99.8%) | 99.7–99.9 | 99.8% |

| Record class | Plots | Map mean | Map median | 10th percentile | Same class |
|---|---|---|---|---|---|
| A (over 80%) | 13,719 | 91.5 | 96 | 76 | 87.2% |
| B (60–80%) | 15,854 | 90.6 | 96 | 73 | 11.4% |
| C (40–60%) | 3,830 | 86.9 | 94 | 64 | 6.3% |
| D (25–40%) | 925 | 82.9 | 87 | 61 | 1.7% |

- Agreement is below what guessing the most common class gives.
- The map puts almost every forest plot in the densest class: 84% on the map, 40% in the record. In the sparsest record class the map mean is still 83%.
- Rank correlation between record class and map value is 0.10. The mean of the 3 × 3 cells around the plot gives the same picture.
- "Is it forest" is answered: 99.8% of plots are at 30% or more.
- **The two numbers may not mean the same thing.** As we understand it, the record class is the crown cover of the main storey of the stand, read from aerial photographs; the map may count low and young trees too. We cannot say how much of the gap is meaning and how much is the map saturating.
- Plots exist only in stands 7 m or taller, so land under 25% cover is not in the record: this row says nothing about the low end of the map.
- The global file is a 5.7 GB BigTIFF that the usual remote reader did not open; `clip_map.py` reads the file's tile index and fetches only the tiles of the window.

## Row 16: forest type

Copernicus Global Land Service LC100 2019 (100 m), forest type layer, against the cover type of the stand at each sample plot of the Quebec fifth forest inventory (conifer, broadleaved, mixed).
Same plots and same development/test blocks as row 8. The map is read at the 100 m cell that holds the plot; needleleaf = conifer, broadleaf = broadleaved, mixed = mixed.
Of 34,328 test plots, 33,611 were scored: at 712 the map gives no type, 2 have no data, 3 lie outside the window we cut from the map.

| | Test | 95% interval | Development |
|---|---|---|---|
| **Agreement on three classes** | 21,397 / 33,611 (**63.7%**) | 61.9–65.7 | 64.5% |
| Guessing the most common record type | 37.3% | | 48.0% |
| Pure stands only (conifer against broadleaved) | 11,191 / 11,440 (97.8%) | 97.2–98.4 | 97.3% |
| Pure stand called the opposite pure type | 249 / 21,070 (1.2%) | 0.9–1.6 | 1.6% |

| Record ＼ Map | Conifer | Broadleaved | Mixed | Right |
|---|---|---|---|---|
| Conifer 11,137 | 7,195 | 49 | 3,893 | 64.6% |
| Broadleaved 9,933 | 200 | 3,996 | 5,737 | 40.2% |
| Mixed 12,541 | 1,735 | 600 | 10,206 | 81.4% |

- The map almost never swaps conifer and broadleaved. The errors are in "mixed".
- The map uses "mixed" too often: 59% of plots on the map, 37% in the record. It calls 58% of broadleaved stands and 35% of conifer stands mixed.
- Where the map says conifer it is right 79% of the time, broadleaved 86%, mixed 51%.
- **The two definitions of "mixed" may differ.** The record is the stand classification of the Quebec inventory; we did not confirm its thresholds from a document, nor the map's. A 100 m cell that straddles two stands also becomes mixed. We cannot say how much of the excess is definition, how much is cell size and how much is error.
- Plots exist only in stands 7 m or taller. We did not check whether the Quebec inventory was used to make the map.

## Row 15: wetlands

ESA WorldCover 2021 v200 (10 m) against the wetlands of the British Columbia Freshwater Atlas (375,178 wetland polygons, same lineage as the lakes of row 11).
Same split of watershed groups as row 11. Wetlands of 1 ha or more were sampled at random in four size classes, 600 per class in the test; all 2,400 were read.
A wetland is "captured" when more than 10% of its cells are in the map's wetland class (class 90, "herbaceous wetland").

| | Test | 95% interval | Development |
|---|---|---|---|
| **Recorded wetlands captured** (size classes weighted by their number in the record) | **2.7%** | 1.7–3.9 | 0.8% |
| Wetland is the most frequent class | 0.9% | 0.4–1.6 | 0.02% |

What the map shows in the recorded wetlands (weighted mean share of area): tree cover 62.4%, grassland 31.9%, shrubland 2.1%, water 1.4%, wetland 1.0%, moss and lichen 0.9%.

| Wetland size | Sampled | Captured |
|---|---|---|
| 1–5 ha | 600 | 14 (2.3%) |
| 5–20 ha | 600 | 24 (4.0%) |
| 20–100 ha | 600 | 15 (2.5%) |
| 100 ha and over | 600 | 7 (1.2%) |

- **The definitions differ, and this explains a large part of the low figure.** The record's wetland is the swamp and marsh symbol of a topographic map and includes treed and shrubby swamps. The map's class 90 is herbaceous wetland only; a treed wetland is "tree cover" by the map's own definition. We cannot say how much of the gap is definition and how much is omission.
- The 32% shown as grassland is not explained by the definition: grass-covered wetland should be class 90.
- Size does not matter here, unlike the lakes of rows 11 and 12. The same map found 88% of the lakes of 1 ha or more in the same region. The class asked for is simply not in the map.
- For a user: no wetland on a general land cover map does not mean no wetland on the ground.
- Not measured: the other direction (is a map wetland in the record?), wetlands under 1 ha, dedicated wetland maps. The record is an outline from older mapping; some wetlands have since dried or grown over.

## Row 14: cropland or grassland?

ESA WorldCover 2021 v200 (10 m), classes cropland and grassland, on the same declared parcels as row 10 (EuroCrops 2021, 1 ha or more; seven test files, 25,747 parcels, all read).
The map "calls" a parcel by the most frequent class among its cells.
Declared annual crop = arable crops including silage maize. Declared grassland = "pasture, meadow, grassland". Temporary forage on arable land, fallow, permanent crops and the rest were set aside by a rule fixed beforehand.

| Declared | Parcels | Map agrees | 95% interval | Map calls it instead | Development |
|---|---|---|---|---|---|
| Annual crop | 12,396 | 11,943 (**96.3%**) | 95.7–96.9 | grassland 368, tree cover 83 | 96.6% |
| Grassland | 11,171 | 9,559 (**85.6%**) | 83.9–87.2 | cropland 1,192, tree cover 385, wetland 35 | 86.5% |

- One declared grassland parcel in ten (10.7%) is called cropland.
- Grassland by file: Lower Saxony 96%, North Rhine-Westphalia 96%, Slovenia 92%, Estonia 84%, Lithuania 83%, Sweden 79%, Slovakia 78%. We cannot tell a difference in the map from a difference in what each country files under "grassland".
- Annual crops: potatoes, sugar beet, soybean, sunflower 100%; maize, winter wheat, rapeseed 98–99%; oats 93%, buckwheat 90%. Parcels under 2 ha 92.7%, 5 ha and over 98.7%.
- Set aside, where the map splits: fallow 600 parcels (grassland 258, cropland 330); lucerne 177 (88, 88); clover 273 (164, 108); legumes harvested green 335 (220, 113); temporary grass 72 (44, 27). Vineyards 96 (grassland 70).
- **"Grassland" means two things.** On the map it is grass that can be seen; in a declaration it is an administrative category. A meadow that was ploughed and reseeded, or just mown, looks like cropland in a one-year map. A mismatch is not always a map error, and it is not evidence of a wrong declaration.
- The first test run stopped at one parcel with an invalid outline before writing any output. The reader was changed to repair such outlines and the freeze was repeated; no test value had been seen, and the development output is identical before and after the change.
- The test parcels had been scored against a different map in row 10. We did not check whether WorldCover used farm declarations in training.

## Row 13: elevation under forest

Copernicus DEM GLO-30 (30 m, from TanDEM-X radar, 2011–2015) against the Quebec government's airborne lidar terrain model (bare earth, 1 m).
GLO-30 is a surface model: it includes trees and buildings. This row measures the error made when it is used as ground elevation, which is a common use.
The plots are the 30 m plots of row 5 (random points in lidar sheets; 15 sheets for development, 60 for the test), so each plot already has a lidar canopy height.
Error = map elevation − lidar ground elevation. Of 2,400 test plots, 2,211 were scored; the rest had lidar over less than 90% of the plot.

| | Plots | Mean error | 95% interval | Mean absolute error | Development |
|---|---|---|---|---|---|
| Wooded (lidar canopy 3 m or more), as frozen | 1,875 | **+4.4 m** | 3.4–5.2 | 5.1 m | +5.4 m |
| Wooded, without one misread plot | 1,874 | +4.7 m | 4.0–5.4 | 4.8 m | |
| Open (lidar canopy under 1 m) | 236 | **−0.3 m** | −0.6–0.0 | 1.1 m | −0.1 m |

**One misread plot.** At one plot whose longitude rounds to exactly −72.0, our code opened the neighbouring map tile and read 0 (error −547 m). This is a fault of our tile selection, not of the map. The frozen number stands; the second line leaves that plot out and was not pre-registered. The tables below leave it out.

| Lidar canopy height | Plots | Mean error | Plots where the map is more than 5 m high |
|---|---|---|---|
| 3–10 m | 555 | +1.0 m | 1% |
| 10–20 m | 1,081 | +5.2 m | 49% |
| 20 m and over | 238 | +10.9 m | 91% |

| Slope (wooded plots) | Plots | Mean error |
|---|---|---|
| under 5° | 1,026 | +3.9 m |
| 5–15° | 663 | +5.2 m |
| 15° and over | 185 | +7.1 m |

- The error follows the trees: correlation 0.82 with the plot's mean canopy height, +0.69 m per metre of mean canopy height. The map sits somewhat above half of the mean canopy height.
- On open ground the map is close: −0.3 m on average, about 1 m absolute error.
- Used as ground elevation, the map puts a step of 5–10 m at forest edges that is not in the terrain. Flow paths, flood extents and slopes computed from it inherit that step.
- **The vertical datums differ and were not reconciled.** The map is in EGM2008; the lidar model is in a Canadian datum, which we did not confirm from a document. Part of the −0.3 m on open ground is this difference. The wooded figure is safer read as "wooded minus open", about 5 m.
- **Dates differ.** Map 2011–2015, lidar 2016–2025. Forest cut or grown in between is mixed in. Means by lidar year range from +2.5 to +7.8 m, and year is tangled with region.

## Row 12: the same lakes on a 10 m map

ESA WorldCover 2021 v200 (10 m, Sentinel-1 and Sentinel-2), class "permanent water bodies", laid on the same 3,600 lakes as row 11 with the same rules.

**Lakes of 1 ha or more captured: 88.2% (95% interval 85.8–90.4).** The 30 m map of row 11: 74.0%. Development: 86.2%.

| Lake size | 10 m map captured | 30 m map captured | 10 m: mean share of lake area marked | 30 m |
|---|---|---|---|---|
| 0.1–0.5 ha | 145 / 600 (24.2%) | 2.7% | 10.9% | 1.2% |
| 0.5–1 ha | 371 / 600 (61.8%) | 27.9% | 33.8% | 10.7% |
| 1–5 ha | 501 / 600 (83.5%) | 63.6% | 54.7% | 28.1% |
| 5–20 ha | 583 / 600 (97.2%) | 94.1% | 80.0% | 60.6% |
| 20–100 ha | 596 / 600 (99.3%) | 98.8% | 89.6% | 77.3% |
| 100 ha and over | 599 / 600 (99.8%) | 99.5% | 95.1% | 89.3% |

Lake by lake, on the 3,579 lakes read in both maps:

| Lake size | Both | 30 m only | 10 m only | Neither |
|---|---|---|---|---|
| 0.1–0.5 ha | 14 | 2 | 131 | 451 |
| 0.5–1 ha | 160 | 7 | 209 | 222 |
| 1–5 ha | 380 | 1 | 120 | 98 |
| 5–20 ha | 558 | 5 | 23 | 12 |
| 20–100 ha | 591 | 1 | 4 | 3 |
| 100 ha and over | 584 | 0 | 2 | 1 |

- The break moves from about 5 ha to about 1 ha. Under 1 ha the 10 m map is still weak.
- Almost every lake the 30 m map finds, the 10 m map finds too (16 exceptions); the 10 m map finds 489 more.
- Three quarters of the smallest lakes are missed by both maps. Some of these may no longer be water; this data cannot tell.
- Water in the ring outside the shoreline: 1.7% (30 m map 0.9%). Part of the rise is other lakes and rivers in the ring that the finer map also sees.
- **Not a pure effect of cell size.** The two maps differ in satellite, in period (one year against 1984–2021) and in method.
- The test lakes had already been scored against the 30 m map in row 11. No rule was changed after that, but this is not a separate pre-registration for the 10 m map.

## Row 11: surface water

JRC Global Surface Water v1.4, water occurrence (30 m, Landsat 1984–2021), against the lakes of the British Columbia Freshwater Atlas (386,025 lakes; the provincial catalogue says they were derived from the TRIM I stream network and elevation model; TRIM is, to our knowledge, the province's 1:20,000 base mapping from aerial photographs, which we did not confirm from a document).
The 246 watershed groups were split at random: 49 for development, 197 for the test. Lakes of 0.1 ha or more were sampled at random in six size classes, 600 per class in the test.
A lake is "captured" when more than 10% of the map cells inside it had water in at least half of the observations (the same lenient rule as rows 1–3).

**Lakes of 1 ha or more captured: 74.0% (95% interval 70.5–77.3)**, size classes weighted by their number in the record. Development: 76.0%.

| Lake size | Lakes read | Captured | At least half the cells marked | Mean share of lake area marked | Lakes in the record (test area) |
|---|---|---|---|---|---|
| 0.1–0.5 ha | 598 | 16 (2.7%) | 1.2% | 1.2% | 130,778 |
| 0.5–1 ha | 598 | 167 (27.9%) | 6.9% | 10.7% | 33,354 |
| 1–5 ha | 599 | 381 (63.6%) | 23.2% | 28.1% | 40,313 |
| 5–20 ha | 598 | 563 (94.1%) | 76.8% | 60.6% | 13,133 |
| 20–100 ha | 599 | 592 (98.8%) | 94.3% | 77.3% | 4,890 |
| 100 ha and over | 587 | 584 (99.5%) | 98.3% | 89.3% | 1,308 |

- The break is at about 5 ha, some 200 map cells. Above it the map finds 94–99% of the lakes; under 1 ha it finds 3–28%.
- Of the lakes in the record, 73% are under 1 ha.
- A captured lake is still short on area: for 5–20 ha lakes the map marks 61% of the recorded area.
- Counting a cell that was ever water (occurrence above 0) raises the small classes only partly: 1–5 ha 85%, 0.5–1 ha 55%, 0.1–0.5 ha 14%.
- Little false water: in a ring 90–180 m outside the shoreline, 0.9% of cells are marked (interval 0.6–1.2), and part of that is other lakes and rivers inside the ring.
- **Dates differ.** The record is an outline from older base mapping and the map sums 1984–2021. A pond that dried or was filled since, or a shallow wetland drawn as a lake, counts as a miss here, and we cannot separate these from true misses.
- 21 lakes that cross a map tile edge were left out.

## Row 10: crop type

ESA WorldCereal 2021 v100 (10 m), maize map and winter cereals map (wheat, barley, rye), against the crops farmers declared for each parcel in 2021 (EU farm subsidy declarations, as collected in EuroCrops).
Development: Austria, Flanders, Latvia, the three places where the map's producers compared the map with 2021 declarations themselves. Test: Slovakia, Slovenia, Lithuania, Estonia, Sweden, North Rhine-Westphalia and Lower Saxony.
From each file 12,000 parcels were drawn at random; those of 1 ha or more were kept, up to 4,000 per file. All declared crops are in the sample, grassland included.
The map "calls" a parcel maize (or winter cereal) when at least half of the map cells inside it carry that crop.

| | Found (declared as the crop, map agrees) | 95% interval | False (declared as something else, map calls the crop) | 95% interval | Development |
|---|---|---|---|---|---|
| Maize | 2,253 / 2,421 (93.1%) | 91.4–94.3 | 78 / 23,326 (0.3%) | 0.2–0.4 | 93.2% / 0.4% |
| Winter cereals | 3,152 / 3,440 (91.6%) | 90.0–93.0 | 76 / 18,516 (0.4%) | 0.3–0.5 | 93.7% / 0.4% |

- Of the ten rows, this is the one where the map agrees best with the record.
- **The record is not fully independent of the map.** WorldCereal was trained in part on European parcel declarations. The seven test files are not in the producers' list of 2021 comparisons, but we could not check whether declarations from these countries, of 2021 or other years, were in the training data. If they were, these numbers are better than the map would do on unseen ground.
- Winter cereals by declared crop: winter wheat 94%, winter barley 89%, winter rye 82%. By parcel size: under 2 ha 86%, 2–5 ha 93%, 5 ha and over 94%.
- Of the 288 missed winter cereal parcels, 160 are parcels the map does not show as cropland at all.
- Maize is confused with other summer crops: sorghum and millet 8 of 20, soybean 10 of 121. Maize in the three northern countries rests on 104 parcels.
- Set aside by a rule fixed beforehand: spring cereals (7% called winter cereal), oats (8 of 567), triticale (237 of 267), spelt, and declarations that name no species. Lithuania declares cereals only as "winter cereals" or "summer cereals"; of its 1,040 "winter cereals" parcels the map calls 943 (91%) winter cereal.
- A parcel where map and declaration differ is counted here as a map error. It is not evidence of a wrong declaration.

## Row 9: how much of a harvest does the biomass map show?

Same map as row 8 (ESA CCI Biomass v7.0), same harvest records as row 6 (Quebec RATF sectors with GPS-surveyed boundaries; 2019-20 file for development, 2021-22 and 2022-23 files for the test).
For each sector the map is averaged over the cells whose centre lies inside it, in the year before the work started and in the year after it ended. Sectors with fewer than 4 cells are left out.
The control is the same sector over an equally long window just before the work, when no work is recorded.

| | Sectors | Map before → after (Mg/ha) | Mean relative change | 95% interval | Control window | Development |
|---|---|---|---|---|---|---|
| Clearcuts | 2,886 | 144 → 96 | −33.7% | −36.3 to −30.5 | −0.5% | −30.7% |
| Partial cuts | 289 | 167 → 149 | −10.9% | −12.1 to −8.9 | +1.0% | −12.3% |

| Map value fell by more than | Clearcut sectors | Control window |
|---|---|---|
| 20% | 79.1% | 1.5% |
| 50% | 16.1% | 0.04% |
| 80% | 0.5% | 0% |

- The map sees the direction: four clearcuts in five drop by more than 20%, which almost never happens without recorded work.
- It does not see the size. The year after a clearcut the map still shows 96 Mg/ha on average, two thirds of the value before.
- By sector size: under 5 ha −28%, 5–20 ha −33%, 20 ha and over −38%. Boundary mismatch alone does not explain it.
- We did not measure what was actually left standing. A clearcut here removes the merchantable trees; saplings, retained trees and uncut patches remain, so the true loss is less than 100% and we cannot say what fraction of it the map shows. In row 6 the Hansen loss map marked 86% of the clearcut area.
- The map's producers state that its change maps "may be affected by substantial biases" and are for research use. This row points the same way.
- Left out: 581 sectors with fewer than 4 map cells, 12 that cross a tile edge, 2 with a before value under 20 Mg/ha. One management unit holds 40% of the clearcuts.

## Row 8: above-ground biomass

The map is ESA CCI Biomass v7.0 (100 m, above-ground biomass in Mg/ha, one map per year, made from radar).
The record is the Quebec government's fifth forest inventory (PET5 file): 400 m² field plots in which every tree was measured, with the government's own per-plot biomass (oven-dry tonnes per hectare).
The map's definition is the woody parts of living trees (stem, bark, branches) without stump, roots or foliage; the plot value was built from the same components.
Each plot is compared with the map of its survey year (2015–2024), at the map cell that contains the plot centre.
Eight of 40 map-sheet blocks were used for development; the 32 others are the test.

| | Test (34,320 plots) | 95% interval | Development |
|---|---|---|---|
| Field mean | 110 Mg/ha | | 92 |
| Map mean | 182 Mg/ha | | 169 |
| Mean absolute error | 80.0 Mg/ha | 71.8–86.6 | 81.2 |
| Bias (map minus field) | +72.7 Mg/ha | 62.7–80.8 | +77.3 |
| Error of one constant (the field mean) at every plot | 34.4 Mg/ha | | 31.6 |

| Field biomass (Mg/ha) | Plots | Mean absolute error | Bias |
|---|---|---|---|
| under 50 | 2,791 | 116.0 | +115.4 |
| 50–100 | 11,685 | 97.8 | +96.4 |
| 100–150 | 14,089 | 71.2 | +66.6 |
| 150 and over | 5,755 | 48.3 | +19.0 |

- Plot-to-cell correlation is 0.25. Means of map-sheet blocks (27 blocks with 30 plots or more) correlate at 0.72, but still differ by 62.7 Mg/ha on average.
- Using the mean of the 3 × 3 cells gives 75.7; adding foliage and stump to the plot value gives 71.6. Neither explains the gap.
- By year the bias ranges from +51 (2019) to +97 (2015).
- **What the map's own guide says.** The v7.0 user guide warns that small inventory plots (10–20 m across) limit what can be said about local error and overall bias of a 100 m map, and that such comparisons falsely make the map look as if it overestimates low values and underestimates high ones. The table by field biomass above is therefore partly that artefact; we could not separate how much. The difference of the overall means (110 against 182) is not conditioned on the field value and does not come from that effect. The plots sit only in stands 7 m or taller, which pushes the field value up relative to the cell, not down.
- The producers' validation report describes "minor over-predictions" in the lower range for boreal forests and saturation near 110 Mg/ha; it gives no figure for Quebec. The guide advises users to evaluate the map in their own area with local field data, which is what this row does.
- Independence of the record: the algorithm document lists Canada's National Forest Inventory averages for 12 ecozones among its calibration data. It does not mention the Quebec provincial plots.
- One version, one region (southern Quebec, boreal and mixed forest), stock at one date. Carbon credits are about change, which this row does not measure.

## Row 7: the 2020 forest baseline map

The EU Deforestation Regulation asks whether land was forest at the end of 2020. The JRC Global Forest Cover 2020 map (V4, 10 m) is a public map of that date.
The record is the LUCAS field survey (Copernicus module): polygons of homogeneous land cover measured by surveyors on the ground. Only polygons of 2,500 m² or more are used.
Field forest is LUCAS class C (woodland). The map calls a plot forest when at least half of its cells are forest. The 2018 survey was used for development, the 2022 survey for the test (8,000 random plots, 27 countries).
This row has two numbers, so it is not in the table above.

| | Plots | Map says forest | 95% interval |
|---|---|---|---|
| Forest found (field: forest) | 3,157 | 2,977 (94.3%) | 89.0–97.6% |
| False forest (field: not forest) | 4,843 | 109 (2.3%) | 1.5–3.5% |

| Field forest | Plots | Map says forest | | Field non-forest | Plots | Map says forest |
|---|---|---|---|---|---|---|
| Broadleaved | 1,364 | 91.0% | | Shrubland | 315 | 67 (21%) |
| Coniferous | 974 | 95.7% | | Grassland | 1,458 | 32 (2.2%) |
| Mixed | 819 | 98.2% | | Orchards, olive groves, vineyards | 204 | 5 (2.5%) |
| Trees under 5 m | 107 | 61.7% | | Cropland | 2,585 | 1 |
| Not used for forestry | 278 | 71.2% | | Bare land | 244 | 3 |

- Development (2018 survey): 92.5% and 1.9%.
- Seven Mediterranean countries together: 480/598 (80%) of forest plots found; the other countries 2,497/2,559 (98%). Computed after scoring.
- Of the 180 missed forest plots, 100 have no forest cell at all in the map.
- The map separates forest from cropland well. Its errors sit between forest and shrubland: low or non-forestry woodland is often left out, and a fifth of shrubland plots are called forest.
- The definitions differ. LUCAS class C is tree cover. The regulation's forest needs 0.5 ha, 5 m height, 10% canopy and excludes agricultural use. Some "trees under 5 m" and "not used for forestry" plots that the map leaves out may be right under the regulation's definition.
- The height and land-use breakdowns use the 16 countries for which the 2022 attribute file has point attributes (5,298 of the 8,000 plots).
- Independence of the record: the two documents describing the map (Bourgoin et al. 2026, ESSD 18:1331, for version 2; JRC report JRC146622 for version 3) do not mention LUCAS, either as an input or in the accuracy assessment, which used photo-interpretation of a different sample. The version 4 report was not available when we checked, and we did not check whether ESA WorldCover, one of the map's inputs, used LUCAS.
- This is the EU, on homogeneous plots. It says nothing about tropical commodity regions, forest edges or small woods.

## Row 6: does the forest loss map see partial cuts?

The record is the Quebec government's yearly file of work done on public forest (RATF): boundary, treatment code, start and end dates for each sector.
Only sectors whose boundaries were all surveyed by GPS are used.
A sector is captured when the map dates loss on more than 10% of its area between the start year of the work and the year after its end.
Partial cuts are progressive (shelterwood) cuts, commercial thinning and selection cuts, grouped by treatment code prefix. Clearcuts are the reference.

| Partial cut type | Sectors | Captured |
|---|---|---|
| Irregular shelterwood (CPI) | 160 | 136 (85%) |
| Commercial thinning (EC) | 135 | 67 (50%) |
| Regular shelterwood (CPR) | 21 | 20 (95%) |

- Partial cuts minus clearcuts: −27.0 points (interval −39.5 to −12.2).
- In partial cuts the map marks 34% of the recorded area; in clearcuts 86%.
- The same rule applied to an equally long window just before the work flags 4.7% (partial) and 7.8% (clearcut) of sectors.
- None of the 96 missed partial cuts was dated as loss in a later year: they were missed, not late.
- The development year (2019-20 file) gave 93.7% for partial cuts. Before freezing we noted that thinning makes up 42% of the test partial cuts against 20% in development. That does not explain all of it: within each type capture is lower too, and lower for work that ended more recently (78%, 68%, 60% for 2021, 2022, 2023). We do not know why. This breakdown was computed after scoring.
- Capture needs only 10% of the area. Skid trails and landings alone can pass it. This is not a measure of how much wood was removed.
- A map with no loss marked is not evidence that no logging took place.

## Row 5: tree height

Row 5 is in metres, so it has its own table.
The record is the Quebec government's airborne lidar canopy height model (1 m).
60 map sheets were drawn at random, with 40 random 30 m squares in each (2,400 plots).
Plot height is the 95th percentile of the 1 m heights in the square; for the 30 m map it is the class height at the centre.
A plot is scored when the map's year is within 2 years of the lidar year.
The headline is the mean absolute error on wooded plots (lidar height 3 m or more).

| Row | Public map | Wooded plots | Mean absolute error | 95% interval | Bias (map − lidar) | Within 5 m |
|---|---|---|---|---|---|---|
| 5a | Meta / WRI global canopy height (about 1 m) | 591 | **5.7 m** | 5.0–6.3 | −5.5 m | 48% |
| 5b | GLAD global land cover 2020, tree height classes (30 m) | 1,139 | **5.0 m** | 4.6–5.5 | −4.2 m | 59% |

| Lidar height | Meta plots | Meta error / bias | Map says under 3 m | GLAD plots | GLAD error / bias | Map says under 3 m |
|---|---|---|---|---|---|---|
| 3–10 m | 138 | 4.2 / −4.1 m | 54% | 325 | 4.5 / −3.5 m | 55% |
| 10–20 m | 358 | 6.1 / −6.0 m | 6% | 648 | 4.9 / −4.1 m | 10% |
| 20 m or more | 95 | 6.1 / −6.1 m | 0% | 166 | 6.4 / −6.4 m | 7% |

- Both maps read trees about 5 m too low. On the 457 plots scored for both, the difference between them is 0.4 m (interval −0.5 to 1.3).
- On plots without trees, the maps rarely show trees: 3 of 118 (Meta) and 6 of 139 (GLAD).
- "95th percentile" is our choice. Compared on the mean height of the square instead, the Meta map's error is 3.0 m (bias −2.8 m, correlation 0.87): it flattens the tree tops more than it misplaces them.
- The Meta map is built from images taken between 2009 and 2020, so only a third of the usable plots were within 2 years of the lidar. Plots outside that window: 6.1 m (Meta, 1,299 plots), 4.6 m (GLAD, 725 plots).
- Development sheets (15 sheets) gave 5.9 m and 5.4 m.
- One Meta tile failed to read (connection reset) and was read again; its 17 plots were all outside the 2-year window, so the headline did not change.

## Capture by fire size

| Size | MODIS (row 1b, four years) | GABAM 2021 | Canada 2023 |
|---|---|---|---|
| 10–100 ha | 8/379 (2%) | 45/105 (43%) | 6/123 (5%) |
| 100–1,000 ha | 102/228 (45%) | 45/66 (68%) | 36/79 (46%) |
| 1,000 ha or more | 155/160 (97%) | 49/50 (98%) | 62/66 (94%) |

## Row 4 by class and by plot size

| Class | Field plots | WorldCover recall / precision | Impact Observatory recall / precision |
|---|---|---|---|
| Cropland | 2,874 | 80% / 75% | 90% / 54% |
| Tree cover | 2,747 | 88% / 68% | 77% / 76% |
| Low vegetation (grass, shrub) | 2,991 | 67% / 65% | 28% / 57% |
| Built / artificial | 1,018 | 18% / 81% | 37% / 45% |
| Bare | 296 | 1% / 11% | 1% / 14% |

Recall: of plots the survey puts in the class, the share the map puts there. Precision: of plots the map puts in the class, the share the survey puts there.

The row 4 headline is not a map-wide area accuracy, and it is low for a reason found after scoring.
The 2022 survey file contains many plots smaller than a 10 m pixel (37% are under 500 m²; artificial plots have a median area of 12 m²).
The 2018 file used for development had a quality flag that removed most of these (development result: 80.7% and 68.7%); the 2022 file has no such flag.
Agreement by plot size, computed after scoring (not pre-registered):

| Plot area | Plots | WorldCover 2021 | Impact Observatory 2022 |
|---|---|---|---|
| under 100 m² | 2,216 | 34% | 32% |
| 100–500 m² | 1,459 | 66% | 49% |
| 500–2,500 m² | 2,714 | 79% | 63% |
| 2,500 m² or more | 3,611 | 85% | 78% |

A minimum plot size should have been part of the frozen rules. It was not, so the frozen headline stands as scored.

## The other direction: what the map marks outside the record

| Row | What was measured | Value |
|---|---|---|
| 1b | Share of MODIS-burned area in British Columbia more than 500 m from any recorded perimeter | 9.5% over four years (3–28% by year) |
| 2 | Same, for the 30 m maps | 1.5% (2021), 1.4% (2023) |
| 3 | Flood outlines that the map also marked as flood water on the same calendar days one year earlier | 9 of 21 (43%, interval 0–71%) |

The row 3 value is not a false-alarm rate. The flood record is not a census, so we do not know whether those places
were under water a year earlier. It does mean that a flood flag on this map is not, on its own, evidence of a recorded flood event.

## What the rows show

1. Large events are found and small ones are missed. All three burned-area maps capture 94–98% of fires of 1,000 ha or more and 2–43% of fires under 100 ha.
2. Finer resolution did not by itself find smaller fires. One of the two 30 m maps captured about the same share as the 500 m MODIS map.
3. The 30 m burned-area maps mark less area. Their marked area is under half of the recorded area (MODIS: 73–85%), and they mark very little outside the record.
4. The copy you read matters. Three missing months in one catalogue moved the 2024 capture from 61% to 27%.
5. The flood map marked 90% of large recorded floods, but the flag also appears outside recorded events.
6. Development-year and test-year numbers differed a lot (MODIS 39% vs 56%; flood 59% vs 90%; land cover 81% vs 69%). Reporting the development numbers would have been wrong.
7. A map cannot get right what is smaller than its pixel. Fire capture collapses under 100 ha, land cover agreement under 500 m². A score needs to be stated together with the size of the things it was scored on.
8. Our own procedure had two gaps of the same kind: a distribution copy with missing months (row 1) and a survey file whose make-up changed between years (row 4). Both could have been seen before freezing.
9. Both public tree height maps read about 5 m low in Quebec forests. Anything computed from height inherits that. We did not measure carbon.
10. The forest loss map sees clearcuts (97%) far better than partial cuts (70%) and thinning (50%).
11. The forest map separates forest from cropland and goes wrong between forest and shrubland (row 7). Grassland and shrubland were also the weak classes in row 4.
12. In southern Quebec the public biomass map reads about 1.7 times the field value on average (row 8), while both public height maps read low (row 5). A rough check of carbon stock against a public map can lean the wrong way.
13. The biomass map sees the direction of a harvest but not its size (row 9). Together with row 8: stock read from this map is too high and loss read from it is too small.

14. What a public map is good for depends on the question. "Is this field maize?" is answered right nine times in ten (row 10). "How many tonnes, and how much was lost?" is answered badly (rows 8 and 9). The maps see kind better than amount.

15. The size below which a map stops seeing things can be measured. For the 30 m water map it is about 5 ha (row 11). Fires (row 1) and partial cuts (row 6) showed the same shape.

16. A finer map lowers the size threshold but does not remove it: on the same lakes the 10 m map finds 84% of 1–5 ha lakes (30 m: 64%) and 24% of 0.1–0.5 ha lakes (row 12).

17. The public radar elevation model sees the middle of the trees, not the ground: 4–5 m high on average in forest, 11 m in forest over 20 m tall, and within 0.3 m on open ground (row 13).

18. Grassland is the weak class whatever the record: against field survey points (row 4) and against farmers' declarations (row 14) the map does worse on grassland (86%) than on crops (96%). Forage grown on arable land and fallow cannot be told apart in a one-year map.

19. A class that the map does not carry is missed at every size: recorded wetlands are 2.7% captured by the wetland class of a general land cover map (row 15), while the same map finds 88% of lakes in the same region (row 12).

20. Maps get the two ends right and go wrong in the middle class: conifer and broadleaved are swapped 1% of the time, but "mixed" is overused and three-class agreement is 64% (row 16). Row 14 has the same shape: crops and grassland are told apart, forage on arable land and fallow are not.

21. A map value in percent is squeezed at the high end: tree cover fraction averages 83% even where the inventory says 25–40% (row 17). The biomass map reading low in large forests (row 8) is the same kind of squeeze. Differences inside forest are hard to read from such values.

22. A class with the same name points at different land on different maps: declared grassland in Europe is called grassland 86% of the time on a 10 m map (row 14) and 8% on a 100 m map (row 18), while annual crops are 96% and 90%. Change the map and "grassland area" changes wholesale.

23. Small things are found when what surrounds them is the same thing: a building is captured 97% of the time inside a built-up area and half the time (one in ten for small buildings) when it stands alone (row 19). Surroundings, not only size, decide capture.

24. "Whether" can be right while "when" slips a year: the loss map finds 96% of clearcuts but gives the recorded year for 35%, mostly one year late (row 20). With a cut-off date, the map year alone is not enough.

25. The year on a loss map is the year the cut was first seen in summer images, not the year of the cut: cuts made from October to December are dated the following year 92% of the time (row 21).

26. A land cover map lets a clearcut leave the tree class late and takes it back after about ten years: 81% of clearcuts 1 to 3 years old are still tree cover, the lowest share is at 6 to 8 years (36–42%), and after 15 years it is above 80% again (row 22). One such map does not find recent cuts and does not tell a 15-year-old stand from uncut forest.

27. A tree cover fraction map also drops late and little on a clearcut: 73–75% one to two years after the cut against 87% before, and 42–44% at the lowest point five to six years after (row 23). A 30% tree cover threshold does not separate cut from uncut forest.

28. Subtracting two yearly land cover maps catches old cuts more than new ones: 24% of the cuts made between the maps show up, while 27–37% of places cut 3 to 8 years earlier show up as new loss (row 24). False alarms on uncut forest are 1–2%.

29. The late dating of autumn cuts repeats in a second region: 90% of October–December clearcuts in British Columbia are dated the following year (row 25), 92% in Quebec (row 21).

30. The late exit of clearcuts from the tree class of a land cover map also appears in a second region, to a lesser degree: 57% of clearcuts 1 to 3 years old are still tree cover in British Columbia (row 26), 81% in Quebec (row 22). With dated records, cuts made more than a year before the map are still tree cover 63% of the time, so a fiscal-year label does not explain it.

31. Calling fresh clearcuts tree cover is a property of one map, not of land cover maps in general: a yearly series made with one method takes 88% of clearcuts out of the tree class in the year of the cut or the next, with 2% false alarms before the cut (row 27), while on the same clearcuts ESA WorldCover 2021 still calls 63% of the previous year's cuts tree cover (row 26).

32. Inside mature forest, public tree height maps hardly tell tall stands from short ones: against heights measured on the ground their errors (6.0 m and 6.9 m) are no smaller than those of writing the mean everywhere (5.6 m and 5.9 m) (row 28; the definition of the ground height was not confirmed).

33. A forest age map dates fresh clearcuts right (92%) but older ones only half of the time: one in five is not seen at all, and 4 to 17 years after a cut more than half of the cells drop out of the map (row 29).

34. A forest age map errs in both directions: it calls 19% of recorded clearcuts old forest (row 29) and 18% of stands that stood before 1985 a forest that began after (row 30).

35. The age of burned ground matches far less often than the age of cut ground: inside fire perimeters the map age points to the fire year at 20% of the points (57% inside clearcuts), with the condition that not everything inside a perimeter burned (row 31).

36. The difference of two yearly biomass maps does not say whether a forest grew: stands that grew and stands that stayed the same get the same rise, and half of the stands that lost get a rise too (row 32). With row 9, neither the gain nor the loss can be confirmed with this map.

37. Three of four forest maps call most tall shrub trees (GLAD 76%, Hansen 81%, WorldCover 68%); the 1 m Meta height map does so at 35% (row 33). Two of them agreeing on "tree" does not rule out shrub.

## Limits

- Few regions: British Columbia for fire, English floodplains for flood, the European Union for land cover, forest and crops, southern and central Quebec for tree height, logging and biomass. Do not carry the numbers elsewhere.
- Row 4: the sample is not area-weighted; the seven-class legend merges classes that the maps define differently (bare, wetland, shrub); WorldCover 2021 is one year older than the survey; we did not check whether either map used LUCAS data in training.
- The records are not perfect either. GPS fire perimeters are outer boundaries that include unburned islands. Flood outlines are peak extents and are not a census.
- The 10% capture rule is lenient. It asks "was it found", not "was the area right".
- Row 3 is small: 59 outlines from 12 events, 31 of them from January 2024. Intervals are drawn by event.
- Rows 2a and 2b are different products, so the two years are not pooled.
- Rows 2 and 3 reuse the row 1 rules; they were not chosen separately. The row 4 rules were set before the 2022 survey was laid on any map. The row 5 rules were set before any map was read at a test plot; the lidar at the test plots had been read first, to compare its make-up with the development sheets.
- Row 33: shrub polygons may hold some trees; photo and map years differ; British Columbia only.
- Row 32: basal area against biomass; periods differ; almost no newly planted ground.
- Row 31: not an error rate (perimeters contain unburned and non-forest ground); some outlines drawn from satellite images.
- Row 30: how the ground age is measured not confirmed; tree age is not years since disturbance; almost no young plots.
- Row 29: the matching sums were chosen from the development result; only recorded clearcuts; one reader fix after the freeze.
- Row 28: definition of the ground height and plot size not confirmed; narrow range of heights; not an even sample.
- Row 27: version history of the series not checked; clearcuts only; the 0.25 threshold is ours.
- Row 26: varies widely by district; the difference from Quebec is unexplained; one map year laid on cuts of many years.
- Row 25: capture method of the outlines unknown; reported dates not checked; live record layer.
- Row 24: the two map versions use different algorithms; "between the maps" is approximate; the 0.25 threshold is ours.
- Row 23: true cover on the clearcuts not measured; one map year laid on cuts of many years; 100 m cells see beyond small outlines.
- Row 22: one map year laid on cuts of many years; the tree-cover call at 1–3 years is unexplained; Quebec boreal clearcuts only.
- Row 21: Quebec public forest; only sectors whose work dates are short; reported dates not checked against felling dates.
- Row 20: Quebec clearcuts only; meaning of the recorded year (calendar or fiscal) not confirmed.
- Row 19: British Columbia only; misses only; record from the 1990s; per-building tables withheld for licence reasons.
- Row 18: seven European regions, parcels of 1 ha or more, one cell per parcel; map 2019 against declarations 2021; cropland definition not checked.
- Row 17: southern Quebec, stands 7 m or taller; density class ranges not confirmed from a document; meanings of the two cover numbers not reconciled.
- Row 16: southern Quebec, stands 7 m or taller; one 100 m cell against a stand class; definitions of mixed not reconciled.
- Row 15: British Columbia only; definitions of wetland differ between record and map (see the row); one general land cover map; map read by range request, so no file hashes.
- Row 14: parcels of 1 ha or more in seven European regions; the call is the most frequent class, which hides mixing at parcel edges; map read by range request, so no file hashes.
- Row 13: boreal and mixed forest in southern and central Quebec; a surface model used as ground, not a map that claims to be bare earth, and no tree-removed derivative was tested; datums not reconciled; dates differ; both layers read by range request, so no file hashes; open plots include points on lakes.
- Row 12: as row 11; the map was read by range request from the public bucket, so there are no file hashes for it.
- Row 11: British Columbia only, with winter ice and mountain shadow; one 30 m map, no 10 m water map tested; permanent water only; record and map differ in date (see the row); we confirmed the record's lineage from one line of the provincial catalogue and did not re-read the map's paper for its inputs.
- Row 10: the record is not fully independent of the map (see the row); parcels of 1 ha or more in seven European regions; rice and small Asian fields were not tested; declarations have errors of their own and carry one crop per parcel; scored per parcel, not by area.
- Row 9: the biomass left after harvest was not measured; mechanised harvest on Quebec public forest; one map version; differences of yearly maps, not the producers' change product.
- Row 8: 400 m² plots against 1 ha cells; plots only in stands 7 m or taller; plot biomass comes from species equations applied to measured trees; the map's uncertainty layer was not used; one version only.
- Row 7: EU only, homogeneous plots of 2,500 m² or more, so the numbers are higher than for the map as a whole; survey two years after the map date, so real clearing is mixed into the misses; class C is not the regulation's forest definition; the 2022 attribute file lacks 11 countries, found before freezing (the row 4 sample has the same gap; its scoring used the polygon class, so its numbers are unaffected).
- Row 6: mechanised partial cuts on Quebec public forest, not tropical selective logging; development and test share the same management units (the split is by year); a quarter of the partial cuts are in one management unit, hence the wide interval; treatment types were grouped by code prefix and not checked against the provincial manual; loss outside the records was not measured.
- Row 5: boreal and mixed forest with a median height of 12 m; lidar has its own error; logging, fire and growth within the 2-year window are mixed into the error; the class-to-height table for the GLAD map was read from its legend file; we did not check whether the Meta model used Quebec lidar in training. In row 3 the summary code was corrected after the development run (three changes, listed in `results/row3_flood/NOTES.md`); the capture rule was not changed.
- Scoring reads the map at the centre of 100 m grid cells.
- The 30 m maps and the flood map have no usable "not observed" class in the scoring, so misses from cloud cannot be separated (in row 3, no outline was cloud-covered throughout).

## Contents

- `code/fire/` – mosaic builders (`mcd64.py`, `mcd64_fill.py`, `gabam.py`), `score_fire.py`, `summarise.py`, settings.
- `code/flood/` – `score_flood.py`, `summarise_flood.py`, settings.
- `code/shrub_tree/` – `frame_vri.py`, `sample_maps.py`, `summarise_shrub.py`, settings.
- `code/growth/` – `prep_growth.py`, `sample_two_years.py`, `summarise_growth.py`, settings.
- `code/age_fire/` – `frame_fire.py`, `sample_age_fire.py`, `summarise_age_fire.py`, settings.
- `code/age_ground/` – `prep_age.py`, `sample_age_points.py`, `summarise_age_ground.py`, settings.
- `code/forest_age/` – `sample_age.py`, `summarise_age.py`, settings, `tools/` (taking tiles out of the archives).
- `code/height_ground/` – `prep_ground.py` (selection and split of the ground plots), `summarise_ground.py`, settings.
- `code/annual_series/` – `sample_series.py` (tree share inside each outline in every yearly map), `summarise_series.py`, settings.
- `code/regrowth_bc/` – `frame_bc_years.py` (sample per year of cutting, outlines), `summarise_halfyear.py`, settings.
- `code/loss_month_bc/` – `fetch_openings.py` (attribute pages), `frame_bc.py` (selection, split, sample, outlines), settings.
- `code/map_difference/` – `sample_cuts_wc2020.py` (the reader of row 22 pointed at the 2020 map), `summarise_difference.py` (takes the 2020 table and the 2021 table of row 22), settings.
- `code/cover_after_cut/` – `sample_cuts_cover.py` (mean fraction inside each outline), `summarise_cover.py`, settings.
- `code/regrowth/` – `sample_cuts_wc.py` (classes inside each outline), `summarise_regrowth.py`, settings. The outlines come from `code/loss_year/frame_year.py`.
- `code/loss_month/` – `frame_month.py` (sectors with short dated work, split), `summarise_month.py`, settings. The map is read with `code/loss_year/score_year.py`.
- `code/loss_year/` – `frame_year.py` (selection, split, samples), `score_year.py` (loss cells per year inside each outline), `summarise_year.py`, settings.
- `code/builtup/` – `fetch_buildings.py`, `frame_bld.py` (blocks, strata, samples), `score_bld.py`, `summarise_bld.py`, settings.
- `code/crop_grass_100m/` – `clip_map.py`, `sample_lc100.py` (class at the parcel's centre point), `pair_maps.py`, settings. The summary is made with `code/crop_grass/summarise_cg.py`, unchanged.
- `code/tree_cover/` – `clip_map.py` (reads the tile index of the global file and fetches the Quebec window), `score_cover.py`, settings.
- `code/forest_type/` – `clip_map.py` (cuts the Quebec window out of the global file on Zenodo), `score_type.py`, settings. The plots come from `code/biomass/prep_plots.py`.
- `code/wetland/` – `frame_wet.py` (sample by size class, row 11 split), `fetch_wetlands.py`, `score_wet.py` (land cover classes inside each wetland), `summarise_wet.py`, settings.
- `code/crop_grass/` – `sample_wc.py` (land cover classes inside the row 10 parcels), `summarise_cg.py`, settings. The parcels come from `code/croptype/prep_parcels.py`.
- `code/elevation/` – `sample_dem.py` (lidar ground and map elevation at the row 5 plots), `summarise_dem.py`, settings. The plots come from `code/height/prep_plots.py`.
- `code/water10m/` – `score_water10.py` (10 m map inside the row 11 lakes), `compare.py` (pairs the two maps lake by lake), settings. Sample and summary code are those of `code/water/`.
- `code/water/` – `frame.py` (split of watershed groups, sample by size class), `fetch_lakes.py` (lake outlines from the provincial web service), `score_water.py` (map inside each lake and in a ring around it), `summarise_water.py`, settings.
- `code/croptype/` – `prep_parcels.py` (fixed random sample of declared parcels, crop classes from the HCAT3 code), `sample_map.py` (reads both maps inside each parcel), `summarise_crop.py`, settings.
- `code/biomass_change/` – `score_change.py` (map mean inside each harvest sector, before and after), `summarise_change.py`, settings. The sectors come from `code/loss/frame.py`.
- `code/biomass/` – `prep_plots.py` (per-plot biomass from the inventory file, development/test blocks), `sample_agb.py`, `summarise_agb.py`, settings.
- `code/forest2020/` – `prep_plots.py` (fixed random sample of survey polygons), `sample_gfc.py` (reads the map inside each polygon), `summarise_gfc.py`, settings.
- `code/loss/` – `frame.py` (harvest units from the yearly files), `score_loss.py`, `summarise_loss.py`, settings.
- `code/height/` – `prep_plots.py` (sheets and plots), `sample_height.py` (reads lidar and both maps), `file_years.py`, `summarise_height.py`, settings.
- `code/landcover/` – `prep_points.py` (fixed random sample), `sample_lc.py` (reads both maps), `summarise_lc.py`, settings with the legend mapping.
- `results/` – summary JSON and one row per fire or flood outline for every row of the scorecard. See `results/README.md`.
- `freeze/` – hashes of the frozen code, settings and input files.

The raw inputs are not included. They can be downloaded from the sources below.

## Data sources

- MODIS MCD64A1 v061: NASA LP DAAC; read through Microsoft Planetary Computer.
- GABAM 2021: Zenodo, doi:10.5281/zenodo.13684005 (CC BY 4.0). Long et al. 2019, Remote Sensing 11:489; Wei et al. 2021, Earth's Future 9:e2020EF001960.
- Canada 2023 burned area: Zenodo, doi:10.5281/zenodo.14630580 (CC BY 4.0). Zhang et al. 2025, Remote Sensing Letters 16(8):902–916.
- GABAM 2012 and 2013 (development only): Zenodo, doi:10.5281/zenodo.25370239 (CC BY 4.0).
- NOAA VIIRS Flood Mapping, 5-day global composites: NOAA JPSS open data on AWS.
- Hansen Global Forest Change v1.12 (loss year).
- British Columbia historical fire perimeters: Province of British Columbia, Open Government Licence – British Columbia.
- Recorded Flood Outlines: Environment Agency, Open Government Licence v3.0.
- ESA WorldCover 2020 v100 and 2021 v200 (CC BY 4.0), read from the ESA WorldCover bucket on AWS.
- British Columbia RESULTS – Openings (`WHSE_FOREST_VEGETATION.RSLT_OPENING_SVW`), Open Government Licence – British Columbia, read from the province's WFS on 2026-12-29 (rows 25, 26, 27 and 29).
- The Global 30m Forest Age Map (Natural vs. Planted Forest), Wang et al., Zenodo record 17636330, CC BY 4.0 (rows 29, 30 and 31; map tiles are not in this repository).
- BC Vegetation Resources Inventory 2025, rank 1 layer (`WHSE_FOREST_VEGETATION.VEG_COMP_LYR_R1_POLY`), Province of British Columbia, Open Government Licence – British Columbia, read 2027-01-01 (row 33; maps as in rows 5, 4 and 6, plus Hansen tree cover 2000).
- Quebec permanent sample plots (Placette-échantillon permanente), Gouvernement du Québec, CC BY 4.0, downloaded 2026-12-31 (row 32).
- British Columbia Forest Inventory Ground Plots – Public Access (`WHSE_FOREST_VEGETATION.ISMC_FOREST_INVENTORY_SITES_SV`), Open Government Licence – British Columbia, read from the province's WFS on 2026-12-29 (rows 28 and 30).
- Impact Observatory / Esri 10 m annual land use land cover (CC BY 4.0), read from AWS open data.
- Meta / WRI global canopy height maps (Tolan et al. 2024), read from the Data for Good bucket on AWS.
- GLAD global land cover and land use 2020 v2 (Potapov et al. 2022), University of Maryland.
- Hansen Global Forest Change v1.12 (Hansen et al. 2013), University of Maryland.
- Copernicus DEM GLO-30: European Space Agency / Airbus, free licence; read from the Copernicus DEM bucket on AWS. Produced using Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved.
- Lidar-derived terrain model (MNT): Government of Quebec, forest open data.
- Copernicus Global Land Service Land Cover 100 m, collection 3, epoch 2019: Zenodo, doi:10.5281/zenodo.3939050 (CC BY 4.0). Buchhorn et al. 2020.
- JRC Global Surface Water v1.4 (occurrence 1984–2021): European Commission, Joint Research Centre. Pekel et al. 2016, Nature 540:418–422.
- Freshwater Atlas lakes and wetlands: Province of British Columbia, Open Government Licence – British Columbia.
- Buildings – TRIM Enhanced Base Map (EBM): Province of British Columbia, listed as "Access Only" in the BC Data Catalogue. Not redistributed here.
- ESA WorldCereal 2021 products v100: Zenodo, doi:10.5281/zenodo.7875105 (CC BY 4.0). Van Tricht et al. 2023, Earth System Science Data 15:5491–5515.
- EuroCrops 2021 country files: Zenodo, doi:10.5281/zenodo.14094196 (CC BY-SA 4.0). Schneider et al. 2023, Scientific Data.
- ESA CCI Biomass v7.0 (Santoro and Cartus 2026), ESA Climate Change Initiative, free and open access; tiles from the CEDA Archive.
- Quebec fifth forest inventory temporary sample plots (PET5): Ministère des Ressources naturelles et des Forêts du Québec, forest open data.
- JRC Global Forest Cover 2020 V4: European Commission, Joint Research Centre (CC BY 4.0). Bourgoin et al. 2026, Earth System Science Data 18:1331–1365.
- Récolte et autres interventions sylvicoles (depuis 1976), layer INTERV_FORES_PROV: Ministère des Ressources naturelles et des Forêts du Québec, Données Québec (CC BY 4.0).
- RATF (Rapport d'activité technique et financier) 2019-20, 2021-22, 2022-23 (rows 6 and 9) and 2014-15 to 2024-25 except 2020-21 (row 21): Ministère des Ressources naturelles et des Forêts du Québec (CC BY 4.0).
- Lidar-derived canopy height model (MHC) and acquisition index: Government of Quebec, forest open data.
- LUCAS Copernicus 2018 and 2022: European Commission, Joint Research Centre (CC BY 4.0). d'Andrimont et al., Earth System Science Data.

## How this was made

- Published by Terravo. The work was done in a private repository; this repository holds the public copy of the code and results.
- The code was written and the scoring was run with an AI coding assistant (Claude Code), under the direction of Terravo's founder. The numbers come from the code and files in this repository and can be re-run from the public sources above.
- Freeze before scoring. In the private repository the freeze commit of each row precedes the commit of its test result (times in UTC):

| Row | Freeze commit | Test result commit |
|---|---|---|
| 1 | `79710ba`, 2026-12-21 17:49 | `f5605a2`, 2026-12-21 18:56 |
| 2 | `e9d1456`, 2026-12-21 21:26 | `fe2c8fa`, 2026-12-21 21:31 |
| 3 | `609f40e`, 2026-12-21 22:57 | `477d2c5`, 2026-12-21 23:02 |
| 4 | `4359dc6`, 2026-12-22 00:49 | `409c647`, 2026-12-22 00:54 |
| 5 | `eeec9a9`, 2026-12-22 01:31 | `cc31b03`, 2026-12-22 01:37 |
| 6 | `78282a3`, 2026-12-22 02:48 | `ffa671d`, 2026-12-22 02:49 |
| 7 | `19ac88f`, 2026-12-22 11:31 | `50a3765`, 2026-12-22 11:37 |
| 8 | `09e1aa7`, 2026-12-22 13:49 | `a005317`, 2026-12-22 13:51 |
| 9 | `0044f27`, 2026-12-22 15:09 | `4c3cc14`, 2026-12-22 15:11 |
| 10 | `46763f5`, 2026-12-22 16:21 | `dd05cef`, 2026-12-22 16:23 |
| 11 | `ac69d42`, 2026-12-22 19:27 | `89e1e75`, 2026-12-22 19:29 |
| 12 | `ef95b77`, 2026-12-23 04:29 | `ff4501f`, 2026-12-23 04:38 |
| 13 | `26d7bed`, 2026-12-23 06:56; input table hash added in `8a2e445`, 2026-12-23 06:56 | `20a8ab9`, 2026-12-23 07:01 |
| 14 | `e14bab4`, 2026-12-23 07:24; repeated after the reader fix in `4e3417c`, 2026-12-23 07:33 | `2e3f78a`, 2026-12-23 07:53 |
| 15 | `36d4b15`, 2026-12-23 10:02 | `e4c0e3e`, 2026-12-23 10:08 |
| 16 | `8a756ee`, 2026-12-23 15:20 | `0f8b614`, 2026-12-23 15:21 |
| 17 | `ff8c2d3`, 2026-12-26 21:25 | `bbcb7bb`, 2026-12-26 21:26 |
| 18 | `6d26ae1`, 2026-12-27 06:53 | `85d89ed`, 2026-12-27 06:54 |
| 19 | `c880cb5`, 2026-12-27 07:02 | `4bfa952`, 2026-12-27 07:05 |
| 20 | `9b5fcf2`, 2026-12-27 12:54 | `0807dcb`, 2026-12-27 12:55 |
| 21 | `a625876`, 2026-12-27 17:05 | `5ce6e3c`, 2026-12-27 17:05 |
| 22 | `735522d`, 2026-12-27 17:56 | `5697993`, 2026-12-27 18:01 |
| 23 | `2bf4074`, 2026-12-27 18:24 | `cb7086b`, 2026-12-27 18:25 |
| 24 | `6ad87ae`, 2026-12-27 18:32 | `4560060`, 2026-12-27 18:37 |
| 25 | `5f4ca69`, 2026-12-29 16:48 | `e214b39`, 2026-12-29 16:49 |
| 26 | `88f9594`, 2026-12-29 21:22 | `1592cc5`, 2026-12-29 21:29 |
| 27 | `8819648`, 2026-12-29 21:44 | `6e75b0d`, 2026-12-29 21:53 |
| 28 | `ea125bc`, 2026-12-29 22:09 | `c0d238c`, 2026-12-29 22:17 |
| 29 | `92c8e40`, 2026-12-29 23:18 (reader fix `ae07776`, 23:18) | `7585a93`, 2026-12-29 23:20 |
| 30 | `fac795f`, 2026-12-30 03:10 | `9f6b8f3`, 2026-12-30 03:12 |
| 31 | `f1166fe`, 2026-12-30 09:09 | `e8b996a`, 2026-12-30 09:11 |
| 32 | `d7b0b5b`, 2026-12-31 08:47 | `56a3075`, 2026-12-31 08:48 |
| 33 | `27fb524`, 2027-01-01 11:53 | `288540b`, 2027-01-01 11:56 |

  These hashes cannot be checked from outside. What can be checked is that the frozen file hashes in `freeze/` match the files in `code/`.

## Licence

- Code (`code/`): MIT, see `LICENSE`.
- Text and result tables (this README, `results/`, `freeze/`): CC BY 4.0, see `LICENSE-CC-BY-4.0.md`.
- The result tables contain identifiers and attributes from the British Columbia fire perimeter data, the British Columbia Freshwater Atlas, the British Columbia RESULTS openings, the British Columbia forest inventory ground plots and the Environment Agency Recorded Flood Outlines, used under their open government licences (see Data sources).
- `results/row10_croptype/test_sampled.csv`, `results/row14_crop_grass/test_sampled.csv` and `results/row18_crop_grass_100m/test_sampled.csv` are derived from EuroCrops (declared crop, area and a point per sampled parcel) and are shared under CC BY-SA 4.0, the licence of that dataset.
