# train-routes

Route and train data for the NeTrainSim simulator and the reinforcement-learning code in
[newuu-se/ERL](https://github.com/newuu-se/ERL). The files use NeTrainSim's own `.dat`
format for nodes, links and trains. `oct-2026/columns.txt` describes the columns. Speeds in
`.dat` files are in m/s.

## Datasets

| Where | Route | Nodes / links | Notes |
|---|---|---|---|
| root: `nodesFile_real_data.dat`, `linksFile_real_data.dat` | Tashkent–Khodjikent, 75.06 km | 1,503 / 1,502, 34–66 m apart | Built from a recorded trip (Jul 2026). The speed column is the recorded speed per link (1.42–21.16 m/s), not legal limits. |
| `oct-2026/` | the same recording | 1,503 / 1,502 | `nodesFile.dat` and `linksFile.dat` are identical to the root files. The folder adds trains files and a nodes file with the 24 stations marked. |
| `tash-khodji/netrainsim_v2/` | Tashkent–Khodjikent, 74.89 km (node 1 → 1499) | 1,500 / 1,499, 50 m apart | Speed limits in zones of 40, 60, 70 and 80 km/h. The RL training currently uses this dataset. |
| `Forward_Trip_Real/` | Tashkent–Khodjikent, 75.06 km, the forward recording | 1,503 / 1,502 | The same five files as `oct-2026/` with identical content: `columns.txt`, both nodes files, `linksFile.dat` and `trainsFile.dat`. |
| `Return_Trip_Real/` and root `log-return-part.csv` | Khodjikent–Tashkent, 74.76 km, a recorded return trip (8 Jul 2026) | 1,498 / 1,497, about 50 m apart | Built from `log-return-part.csv` by `Return_Trip_Real/make_dat_files.py`. The speed column is the recorded speed per link (1.16–22.71 m/s), not legal limits. |

## The train

ER9E electric multiple unit, **295 t**:
- 3 motor cars of 1,213 kW and 60 t each;
- 3 trailers, 2 of 39 t and 1 of 37 t.

Since 2 Dec 2026 every trains file in `oct-2026/` uses 295 t, as do
`tash-khodji/netrainsim_v2/trainsFile.dat` and `trainsFile_return.dat`, and the trains files
in `Forward_Trip_Real/` and `Return_Trip_Real/`. Before that, the two
39 t trailers were 78 t, for 373 t in all. `tash-khodji/netrainsim_v2/trainsFile_rl.dat`
still has the old 373 t train.

## Which ERL branch uses which files

| ERL branch | Files from this repo | Where they are set |
|---|---|---|
| `discrete-action-space` (each of its three folders) and `continuous-action-floor`, for training and evaluation | `tash-khodji/netrainsim_v2/nodesFile_24_stations.dat`, `linksFile_v2_clean.dat`, `trainsFile.dat` (forward), `trainsFile_return.dat` (return) | `.env`: `NODE_FILE`, `LINK_FILE`, `TRAIN_FILE`, `TRAIN_RETURN_FILE` |
| the same two branches, comparison charts only (`rl/compare_driver.py`) | `oct-2026/nodesFile_24station.dat`, `oct-2026/linksFile.dat`, `oct-2026/trainsFile.dat` for NeTrainSim's own driver on the forward trip (on the return the driver runs on the RL files above); `oct-2026/linksFile.dat` also gives the recorded real speed (forward only) | `.env`: `DRIVER_NODE_FILE`, `DRIVER_LINK_FILE`, `DRIVER_TRAIN_FILE`, `REAL_SPEED_LINK_FILE` |
| `continuous-action-space` | Whatever the `.env` names; its code comments quote measurements on the `oct-2026` files | `.env`: `NODE_FILE`, `LINK_FILE`, `TRAIN_FILE`, `TRAIN_RETURN_FILE` |
| `env-configuration` | Whatever the `.env` names; its README describes the root `real_data` files with `trainsFile_rl.dat` and `train_return.dat` | `.env`: the same four variables |
| `main`, `ordinary-crocodile` | `nodesFile_real_data.dat` and `linksFile_real_data.dat` (root), plus `trainsFile_rl.dat` and `train_return.dat` | Looked up by name in the data checkout (`NTS_DATA_DIR`, default `../data`), at its root or in `real_data/` or `netrainsim_v2/` |

`Forward_Trip_Real/` holds the same files as `oct-2026/`, so the `DRIVER_*` and
`REAL_SPEED_LINK_FILE` variables can name either folder. No ERL branch on GitHub reads a
return-trip driver file yet, so none of them uses `Return_Trip_Real/`.

`main` and `ordinary-crocodile` need two trains files supplied separately:
- this repo has no `train_return.dat`;
- its `trainsFile_rl.dat` sits under `tash-khodji/netrainsim_v2/`, outside the folders
  those branches search, and runs the v2 path (1 → 1499).

## Every file

### Root

| File | What it is | Used by |
|---|---|---|
| `nodesFile_real_data.dat` | Real-data nodes, terminals at 1 and 1503 | ERL `main`, `ordinary-crocodile` |
| `linksFile_real_data.dat` | Real-data links, recorded speed per link | ERL `main`, `ordinary-crocodile` |
| `log-return-part.csv` | The return-trip recording: 1,498 rows, one about every 50 m, with timestamp (UTC), latitude, longitude, speed (km/h), altitude, segment distance, grade, curvature and total distance | Input of `Return_Trip_Real/make_dat_files.py` |

The return recording starts about 340 m past the forward route's Khodjikent end (node 1503)
and stops about 650 m before its Tashkent end (node 14 of the forward route), hence "part".

In both recordings the logged grades add up to only about half of the real altitude change.
On the return trip, the grade × distance sums to −153 m, while `altitude_m` drops by 344 m.
The `altitude_m` column itself is correct.

### `oct-2026/`

| File | What it is | Used by |
|---|---|---|
| `nodesFile.dat` | Same as the root nodes file, 2 terminals | — |
| `nodesFile_24station.dat` | The same nodes with the 24 stations marked | `compare_driver.py` driver run |
| `linksFile.dat` | Same as the root links file | `compare_driver.py`: driver run and recorded speed |
| `trainsFile.dat` | One 295 t train, node 1 → 1502 | `compare_driver.py` driver run |
| `trainsFileReturn.dat` | One 295 t train, 1502 → 1 | — |
| `trainsFile_11.dat` | 11 trains, one per section between stations (1 → 62, 62 → 136, … 1172 → 1502), for simulator runs | — |
| `trainsFileReturn_11.dat` | The same 11 sections in reverse | — |
| `columns.txt` | The simulator manual's description of the file columns | — |

The `compare_driver.py` rows are on `discrete-action-space` and `continuous-action-floor`.

### `Forward_Trip_Real/`

| File | What it is | Used by |
|---|---|---|
| `nodesFile.dat` | Same as `oct-2026/nodesFile.dat`, 2 terminals | — |
| `nodesFile_24station.dat` | Same as `oct-2026/nodesFile_24station.dat`, the 24 stations marked | `compare_driver.py` driver run, if `.env` names it |
| `linksFile.dat` | Same as `oct-2026/linksFile.dat` | `compare_driver.py` driver run and recorded speed, if `.env` names it |
| `trainsFile.dat` | Same as `oct-2026/trainsFile.dat`: one 295 t train, node 1 → 1502 | `compare_driver.py` driver run, if `.env` names it |
| `columns.txt` | Same as `oct-2026/columns.txt` | — |

### `Return_Trip_Real/`

| File | What it is | Used by |
|---|---|---|
| `nodesFile.dat` | One node per recording row, in UTM zone 42N metres (the same projection as the forward nodes); terminals at 1 (Khodjikent) and 1498 (Tashkent) | — |
| `nodesFile_24station.dat` | The same nodes with the 22 stops also marked as terminals (dwell 0 s), 24 in all | NeTrainSim's own driver on the return trip |
| `linksFile.dat` | Link i joins node i and node i + 1 and takes row i + 1's segment distance, recorded speed (m/s), grade and curvature, as recorded, without smoothing | NeTrainSim's own driver on the return trip |
| `trainsFile.dat` | The 295 t train of `Forward_Trip_Real/trainsFile.dat`, node 1 → 1498 | NeTrainSim's own driver on the return trip |
| `make_dat_files.py` | Writes the four files above from `../log-return-part.csv` (`python3 make_dat_files.py`) | — |

The 22 stops are the 50 m stretches whose average speed (distance ÷ time) is under 8 km/h.
On this recording they average 0.9–4.5 km/h (39–180 s each); the next slowest stretch averages
11.0 km/h. Each stop matches one of the 22 intermediate stations of the forward file.

### `tash-khodji/netrainsim_v2/`

| File | What it is | Used by |
|---|---|---|
| `linksFile_v2_clean.dat` | v2 links with the speed-limit zones and smoothed grades (−2.70 % to +4.47 %) | RL training (`LINK_FILE`) |
| `nodesFile_24_stations.dat` | v2 nodes with the 24 stations marked | RL training (`NODE_FILE`) |
| `trainsFile.dat` | 295 t train, node 1 → 1499 | RL training, forward (`TRAIN_FILE`) |
| `trainsFile_return.dat` | 295 t train, 1499 → 1 | RL training, return (`TRAIN_RETURN_FILE`) |
| `linksFile_v2_fixed_speed.dat` | The same links before smoothing: speed zones, but grade spikes from −12.39 % to +16.97 % | — (replaced by `_clean`) |
| `linksFile_v2_fixed.dat` | v2 links with one speed, 19.4 m/s, everywhere | Input of `set_speed.py` |
| `set_speed.py` | Writes the speed-limit zones into `linksFile_v2_fixed_speed.dat` | — |
| `nodesFile_v2_fixed.dat` | v2 nodes with 12 older station marks (nodes 1, 62, 136, 208, 410, 484, 670, 786, 872, 1018, 1172, 1499) | — (replaced by `nodesFile_24_stations.dat`) |
| `trainsFile_rl.dat` | The old 373 t train, node 1 → 1499 | Named by ERL `main`'s default lookup and older ERL READMEs |
| `ER9E trains (UZB train) v2.csv` | The train's specification | Reference |
| `linksFile_v2.csv.old.csv`, `nodesFile_v2.csv.old.csv` | Older CSV versions of the v2 files | — |

RL training here means `discrete-action-space` and `continuous-action-floor`.

### `tash-khodji/`

| File | What it is | Used by |
|---|---|---|
| `coordinates.csv` | Point coordinates along the route | — |
| `data.csv` | Grade, curvature and speed limit per point | — |

## Using these files from ERL

Clone this repo next to the ERL checkout. On `discrete-action-space` and
`continuous-action-floor`, put the full paths of the files above into `.env` (see
`.envexample`), for example:

```
NODE_FILE="/path/to/train-routes/tash-khodji/netrainsim_v2/nodesFile_24_stations.dat"
LINK_FILE="/path/to/train-routes/tash-khodji/netrainsim_v2/linksFile_v2_clean.dat"
TRAIN_FILE="/path/to/train-routes/tash-khodji/netrainsim_v2/trainsFile.dat"
TRAIN_RETURN_FILE="/path/to/train-routes/tash-khodji/netrainsim_v2/trainsFile_return.dat"
```
