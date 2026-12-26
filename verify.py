#!/usr/bin/env python3
"""Verifier for "A Bright Patch near Lop Nur after the Nuclear Test of 17
November 1976".

Recomputes the numbers of the paper from the files in data/ and compares them
with those printed in lop-nur-1976-landsat.tex, in README.md and in
data/README.md. A printed number passes if the computed value rounds to it.

  Section 2  the images, the order of events, the tables behind the figures
  Section 3  the change of 2 December 1976, its size and its colours, the
             snow of the weather model and the rain at two stations
  Section 4  the factor and the strength on every date, and the film of
             20 November 1976
  Section 5  the places, the error areas, the small disc of October 1976
  Section 6  the natural changes, the wind, the look without dates
  Others     limitations, abstract, Table 1, README, notes in data/README.md

The numbers in data/from_the_record.csv cannot be recomputed from this
package. They are only compared with the text. The strengths at the 28 other
places of the film and between the older frames are read from tables as well,
and so is what the eye saw in 48 of the natural rises. Not checked are
quotations from the literature, the points that data/README.md calls not
checked, and the verdict on the claim, whose weights are in the working record
that the paper names.

Usage:
    python3 -I -B verify.py

Python 3.9 or later with NumPy. Takes about half a minute and 1.5 GB of memory.
"""
import csv
import gzip
import math
import re
import warnings
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

C = (732394.0, 4520991.0)                        # the point C, metres east and north in UTM zone 45
C_DEGREES, G0_DEGREES = (40.8070, 89.7551), (40.786675, 89.726231)       # C and the target G0, north and east
WINDOW = (-48.424, 31.556, -35.001, 39.999)      # west, east, south and north edge of the images, km from C
INNER, RING, FAR = 10.0, (14.0, 22.0), 22.0      # the circle, the ring and the ground for the match, km from C
TEST = date(1976, 11, 17)
OCTOBER, DECEMBER, LATE_DECEMBER = "1976-10-27_151032", "1976-12-02_151032", "1976-12-21_152032"
LIMIT = 1.062                                    # two thirds of the rise at the patch, fixed in the rules
BLOCK = 8                                        # the strength is measured in blocks of 8 by 8 points of 120 m
SQUARE = 25                                      # clear ground is judged in squares of 25 by 25 points

count = {"PASS": 0, "FAIL": 0}


# ---------------------------------------------------------------------------
# Comparison with the printed text
# ---------------------------------------------------------------------------

def running_text(name):
    """A LaTeX or Markdown file as one line, without comments, references and marks."""
    text = (HERE / name).read_text(encoding="utf-8")
    if name.endswith(".tex"):
        text = re.sub(r"(?m)(?<!\\)" + chr(37) + ".*$", "", text)
        text = re.sub(r"~?\\cite\{[^}]*\}", "", text)
        for old, new in ((r"\pm", " +- "), ("$", ""), ("~", " "), (r"\code{", ""), ("{", ""), ("}", "")):
            text = text.replace(old, new)
    return re.sub(r"\s+", " ", text.replace("**", ""))


PAPER, README = running_text("lop-nur-1976-landsat.tex"), running_text("README.md")
NOTES = running_text("data/README.md")


def report(good, text):
    count["PASS" if good else "FAIL"] += 1
    print(f"  [{'PASS' if good else 'FAIL'}] {text}")


def rounds_to(value, text):
    """Whether a value rounds to a printed number, with as many decimals as are printed."""
    text = text.strip(",").replace(",", "")
    return abs(value - float(text)) <= 0.5 * 10.0 ** -len(text.partition(".")[2]) + 1e-9


def printed(passage, *values, where=PAPER):
    """Compares the numbers of a passage, which stand at the marks #, with the computed values. A passage that is
    missing in the text fails. If it occurs more than once, all places must agree."""
    pattern = r"([0-9][0-9,]*(?:\.[0-9]+)?)".join(re.escape(part) for part in passage.split("#"))
    places = list(re.finditer(pattern, where))
    good = bool(places) and all(len(place.groups()) == len(values) and all(map(rounds_to, values, place.groups()))
                                for place in places)
    computed = ", ".join(f"{value:.6g}" for value in values)
    report(good, f"{places[0].group(0) if places else passage + ' (NOT FOUND)'}  [{computed}]")


def check(statement, good, shown=""):
    report(bool(good), statement + (f": {shown}" if shown != "" else ""))


def table(name):
    opener = gzip.open if name.endswith(".gz") else open
    with opener(DATA / name, "rt", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


# ---------------------------------------------------------------------------
# Images, factor and strength
# ---------------------------------------------------------------------------

def positions(shape):
    """Kilometres east and north of C of the points of an image that fills the window."""
    west, east, south, north = WINDOW
    x = west + (np.arange(shape[1]) + 0.5) * (east - west) / shape[1]
    y = north - (np.arange(shape[0]) + 0.5) * (north - south) / shape[0]
    return np.meshgrid(x, y)


def average(image, size):
    """Means over squares of size by size points. At least half of the points must be there."""
    rows, columns = image.shape[0] // size, image.shape[1] // size
    parts = image[:rows * size, :columns * size].reshape(rows, size, columns, size)
    seen = np.isfinite(parts)
    number = seen.sum(axis=(1, 3))
    means = np.where(seen, parts, 0).sum(axis=(1, 3)) / np.maximum(number, 1)
    return np.where(number >= size * size / 2, means, np.nan)


def moved(image, rows, columns):
    """Undoes a shift by whole points."""
    high, wide = image.shape
    out = np.full(image.shape, np.nan)
    out[max(0, -rows):min(high, high - rows), max(0, -columns):min(wide, wide - columns)] = \
        image[max(0, rows):min(high, high + rows), max(0, columns):min(wide, wide + columns)]
    return out


def without_bad_points(image):
    """Takes out bad scan lines: points that differ from the median of the 5 by 5 points around them by more
    than a quarter, and by more than 12 steps."""
    padded = np.pad(image.astype(np.float32), 2, mode="symmetric")
    around = np.lib.stride_tricks.sliding_window_view(padded, (5, 5)).reshape(*image.shape, 25)
    middle = np.partition(around, 12, axis=2)[:, :, 12]
    bad = np.abs(image - middle) > np.maximum(12, 0.25 * middle)
    return np.where((image > 0) & ~bad, image, np.nan)


def straight_line(x, y):
    """Straight line y = gain * x + base in six rounds, without points beyond 2.5 standard deviations."""
    good = np.ones(len(x), bool)
    for _ in range(6):
        dx = x[good] - x[good].mean()
        gain = (dx * y[good]).sum() / (dx * dx).sum()
        base = y[good].mean() - gain * x[good].mean()
        rest = y - gain * x - base
        good = np.abs(rest) < 2.5 * rest[good].std()
    return gain, base


def matched(image, reference, ground):
    """The image in the brightness steps of the reference, by a straight line on the given ground."""
    use = ground & np.isfinite(image) & np.isfinite(reference)
    gain, base = straight_line(reference[use], image[use])
    return (image - base) / gain


def rise(change, circle, ring):
    """Mean change in the circle minus that in the ring."""
    seen = np.isfinite(change)
    if not (seen & circle).any() or not (seen & ring).any():
        return math.nan
    return change[seen & circle].mean() - change[seen & ring].mean()


def smoothing(points, width):
    """Matrix that smooths a column of points with a Gaussian. The column is mirrored at its ends."""
    reach = int(4 * width + 0.5)
    offsets, rows = np.arange(-reach, reach + 1), np.arange(points)
    weights = np.exp(-0.5 * (offsets / width) ** 2)
    matrix = np.zeros((points, points))
    for offset, weight in zip(offsets, weights / weights.sum()):
        place = rows + offset
        place = np.where(place < 0, -place - 1, place)
        place = np.where(place >= points, 2 * points - 1 - place, place)
        np.add.at(matrix, (rows, place), weight)
    return matrix


def smooth(image, width):
    """Gaussian mean of what is seen."""
    down, across = smoothing(image.shape[0], width), smoothing(image.shape[1], width).T
    seen = np.isfinite(image)
    return down @ np.where(seen, image, 0) @ across / np.maximum(down @ seen @ across, 1e-3)


def slope(x, y):
    dx = x - x.mean()
    return float((dx * y).sum() / (dx * dx).sum())


def pattern_slope(change, pattern, ground):
    """How much of a pattern is in a change map: 1 for all of it, 0 for nothing."""
    use = ground & np.isfinite(change) & np.isfinite(pattern)
    return slope(pattern[use], change[use]) if use.sum() >= 40 else math.nan


def days_between(first, second):
    return (date.fromisoformat(second) - date.fromisoformat(first)).days


class Dates:
    """The images of the place, matched to that of 27 October 1976, with the factor and the strength of each."""

    def __init__(self):
        store = np.load(DATA / "pictures.npz")
        self.rows = {row["picture"]: row for row in table("pictures.csv")}
        images = {name: np.where(store[name] > 0, store[name] / 4.0, np.nan) for name in store.files}
        self.usable = [name for name in images if self.rows[name]["usable"] == "yes"]
        self.sun = {name: float(row["sun_height_deg"]) for name, row in self.rows.items()}
        self.controls = [name for name in self.usable if self.is_control(name[:10])]
        self.reference = images[OCTOBER]
        self.east, self.north = positions(self.reference.shape)
        self.distance = np.hypot(self.east, self.north)
        self.circle, self.ring = self.distance < INNER, (self.distance >= RING[0]) & (self.distance < RING[1])
        self.level = np.nanmean(self.reference[self.circle])
        self.detail = self.reference - smooth(self.reference, 8)
        self.matched, self.factor, self.seen, self.clear, self.maps = {OCTOBER: self.reference}, {}, {}, {}, {}
        for name in self.usable:
            image = images[name]
            self.matched[name] = matched(image, self.reference, self.distance > FAR)
            self.factor[name] = 1 + rise(self.matched[name] - self.reference, self.circle, self.ring) / self.level
            self.seen[name] = (np.isfinite(image) & np.isfinite(self.reference) & self.circle).sum() / self.circle.sum()
            clear = self.clear[name] = self.clear_ground(image)
            on_clear_ground = matched(image, self.reference, clear & (self.distance > FAR))
            self.maps[name] = average(np.where(clear, on_clear_ground, np.nan), BLOCK)
        near = self.distance < 12
        self.clear_share = {name: (self.clear[name] & near & np.isfinite(images[name])).sum() / near.sum()
                            for name in self.usable}
        self.block_distance = average(self.distance, BLOCK)
        self.zone, self.near = self.block_distance < FAR, self.block_distance < 12
        self.strength, self.error = {}, {}
        for name in self.usable:
            self.strength[name], self.error[name] = self.strength_of(name)

    @staticmethod
    def is_control(day):
        """Control dates are those before the test and those more than six months after it."""
        after = (date.fromisoformat(day) - TEST).days
        return after < 0 or after > 182

    def clear_ground(self, image):
        """Squares of 3 km in which the detail smaller than 1 km agrees with that of the reference: correlation
        at least 0.5, and slope at least 0.75 of the usual slope of the squares more than 22 km from C."""
        detail, shape = image - smooth(image, 8), [points // SQUARE for points in image.shape]
        agreement, slopes = np.full(shape, np.nan), np.full(shape, np.nan)
        for i, j in np.ndindex(*shape):
            square = slice(i * SQUARE, (i + 1) * SQUARE), slice(j * SQUARE, (j + 1) * SQUARE)
            x, y = self.detail[square], detail[square]
            use = np.isfinite(x) & np.isfinite(y)
            if use.sum() < SQUARE * SQUARE / 2:
                continue
            x, y = x[use], y[use]
            use = (np.abs(x) < 4 * x.std()) & (np.abs(y) < 4 * y.std())
            if use.sum() >= 100:
                agreement[i, j], slopes[i, j] = np.corrcoef(x[use], y[use])[0, 1], slope(x[use], y[use])
        middles = self.distance[SQUARE // 2::SQUARE, SQUARE // 2::SQUARE][:shape[0], :shape[1]]
        usual = slopes[(middles > FAR) & (agreement >= 0.5)]
        good = (agreement >= 0.5) & (slopes >= 0.75 * (np.median(usual) if len(usual) >= 10 else np.nan))
        ground = np.zeros(image.shape, bool)
        ground[:shape[0] * SQUARE, :shape[1] * SQUARE] = np.kron(good, np.ones((SQUARE, SQUARE), bool))
        return ground

    def usual(self, without=()):
        """Median of all control images, without those of the given days."""
        return np.nanmedian([self.maps[name] for name in self.controls if name[:10] not in without], axis=0)

    def strength_of(self, name):
        """Strength of the pattern of 2 December 1976 in one image, and its error: the scatter of the same
        number, on the same ground, among the control images of other days."""
        ground = self.zone & np.isfinite(self.maps[name])
        if not (ground & self.near).any():
            return math.nan, math.nan
        usual = self.usual((name[:10],))
        value = pattern_slope(self.maps[name] - usual, self.maps[DECEMBER] - usual, ground)
        others = []
        for other in self.controls:
            shared = ground & self.near & np.isfinite(self.maps[other])
            if other[:10] != name[:10] and shared.sum() >= 0.5 * (ground & self.near).sum():
                usual = self.usual((name[:10], other[:10]))
                others.append(pattern_slope(self.maps[other] - usual, self.maps[DECEMBER] - usual, ground))
        others = [v for v in others if math.isfinite(v)]
        return value, float(np.std(others, ddof=1)) if len(others) > 3 else math.nan

    def with_error(self, name):
        return self.strength[name], self.error[name]

    def together(self, *days):
        """Mean map of all images of some days."""
        return np.nanmean([self.maps[name] for name in self.usable if name[:10] in days], axis=0)

    def small_circles(self, day):
        """Mean factor of a circle of 5 km around every block, against the median of all control images."""
        change = around_every_point(self.together(day) - self.usual(), masks(5, (5, 6), 0.96)[0], 0.7)
        return 1 + change / self.level

    def best(self, names, value):
        """Of several images of one day the one with the highest value."""
        found = {}
        for name in names:
            if name[:10] not in found or value[name] > value[found[name[:10]]]:
                found[name[:10]] = name
        return found

    def with_strength(self, names):
        """For each day the image that shows most clear ground, if its strength and its error are known."""
        known = [n for n in names if math.isfinite(self.strength[n]) and math.isfinite(self.error[n])]
        return self.best(known, self.clear_share)


# ---------------------------------------------------------------------------
# Discs and circles on maps
# ---------------------------------------------------------------------------

def disc_misfit(place, east, north, values, edge, weights):
    """Fits a flat disc with a soft edge on a sloping plane. Returns the misfit and the height of the disc."""
    middle_east, middle_north, radius = place
    outside = (np.hypot(east - middle_east, north - middle_north) - radius) / edge
    disc = 1 / (1 + np.exp(np.clip(outside, -60, 60)))
    terms = np.stack([disc, np.ones_like(east), east, north], axis=1) * weights[:, None]
    fit = np.linalg.lstsq(terms, values * weights, rcond=None)[0]
    return float(((values * weights - terms @ fit) ** 2).sum()), float(fit[0])


def best_disc(east, north, values, starts, edge, weights=None, step=1.0):
    """Middle (east, north), radius and height of the disc that fits best, by ever smaller steps."""
    weights = np.ones(len(values)) if weights is None else weights

    def misfit(place):
        return disc_misfit(place, east, north, values, edge, weights)[0]

    place = min(starts, key=misfit)
    best = misfit(place)
    while step > 0.004:
        around = [tuple(v + step * sign * (i == axis) for i, v in enumerate(place))
                  for axis in range(3) for sign in (-1, 1)]
        nearest = min(around, key=misfit)
        if misfit(nearest) < best:
            place, best = nearest, misfit(nearest)
        else:
            step /= 2
    return (*place, disc_misfit(place, east, north, values, edge, weights)[1])


def scatter_of_the_middle(east, north, values, place, draws=60):
    """Standard errors of the middle of a disc, from squares of 4 km that are drawn again and again."""
    number = np.unique(np.floor((east + 100) / 4) * 1000 + np.floor((north + 100) / 4), return_inverse=True)[1]
    random, squares, found = np.random.default_rng(1976), number.max() + 1, []
    for _ in range(draws):
        drawn = np.bincount(random.integers(0, squares, squares), minlength=squares)
        found.append(best_disc(east, north, values, [place], 0.5, np.sqrt(drawn[number].astype(float)))[:2])
    return np.std(found, axis=0)


def masks(circle, ring, point):
    """Masks of a circle and of a ring, given in km, for points of the given size."""
    reach = int(ring[1] / point) + 1
    y, x = np.mgrid[-reach:reach + 1, -reach:reach + 1] * point
    distance = np.hypot(x, y)
    return (distance < circle).astype(float), ((distance >= ring[0]) & (distance < ring[1])).astype(float)


def around_every_point(image, mask, least):
    """Mean of the image under a small mask around every point, where at least the given share of it is seen."""
    seen = np.isfinite(image)
    size = [a + b - 1 for a, b in zip(image.shape, mask.shape)]
    rows, columns = (slice(k // 2, k // 2 + n) for k, n in zip(mask.shape, image.shape))
    turned = np.fft.rfft2(mask, size)
    total, number = (np.fft.irfft2(np.fft.rfft2(a, size) * turned, size)[rows, columns]
                     for a in (np.where(seen, image, 0), seen.astype(float)))
    return np.where(number > least * mask.sum(), total / np.maximum(number, 1), np.nan)


# ---------------------------------------------------------------------------
# Section 2: images and rules
# ---------------------------------------------------------------------------

def section_2(dates, record):
    print("Section 2: images and rules")
    names = sorted(dates.rows)
    printed("The archives hold # images of Landsat 1 to 3 that touch the patch", len(names))
    check("they are from October 1972 to December 1978", (names[0][:7], names[-1][:7]) == ("1972-10", "1978-12"))
    printed("Of these #, from # days, can be matched to that of 27 October 1976.",
            len(dates.usable), len({name[:10] for name in dates.usable}))
    printed("# further images of the deserts from # to # E and # to # N.", *(record[key] for key in (
        "images of the deserts", "deserts, west", "deserts, east", "deserts, south", "deserts, north")))
    printed("with points about # m apart",
            (record["film, points along the frame"] + record["film, points across the frame"]) / 2)
    printed("more than # km from C. The factor of an image is # plus the mean change within # km of C, minus the mean "
            "change between # and # km", FAR, 1, INNER, *RING)
    printed("We call its centre, # N, # E,", *C_DEGREES)
    check("this is the point C of the program", math.dist(utm(*C_DEGREES), C) < 10)

    known = record["images measured before the rules"], record["control dates among them"]
    printed("the first session had measured # of the images in red light, nine control dates among them", known[0])
    check("there were nine of them", known[1] == 9)
    events = table("order_of_events.csv")
    check("for all eight tests the rules were on GitHub before the data were opened, and the result came last",
          set(re.findall("[1-8]", " ".join(e["test"] for e in events))) == set("12345678") and all(
              e["rules_on_github_utc"] < e["data_opened_utc"] < e["result_committed_utc"] for e in events))

    drawn, columns = table("strength_by_date.csv"), ("strength", "error", "clear_share")
    computed = sorted(dates.with_strength(dates.usable).items())
    check("Figure 3: strength_by_date.csv agrees with the images", len(drawn) == len(computed) and all(
        row["date"] == day and abs(float(row["sun_height_deg"]) - dates.sun[name]) < 0.06 and all(
            abs(float(row[c]) - getattr(dates, c)[name]) < 6e-4 for c in columns)
        for row, (day, name) in zip(drawn, computed)), f"{len(drawn)} dates")
    months = ("Jan", "Feb", "March", "April", "May", "June", "July", "Aug", "Sept", "Oct", "Nov", "Dec")
    suns = []
    for day, month, year, sun in re.findall(r"(\d+) (\w+)\.? (\d{4})/(\d+)", PAPER):
        image_of = f"{year}-{months.index(month) + 1:02d}-{int(day):02d}"
        heights = [dates.sun[name] for name in [*dates.usable, OCTOBER] if name.startswith(image_of)]
        suns.append(min(heights) - 0.5 <= float(sun) <= max(heights) + 0.5)
    check("Figure 2: the heights of the sun", len(suns) == 12 and all(suns), f"{len(suns)} maps")


# ---------------------------------------------------------------------------
# Section 3: the change and its colours
# ---------------------------------------------------------------------------

def connected(area, start):
    """The part of an area that hangs together with the starting point."""
    part = np.zeros(area.shape, bool)
    part[start] = True
    while True:
        larger = part.copy()
        larger[1:] |= part[:-1]
        larger[:-1] |= part[1:]
        larger[:, 1:] |= part[:, :-1]
        larger[:, :-1] |= part[:, 1:]
        larger &= area
        if (larger == part).all():
            return part
        part = larger


def section_3_change(dates):
    """Returns the four bands of the images of 27 October, 2 December and 21 December 1976."""
    print("Section 3: the change and its colours")
    store, far = np.load(DATA / "images_1976.npz"), dates.distance > FAR

    def factor(before, after):
        change = matched(after, before, far) - before
        return 1 + rise(change, dates.circle, dates.ring) / np.nanmean(before[dates.circle])

    def as_received(key):
        return average(np.where(store[key] > 0, store[key], np.nan), 2)

    present = factor(as_received("1976-10-27_band5"), as_received("1976-12-02_band5"))
    older = factor(as_received("1976-10-27_band5_older"), as_received("1976-12-02_band5_older"))
    printed("The factor of 2 December is # in the present files of the US Geological Survey", present)
    printed("The factor of 2 December is #", older)
    printed("factor # in two processings from two hosts", present)
    check("Test 1 is passed by its rule: a factor between 1.073 and 1.113 in both processings",
          all(1.073 <= value <= 1.113 for value in (present, older)))
    printed("Without bad scan lines it is #.", dates.factor[DECEMBER])
    images = {}
    for name in (OCTOBER, DECEMBER, LATE_DECEMBER):
        shift = int(dates.rows[name]["shift_rows"]), int(dates.rows[name]["shift_columns"])
        images[name] = [moved(average(without_bad_points(store[f"{name[:10]}_band{band}"]), 2), *shift)
                        for band in "4567"]
    printed("The bands 4 to 7 give #, #, # and #.", *map(factor, images[OCTOBER], images[DECEMBER]))

    change = smooth(dates.matched[DECEMBER] - dates.reference, 1000 / 120)
    top = change[dates.distance < 6].mean()
    base = change[(dates.distance > 18) & (dates.distance < 22)].mean()
    middle = np.unravel_index(dates.distance.argmin(), dates.distance.shape)
    area = connected(change > (top + base) / 2, middle).sum() * 0.12 ** 2
    printed("the bright area covers # square kilometres, as much as a disc # km across.",
            area, 2 * math.sqrt(area / math.pi))
    return images


def inverse_covariance(use):
    """Of the changes in four bands on the control dates, with half of the covariance moved to the diagonal."""
    rows = [[float(row[f"band{b}"]) for b in "4567"] for row in table("colour_controls.csv") if row["used_for"] == use]
    covariance = np.cov(np.array(rows).T)
    return np.linalg.inv(0.5 * covariance + 0.5 * np.diag(np.diag(covariance)))


def misfit(change, colour, inverse):
    """Chi-square of a change in four bands after the best amount of a colour, zero or more, is taken away."""
    amount = max(0.0, float(change @ inverse @ colour / (colour @ inverse @ colour)))
    rest = change - amount * colour
    return float(rest @ inverse @ rest)


def section_3_colours(dates, images):
    """Test 4: the change in the four bands, as reflectance, against the colours of snow, bright silt, a white veil and
    a rise by the same share."""
    bands = table("reflectance.csv")
    sine = math.sin(math.radians(float(bands[0]["sun_height_deg"])))
    gain, offset, snow = (np.array([float(row[key]) for row in bands]) for key in ("gain", "offset", "snow"))
    gain, offset, october = gain / sine, offset / sine, images[OCTOBER]
    changes = {day: [matched(after, before, dates.distance > FAR) - before
                     for before, after in zip(october, images[day])] for day in (DECEMBER, LATE_DECEMBER)}

    def reflectance(ground):
        return np.array([np.nanmean(image[ground]) for image in october]) * gain + offset

    def change_on(day, ground):
        rises = [rise(np.where(ground, band, np.nan), dates.circle, dates.ring) for band in changes[day]]
        return np.array(rises) * gain

    ground = reflectance(dates.circle)
    silt = reflectance((dates.distance < 25) & (october[1] > np.nanpercentile(october[1], 90)))
    of_snow, of_silt, of_share = [], [], []
    for day in (DECEMBER, LATE_DECEMBER):
        change, inverse = change_on(day, np.isfinite(changes[day][1])), inverse_covariance(day[:10])
        of_snow.append(misfit(change, snow - ground, inverse))
        of_silt.append(misfit(change, silt - ground, inverse))
        of_share.append(misfit(change, ground, inverse))
    worse = [a - b for a, b in zip(of_snow, of_silt)]
    printed("On 2 and 21 December snow fits worse by # and # in chi-square, where the rule asked for #.", *worse, 6)
    printed("snow fits worse, by # and # in chi-square", *worse)
    check("Test 4 is passed by its rule", worse[1] >= 6 and worse[0] >= 0 and max(of_silt) < 20)
    printed("fits nearly as well as silt, with # and # against # and #.", *of_share, *of_silt)

    seen = np.isfinite(changes[LATE_DECEMBER][1])       # haze was tested on the ground seen on 21 December
    change, inverse, ground = change_on(DECEMBER, seen), inverse_covariance("veil"), reflectance(dates.circle & seen)
    printed("a white veil of haze also fits worse than silt, by #.",
            misfit(change, np.full(4, 0.6) - ground, inverse) - misfit(change, silt - ground, inverse))
    return {day: change[1] for day, change in changes.items()}


def section_3_snow():
    water = {row["date"]: float(row["snow_mm_of_water"]) for row in table("snow_model.csv")}
    spells = []
    for day in sorted(day for day in water if water[day] > 0.05):
        if spells and days_between(spells[-1][-1], day) == 1:
            spells[-1].append(day)
        else:
            spells.append([day])
    longest = max(spells, key=len)
    printed("has snow at the patch on each of the # days from 8 November to 16 February.", len(longest))
    check("the first and the last of these days", (longest[0], longest[-1]) == ("1976-11-08", "1977-02-16"))
    on_images = [water[day] for day in ("1976-11-20", "1976-12-02", "1976-12-21", "1977-02-13")]
    printed("It is thin, # to # mm of water on the days of our images, and the model has # mm on 27 October too.",
            min(on_images), max(on_images), water["1976-10-27"])
    check("the model has no snow on the days of the images of March and April",
          max(water[day] for day in ("1977-03-02", "1977-03-03", "1977-03-20", "1977-04-07")) < 0.05)
    air = [float(row["temperature_c"]) for row in table("weather_model.csv.gz")
           if "1976-10-27" <= row["time_utc"][:10] <= "1976-12-21"]
    printed("From then to 21 December its mean temperature is # degrees below zero.", -np.mean(air))
    gauges = table("rain_gauges.csv")
    away = {row["name"]: math.hypot(*km_from_c(float(row["lat"]), float(row["lon"]))) for row in gauges}
    printed("The two nearest rain gauges, # and # km away, measured neither rain nor snow in this time.",
            *sorted(away.values()))
    days = {row["date"] for row in gauges}
    check("their values are zero on every day from 27 October to 21 December", len(gauges) == 2 * len(days) == 112 and
          (min(days), max(days)) == ("1976-10-27", "1976-12-21") and all(float(row["water_mm"]) == 0 for row in gauges))
    nearer, other = sorted(away, key=away.get)
    amounts = [(row["name"], row["date"], float(row["summary_water_mm"]))
               for row in gauges if float(row["summary_water_mm"] or 0) > 0]
    named = [(row["name"], row["date"], row["summary_water_mm"])
             for row in gauges if row["summary_names_rain_or_snow"] == "yes"]
    printed("Another file has # mm at the nearer one on 30 November", amounts[0][2])
    check("this is its only amount, and it names rain without an amount at each station on one other day",
          [entry[:2] for entry in amounts] == [(nearer, "1976-11-30")] and
          sorted(named) == sorted([(nearer, "1976-11-15", ""), (other, "1976-11-08", "")]))


# ---------------------------------------------------------------------------
# Section 4: before and after
# ---------------------------------------------------------------------------

def section_4_other_dates(dates):
    print("Section 4: before and after")
    printed("a factor of #, two thirds of the rise, on another date", LIMIT)
    check("this is two thirds", abs((LIMIT - 1) / (dates.factor[DECEMBER] - 1) - 2 / 3) < 0.02)
    shown = dates.best([name for name in dates.controls if dates.seen[name] >= 0.2], dates.seen)
    factors = [dates.factor[name] for name in shown.values()]
    printed("On # control dates that show at least a fifth of the circle the factor lies between # and #.",
            len(shown), min(factors), max(factors))
    printed("# to # on # dates; a clouded one at the limit", min(factors), max(factors), len(shown))
    printed("on none of the # control dates was the place nearly as bright", len(shown))
    printed("On # other dates that show enough of the place it was never nearly as bright.", len(shown), where=README)
    bad, change = "1972-11-26_151031", dates.matched["1972-11-26_151031"] - dates.reference
    change = np.where(np.abs(change) <= 0.25 * dates.reference, change, np.nan)
    without_lines = 1 + rise(change, dates.circle, dates.ring) / dates.level
    lowest, next_lowest = sorted(factors)[:2]
    printed("The factor of #, the lowest on a control date, comes from bad scan lines that our filter left in.",
            dates.factor[bad], where=NOTES)
    printed("Without the points that differ from the image of October 1976 by more than a quarter it is #. The next "
            "lowest factor is #.", without_lines, next_lowest, where=NOTES)
    check("it is the lowest", lowest == dates.factor[bad])
    measured = [name for name in dates.usable if math.isfinite(dates.strength[name])]
    others = {day: name for day, name in dates.best(measured, dates.seen).items()
              if name in dates.controls and day not in shown}
    high = [day for day, name in others.items() if dates.strength[name] >= 2 / 3]
    check("Test 2 is unclear by its rule: exactly one control date reaches the limit, 22 November 1978",
          max(factors) < LIMIT and high == ["1978-11-22"])
    late = [(day, name) for day, name in sorted(dates.best(measured, dates.clear_share).items()) if day > "1978-10"]
    printed("One of them reaches the limit, 22 November 1978 with # +- #, so by the rule the test is unclear.", *dates.with_error(dict(late)["1978-11-22"]))
    check("late in 1978 there are four days with an image, and one of them is 22 November",
          [day for day, _ in late] == ["1978-11-04", "1978-11-13", "1978-11-22", "1978-12-01"])
    enough = [(day, name) for day, name in late if dates.clear_share[name] >= 0.1]
    printed("Only that of 13 November has as much clear ground as the rule asks for, and by it, with # +- #, the patch "
            "was temporary.", *dates.with_error(enough[0][1]))
    check("it is the only one, and its strength is below a third",
          [day for day, _ in enough] == ["1978-11-13"] and dates.strength[enough[0][1]] < 1 / 3)

    # the strip of ground in the image of 22 November 1978
    maps, clear = {day: dates.maps[name] for day, name in late}, [day for day, _ in late if day != "1978-11-22"]
    strip = dates.zone & np.isfinite(maps["1978-11-22"])

    def apart(day):
        """How far the map of a day lies from the mean of the other clear images of late 1978, as a share of the rise
        of the patch. A difference that is the same everywhere does not count."""
        others = np.nanmean([maps[other] for other in clear if other != day], axis=0)
        change = (maps[day] - others)[strip & np.isfinite(maps[day] - others)]
        return rms(change - np.median(change)) / (dates.factor[DECEMBER] - 1) / dates.level

    printed("There it differs from the three other images of late 1978 by # of the rise of the patch, these from "
            "each other by at most #.", apart("1978-11-22"), max(map(apart, clear)))
    east, on_strip = average(dates.east, BLOCK), strengths_on_the_strip(dates)
    parts = [strengths_on_the_strip(dates, part) for part in (
        east < -8, (east >= -8) & (east < 0), (east >= 0) & (east < 8), east >= 8)]
    printed("More than 8 km east of C its strength is #.", parts[3]["1978-11-22"])
    before = {day: value for day, value in on_strip.items() if day < "1976-11-17"}
    printed("the three other images have #, # and # of the pattern, and no image from before the test has more than #",
            *(on_strip[day] for day in clear), max(before.values()))
    lowest = max(before, key=before.get)
    check("that is an image of January 1973 with the sun as low", lowest.startswith("1973-01") and
          min(dates.sun[name] for name in dates.usable if name.startswith(lowest)) < dates.sun["1978-11-22_151031"])
    printed("More than 8 km west of C it is #, in the next two parts of 8 km each # and #, and further east #. In the "
            "three other images no part has more than #.", *(part["1978-11-22"] for part in parts),
            np.nanmax([part.get(day, math.nan) for part in parts for day in clear]), where=NOTES)


def strengths_on_the_strip(dates, part=True):
    """Strength for every day on the strip of ground that the image of 22 November 1978 shows, or on a part of it."""
    maps = {name: dates.maps[name] for name in dates.usable if math.isfinite(dates.strength[name])}
    maps[OCTOBER] = average(dates.reference, BLOCK)
    controls = [name for name in maps if name in dates.controls or name == OCTOBER]
    strip, found = dates.zone & part & np.isfinite(maps["1978-11-22_151031"]), {}
    for name in maps:
        points = (strip & np.isfinite(maps[name])).sum()
        if name != DECEMBER and points >= 0.6 * strip.sum() and points > found.get(name[:10], (0, 0))[0]:
            usual = np.nanmedian([maps[other] for other in controls if other[:10] != name[:10]], axis=0)
            found[name[:10]] = points, pattern_slope(maps[name] - usual, maps[DECEMBER] - usual, strip)
    return {day: value for day, (_, value) in found.items()}


def section_4_low_sun(dates):
    clouded = [name for name in dates.rows if name[:10] in ("1976-11-14", "1976-11-15")]
    check("Test 3: no image of 14 and 15 November 1976 can be used",
          clouded and all(dates.rows[name]["usable"] == "no" for name in clouded))
    printed("images with a sun of # degrees or less", dates.sun[DECEMBER])

    # March 1977 against October 1976, and the same for pairs of control days with suns within 5 degrees of each other
    october, march = ("1976-10-27", "1976-10-28"), ("1977-03-02", "1977-03-03")
    pattern = dates.maps[DECEMBER] - dates.usual(october)
    value = pattern_slope(dates.together(*march) - dates.together(*october), pattern, dates.zone)
    days = sorted({name[:10] for name in dates.controls})
    sun = {day: np.mean([dates.sun[name] for name in dates.controls if name[:10] == day]) for day in days}
    others = []
    for first in days:
        for second in days:
            if first < second and days_between(first, second) > 1 and abs(sun[first] - sun[second]) <= 5:
                change = dates.together(second) - dates.together(first)
                if (np.isfinite(change) & dates.near).sum() >= 0.4 * dates.near.sum():
                    pattern = dates.maps[DECEMBER] - dates.usual((first, second))
                    others.append(pattern_slope(change, pattern, dates.zone))
    heights = [dates.sun[name] for name in [*dates.usable, OCTOBER] if name[:10] in october + march]
    printed("both with the sun # to # degrees high, gives a strength of # +- #,",
            min(heights), max(heights), value, rms(others))
    printed("at equal sun, strength # +- #", value, rms(others))
    check("Test 3 is unclear by its rule, which asks for two errors", value < 2 * rms(others))

    best = dates.best([name for name in dates.controls if math.isfinite(dates.strength[name])
                       and dates.clear_share[name] >= 0.1], dates.clear_share).values()
    low, high = [name for name in best if dates.sun[name] < 30], [name for name in best if dates.sun[name] >= 30]

    def mean(values, names):
        return np.mean([values[name] for name in names])

    printed("have a mean strength of #, the # others #.",
            mean(dates.strength, low), len(high), mean(dates.strength, high))
    printed("On the five control dates with the sun below 30 degrees the mean factor is #.", mean(dates.factor, low),
            where=NOTES)
    check("there are five control dates with the sun below 30 degrees", len(low) == 5)


def section_4_fading(dates, changes):
    on = dates.with_strength(dates.usable)
    printed("Its strength was # +- # on 21 December, # +- # on 13 February and # +- # on 7 April 1977.",
            *(value for day in ("1976-12-21", "1977-02-13", "1977-04-07") for value in dates.with_error(on[day])))
    value, error = dates.with_error(on["1977-04-26"])
    check("at the end of April it was gone: on 26 April the strength is within its error", abs(value) < error)
    printed("Values of # and # on 2 and 3 March", dates.strength[on["1977-03-02"]], dates.strength[on["1977-03-03"]])

    seen = np.isfinite(changes[LATE_DECEMBER])
    south, ring = dates.circle & (dates.north <= 0) & seen, dates.ring & seen
    printed("In the southern half of the circle the factor was # on that day and # on 2 December.",
            *(1 + rise(changes[day], south, ring) / dates.reference[south].mean() for day in (LATE_DECEMBER, DECEMBER)))

    near = dates.block_distance < INNER
    highest = np.nanmax(dates.small_circles("1976-12-02")[near]) - 1
    share = [(1 - np.nanmin(dates.small_circles(day)[near])) / highest for day in ("1973-06-12", "1977-09-16")]
    check("Figure 2: in June 1973 and September 1977 a part of the plain is darker by about two thirds of the rise",
          all(0.55 < value < 0.75 for value in share), f"{share[0]:.2f} and {share[1]:.2f}")


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def film_strength(change, pattern, east, north, degree):
    """Strength of the pattern in the film within 22 km of C, with a smooth trend of the given degree left free."""
    use = (np.hypot(east, north) < 22) & np.isfinite(change) & np.isfinite(pattern)
    middle = np.median(change[use])
    use &= np.abs(change - middle) < 4 * 1.4826 * np.median(np.abs(change[use] - middle))
    x, y = east[use] / 22, north[use] / 22
    trend = [x ** i * y ** j for i in range(degree + 1) for j in range(degree + 1 - i)]
    return float(np.linalg.lstsq(np.stack([pattern[use], *trend], axis=1), change[use], rcond=None)[0][0])


def section_4_film(dates, record):
    store = np.load(DATA / "film_1976-11-20.npz")
    against_older, change, december, october = (
        store[key].astype(float) for key in ("against_older_film", "against_landsat", "december", "october"))
    east, north = np.meshgrid(float(store["first_east_km"]) + 0.24 * np.arange(change.shape[1]),
                              float(store["first_north_km"]) - 0.24 * np.arange(change.shape[0]))
    distance, seen = np.hypot(east, north), np.isfinite(change)
    circle, ring = distance < INNER, (distance >= RING[0]) & (distance < RING[1])
    level = np.nanmean(october[circle])
    printed("It ends # km north of C and holds # of the circle, and the next frames are missing",
            record["film, edge north of C"], (seen & circle).sum() / circle.sum())

    # by the rule: against older film, with the larger of two scatters as the error
    places, pairs = table("film_places.csv"), table("film_pairs.csv")
    value = pattern_slope(against_older, december, distance < 22)
    elsewhere = [float(row["strength_against_older_film"]) for row in places if row["strength_against_older_film"]]
    error = max(rms([float(row["strength"]) for row in pairs]), rms(elsewhere))
    printed("the result, # +- #, is unclear.", value, error)
    check("Test 8 is unclear by its rule, which asks for three errors", 0.25 < value < 3 * error)

    # the second measure: against Landsat, with a free trend of third degree
    second = film_strength(change, december, east, north, 3)
    others = [float(row["strength_against_landsat"]) for row in places]
    printed("The surface was chosen on # other places of the frame", len(others))
    printed("The result is # +- #, with at most # at the other places.", second, rms(others), max(map(abs, others)))
    printed("strength # +- #; by a second measure # +- #", value, error, second, rms(others))
    check("by the limits for the second measure the patch was there", second >= 0.5 and second >= 3 * rms(others))
    blocks, middles = np.load(DATA / "film_blocks.npz"), (np.arange(50) - 24.5) * 0.96
    block_east, block_north = np.meshgrid(middles, -middles)
    here = [film_strength(*blocks["km_0"].astype(float), block_east, block_north, degree) for degree in range(5)]
    elsewhere = [film_strength(*blocks[key].astype(float), block_east, block_north, 3)
                 for key in blocks.files if key != "km_0"]
    printed("In blocks of 1 km the same measure gives # +- #, and with other surfaces # to #.",
            here[3], rms(elsewhere), min(here), max(here))

    # two later checks: the height of the sun, and the bright strip along the southern edge
    printed("the sun stood # degrees high in the film, nearly as high as on 27 October (#) and much higher than on "
            "2 December (#).", record["film, height of the sun"], dates.sun[OCTOBER], dates.sun[DECEMBER])
    edge = np.array([north[column, j].min() if column.any() else np.nan for j, column in enumerate(seen.T)])
    inside = north - edge
    strip = np.where(inside >= 0, np.minimum(np.nan_to_num(inside) // 0.5, 50), 0).astype(int)
    away = seen & (np.abs(east) > 22) & (np.abs(east) < 40)
    strips = [change[away & (strip == k)] for k in range(51)]
    medians = [np.median(values) if len(values) > 30 else np.nan for values in strips]
    film, landsat = [], []
    for corrected in (change, change - np.array(medians)[strip]):       # as it is, and without the mean along the edge
        for left_out in range(5):
            use = seen & (inside > left_out) & np.isfinite(corrected) & np.isfinite(december)
            film.append(1 + rise(np.where(use, corrected, np.nan), circle, ring) / level)
            landsat.append(1 + rise(np.where(use, december, np.nan), circle, ring) / level)
    printed("the factor is # to #, against # to # on the same ground on 2 December.",
            min(film), max(film), min(landsat), max(landsat))
    printed("but it ends # to # km west of C.",
            record["film of 6 November, nearest end"], record["film of 6 November, farthest end"])
    good = []
    for row in table("film_by_distance.csv"):
        middle = float(row["km_from_c"])
        zone = seen & np.isfinite(december) & (distance >= middle - 1) & (distance < middle + 1)
        good += [rounds_to(1 + image[zone].mean() / level, row[key])
                 for image, key in ((change, "film_20_november"), (december, "landsat_2_december"))]
    check("Figure 4: film_by_distance.csv agrees with the maps", all(good), f"{len(good)} values")


# ---------------------------------------------------------------------------
# Section 5: the place of the test
# ---------------------------------------------------------------------------

def utm(lat, lon, zone=45):
    """Metres east and north in a UTM zone (WGS84), by the series of Krueger."""
    n = 1 / 298.257223563 / (2 - 1 / 298.257223563)
    radius = 6378137 / (1 + n) * (1 + n ** 2 / 4 + n ** 4 / 64)
    series = (n / 2 - 2 * n ** 2 / 3 + 5 * n ** 3 / 16, 13 * n ** 2 / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240)
    phi, turn = math.radians(lat), math.radians(lon - (6 * zone - 183))
    root = 2 * math.sqrt(n) / (1 + n)
    t = math.sinh(math.atanh(math.sin(phi)) - root * math.atanh(root * math.sin(phi)))
    xi, eta = math.atan2(t, math.cos(turn)), math.atanh(math.sin(turn) / math.hypot(1, t))
    east = eta + sum(a * math.cos(2 * k * xi) * math.sinh(2 * k * eta) for k, a in enumerate(series, 1))
    north = xi + sum(a * math.sin(2 * k * xi) * math.cosh(2 * k * eta) for k, a in enumerate(series, 1))
    return 500000 + 0.9996 * radius * east, 0.9996 * radius * north


def km_from_c(lat, lon):
    east, north = utm(lat, lon)
    return (east - C[0]) / 1000, (north - C[1]) / 1000


def in_error_area(point, row):
    """Place of a point in the error area of a seismic position: 1 is its edge, more is outside."""
    east, north = point[0] - float(row["km_east"]), point[1] - float(row["km_north"])
    turn = math.radians(float(row["long_axis_from_north_deg"]))
    along, across = east * math.sin(turn) + north * math.cos(turn), east * math.cos(turn) - north * math.sin(turn)
    return math.hypot(along / float(row["half_axis_long_km"]), across / float(row["half_axis_short_km"]))


def disc_of_december(dates, target):
    """The flat disc that fits the change of 2 December best, against three states of the plain before the test: the
    image of 27 October, the median of October 1976, and the median of all control images. Returns the distances of its
    middle from the target, the errors of the middle, and the radii."""
    controls = [name for name in dates.controls if dates.seen[name] > 0.2] + [OCTOBER]
    of_october = [name for name in controls if name.startswith("1976-10")]
    states = [dates.reference, *(np.nanmedian([dates.matched[name] for name in names], axis=0)
                                 for names in (of_october, controls))]
    east, north = average(dates.east, BLOCK), average(dates.north, BLOCK)
    starts = [(x, y, r) for x in np.arange(-6, 7, 2.0) for y in np.arange(-6, 7, 2.0) for r in (8.0, 10.0, 12.0, 14.0)]
    from_target, errors, radii = [], [], []
    for state in states:
        change = average((dates.matched[DECEMBER] - state) / dates.level, BLOCK)
        use = (np.hypot(east, north) < 24) & np.isfinite(change)
        disc = best_disc(east[use], north[use], change[use], starts, 0.5)
        from_target.append(math.dist(disc[:2], target))
        errors.extend(scatter_of_the_middle(east[use], north[use], change[use], disc[:3]))
        radii.append(disc[2])
    return from_target, errors, radii


def small_disc(dates, target):
    """The small bright disc at the target on 10 October 1976. Returns for images of October the step at the target, the
    number of other places and how many of them have as high a step. Then the radius and the height of the disc."""
    circle, ring = masks(1.9, (2.3, 3.3), 0.12)
    distance = np.hypot(dates.east - target[0], dates.north - target[1])
    at = np.unravel_index(distance.argmin(), distance.shape)
    other_years = [name for name in dates.controls if dates.seen[name] > 0.2 and not name.startswith("1976")]
    usual = np.nanmedian([dates.matched[name] for name in other_years], axis=0)
    level = around_every_point(dates.reference, circle + ring, 0.3)
    mean, square = (around_every_point(image, circle + ring, 0.3) for image in (usual, usual ** 2))
    rough = np.sqrt(np.maximum(square - mean ** 2, 0)) / mean
    net = np.zeros(distance.shape, bool)
    net[::8, ::8] = True
    net &= (distance > 5) & (distance < 30) & (rough < 1.5 * rough[at])        # places on ground of the same kind
    steps = {}
    for name in ("1976-10-10_152031", "1976-10-10_152032", OCTOBER, "1976-10-28_152031"):
        change = dates.matched[name] - usual
        step = (around_every_point(change, circle, 0.75) - around_every_point(change, ring, 0.5)) / level
        others = step[net & np.isfinite(step)]
        steps[name] = step[at], len(others), int((others >= step[at]).sum())
    change = (dates.matched["1976-10-10_152032"] - usual) / np.nanmean(dates.reference[distance < 5])
    use = (distance < 6) & np.isfinite(change)
    offsets = np.arange(-2.4, 2.5, 0.8)
    starts = [(x, y, r) for x in offsets for y in offsets for r in (1.2, 1.6, 2.0, 2.4, 2.8, 3.4)]
    east, north = dates.east[use] - target[0], dates.north[use] - target[1]
    *_, radius, height = best_disc(east, north, change[use], starts, 0.12, step=0.4)
    return steps, radius, height


def section_5_target(dates, places, at):
    """Returns the diameters of the disc that fits the change of 2 December."""
    from_c, target = {name: math.hypot(*point) for name, point in at.items()}, at["G0, target for air drops"]
    printed("in radius around G0 at # N, # E,", *G0_DEGREES)
    check("the target of the table is this point", math.dist(target, km_from_c(*G0_DEGREES)) < 0.001)
    from_target, errors, radii = disc_of_december(dates, target)
    here = from_c["G0, target for air drops"]
    printed(", # km from C and # to # km from the middle of the flat disc that fits the change best",
            here, min(from_target), max(from_target))
    check("this middle is known to about a kilometre", 0.5 < min(errors) and max(errors) < 1.5)
    printed("The rule of Test 7 asked for # km.", 8)
    printed("target # km from C", here)
    check("Test 7 is passed by its rule", here <= 8)
    known = [from_c[name] for name, row in places.items() if not row["kind"].startswith("seismic")]
    printed("All five places of tests and targets that we knew lie # to # km from C.", min(known), max(known))
    check("there are five of them", len(known) == 5)
    place_of_1973 = at["Test of 27 June 1973"]
    printed("Gupta found that test in Landsat images # km further east.", math.dist(place_of_1973, target))
    printed("Gupta's place, # km from C, is also in the patch.", from_c["Test of 27 June 1973"])
    printed("moves to # km from C.",
            math.hypot(*(at["Gupta 1995"][axis] + target[axis] - place_of_1973[axis] for axis in (0, 1))))

    marks = table("film_marks.csv")
    printed("Both marked the same spot in the image of 11 September 1976, # and # m from G0",
            *(1000 * math.dist((float(mark["km_east"]), float(mark["km_north"])), target) for mark in marks))
    check("both were about half sure of it", all(45 <= float(mark["sure_of_100"]) <= 55 for mark in marks))
    steps, radius, height = small_disc(dates, target)
    printed("On 10 October, # days after the air test of 26 September, a small disc around G0 with a radius of # km is "
            "brighter by a factor of # in Landsat.", days_between("1976-09-26", "1976-10-10"), radius, 1 + height)
    on_the_day = [steps[name] for name in steps if name.startswith("1976-10-10")]
    check("in both images of that day none of more than 500 other places has such a step",
          all(others > 500 and higher == 0 for _, others, higher in on_the_day))
    left = [steps[name][0] / max(step for step, _, _ in on_the_day) for name in (OCTOBER, "1976-10-28_152031")]
    check("at the end of October most of it was gone", max(left) < 0.5, f"{left[0]:.2f} and {left[1]:.2f} are left")
    printed("It changes our factor by only #,", height * (radius / INNER) ** 2)
    return [2 * radius for radius in radii]


def section_5_stations(places, at):
    from_c, target = {name: math.hypot(*point) for name, point in at.items()}, at["G0, target for air drops"]
    gupta, today = places["Gupta 1995"], places["ISC Bulletin in 2026"]
    printed("Gupta puts the test # km southwest of C, with a small error area that should hold the true place in # of "
            "100 cases", from_c["Gupta 1995"], int(gupta["holds_of_100"]))
    check("this area holds neither C nor G0", in_error_area((0, 0), gupta) > 1 and in_error_area(target, gupta) > 1)
    listed = math.hypot(*at["ISC reference list"])
    printed("the bomb did not burst at G0, which is # km away.", math.dist(at["ISC reference list"], target))
    printed("the seismic position that is listed as a reference lies # km from C.", listed)
    for text in (PAPER, README):
        printed("the one that is listed as a reference lies # km away", listed, where=text)
    printed("have it # and # km west-southwest of C, and a British study about # km southwest.",
            from_c["ISC Bulletin in 1995"], from_c["NEIS"], from_c["British study"])
    printed("The bulletin of today has it # km northeast. Its error area, about # by # km, should hold the true place "
            "in # of 100 cases", from_c["ISC Bulletin in 2026"], 2 * float(today["half_axis_long_km"]),
            2 * float(today["half_axis_short_km"]), int(today["holds_of_100"]))
    check("this area holds both C and G0", in_error_area((0, 0), today) < 1 and in_error_area(target, today) < 1)
    bearings = {"Gupta 1995": -135, "British study": -135, "ISC Bulletin in 1995": -112.5, "NEIS": -112.5,
                "ISC Bulletin in 2026": 45}
    check("the directions from C are southwest, west-southwest and northeast", all(
        abs(math.degrees(math.atan2(*at[name])) - bearing) < 12 for name, bearing in bearings.items()))
    bursts = [name for name, row in places.items() if row["kind"] == "seismic, another test"]
    away = [math.dist(at[name], target) for name in bursts]
    printed("In Gupta's study five other air bursts lie # to # km from G0", min(away), max(away))
    check("G0 is outside the error areas of all five", len(bursts) == 5 and all(
        in_error_area(target, places[name]) > 1 for name in bursts))


def section_5(dates):
    """Returns the diameters of the disc that fits the change of 2 December."""
    print("Section 5: the place of the test")
    places = {row["name"]: row for row in table("places.csv")}
    at = {name: km_from_c(float(row["lat"]), float(row["lon"])) for name, row in places.items()}
    check("the kilometres of places.csv agree with its degrees", all(
        math.dist(at[name], (float(row["km_east"]), float(row["km_north"]))) < 0.002 for name, row in places.items()))
    check("Figure 5: the places stand where the table has them", all(
        f"({row['km_east']},{row['km_north']})" in PAPER
        for row in places.values() if row["kind"] != "seismic, another test"))
    diameters = section_5_target(dates, places, at)
    section_5_stations(places, at)
    return diameters


# ---------------------------------------------------------------------------
# Section 6: natural causes
# ---------------------------------------------------------------------------

def section_6_places(record):
    """Test 5: circles on a net of 10 km in the deserts, in pairs of successive images whose later one has the sun below
    30 degrees."""
    print("Section 6: natural causes")
    rows = table("natural_changes.csv.gz")
    factor = np.array([float(row["factor"]) for row in rows])
    high, low, pairs = factor > LIMIT - 1e-6, factor < 2 - LIMIT + 1e-6, {}
    number = [pairs.setdefault(row["pair"], len(pairs)) for row in rows]
    printed("We laid the same circles on # places in the deserts, in # pairs of successive images",
            len(rows), len(pairs))
    printed("At # places the factor is # or more, and at # it fell by as much.", high.sum(), LIMIT, low.sum())

    # the upper limit of the rate: whole pairs of images are drawn again and again
    counts = np.stack([np.bincount(number), np.bincount(number, high)], axis=1)
    drawn = np.random.default_rng(1976).integers(0, len(counts), (2000, len(counts)))
    of_all, of_high = counts[drawn].sum(axis=1).T
    upper = 1000 * np.percentile(of_high / of_all, 95)
    printed("The upper limit of the rate is # in 1,000 places, and the rule allowed # for a pass.", upper, 25)
    printed("# of # places; limit # in 1,000, allowed #", high.sum(), len(rows), upper, 25)
    printed("at # of # places between two images", high.sum(), len(rows), where=README)
    check("Test 5 is unclear by its rule: the limit is above 25 and the rate below 50 in 1,000",
          upper > 25 and high.mean() < 0.05)

    # how much of this is cloud: by the catalogue, and by eye
    clear = {row["pair"] for row in table("natural_pairs.csv") if max(int(row["cloud_of_first"]),
                                                                      int(row["cloud_of_second"])) <= 1}
    in_clear = np.array([row["pair"] in clear for row in rows])
    printed("In the # pairs of images with at most a hundredth of cloud by the catalogue the rate is # in 1,000, or # "
            "of # places, and in the others # in 1,000, or # of #.", len(clear & set(pairs)), *(value for part in (
                in_clear, ~in_clear) for value in (1000 * high[part].mean(), high[part].sum(), part.sum())))
    looked_at = table("natural_rises_by_eye.csv")
    seen = [row["seen"] for row in looked_at]
    plain, probable = seen.count("cloud, haze or shadow"), seen.count("probably cloud, haze or shadow")
    printed("we looked at # of the rises, drawn at random. By eye # are plainly of this kind and # more probably.",
            len(looked_at), plain, probable)
    place = ("pair", "east_m", "north_m", "factor")
    rises = {tuple(row[key] for key in place) for row, rose in zip(rows, high) if rose}
    check("they are different places among these rises", len({tuple(row[key] for key in place) for row in looked_at}
                                                             & rises) == len(looked_at))
    clouded = [("cloud" in row["seen"]) for row in looked_at if row["pair"] in clear]
    printed("# of them come from the # clear pairs, and # of these hold cloud, haze or a shadow all the same. # rises "
            "are plainly a change of the ground, # come from snow on mountains nearby, and # stay unclear.",
            len(clouded),
            len(clear & set(pairs)), sum(clouded), *(seen.count(word) for word in (
                "change of the ground", "snow on mountains nearby", "unclear")), where=NOTES)

    printed("But # of the # rises that we saw from the clear pairs are clouded too.", sum(clouded), len(clouded))

    windows = {}
    for row, value in zip(rows, factor):
        windows.setdefault((row["pair"], row["window"]), []).append((value, row["still_there"] == "yes"))
    windows = [window for window in windows.values() if len(window) >= 10]
    highest = [max(value for value, _ in window) for window in windows]
    ours = record["rise of the patch, measured as the natural ones"]
    printed("Of # windows of 80 by 75 km, the size that the first session had searched, # hold such a rise, "
            "# one as strong as ours.", len(windows), sum(value > LIMIT - 1e-6 for value in highest),
            sum(value > ours - 1e-6 for value in highest))
    printed("the next clear image from the same orbit, which leaves # windows.",
            sum(any(lasting for _, lasting in window) for window in windows))
    lasting, no_later = (sum(row["still_there"] == word for row in rows) for word in ("yes", "not seen again"))
    printed("Of the # rises, # have no later image and were counted as gone, and of the other # only # lasted.",
            high.sum(), no_later, high.sum() - no_later, lasting)


def section_6_free_centre():
    """The same with the middle of the circle free, on a net of 2 km. The maps hold for every point the change of a
    circle around it in units of 1/10000, or -32768 if the place cannot carry a patch or is not clear."""
    store, nothing, limit = np.load(DATA / "natural_maps.npz"), -32768, round((LIMIT - 1) * 10000)
    y, x = np.meshgrid(np.arange(-18, 19) * 2, np.arange(-20, 21) * 2, indexing="ij")
    near, far = np.hypot(x, y) <= 8, np.hypot(x, y) > 20
    windows, targets, ours = [], [], None
    for row in table("natural_pairs.csv"):
        change = store["pair_" + row["pair"]].astype(int)
        rows, columns = change.shape
        east, north = np.meshgrid(float(row["west_m"]) + 2000 * np.arange(columns),
                                  float(row["north_m"]) - 2000 * np.arange(rows))
        carries = change > nothing
        on_net = carries & (east // 10000 * 10000 == east) & (north // 10000 * 10000 == north)
        from_c, zone = np.full(change.shape, math.inf), int(row["utm_zone"])
        if row["test_between"] == "yes":
            middle = utm(*C_DEGREES, zone)
            from_c = np.hypot(east - middle[0], north - middle[1])

        window = (float(row["east_edge_m"]) - east) // 80000 * 100 + (float(row["north_edge_m"]) - north) // 75000
        for number in np.unique(window):
            use = carries & (window == number) & (from_c > 40000)                # without the patch itself
            if (use & on_net).sum() >= 10:
                windows.append(change[use].max() >= limit)

        # a window of 80 by 72 km around a target: the share of it that can carry a patch, whether there is a rise
        # within 8 km of the target, and the highest value more than 20 km from it
        padded = np.full((rows + 36, columns + 40), nothing)
        padded[18:18 + rows, 20:20 + columns] = change

        def around(i, j):
            part = padded[i:i + 37, j:j + 41]
            return (part > nothing).mean(), part[near].max() >= limit, part[far].max()

        targets += [around(i, j) for i, j in zip(*np.nonzero(on_net & (from_c > 80000)))]
        if "_151032_" in row["first_picture"] and from_c.min() < 3000:
            target = utm(*G0_DEGREES, zone)
            ours = around(*np.unravel_index(np.hypot(east - target[0], north - target[1]).argmin(), change.shape))
    printed("With free centres # of the # windows hold such a rise.", sum(windows), len(windows))
    share, rises, quiet = (np.array(column) for column in zip(*targets))
    quiet, counted = quiet < limit, []
    for least in (0, 0.45, 0.60, 0.70):
        counted += [least, (rises & quiet & (share >= least)).sum(), (quiet & (share >= least)).sum()]
    printed("With points of the net as targets it is # among #.", *counted[1:3])
    printed("Where at least #, # and # of the window can carry a patch, it is # among #, # among # and # among #.",
            *counted[3::3], *(counted[k] for k in (4, 5, 7, 8, 10, 11)))
    printed("Here this share is #.", ours[0])
    check("at the true target there is a rise within 8 km, and none more than 20 km away", ours[1] and ours[2] < limit)


def section_6_same_plain(dates):
    """Between successive clear days: the highest and the lowest factor of a circle of 10 km whose middle lies within
    20 km of C. Left out are the pairs in which the patch itself came or went, so that the factor at C changed by the
    limit or more."""
    circle, ring = masks(INNER, RING, 0.48)
    maps = {name: average(np.where(dates.clear[name], dates.matched[name], np.nan), 4) for name in dates.usable}
    maps[OCTOBER], distance = average(dates.reference, 4), average(dates.distance, 4)
    days = {day: np.nanmean([maps[name] for name in maps if name.startswith(day)], axis=0)
            for day in {name[:10] for name in maps}}
    clear = [day for day in sorted(days) if np.isfinite(days[day][distance < 20]).mean() >= 0.5]
    found = []
    for first, second in zip(clear, clear[1:]):
        change = days[second] - days[first]
        far = np.isfinite(change) & (distance > FAR)
        change -= np.median(change[far]) if far.sum() > 300 else 0
        factor = 1 + (around_every_point(change, circle, 0.5) - around_every_point(change, ring, 0.5)) / dates.level
        at_c, factor = factor.flat[distance.argmin()], np.where(distance <= 20, factor, np.nan)
        if 1 < days_between(first, second) <= 400 and not abs(at_c - 1) >= LIMIT - 1 and np.isfinite(factor).any():
            found += [(factor.flat[place], distance.flat[place], f"{first} to {second}")
                      for place in (np.nanargmax(factor), np.nanargmin(factor))]
    highest, lowest = max(found), min(found)
    printed("A circle of the same size # km from C had a factor of # between 7 April and 31 May 1977, and one at # km "
            "had # between 14 March and 12 June 1973.", highest[1], highest[0], lowest[1], lowest[0])
    check("these are the days", (highest[2], lowest[2]) == ("1977-04-07 to 1977-05-31", "1973-03-14 to 1973-06-12"))

    distance, highest, away = dates.block_distance, [], []
    for day, area in (("1976-12-02", dates.block_distance < INNER), ("1973-03-14", dates.block_distance > RING[0]),
                      ("1977-04-07", dates.block_distance > RING[0])):
        factor = np.where(area & (distance < 30), dates.small_circles(day), np.nan)
        highest.append(np.nanmax(factor))
        away.append(distance.flat[np.nanargmax(factor)])
    printed("Within 5 km of a point, against the median of the control images, the factor reached # in the patch on "
            "2 December 1976, but # on 14 March 1973 and # on 7 April 1977 at the edge of the silt, # and # km from C.",
            *highest, *away[1:])


def section_6_shape():
    shapes = [(row["window"], float(row["share_explained_by_a_disc"])) for row in table("natural_shapes.csv")]
    patch = max(share for window, share in shapes if window == "the patch")
    others = [share for window, share in shapes if window != "the patch"]
    printed("A flat disc explains # of its change map, against a median of # for # natural cases.",
            patch, np.median(others), len(others))
    check("five of these are as round", sum(share >= patch for share in others) == 5)


def section_6_wind(dates):
    model = table("weather_model.csv.gz")
    hours = np.array([row["time_utc"] for row in model], "datetime64[m]")
    wind, gust = (np.array([float(row[key] or "nan") for row in model]) for key in ("wind_m_s", "gust_m_s"))
    windy = (hours >= np.datetime64("1976-10-27")) & (hours < np.datetime64("1976-11-21")) & (wind > 10)
    check("the model has one windy day from 27 October to 20 November 1976, the 12th of November",
          {str(hour)[:10] for hour in hours[windy]} == {"1976-11-12"})
    printed("12 November, # days before the test, with # hours above 10 m/s and gusts of # m/s.",
            days_between("1976-11-12", "1976-11-17"), windy.sum(), gust[windy].max())
    reports = [row for row in table("weather_stations.csv") if float(row["strongest_wind_m_s"] or 0) > 10]
    away = [math.hypot(*km_from_c(float(row["lat"]), float(row["lon"]))) for row in reports]
    printed("Weather stations # to # km away reported more than 10 m/s on # days of this time.",
            min(away), max(away), len({row["date"] for row in reports}))

    best = dates.best([name for name in dates.usable if dates.seen[name] >= 0.2], dates.seen)
    factor = {**{day: dates.factor[name] for day, name in best.items()}, "1976-10-27": 1.0}
    days, rises, windy_hours, pairs, no_weather = sorted(factor), [], [], [], {}
    for first, second in zip(days, days[1:]):
        between = (hours >= np.datetime64(first + "T04:00")) & (hours < np.datetime64(second + "T04:00"))
        if days_between(first, second) == 1:
            continue
        if between.sum() < 24 * days_between(first, second):
            no_weather[first, second] = factor[second] - factor[first]
        elif first < "1976-11-17" <= second:
            before_december = (wind[between] > 10).sum()
        else:
            rises.append(factor[second] - factor[first])
            windy_hours.append((wind[between] > 10).sum())
            pairs.append(first)
    printed("Between # other pairs of clear images, more than a day apart and with weather data, the factor never rose "
            "by more than #, although # of them had more windy hours in the model, up to #.",
            len(rises), max(rises), sum(number > before_december for number in windy_hours), max(windy_hours))
    printed("The same lines make the largest rise between the other pairs of images in Section 6.1, #. Without this "
            "pair it is #.", max(rises), sorted(rises)[-2], where=NOTES)
    check("this pair begins with the image of 26 November 1972", pairs[int(np.argmax(rises))] == "1972-11-26")
    largest = [no_weather["1973-09-11", "1973-09-28"], no_weather["1977-09-17", "1978-11-13"]]
    printed("From 11 to 28 September 1973 the factor rose by #, and from 17 September 1977 to 13 November 1978 by #.",
            *largest, where=NOTES)

    def on_common_ground(first, second):
        """The rise on the ground that both images show, without the points that differ by more than a quarter."""
        before, after = dates.matched[best[first]], dates.matched[best[second]]
        change = np.where(np.abs(after / before - 1) <= 0.25, after - before, np.nan)
        return rise(change, dates.circle, dates.ring) / dates.level

    printed("On the ground that both images show, without the points that differ by more than a quarter, the rises are "
            "# and #.", on_common_ground("1973-09-11", "1973-09-28"), on_common_ground("1977-09-17", "1978-11-13"),
            where=NOTES)
    check("no other pair without weather data rose as much", sorted(no_weather.values())[-2:] == sorted(largest))
    printed("From 2 to 3 March 1977, on neighbouring orbits, it rose by #.",
            factor["1977-03-03"] - factor["1977-03-02"], where=NOTES)


def section_6_look(dates):
    """Returns the diameter of the patch in the look without dates."""
    areas = table("look_without_dates.csv")
    first, days = areas[0], areas[0]["dates"].split()
    printed("a new session was given the # images under random names", len(dates.usable))
    printed("it put this patch first of eight, # km from C,",
            math.hypot(float(first["km_east"]), float(first["km_north"])))
    printed("first of # areas", len(areas))
    check("it named seven dates for it, all after the test", len(days) == 7 and min(days) > "1976-11-17")
    check("Test 6 is unclear by its rule: more than two dates besides those of December",
          {"1976-12-02", "1976-12-21"} < set(days) and len(days) > 4 and first["sign"] == "brighter")
    first_date = {area["dates"].split()[0]: area for area in areas}
    may, september = first_date["1977-05-31"], first_date["1977-09-16"]
    printed("such as a bright area # km wide at the end of May 1977 and a dark one # km wide in September 1977",
            float(may["diameter_km"]), float(september["diameter_km"]))
    check("the one is brighter and the other darker", (may["sign"], september["sign"]) == ("brighter", "darker"))
    return float(first["diameter_km"])


# ---------------------------------------------------------------------------
# Limitations, abstract, README
# ---------------------------------------------------------------------------

def the_rest(dates, record, diameters):
    print("Limitations, abstract, Table 1 and README")
    before, after = days_between("1976-10-27", "1976-11-17"), days_between("1976-11-17", "1976-12-02")
    size, factor = (min(diameters), max(diameters)), dates.factor[DECEMBER]
    for text in (PAPER, README):
        printed("In a Landsat image taken # days later, a round patch of gravel plain on the range, # to # km across, "
                "is brighter in red light by a factor of # than # days before the explosion.",
                after, *size, factor, before, where=text)
    printed("a round area # to # km across on China's test range, centred at # N, # E, became brighter in red light "
            "by a factor of #", *size, *C_DEGREES, factor)
    printed("The patch, # days before the test (a) and # days after it (b)", before, after)
    printed("The last clear image before the test is # days older", before)
    june = dates.with_strength(dates.usable)["1973-06-30"]
    printed("Three days later the factor is # and the strength # +- #.", dates.factor[june], *dates.with_error(june))
    clearest = dates.best([name for name in dates.usable if dates.seen[name] >= 0.2], dates.seen)
    steps = [dates.factor[clearest[second]] - dates.factor[clearest[first]]
             for first, second in (("1973-06-12", "1973-06-30"), ("1977-05-13", "1977-05-31"))]
    printed("Since 12 June it had risen by #, but from 13 to 31 May 1977, without a test, it rose by # too. The high sun "
            "(# degrees) may hide a change.", *steps, dates.sun[june])
    for text in (PAPER, README):
        printed("Their rules were fixed before the original files for each test were opened, but after the patch had "
                "been measured in # images.", record["images measured before the rules"], where=text)
    results = re.findall(r"& (pass|unclear|fail) &", PAPER)
    check("Table 1: three tests passed, five unclear, none failed",
          [results.count(word) for word in ("pass", "unclear", "fail")] == [3, 5, 0])
    printed("holds the # usable images in red light", len(dates.usable))
    printed("the # places and # maps of the natural changes",
            len(table("natural_changes.csv.gz")), len(table("natural_pairs.csv")))
    printed("the results at its # places", len(table("film_places.csv")))
    printed("These need the original images, about # GB", record["original images"])
    printed("but # serious and # smaller points", record["reviews, serious points"], record["reviews, smaller points"])
    printed("one of them found a factor of #, and the other, from two older files that it fetched itself, #.",
            record["first review, factor"], record["second review, factor"])


def main():
    warnings.simplefilter("ignore", RuntimeWarning)             # means over places without a value
    record = {row["what"]: float(row["value"]) for row in table("from_the_record.csv")}
    dates = Dates()
    section_2(dates, record)
    changes = section_3_colours(dates, section_3_change(dates))
    section_3_snow()
    section_4_other_dates(dates)
    section_4_low_sun(dates)
    section_4_fading(dates, changes)
    section_4_film(dates, record)
    diameters = section_5(dates)
    section_6_places(record)
    section_6_free_centre()
    section_6_same_plain(dates)
    section_6_shape()
    section_6_wind(dates)
    diameters.append(section_6_look(dates))
    the_rest(dates, record, diameters)
    print()
    if count["FAIL"]:
        print(f"{count['FAIL']} OF {sum(count.values())} CHECKS FAILED")
        raise SystemExit(1)
    print(f"ALL {count['PASS']} CHECKS PASSED")


if __name__ == "__main__":
    main()
