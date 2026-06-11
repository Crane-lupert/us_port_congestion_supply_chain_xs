# U75 Phase 0 Day-2 Step 1a evidence audit — NOAA Marine Cadastre US port AIS coverage probe

**작성일**: 2026-06-07
**Source-of-truth**: `<internal>/meta-harness/audits/2026-06-07-U75-autopilot-prompt.txt` §STEP 1 sub-gate 1a
**Repo**: `<internal>/us_port_congestion_supply_chain_xs/`
**Scope**: Day-2 Step 1a only — NOAA Marine Cadastre US 200-port AIS coverage 2014-2024 floor verification. Sub-gates 1b (event count) + 1c (firm-port mapping) DEFERRED to Day 2-3 multi-day data probe.
**Predecessor**: `audits/2026-06-07-U75-day1-evidence-audit.md` (Day-1 5/6 PASS + Bai-Li 1e PARTIAL via Option B override)

---

## §0 Verdict summary

| Probe | Status | Evidence | Notes |
|---|---|---|---|
| 1a(i) WPI ≥200 US ports indexed | **PASS** | 666 US ports in NGA/HDX WPI shapefile | well above 200 floor; CC0 public domain |
| 1a(ii) NOAA AIS daily-CSV schema viable | **PASS** | `AIS_2024_01_01.csv` head + 7.3M rows/day | standard 17-field schema (MMSI/Lat/Lon/SOG/...) |
| 1a(iii) Spatial-join AIS × WPI sanity | **PASS** | 362/666 US ports touched on 1-day 2024-01-01 sample | 36.4% rows port-proximal (≤0.05°); 89.4% stopped (SOG<1) |
| 1a(iv) Calendar coverage 2015-2024 daily | **PASS** | 3,653 / 3,653 daily-file availability (dir-listing index) | 100.0% — well above 80% floor |
| 1a(v) 2014 format heterogeneity | **DECISION FLAG** | 2014 = monthly-by-UTM-zone .gdb (not daily CSV) | 18 US-area zones × 12 months × 100% coverage, but different schema |

**Composite Step 1a verdict**: **4 PASS + 1 DECISION FLAG** (2014 format heterogeneity; not a HARD KILL but requires period-window design choice).

---

## §1 1a(i) NGA World Port Index US-flagged port count

### 1.1 Source identification

- **Primary source**: NGA Maritime Safety Information (msi.nga.mil/Publications/WPI) — direct download returned 403 to scripted requests.
- **CC0 mirror (used)**: HDX (Humanitarian Data Exchange) — package `world-port-index` (id `3f976f27-2566-4ea7-b29e-7fc6ebc90aab`).
  - Direct: `https://data.humdata.org/dataset/3f976f27-2566-4ea7-b29e-7fc6ebc90aab/resource/060abaf3-8c9f-4df4-b7e3-5335a15c6247/download/world_port_index.zip`
  - License: `other-pd-nr` (Public Domain / No restrictions, CC0).
  - HDX last_modified: 2025-04-08; underlying WPI vintage: 2017-03-28 (file timestamps inside ZIP).
- **Format**: ESRI Shapefile (`WPI.shp/.shx/.dbf/.prj/.cpg/.sbn/.sbx`), 603 KB ZIP / 65 MB extracted.
- **Projection**: WGS84 GCS (`GCS_WGS_1984`), point geometry, 78 fields.

### 1.2 US port extraction

- pyshp 가 설치되어 있어 stream-parsed (no GeoPandas dependency).
- Filter: `COUNTRY == 'US'` field-3 exact match.
- **US port total: 666** (well above ≥200 floor).
- Saved → `data/wpi_us/wpi_us_ports.csv` (INDEX_NO, REGION_NO, PORT_NAME, LATITUDE, LONGITUDE, HARBORSIZE, HARBORTYPE).
- Lat range: 19.08 N (Honuapo HI) — 71.28 N (Alaska); Lon range: -176.6 (Hawaii/Aleutians) to +179.3 (Aleutian east).
- HARBORSIZE distribution: **V**(very small) 475 / **S**(small) 132 / **M**(medium) 38 / **L**(large) 21.
  - L+M+S commercial-grade subset: **191** (just below 200 floor if filtering to non-V harbors).
  - **Step 2 design note**: port universe selection (all 666 vs L+M+S=191 vs custom NOAA principal-ports filter) defers to signal construction step. Sub-gate 1a per autopilot literal = "200 US ports indexed" → 666 PASS unambiguously.

### 1.3 Region distribution (top 8 REGION_NO)

| REGION_NO | Ports | Likely region (cross-ref WPI codebook) |
|---|---|---|
| 6585 | 197 | US Atlantic / Northeast |
| 16000 | 129 | US Pacific Northwest |
| 19080 | 98 | US Gulf |
| 8650 | 58 | US Pacific Southwest |
| 4570 | 46 | US Atlantic / Southeast |
| 20185 | 30 | US Caribbean territories |
| 56050 | 24 | US Pacific islands (Hawaii) |
| 5230 | 21 | US Atlantic / mid |

Geographic spread covers all major US coasts. PASS.

---

## §2 1a(ii) NOAA Marine Cadastre AIS daily-CSV schema viability

### 2.1 Sample file

- `data/raw_sample/AIS_2024_01_01.zip` (290,340,871 bytes = 277 MB; committed in `d7b5dd7` Day-1)
- Inside: `AIS_2024_01_01.csv`, 807,493,177 bytes uncompressed.

### 2.2 Schema (header + 2 sample rows)

```
MMSI,BaseDateTime,LAT,LON,SOG,COG,Heading,VesselName,IMO,CallSign,VesselType,Status,Length,Width,Draft,Cargo,TransceiverClass
338075892,2024-01-01T00:00:03,43.65322,-70.25298,0.0,358.8,511.0,PILOT BOAT SPRING PT,,WDB8945,90,0,0,0,0.0,90,A
367669550,2024-01-01T00:00:04,46.20031,-123.38573,0.0,281.9,141.0,ALASKA CHALLENGER,IMO7938024,WDH9586,30,15,30,8,0.0,30,A
```

17 fields, standard NOAA Marine Cadastre AIS broadcast point schema. Y1-sister identical (close-report §5 inheritance baseline).

### 2.3 Row count

- **7,296,275 rows / day** (streamed via `zipfile.ZipFile` + `csv.DictReader`).
- Average sustained throughput in streaming spatial-join: ~94k rows/sec on Win10 single-thread Python 3 → full day processed in ~78 seconds.

---

## §3 1a(iii) Spatial-join AIS × WPI US ports sanity

### 3.1 Method

- WPI US 666 ports loaded into 0.5° grid index (defaultdict).
- AIS streaming pass over `AIS_2024_01_01.csv`.
- For each AIS row, find nearest WPI US port within 0.05° (~5.5 km equator, ~4 km @ 40°N) squared-Euclidean in lat-lon space.
- Aggregate: per-port row count, stopped-vessel proxy (SOG<1.0).

### 3.2 Results (single day 2024-01-01)

| Metric | Value | Interpretation |
|---|---|---|
| Total AIS rows | 7,296,275 | full-day US AIS stream |
| Within 0.05° of any US WPI port | 2,656,607 (36.41%) | port-proximal activity |
| Of port-proximal, SOG < 1.0 (stopped/anchored) | 2,375,836 (89.4%) | dwell/queue/berth proxy |
| Distinct US ports touched | 362 / 666 (54.4%) | port-call density signal viability |
| Pipeline elapsed (single thread) | ~78 sec | tractable for daily aggregation |

### 3.3 Top 15 ports by 1-day AIS row count

| Port | Size | Lat / Lon | Rows |
|---|---|---|---:|
| SAN DIEGO | M | 32.717, -117.183 | 107,580 |
| MIAMI | S | 25.783, -80.183 | 85,426 |
| SEATTLE | L | 47.600, -122.333 | 82,328 |
| LOS ANGELES | L | 33.750, -118.250 | 75,406 |
| PORT EVERGLADES | M | 26.100, -80.117 | 64,220 |
| GALVESTON | L | 29.317, -94.783 | 59,126 |
| HONOLULU | M | 21.300, -157.867 | 48,190 |
| PORT NECHES | S | 30.000, -93.950 | 47,560 |
| BAYTOWN | V | 29.733, -95.017 | 45,151 |
| ANACORTES | S | 48.517, -122.617 | 44,138 |
| DESTREHAN | V | 29.950, -90.367 | 43,387 |
| PORT ARANSAS | V | 27.833, -97.050 | 42,488 |
| BATON ROUGE | S | 30.450, -91.183 | 41,026 |
| CORPUS CHRISTI | M | 27.817, -97.400 | 40,133 |
| NEWPORT BEACH | V | 33.617, -117.900 | 39,971 |

Plausibility: top set includes major commercial container/bulk/cruise ports (LA, Seattle, Miami, Galveston, Corpus Christi) + Gulf petrochemical complexes (Port Neches, Baytown, Destrehan, Baton Rouge). No anomalies. PASS sanity.

### 3.4 Implications

- **5.5km radius is generous** (will pick up vessels in approach lanes + anchorages). Tightening to 0.02° (~2km) for port-call event triggers is a Step-2 calibration knob.
- **362 ports touched in just 1 day** strongly suggests ≥200 ports will have non-trivial activity across the full 11-year window — port-call density z-score signal (autopilot §2) construction is data-feasible.
- **SOG<1 89.4% of port-proximal** → queue / berth-dwell signal extractable from raw broadcasts without separate AIS-derived port-call denormalization vendor.

---

## §4 1a(iv) Calendar coverage 2015-2024 (daily-CSV format)

### 4.1 Method

- Fetched `https://coast.noaa.gov/htdata/CMSP/AISDataHandler/{YEAR}/` directory listing HTML for each year 2015-2024.
- Regex-counted `AIS_{YEAR}_MM_DD.zip` link patterns (deduplicated by (MM, DD)).

### 4.2 Result

| Year | Daily files | Calendar days | Coverage |
|---:|---:|---:|---:|
| 2015 | 365 | 365 | 100.0% |
| 2016 | 366 | 366 | 100.0% |
| 2017 | 365 | 365 | 100.0% |
| 2018 | 365 | 365 | 100.0% |
| 2019 | 365 | 365 | 100.0% |
| 2020 | 366 | 366 | 100.0% |
| 2021 | 365 | 365 | 100.0% |
| 2022 | 365 | 365 | 100.0% |
| 2023 | 365 | 365 | 100.0% |
| 2024 | 366 | 366 | 100.0% |
| **TOTAL** | **3,653** | **3,653** | **100.0%** |

Corroborated by 10 random spot-checks (Day-1 to Day-2 boundary) — all 10/10 returned HTTP 200 with 73-376 MB file size (none truncated).

**PASS ≥80% floor by wide margin.**

---

## §5 1a(v) 2014 format heterogeneity — DECISION FLAG

### 5.1 Finding

- **2014 directory exists** at `https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2014/` (HTTP 200, 13,891 bytes HTML index).
- **NO daily CSV files** for 2014: `AIS_2014_01_01.zip` → 404. The 2015+ daily-CSV pipeline cannot ingest 2014.
- **Format is monthly-by-UTM-zone file geodatabase**: pattern `Zone{N}_2014_{MM}.zip` (file geodatabase inside ZIP), e.g. `Zone10_2014_01.zip` = 795 MB.
- Total 2014 archive: 54 GB (per `ReadMe.txt` 2014-08-05 RPS Applied Science Associates).

### 5.2 2014 zone-month coverage (current probe)

- 216 distinct `Zone{N}_2014_{MM}.zip` cells across 18 UTM zones × 12 months.
- US main coastal zones (Pacific 9-11 / Gulf 14-16 / Atlantic 17-20 = 10 zones): **120/120 cells = 100% coverage**.
- Alaska zones (1-8): **96/96 cells = 100% coverage**.
- Format: ESRI file geodatabase (.gdb) inside zip — readable via GDAL/OGR or pyogrio, NOT plain CSV. Schema differs from 2015+ broadcast-point CSV (geodatabase has multiple feature classes: Broadcast, Vessel, AttributeAtoN, etc.).

### 5.3 DECISION FLAG — period window choice

Three options:

#### Option α: Drop 2014, set period_start = 2015-01-01
- Pipeline: single daily-CSV ingest path (2015-2024 = 10 years × ~3,653 days).
- Lock F US-data anti-pattern risk: **MINIMAL** (single format, single asof semantic).
- Loss: 1 year (~10% sample reduction); pre-Suez-2021 pre-Ever-Given pre-COVID-LA-LB baseline becomes 2015-2019 instead of 2014-2019.
- Carvalho 2021 QJE anchor period: 2011 Japan EQ — agnostic to U75 sample start.
- Pre-bootstrap review SoT Lock C schema 명시 period_start: 2014-01-01 → **schema revision needed**.

#### Option β: Include 2014 via dual-pipeline (CSV + gdb)
- Pipeline: 2014 monthly-zone .gdb → port-aggregation; 2015-2024 daily-CSV → port-aggregation; harmonize at per-port-per-week level.
- Lock F risk: **HIGH** (two formats, two asof semantics — exactly the Layer F deterministic-violation class). 2014 cells have monthly granularity which CANNOT be re-aggregated to daily without timestamp inside Broadcast feature class — which DOES exist in 2014 .gdb format (timestamp field `BaseDateTime` is per-broadcast even in .gdb), so it IS technically possible to recover daily granularity.
- Implementation cost: GDAL/OGR setup on Win10 + 2 ingest paths + cross-format validation.
- Gain: 2014 included = full 11-year window aligns with original Lock C schema.

#### Option γ: Include 2014 at monthly granularity only (frozen-two-layer admission)
- Pipeline: 2014 monthly z-scores (12 cells × 18 zones); 2015-2024 weekly z-scores (~520 cells).
- Mixed-granularity statistics → Layer F deterministic violation risk = HIGH.
- Step 4 cheap-kill statistic (event-window CAR) becomes mixed-granularity — likely violates pre-reg.
- **NOT recommended.**

### 5.4 Recommendation

**Option α (drop 2014, period_start = 2015-01-01)** — for the following reasons:

1. Lock F US-data deterministic violation is a **strict HARD KILL** per CLAUDE.md §0.3-1. Dual-format ingestion (Option β) is exactly the Pattern A/A'/B/C anti-pattern family this lock is designed to catch at audit. Single-format pipeline is the cleanest defense.
2. Sample size impact: 10 years (2015-2024) instead of 11 years (2014-2024) = 9.1% reduction. Event-study power at Bonferroni-12 cells does not materially degrade.
3. Major shocks span 2015-2024 covered intact: 2018-2019 trade war + 2020-2022 COVID LA-LB cascade + 2021 Suez/Ever-Given + 2024 Red Sea/Houthi + Cape Good Hope re-routing. Carvalho 2021 QJE anchor (Japan 2011) is pre-window for both options.
4. Pre-bootstrap review SoT Lock C schema `period_start: 2014-01-01` → revise to `2015-01-01` on Day-2 EOD Lock C commit (SHA-256). Schema version becomes `v1.1-2026-06-07-reframe-with-6amendments-2015-window`.
5. Y1 sister (storage signal, 5 ports, 2014-2024) DID use a 2014-2024 window per close-report §5 — BUT Y1 was a much narrower 5-port subset using a single Zone (Zone 11 LA-LB) where dual-format was tractable. U75's 200-port scope spans 18 zones → dual-format cost balloons.

**Alternative**: If user prefers Option β (preserve 11-year window), accept Lock F risk and implement GDAL/OGR `Broadcast` feature class extraction with strict per-second timestamp preservation. Bonferroni-12 statistic must use single-format cells only OR explicit two-format consistency test as Step 7 robustness (g).

**USER DECISION REQUIRED before Lock C SHA-256 commit (Day-2 EOD).**

---

## §6 Day-2 plan post-Step 1a

Conditional on user decision:

### If Option α (recommended, period_start = 2015-01-01)
- **Step 1b (Day 2-3)**: US port-call density event count construction
  - Stream 2015-2024 daily-CSV (3,653 files × ~280 MB avg ≈ 1 TB raw → port-aggregated parquet ≈ 5-10 GB).
  - Resource note: ingestion is the bottleneck. Sample-and-extrapolate via ~120 random daily files (3.3% sample) for sub-gate 1b alone OR pre-cache full pipeline. Recommend **sample-and-extrapolate at sub-gate stage; full ingest at Lock C commit stage**.
  - Aggregation: per-port per-week (sum of distinct MMSI port-calls; weekly z-score rolling 90d).
  - Event trigger: z ≥ 2 + persistence ≥ 7d (autopilot §2).
  - Floor: ≥30 events 2015-2024.
- **Step 1c (Day 2-3)**: Firm-port exposure mapping
  - SEC EDGAR 10-K Item 1 + segment data scrape (existing Y1 sister inheritance baseline).
  - ≥30 US-listed commodity producer firms × ≥1 port mapping.
- **Step 1h re-run (optional)**: Vendored asof drift re-check after period-window schema revision.
- **Lock C SHA-256 commit Day-2 EOD**: contingent on 1b/1c PASS. Schema version `v1.1` with `period_start: 2015-01-01`.

### If Option β (full 2014-2024 dual-format)
- **Step 1b' (Day 2-3)**: Same as Option α + 2014 .gdb ingest path via GDAL/OGR + cross-format consistency unit test.
- **Step 1h re-run mandatory**: vendored asof needs explicit 2014-gdb vs 2015+-csv adapter — likely requires new schema in `_vendored/asof_manifest/marine_cadastre_2014_gdb.json` and adapter logic in `_vendored/asof.py`.
- **Lock C SHA-256 commit Day-2 EOD**: includes explicit dual-format asof manifest hashes.

### If Option γ (NOT recommended)
- Mixed-granularity statistics violate Lock F. Skip.

---

## §7 Audit reproducibility trail

| Probe | Reproduction command |
|---|---|
| WPI HDX download | `curl -sL -A 'Mozilla/5.0' -o data/wpi_us/world_port_index.zip 'https://data.humdata.org/dataset/3f976f27-2566-4ea7-b29e-7fc6ebc90aab/resource/060abaf3-8c9f-4df4-b7e3-5335a15c6247/download/world_port_index.zip'` |
| WPI US extract | `pip install pyshp && python -c "import shapefile; r=shapefile.Reader('data/wpi_us/WPI'); ..."` (see §1.2) |
| AIS 2024-01-01 schema peek | `unzip -p data/raw_sample/AIS_2024_01_01.zip AIS_2024_01_01.csv \| head -3` |
| Spatial-join probe | streaming `zipfile.ZipFile` + `csv.DictReader` + 0.5° grid + 0.05° squared-Euclidean nearest (see §3.1) |
| Calendar 2015-2024 | dir-listing HTML scrape + regex `AIS_{YEAR}_MM_DD\.zip` count (see §4.1) |
| 2014 monthly-zone listing | dir-listing HTML scrape + regex `Zone{N}_2014_MM\.zip` (see §5.2) |
| 2015-2024 spot-checks | 10 random `curl -sI -L -A 'Mozilla/5.0' ${url}` HTTP HEAD all 200 |
| Sample daily file 2014 | `curl -sI -L 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2014/01/Zone10_2014_01.zip'` → 200, 795 MB |

---

## §8 Cross-reference

- Autopilot SoT: `<internal>/meta-harness/audits/2026-06-07-U75-autopilot-prompt.txt` §STEP 1
- Day-1 audit: `audits/2026-06-07-U75-day1-evidence-audit.md`
- Y1 LOCKED close-report: `<internal>/meta-harness/audits/2026-05-31-Y1-ais-maritime-LAYER-A-LOCKED-close-report.md` §5 (NOAA inheritance baseline)
- CLAUDE.md §0.3-1 Lock F US-data deterministic violation HARD KILL
- Pre-bootstrap review SoT: `<internal>/meta-harness/audits/2026-06-07-U75-port-congestion-reframe-bootstrap-review.md` Lock C schema (period_start needs revision)
- WPI HDX dataset: https://data.humdata.org/dataset/world-port-index (id `3f976f27-2566-4ea7-b29e-7fc6ebc90aab`, license CC0)
- NOAA Marine Cadastre AIS data: https://coast.noaa.gov/htdata/CMSP/AISDataHandler/

**End of Day-2 Step 1a evidence audit.**
