# Spatial GroupKFold Decision — Evidence-Based Report

## 1. Scope
This document records the Phase 2, Step 2 diagnostics on spatial grouping candidates
(`sensor_node_id`, `field_zone`, and rounded coordinates) and decides whether a
reliable spatial GroupKFold can be used for Phase 3/4.

## 2. Quantitative Evidence

### 2.1 Cardinality and observations
- Total observations: 15,000
- Distinct `sensor_node_id`: 30
- Distinct `field_zone`: 5
- Observations per sensor: min = 453, median = 492, max = 553

### 2.2 Sensor-to-zone mapping
- Sensors visiting all 5 zones: **30 / 30 (100%)**
- Sensors visiting more than one zone: **30 / 30 (100%)**
- Every sensor appears in every `field_zone` (~100 obs per sensor-zone cell).
- The sensor × zone matrix is **fully crossed (30 × 5 = 150 combinations)**.

### 2.3 Coordinate stability within a sensor
- Across all sensors, the unique coordinate-pair ratio (`unique (lat,lon) / n_obs`) ranges
  from **1.0000 to 1.0000** (near 1.00).
- Each sensor has ~500 observations with ~500 distinct (latitude, longitude) pairs; `lat_std` and
  `lon_std` are substantial for every sensor.
- Therefore **one sensor ID does NOT map to one stable physical location**; coordinates vary on
  nearly every observation.

### 2.4 Geographical overlap between sensors
- Pairwise bounding-box overlap between sensors: **435 / 435 pairs (100.00%)**.
- At ~11 km grid (0.1°): 475 cells, with cells containing up to **29 sensors**
  and **5 zones**.
- At ~1.1 km grid (0.01°): 12683 cells for 15,000 observations (near 1 observation per cell),
  confirming coordinates behave as per-row noise rather than stable spatial identifiers.

## 3. Candidate-by-Candidate Evaluation

| Candidate | What it actually separates | Verdict |
|---|---|---|
| `field_zone` (5 groups) | Zone label only; every sensor appears in every zone | **Not unseen-location**; GroupKFold by zone leaves all sensors in train and validation |
| `sensor_node_id` (30 groups) | Unseen sensor/device; all zones remain present in training via other sensors | **Not unseen-location**; tests unseen-device generalization only |
| Rounded coordinates (0.1° / 0.01°) | Arbitrary grid cells with mixed sensors and zones, or near-unique per-row noise | **Invalid**; fabricating spatial groups is prohibited by the workflow |

## 4. Decision

**A reliable "unseen-location" spatial GroupKFold is NOT valid on this dataset.**
Reasons:
1. All 30 sensors appear in all 5 zones (fully crossed); splitting by `field_zone` cannot guarantee
   unseen sensors or unseen physical stations in validation.
2. One sensor ID does not correspond to one stable physical location; `latitude` and `longitude`
   vary on nearly every row and overlap heavily across sensors.
3. Rounded coordinates do not form independent spatial groups (they either mix all sensors/zones
   or produce near-unique per-row cells).

**Action for Phase 3 / Step 8 & Phase 4 / Step 11:**
- Do **not** fabricate spatial groups from coordinates.
- Document spatial generalization as **not evaluable as unseen-location** on this dataset.
- If spatial group splits are still reported under Step 11, they must be explicitly labelled as
  **"unseen-device (`sensor_node_id`)"** and **"unseen-zone (`field_zone`)"** stress tests, not as
  unseen-location generalization.
- The primary target-oriented evaluation remains **TimeSeriesSplit** (temporal validation with
  `gap = 48` rows, verified in Step 1).



## Phase 3, Step 8 — Formal Decision (Rule 27 invoked)

### Re-check on DEVELOPMENT partition (11,952 rows)
- Distinct sensors: 30 | Distinct zones: 5
- Sensors visiting more than one zone: **30 / 30**
- Per-sensor coordinate unique ratio: **1.0000 – 1.0000**
- Sensors per zone (min / max): 30 / 30

### Verdict
**reliable_location_groups_exist = False**

Because:
1. Every sensor appears in every zone (fully crossed sensor × zone matrix), a
   `GroupKFold` on `field_zone` cannot guarantee unseen sensors in validation,
   and a `GroupKFold` on `sensor_node_id` cannot guarantee unseen zones.
2. Coordinates vary on virtually every row (unique ratio ≈ 1.0000 per sensor),
   so neither a sensor ID nor a rounded coordinate defines a stable physical site.
3. Rounded-coordinate grids mix multiple sensors/zones per cell (or produce
   near-unique per-row noise), so they do not form independent spatial groups.

### Action
- Per Rule 27 ("do not fabricate spatial groups"), **spatial GroupKFold is NOT RUN**.
- **`splits_spatial.csv` and `splits_spatial.json` are intentionally NOT generated**
  (marked "(if applicable)" in the Step-8 table).
- Diagnostics and justification are recorded here and in
  `spatial_diagnostics.csv`; `spatial_cv_config.json` records status = "NOT_RUN".
- The **primary target-oriented validation remains `TimeSeriesSplit (gap=48)`**,
  and the **random reference remains `StratifiedKFold (10×3)`**; both are built
  strictly inside Development in Steps 6 and 7.
