# ECO346 Assignment 3: Mapping Remittances Across the World

| | |
|---|---|
| **Course** | Data Visualization Techniques for Economists (ECO346), Section B, Fall 2026 |
| **Student** | Abdul Muqeet, FA24-BED-004 |
| **Language** | Python (pandas, geopandas, matplotlib) |
| **Indicator** | Personal remittances received (% of GDP), World Bank WDI `BX.TRF.PWKR.DT.GD.ZS` |
| **Focus country** | k = ((4 − 1) mod 217) + 1 = **4**, the 4th row of `countries.csv`: **Albania (ALB)** |

## Repository structure

```
ECO346-A3-FA24-BED-004/
├── README.md             written answers (this file)
├── requirements.txt
├── code/
│   ├── 00_setup.py       reads all files from the course repo, cleans and joins the data, shared palette/helpers
│   ├── 01_Q1.py          Question 1: cleaning, joins, anti-joins, focus country, Equal Earth map
│   ├── 02_Q2.py          Question 2: continent area shares, Mercator vs Equal Earth
│   ├── 03_Q3.py          Question 3: change 2013 to 2023, diverging map
│   └── 04_bonus.py       Bonus: Dorling cartogram
└── figures/
    ├── fig_q1.svg
    ├── fig_q2.svg
    ├── fig_q3.svg
    └── fig_bonus.svg
```

## How to run

```bash
pip install -r requirements.txt
for f in 00_setup 01_Q1 02_Q2 03_Q3 04_bonus; do python code/$f.py; done
```

Every file is read directly from the course repository (no local copies). Each script prints its numbers to the console and saves its figure to `figures/`.

## Summary of reported numbers

| Item | Value |
|---|---|
| Economies after removing aggregates | **217** |
| Economies with a 2023 value | **174** |
| Map units with a value: `ISO_A3` / `ISO_A3_EH` / `ADM0_A3` | **141 / 143 / 142** (of 177) |
| Best key | `ISO_A3_EH` |
| Recovered map unit | Kosovo (`KOS` recoded to `XKX`) |
| Final map units with a value | **144** of 177 |
| Focus country, Albania: 2023 value | **8.66 % of GDP**; has a map unit: **yes** |
| Countries on the map with a 2013 to 2023 change | **141** |
| Of which show a fall | **57** (84 show a rise) |
| Largest rise | **Nicaragua, +16.34 pp** (9.85 to 26.18) |
| Largest fall | **Armenia, −13.32 pp** (19.71 to 6.40) |
| Albania, change 2013 to 2023 | **−1.32 pp** (9.99 to 8.66) |

---

## Question 1: From a raw World Bank file to a world map

### 1.1 Reading, reshaping and cleaning

The raw file has four note lines above the column names and one column per year (1960 to 2025). I skipped the notes, reshaped it to one row per country-year, and joined it to the metadata file on `Country Code`. Aggregates have no Region, so dropping rows without a Region removes them.

- Join check: **265 of 266** codes matched the metadata. The one miss is `INX` (not classified), so no country was lost silently.
- Aggregates removed: **49**.
- **Economies remaining: 217. Economies with a 2023 value: 174.**

### 1.2 Joining the 2023 values to the map, once per key

| Join key | Map units (of 177) receiving a value |
|---|---|
| `ISO_A3` | 141 |
| `ISO_A3_EH` | **143** (best) |
| `ADM0_A3` | 142 |

### 1.3 Anti-joins and the recode

Using `ISO_A3_EH`: **34** map units have no value, and **31** economies with a 2023 value have no map unit (mostly micro-states such as Malta, Maldives, Hong Kong and Aruba). One unit can be recovered: **Kosovo** is stored as `-99` in `ISO_A3_EH` (its `ADM0_A3` is `KOS`), while the World Bank uses `XKX`. After recoding, **144 of 177 map units have a value**.

**Why `ISO_A3` misses two large countries, and why many units still have no value (77 words):**
Natural Earth stores `-99` as the `ISO_A3` code of France and Norway, because their overseas territories complicate the code, so these two never join. Kosovo, Northern Cyprus and Somaliland also hold `-99`. Many units stay empty for two reasons. The World Bank has no 2023 figure for 26 countries (for example Cuba, Iran, Vietnam, Afghanistan and Libya), and seven map units are not in the World Bank file at all (Taiwan, Western Sahara and Antarctica, among others).

### 1.4 Focus country

**Albania (ALB)**, k = 4. Its 2023 value is **8.66 % of GDP**, and it **has a map unit** after the join.

### 1.5 Map

![Remittances 2023, Equal Earth](figures/fig_q1.svg)

Equal Earth (EPSG:8857), Antarctica excluded, sequential YlGnBu classes, gray = no data.

---

## Question 2: Projections change what a map says

### 2.1 Share of total area by continent (Antarctica excluded), %

| Continent | Web Mercator (EPSG:3857) | Equal Earth (EPSG:8857) |
|---|---:|---:|
| Asia | 14.4 | 23.1 |
| Africa | 10.2 | 22.2 |
| North America | 34.6 | 18.1 |
| Europe | 31.1 | 17.1 |
| South America | 6.4 | 13.2 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |

Natural Earth places Russia in Europe.

### 2.2 Web Mercator beside Equal Earth

![Mercator vs Equal Earth](figures/fig_q2.svg)

### 2.3 Which projection a choropleth should use (71 words)

A choropleth should use an equal-area projection such as Equal Earth, because readers judge importance by how much area is coloured. In Web Mercator, Africa gets only 10.2% of the world's area and Europe 31.1%. In Equal Earth, Africa gets 22.2% and Europe 17.1%. Mercator shrinks tropical regions and inflates high-latitude ones, so northern places look more dominant than they are. Equal Earth keeps shares true, so colour patches compare fairly.

---

## Question 3: Mapping change

### 3.1 Change in remittances, 2023 minus 2013 (percentage points of GDP)

| Measure | Result |
|---|---|
| Countries on the map with a change (value in both years) | **141** (167 economies in the World Bank file; the rest have no map unit) |
| Countries showing a fall | **57** (84 show a rise) |
| Largest rise | **Nicaragua, +16.34 pp** (9.85 in 2013 to 26.18 in 2023) |
| Largest fall | **Armenia, −13.32 pp** (19.71 in 2013 to 6.40 in 2023) |
| Focus country, Albania | **−1.32 pp** (9.99 to 8.66) |

### 3.2 Map of the change

![Change in remittances 2013 to 2023](figures/fig_q3.svg)

Diverging RdBu scale: red = fall, blue = rise, midpoint 0, limits ±20 pp (same length on both sides). Equal Earth projection, gray = no data.

### 3.3 Why the midpoint must be zero (73 words)

Zero is the real dividing line between a rise and a fall, so the neutral colour must sit exactly there, with blue meaning gain and red meaning loss. If the two sides have different lengths, the same colour intensity stands for different amounts on each side, and the neutral colour drifts away from zero. Countries with no change would look like small rises or falls, and equal-sized rises and falls would look unequal.

---

## Bonus: Dorling cartogram

![Dorling cartogram](figures/fig_bonus.svg)

Each country is a circle with area proportional to its 2023 population (`wdi_multi.csv`), coloured by 2023 remittances with the Q1 palette. `cartogram_dorling()` is R-only, so the algorithm is coded by hand in Python: circles start at country centroids in Equal Earth and overlaps are pushed apart. 170 map units are drawn, 26 of them gray (no value).

**What it shows that the Q1 map hides (65 words):**
The Q1 map lets large, thinly populated countries (Russia, Canada, Australia) dominate. The cartogram shows where people live. India, Pakistan, Bangladesh and Nigeria are big circles with moderate dependence (3 to 8% of GDP), while China and the USA are big circles in the lowest class. The most dependent countries (Tajikistan, Nepal, Nicaragua, Honduras) are small in population, so the Q1 map exaggerates their weight.

---

*Data: World Bank WDI indicator BX.TRF.PWKR.DT.GD.ZS; Natural Earth 1:110m. Both read from the course repository `rafi-amiruddin/DVTE`.*
