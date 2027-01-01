# What a public map can and cannot confirm, by kind of claim

This page regroups the rows of the scorecard (see `README.md`) by the kind of statement a land or carbon project makes. **Nothing here was newly measured**: every number is copied from a row, and the conditions of that row (region, size of the objects, limits of the record) come with it.

**The "verdict" column is our judgement, not the result of a rule set in advance.**
- **usable** – the map largely agreed with the government record.
- **conditional** – it agreed only under a stated condition.
- **not usable** – it did no better than a constant guess, or pointed the wrong way.

Almost every row is from Canada (Quebec, British Columbia) or Europe. Nothing was measured in the tropics, in Asian rice fields or on peatland. This is research, not a claim about the performance of any product.

## 1. "This is forest / this is not forest"

| Claim | Map tested | Result | Verdict | Watch out for |
|---|---|---|---|---|
| It was forest at the reference date | JRC Global Forest Cover 2020 (10 m) | 94% of field-surveyed forest called forest; 2.3% of non-forest called forest (row 7) | usable | Forest under 5 m: only 62%. 21% of shrubland called forest. Europe only. |
| These are trees, not shrubs (or the reverse) | GLAD height 2020, Hansen tree cover 2000, ESA WorldCover 2021 | 76%, 81% and 68% of tall shrub called tree (row 33) | not usable | GLAD and Hansen agree on "tree" at 70% of tall shrub points. British Columbia only. |
| These are trees, not shrubs (or the reverse) | Meta / WRI canopy height (1 m) | 35% of tall shrub and 86% of trees of 5 m or more called tree (row 33) | conditional | Image dates differ from place to place: check the date. |
| It is farmland, not forest | same | 1 of 2,585 cropland sites called forest (row 7) | usable | Orchards and shrubland are weaker. |
| Tree cover is x% | Copernicus LC100 tree cover fraction (100 m) | Almost every forest gets more than 80%; class agreement 41%, below the constant guess of 46% (row 17) | not usable | "30% or more" is right (99.8%); differences above that are not resolved. |
| It is conifer / broadleaf forest | Copernicus LC100 forest type (100 m) | Conifer and broadleaf swapped in 1.2%; three classes with "mixed": 64% (row 16) | conditional | Right for pure stands; the map overuses "mixed". |

## 2. "It was cut then / it was not cut"

| Claim | Map tested | Result | Verdict | Watch out for |
|---|---|---|---|---|
| A clearcut happened in this period | Hansen Global Forest Change loss (30 m) | 97% of clearcuts flagged (row 6) | usable | Flagged means 10% of the area; it is not the amount cut. |
| No harvest happened in this period | same | Partial cuts 70%, commercial thinning 50% flagged (row 6) | conditional | **No flag is not evidence of no harvest.** Half of the lighter cuts are missing. |
| It was cut in year X | same | Same year as the cut 73% (Quebec); same or next year 92–98% (rows 21, 25) | conditional | 90–92% of cuts made in October–December are dated to the next year. **Do not use the map year as is for a 31 December cut-off.** The map dates a cut earlier than the record in 2–7.5%. |
| Nothing was cut after the cut-off date (e.g. 2020-12-31) | same | as above | conditional | The map's "2021 loss" contains cuts of autumn 2020. The map's "2020 loss" is almost all 2020 or earlier. |
| Cut in the last few years? (from one land cover map) | ESA WorldCover 2021 (10 m) | 57–81% of ground cut 1–3 years before still called tree (rows 22, 26) | not usable | One such map does not find recent cuts. |
| The same, from a yearly series made with one method | Impact Observatory 2017–2023 (10 m) | 88% of clearcuts leave the tree class in the year of the cut or the next; false alarms before the cut 2% (row 27) | usable | One region, clearcuts only. Second-half cuts show the next year. |
| Subtract two yearly maps to find the cuts of that year | ESA WorldCover 2020 − 2021 | Only 24% of the cuts made between the maps show; cuts 3–8 years old show as "new loss" in 27–37% (row 24) | not usable | False alarms in uncut forest are low (1–2%). The errors sit on regrowing ground. |

## 3. "This forest is x years old / it grew back then"

| Claim | Map tested | Result | Verdict | Watch out for |
|---|---|---|---|---|
| Young forest, x years after a cut | Global 30 m Forest Age Map | Age matches the cut 57%; cuts of the last two years 92% (row 29) | conditional | 19% of cuts are not seen and called old forest. 4–17 years after a cut more than half of the cells have no age. |
| Old forest, more than 40 years | same | 79% of stands 45+ years old on the ground called old; 18% called younger (row 30) | conditional | Tree age is not years since disturbance: a partial cut or insects make a stand look young. |
| Forest x years after a fire | same | Inside fire perimeters the age matches the fire year at 20% of points (row 31) | not usable | Not an error rate (not everything inside a perimeter burned). Still, the age after fire is hard to confirm with this map. |
| The cut area is forest again | ESA WorldCover 2021 (10 m) | Lowest share called tree 6–8 years after the cut (24–42%); 55–84% after 15 years (rows 22, 26) | conditional | Cannot tell a 15-year-old stand from uncut forest. |

## 4. "It holds x tonnes of carbon / it gained or lost that much"

| Claim | Map tested | Result | Verdict | Watch out for |
|---|---|---|---|---|
| Biomass is x t/ha | ESA CCI Biomass (100 m) | Field mean 110, map mean 182 Mg/ha; error 80, more than twice that of writing the mean (34) (row 8) | not usable | Read 1.7 times too heavy in southern Quebec; worse in low stands. |
| Harvest removed x of the biomass | same | Map value falls by only 34% after a clearcut (row 9) | not usable | The direction is seen (79% of clearcuts fall by more than 20%), the size is not. |
| Trees are x m tall | Meta / WRI and GLAD height maps | Error 5.0–5.7 m against lidar, about 5 m too low (row 5); 6.0–6.9 m against ground measurements, no better than writing the mean (row 28) | not usable | Separates forest from non-forest; does not resolve height differences inside mature forest. |
| The forest grew and gained x of biomass | same (difference of two years) | Rank correlation 0.18 with the change of basal area on the ground; stands that grew and stands that stayed the same get the same rise; 48% of stands that lost get a rise (row 32) | not usable | Units (basal area against biomass) and periods differ. Newly planted ground not measured. |
| Ground elevation under forest | Copernicus DEM GLO-30 | 4.4 m too high in forest; within 0.3 m on open ground (row 13) | conditional | In forest it sees the middle of the trees, not the ground. |

Row 32 was added after this page was first written. Growth on newly planted ground, starting from zero, is still not measured.

## 5. "It burned / it flooded / there is water"

| Claim | Map tested | Result | Verdict | Watch out for |
|---|---|---|---|---|
| A fire happened (100 ha or more) | MODIS MCD64A1, GABAM, Canada 2023 | 56–81% of recorded fires flagged (rows 1, 2) | conditional | 94–98% above 1,000 ha, 2–43% below 100 ha. The 30 m maps mark less than half of the recorded area. A distributed copy can lack months. |
| No fire happened | same | as above | conditional | Small fires are not in the maps. |
| A flood happened (100 ha or more) | NOAA VIIRS flood map | 90% of recorded large floods flagged (row 3) | conditional | 43% of the flagged records were also flagged a year earlier: a flag is not the event. |
| There is a lake or pond | JRC Global Surface Water (30 m), ESA WorldCover (10 m) | 74% and 88% of lakes of 1 ha or more (rows 11, 12) | conditional | Breaks down below 5 ha (30 m) and below 1 ha (10 m). |
| It is wetland | ESA WorldCover (10 m) | 2.7% of inventory wetlands in the wetland class (row 15) | not usable | The map's class is herbaceous wetland only; treed wetland comes out as forest. |

## 6. "This was planted / this is that kind of land"

| Claim | Map tested | Result | Verdict | Watch out for |
|---|---|---|---|---|
| Maize / winter cereals were grown | ESA WorldCereal (10 m) | 93% and 92% found; 0.3–0.4% false (row 10) | usable | European fields of 1 ha or more; the record is not fully independent of the map's training data. Rice not measured. |
| It is cropland | ESA WorldCover (10 m) / LC100 (100 m) | 96% / 90% (rows 14, 18) | usable | |
| It is grassland | ESA WorldCover (10 m) | 86% (row 14) | conditional | Fodder crops and fallow split half and half; 78–96% by country. |
| It is grassland | Copernicus LC100 (100 m) | 8% (row 18) | not usable | A class of the same name means different land in different maps: change the map and the grassland area changes wholesale. |
| Land cover is class X (many classes) | ESA WorldCover / Impact Observatory (10 m) | 69% / 59% agreement with a field survey (row 4) | conditional | Weak for grassland and shrub; breaks down under 500 m². |
| There is a building | ESA WorldCover (10 m) | 86% of outlined buildings, 36% of small ones (row 19) | conditional | 97% inside built-up areas, 50% for isolated buildings. |

## 7. What repeated across the rows

1. **Kind is seen, amount is not.** Forest or field or maize: above 90%. Tonnes, metres, percent: no better than writing the mean.
2. **A large change is seen right after it; ground a few years on is not.** Clearcuts and large fires are caught. Ground cut some years ago is forest in one map and not in another.
3. **No flag does not mean it did not happen.** Thinning, small fires, small ponds and treed wetland are not in the maps.
4. **"When" slips by a year.** Autumn cuts are dated to the next year.
5. **Change the map and the answer changes.** Grassland (86% against 8%), freshly cut ground (63% against 16% called tree). A number without the name of its map cannot be compared.
6. **Development and test numbers differed in several rows.** A number fitted once is not a score.

## 8. Blanks (not measured)

| Blank | Why it matters | What blocks it |
|---|---|---|
| Tropical forest (harvest, forest maps, biomass) | Most forest carbon projects and most EUDR commodities are tropical | No open record independent of satellites found yet |
| Growth on newly planted ground | The central claim of planting projects; row 32 covers standing forest only | Needs an open record with the planting year and later measurements |
| Rice fields and water management | Methane projects | No open parcel-level record found |
| Peatland, mangrove, saltmarsh | Blue carbon and peat projects | No open record obtained |
| How severely a fire burned | Needed to turn row 31 into an error rate | The British Columbia severity record is not openly licensed |
| Inside against outside a project boundary (additionality, leakage) | The central questions of an audit | Needs project documents, not a map score |
