# UzRail Route Data

Route and timetable data for railway lines in Uzbekistan, ready for a train simulator: track nodes and links, train definitions, real track geometry and published timetables, released as versioned GitHub Releases. It starts with the Tashkent–Khodjikent line.

Used by:
- [UzRailSim-Interactive](https://github.com/newuu-se/uzrail-interactive-simulator), the simulator these files configure;
- [rail-energy-saving-rl-model](https://github.com/newuu-se/rail-energy-saving-rl-model) (ERL), which trains the RL policy on them;
- [erl-inference-server](https://github.com/newuu-se/erl-inference-server), which downloads the route release at Docker build time.

The route files use NeTrainSim's own `.dat` format for nodes, links and trains;
`Forward_Trip_Real/columns.txt` describes the columns. Speeds in `.dat` files are in m/s.

## Datasets

| Where | Route | Nodes / links | Notes |
|---|---|---|---|
| `tash-khodji/netrainsim_v2/` | Tashkent–Khodjikent, 74.89 km (node 1 → 1499) | 1,500 / 1,499, 50 m apart | Speed limits in zones of 40, 60, 70 and 80 km/h. The RL training uses this dataset. |
| `Forward_Trip_Real/` | Tashkent–Khodjikent, 75.06 km, a recorded forward trip (Jul 2026) | 1,503 / 1,502, 34–66 m apart | The speed column is the recorded speed per link (1.42–21.16 m/s), not legal limits. |
| `Return_Trip_Real/` | Khodjikent–Tashkent, 74.76 km, a recorded return trip (8 Jul 2026) | 1,498 / 1,497, about 50 m apart | Built by `Return_Trip_Real/make_dat_files.py` from the raw recording `log-return-part.csv`, which is not in this repo. The speed column is the recorded speed per link (1.16–22.71 m/s), not legal limits. |

## Releases

`tash-khodji/release/` holds the route that [erl-inference-server](https://github.com/newuu-se/erl-inference-server)
downloads at Docker build time, as `tash-khodji.tar.gz` from the GitHub Release `v<VERSION>`:

```
tash-khodji/
  nodes.dat            nodes file (-n)
  links.dat            links file (-l)
  trains_forward.dat   trains file, Tashkent → Khodjikent (-t)
  trains_return.dat    trains file, Khodjikent → Tashkent (-t)
  nodes_lonlat.csv     track geometry: node_id,lon,lat, one row per node in path order
```

The files are kept byte for byte (the trained policy depends on them; three use CRLF).
`SHA256SUMS` lists them and pins their checksums, `VERSION` holds the release version, and
`build.sh` and `check-archive.sh` build and check the archive.

**Versioning:** a release is never edited. Any change in `tash-khodji/release/` needs a new
`VERSION` (1.0.0 → 1.1.0 for new or changed data, 2.0.0 if the layout changes).

**Cutting a release:**
1. On a branch from `develop`, change the files, update `SHA256SUMS` (`sha256sum *.dat *.csv`)
   and bump `VERSION`.
2. Open a PR into `develop`, then from `develop` into `main`. The Checks workflow verifies the
   checksums, builds the archive and checks it, and on PRs into `main` refuses changed files
   without a new `VERSION`.
3. Merging into `main` runs the Release workflow, which creates tag `v<VERSION>` and the release
   with the archive and its sha256 in the notes.

## Timetable

`timetable/` holds the timetable of the Tashkent (Южный вокзал) – Khodjikent suburban trains,
taken from the HTML table on
[tashtrans.uz](https://tashtrans.uz/raspisanie-prigorodnih-elektropoezdov-tashkenta/) (© tashtrans.uz).
It is released separately from the route, as `forward.csv` and `return.csv` under tags
`timetable-v<VERSION>`:

| File | What it is |
|---|---|
| `forward.csv`, `return.csv` | `station,<train numbers…>`: one row per stop in travel order, times HH:MM |
| `fetch.py` | Downloads the page and writes the two CSVs (needs `requirements.txt`) |
| `validate.py` | Checks the CSVs: terminals, stops, times increasing per train |
| `VERSION` | Timetable release version |

The site lists "о.п. Аранчи" before "ст. Аранчи" in both directions; the CSVs keep it as published.

**Updating:** run Actions → *Update timetable* → *Run workflow*. It downloads the page and
compares it with `develop`. With no change it says so in the run summary; otherwise it shows the
diff and commits the new CSVs with the next minor `VERSION` to `develop`. A PR from `develop`
into `main` then publishes `timetable-v<VERSION>` when merged; the same versioning rule as the
route applies.

## The train

ER9E electric multiple unit, **295 t**:
- 3 motor cars of 1,213 kW and 60 t each;
- 3 trailers, 2 of 39 t and 1 of 37 t.

Every trains file uses 295 t (since 2 Dec 2026). Before that, the two 39 t trailers were
78 t, for 373 t in all.

## Which files ERL uses

ERL `main` reads every path from its `.env` file (see its `.envexample`):

| Use | Files from this repo | `.env` variables |
|---|---|---|
| RL training and evaluation | `tash-khodji/netrainsim_v2/nodesFile_24_stations.dat`, `linksFile_v2_clean.dat`, `trainsFile.dat` (forward), `trainsFile_return.dat` (return) | `NODE_FILE`, `LINK_FILE`, `TRAIN_FILE`, `TRAIN_RETURN_FILE` |
| Comparison charts only (`rl/compare_driver.py`): NeTrainSim's own driver on the forward trip | `Forward_Trip_Real/nodesFile_24station.dat`, `linksFile.dat`, `trainsFile.dat` | `DRIVER_NODE_FILE`, `DRIVER_LINK_FILE`, `DRIVER_TRAIN_FILE` |
| Comparison charts only: the real train's recorded speed curve (forward) | `Forward_Trip_Real/linksFile.dat` | `REAL_SPEED_LINK_FILE` |

On ERL `main` the driver's return trip runs on the RL files above. `Return_Trip_Real/` is for
a return-trip driver, which ERL `main` does not have yet.

## Every file

### `Forward_Trip_Real/`

| File | What it is | Used by |
|---|---|---|
| `nodesFile.dat` | One node per recording row; terminals at 1 (Tashkent) and 1503 (Khodjikent) | — |
| `nodesFile_24station.dat` | The same nodes with the 22 stations where the train stopped also marked as terminals (dwell 0 s), 24 in all | `compare_driver.py` driver run (`DRIVER_NODE_FILE`) |
| `linksFile.dat` | Link i joins node i and node i + 1: segment distance, recorded speed (m/s), grade and curvature, as recorded | `compare_driver.py`: driver run (`DRIVER_LINK_FILE`) and recorded speed (`REAL_SPEED_LINK_FILE`) |
| `trainsFile.dat` | One 295 t train, node 1 → 1502 | `compare_driver.py` driver run (`DRIVER_TRAIN_FILE`) |
| `columns.txt` | The simulator manual's description of the file columns | — |

### `Return_Trip_Real/`

| File | What it is | Used by |
|---|---|---|
| `nodesFile.dat` | One node per recording row, in UTM zone 42N metres (the same projection as the forward nodes); terminals at 1 (Khodjikent) and 1498 (Tashkent) | — |
| `nodesFile_24station.dat` | The same nodes with the 22 stops also marked as terminals (dwell 0 s), 24 in all | NeTrainSim's own driver on the return trip |
| `linksFile.dat` | Link i joins node i and node i + 1 and takes row i + 1's segment distance, recorded speed (m/s), grade and curvature, as recorded, without smoothing | NeTrainSim's own driver on the return trip |
| `trainsFile.dat` | The 295 t train of `Forward_Trip_Real/trainsFile.dat`, node 1 → 1498 | NeTrainSim's own driver on the return trip |
| `make_dat_files.py` | Writes the four files above from `../log-return-part.csv` (`python3 make_dat_files.py`). That recording is not in this repo, so place it next to this folder before running the script | — |

The 22 stops are the 50 m stretches whose average speed (distance ÷ time) is under 8 km/h.
On this recording they average 0.9–4.5 km/h (39–180 s each); the next slowest stretch averages
11.0 km/h. Each stop matches one of the 22 intermediate stations of the forward file.

The return recording starts about 340 m past the forward route's Khodjikent end (node 1503)
and stops about 650 m before its Tashkent end (node 14 of the forward route).

In both recordings the logged grades add up to only about half of the real altitude change.
On the return trip, the grade × distance sums to −153 m, while the recorded altitude drops by
344 m.

### `tash-khodji/netrainsim_v2/`

| File | What it is | Used by |
|---|---|---|
| `linksFile_v2_clean.dat` | v2 links with the speed-limit zones and smoothed grades (−2.70 % to +4.47 %) | RL training (`LINK_FILE`) |
| `nodesFile_24_stations.dat` | v2 nodes with the 24 stations marked | RL training (`NODE_FILE`) |
| `trainsFile.dat` | 295 t train, node 1 → 1499 | RL training, forward (`TRAIN_FILE`) |
| `trainsFile_return.dat` | 295 t train, 1499 → 1 | RL training, return (`TRAIN_RETURN_FILE`) |
| `linksFile_v2_fixed_speed.dat` | The same links before smoothing: speed zones, but grade spikes from −12.39 % to +16.97 % | — (replaced by `_clean`) |
| `set_speed.py` | Wrote the speed-limit zones into `linksFile_v2_fixed_speed.dat`. Its input, `linksFile_v2_fixed.dat` (one speed everywhere), is no longer in this repo | — |
| `nodesFile_v2_fixed.dat` | v2 nodes with 12 older station marks (nodes 1, 62, 136, 208, 410, 484, 670, 786, 872, 1018, 1172, 1499) | — (replaced by `nodesFile_24_stations.dat`) |

## Using these files from ERL

Clone this repo next to the ERL checkout and put the full paths of the files above into
ERL's `.env` (see `.envexample`), for example:

```
NODE_FILE="/path/to/uzrail-route-data/tash-khodji/netrainsim_v2/nodesFile_24_stations.dat"
LINK_FILE="/path/to/uzrail-route-data/tash-khodji/netrainsim_v2/linksFile_v2_clean.dat"
TRAIN_FILE="/path/to/uzrail-route-data/tash-khodji/netrainsim_v2/trainsFile.dat"
TRAIN_RETURN_FILE="/path/to/uzrail-route-data/tash-khodji/netrainsim_v2/trainsFile_return.dat"
DRIVER_NODE_FILE="/path/to/uzrail-route-data/Forward_Trip_Real/nodesFile_24station.dat"
DRIVER_LINK_FILE="/path/to/uzrail-route-data/Forward_Trip_Real/linksFile.dat"
DRIVER_TRAIN_FILE="/path/to/uzrail-route-data/Forward_Trip_Real/trainsFile.dat"
REAL_SPEED_LINK_FILE="/path/to/uzrail-route-data/Forward_Trip_Real/linksFile.dat"
```
