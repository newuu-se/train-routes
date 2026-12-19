"""Downloads the Tashkent (Южный вокзал) – Khodjikent timetable from tashtrans.uz and writes
forward.csv and return.csv next to this script: one row per stop, one column per train.

Run validate.py afterwards; this script only extracts.
"""

import csv
import urllib.request
from pathlib import Path

from lxml import html

URL = "https://tashtrans.uz/raspisanie-prigorodnih-elektropoezdov-tashkenta/"
OUT = Path(__file__).parent

# The page shows one table per direction, told apart by its heading.
DIRECTIONS = {"Отправление из Ташкента": "forward.csv", "Отправление из Ходжикента": "return.csv"}


def main():
    # The site answers bots without a browser-like User-Agent differently.
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        page = html.fromstring(response.read())

    # Found by class and title, not by full XPath, so wrapper changes on the site do not break it.
    sections = page.xpath(
        '//section[@class="tt-rail-detail-section"]'
        '[contains(div[@class="tt-rail-detail-title"], "Ходжикент")]'
    )
    if len(sections) != 1:
        raise SystemExit(f"expected 1 Khodjikent timetable on the page, found {len(sections)}")

    written = set()
    for half in sections[0].xpath('.//div[@class="tt-rail-detail-half"]'):
        heading = half.xpath('normalize-space(div[@class="tt-rail-detail-half-title"])')
        if heading not in DIRECTIONS:
            raise SystemExit(f"unknown direction heading: {heading!r}")
        trains = [th.text_content().strip() for th in half.xpath(".//thead//th")][1:]
        # Stations come as "↓ ст. Салар": drop the arrow, keep "ст."/"о.п.", since
        # "ст. Аранчи" and "о.п. Аранчи" are different stops.
        rows = [
            [cells[0].lstrip("↓ ")] + cells[1:]
            for cells in ([td.text_content().strip() for td in tr] for tr in half.xpath(".//tbody/tr"))
        ]
        with open(OUT / DIRECTIONS[heading], "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["station"] + trains)
            writer.writerows(rows)
        written.add(heading)

    if written != set(DIRECTIONS):
        raise SystemExit(f"missing directions: {set(DIRECTIONS) - written}")


if __name__ == "__main__":
    main()
