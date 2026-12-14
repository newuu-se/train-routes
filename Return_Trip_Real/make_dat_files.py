"""NeTrainSim input files for the recorded return trip (Khodjikent -> Tashkent).

Reads ../log-return-part.csv (one row about every 50 m of the trip, in the order the train
travelled) and writes, next to this script:

    nodesFile.dat   one node per row: the GPS point in UTM zone 42N metres; the first and last
                    nodes are terminals
    nodesFile_24station.dat
                    the same nodes with the stations where the train stopped also marked as
                    terminals (dwell 0 s, as in ../Forward_Trip_Real/nodesFile_24station.dat)
    linksFile.dat   link i joins node i and node i + 1 and takes row i + 1's values: segment
                    distance (m), recorded speed (km/h / 3.6 = m/s), grade (%) and curvature (%)
    trainsFile.dat  the 295 t ER9E train of ../Forward_Trip_Real/trainsFile.dat, running from
                    node 1 (Khodjikent) to the last node (Tashkent)

These are the same rules as the forward files in ../Forward_Trip_Real/: there, node i is row i of
the forward recording and link i has row i + 1's values (checked on its first rows). Grade and
curvature are written as recorded, without smoothing, as in the forward file. Nodes are numbered
in the order of travel, so the grade is already signed for the direction the train runs.

Stops: the logger writes no rows while the train stands, so a stop shows as one ~50 m stretch
(row r to row r + 1) that took far longer than its neighbours. The logged speed is one sample
and is never 0, so stops are found from the stretch's own average speed, distance / time. On
this recording 22 stretches average 0.9-4.5 km/h (39-180 s each) and the next slowest is
11.0 km/h, so any limit in that gap gives the same 22. As on the forward trip, the station is
the end of the stretch with the lower logged speed (node r or r + 1; a tie takes r + 1).

    python3 make_dat_files.py
"""

import csv
import datetime as dt
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "log-return-part.csv")
TRAIN_SRC = os.path.join(HERE, "..", "Forward_Trip_Real", "trainsFile.dat")
UTM_ZONE = 42  # northern hemisphere; the forward nodes use the same zone
STOP_KMH = 8.0  # a stretch averaging less than this is a stop (the data has a gap 4.5-11.0)


def utm(lat_deg: float, lon_deg: float, zone: int = UTM_ZONE) -> tuple[float, float]:
    """WGS84 latitude/longitude -> UTM easting/northing (m), northern hemisphere.
    Krüger series to n^6 (Karney 2011): well under a millimetre inside the zone."""
    a, f, k0 = 6378137.0, 1 / 298.257223563, 0.9996
    n = f / (2 - f)
    big_a = a / (1 + n) * (1 + n**2 / 4 + n**4 / 64 + n**6 / 256)
    alpha = (
        n / 2 - 2 * n**2 / 3 + 5 * n**3 / 16 + 41 * n**4 / 180 - 127 * n**5 / 288 + 7891 * n**6 / 37800,
        13 * n**2 / 48 - 3 * n**3 / 5 + 557 * n**4 / 1440 + 281 * n**5 / 630 - 1983433 * n**6 / 1935360,
        61 * n**3 / 240 - 103 * n**4 / 140 + 15061 * n**5 / 26880 + 167603 * n**6 / 181440,
        49561 * n**4 / 161280 - 179 * n**5 / 168 + 6601661 * n**6 / 7257600,
        34729 * n**5 / 80640 - 3418889 * n**6 / 1995840,
        212378941 * n**6 / 319334400,
    )
    phi = math.radians(lat_deg)
    lam = math.radians(lon_deg - (zone * 6 - 183))
    e = math.sqrt(f * (2 - f))
    t = math.sinh(math.atanh(math.sin(phi)) - e * math.atanh(e * math.sin(phi)))
    xi = math.atan2(t, math.cos(lam))
    eta = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
    x = eta + sum(al * math.cos(2 * j * xi) * math.sinh(2 * j * eta) for j, al in enumerate(alpha, 1))
    y = xi + sum(al * math.sin(2 * j * xi) * math.cosh(2 * j * eta) for j, al in enumerate(alpha, 1))
    return 500000.0 + k0 * big_a * x, k0 * big_a * y


def num(text: str) -> float:
    if text.strip() == "":
        raise SystemExit("a value the links need is blank")
    return float(text)


def stations(rows: list[dict]) -> list[int]:
    """Node numbers (1-based) where the train stopped, in the order of travel."""
    t = [dt.datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")) for r in rows]
    found = []
    for r in range(1, len(rows)):  # the stretch from node r to node r + 1
        seconds = (t[r] - t[r - 1]).total_seconds()
        if num(rows[r]["segment_distance_m"]) / seconds * 3.6 < STOP_KMH:
            before, after = num(rows[r - 1]["speed_kmh"]), num(rows[r]["speed_kmh"])
            found.append(r if before < after else r + 1)
    return found


def write_nodes(path: str, rows: list[dict], terminals: set[int]) -> None:
    with open(path, "w", newline="\n") as f:
        f.write("This is the node file of the recorded return trip (log-return-part.csv)\n")
        f.write(f"{len(rows)}\t1\t1\n")
        for i, r in enumerate(rows, start=1):
            x, y = utm(float(r["latitude"]), float(r["longitude"]))
            f.write(f"{i}\t{x:.7f}\t{y:.7f}\t{int(i in terminals)}\t0\tND\n")


def main() -> None:
    with open(SRC, newline="") as f:
        rows = list(csv.DictReader(f))
    if [int(r["index"]) for r in rows] != list(range(1, len(rows) + 1)):
        raise SystemExit("index is not 1, 2, 3, ...")
    n = len(rows)

    # same check as on the forward files: the projection must give back their node 1 and 2
    for (lat, lon), (x0, y0) in [
        ((41.2587895, 69.2257817), (518914.1283526, 4567510.3747561)),
        ((41.2589918, 69.2262135), (518950.2425454, 4567532.9271031)),
    ]:
        x, y = utm(lat, lon)
        if abs(x - x0) > 0.001 or abs(y - y0) > 0.001:
            raise SystemExit(f"projection differs from the forward nodes file: {x}, {y}")

    write_nodes(os.path.join(HERE, "nodesFile.dat"), rows, {1, n})
    stops = stations(rows)
    marked = {1, n, *stops}
    write_nodes(os.path.join(HERE, f"nodesFile_{len(marked)}station.dat"), rows, marked)
    print(f"{len(stops)} stops: nodes {', '.join(map(str, stops))}")

    with open(os.path.join(HERE, "linksFile.dat"), "w", newline="\n") as f:
        f.write("This is the link file of the recorded return trip (log-return-part.csv)\n")
        f.write(f"{n - 1}\t1\t1\n")
        for i in range(1, n):
            r = rows[i]  # row i + 1
            length = num(r["segment_distance_m"])
            speed = num(r["speed_kmh"]) / 3.6
            grade = num(r["grade_percent"])
            curvature = num(r["curvature_percent"])
            # id, from, to, length m, speed m/s, signal, grade %, curvature %, two-way,
            # speed variation, catenary
            f.write(f"{i}\t{i}\t{i + 1}\t{length!r}\t{speed:.4f}\t0\t{grade!r}\t{curvature!r}\t2\t0\t1\n")

    with open(TRAIN_SRC) as f:
        head, count, train = f.read().splitlines()[:3]
    fields = train.split("\t")
    fields[1] = f"1,{n}"
    with open(os.path.join(HERE, "trainsFile.dat"), "w", newline="\n") as f:
        f.write(f"{head}\n{count}\n" + "\t".join(fields) + "\n")

    print(f"{n} nodes, {n - 1} links, train path 1 -> {n}")


if __name__ == "__main__":
    main()
