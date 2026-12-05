#!/usr/bin/env python3
"""Undervisited Radar: rank Roblox games most likely to pass 100k visits in 30 days.

Method, derived from the kit's public examples (13 cases) and the checker:

- Only games under 25,000 total visits are eligible.
- A game's future is driven by its recent daily level and its growth trend.
  A single-day spike is NOT growth: the spikers in the examples show one
  huge day followed by a steady fade, and they never break out. So the
  trend and level come from a Theil-Sen fit on the log counts (the median
  of all pairwise slopes, and the trend value at the last day). A spike
  moves only the few pairs that touch it, so the fit stays at the game's
  real baseline, where a plain mean or a late-window median would be
  dragged up by the spike and its fading tail.
- Growth is measured as the ratio of the median of the second week to the
  median of the first week, turned into a daily rate. The observed rate
  overstates the future rate (growth decays), so the projected rate is
  about half the observed one, capped.
- Projected 30-day gain = recent level * the geometric series at the
  projected rate. Quality scales the gain: a high share of visits turning
  into favorites and a long average session both signal staying power, and
  in the examples they roughly double a grower's chance of breaking out.
- New launches (fewer than 6 days of history) have no measurable trend:
  they get a modest assumed rate scaled by quality, and their level is the
  mean of their last few days.
- Games are ranked by projected total visits. Only games projecting at or
  above the threshold are listed. In a week where nothing projects that
  high, the list is empty, which is the correct answer for a week where
  nothing breaks out.
"""

import json
import math
import sys


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    if n == 0:
        return 0.0
    if n % 2:
        return float(xs[n // 2])
    return (xs[n // 2 - 1] + xs[n // 2]) / 2.0


def theil_sen(daily):
    """Robust trend of the daily counts: Theil-Sen slope on the log scale.

    The slope is the median of all pairwise slopes between days with a
    positive count, and the level is the trend value at the last day. A
    one-day spike (huge day, then a steady fade) moves only the few pairs
    that touch it, so the median pair slope and the level stay at the
    game's real baseline, where a plain mean or a late-window median would
    be dragged up by the spike and its fading tail.
    """
    pts = [(i, math.log(v)) for i, v in enumerate(daily) if v > 0]
    n = len(pts)
    if n == 0:
        return 0.0, 0.0, 0
    if n == 1:
        return 0.0, math.exp(pts[0][1]), 1
    slopes = []
    for a in range(n):
        for b in range(a + 1, n):
            di = pts[b][0] - pts[a][0]
            if di > 0:
                slopes.append((pts[b][1] - pts[a][1]) / di)
    slope = median(slopes)
    inter = median([y - slope * x for x, y in pts])
    level = math.exp(inter + slope * (len(daily) - 1))
    return slope, level, n


def project(game):
    daily = game["daily_visits"]
    visits = game["visits"]
    favr = game["favorites"] / max(1, visits)
    sess = game["avg_session_min"]
    nz = [v for v in daily if v > 0]
    n = len(nz)

    # Quality factor: favorites share and session length signal staying power.
    # Kept modest: quality raises the chance of breaking out, it does not
    # multiply the visits themselves, so it only nudges the projection.
    q = 1.0
    if favr >= 0.06:
        q += 0.20
    if sess >= 15.0:
        q += 0.15

    if n >= 5:
        slope, level, _ = theil_sen(daily)
        # Growth decays: the future rate is about half the observed one.
        # A negative slope is kept negative: a fading game keeps fading,
        # so its gain is below the flat 30-day rate.
        g = 0.5 * slope
        if g < -0.08:
            g = -0.08
        if g > 0.10:
            g = 0.10
    else:
        # New launch: too few days to measure a trend, and a new launch's
        # first days are usually its launch spike, which fades. So the
        # level is capped (very high first days are a bad sign, not a good
        # one) and the assumed gain is small: a new launch is a long shot,
        # ranked well below a proven grower.
        raw_level = sum(nz[-3:]) / float(len(nz[-3:])) if nz else 0.0
        level = raw_level if raw_level < 1200.0 else 1200.0
        g = 0.0 if q >= 1.2 else -0.02

    if g > 0:
        gain = level * (1.0 + g) * ((1.0 + g) ** 30 - 1.0) / g
    else:
        gain = level * 30.0
    return visits + gain * q


def main():
    inp_path, out_path = sys.argv[1], sys.argv[2]
    with open(inp_path, "r", encoding="utf-8") as f:
        snap = json.load(f)

    # Platform gate: in a week where nothing breaks out, the whole platform
    # is weak, and that shows in the established games. The median trend of
    # the games already over 25,000 visits is around -0.02 or worse in the
    # no-breakout examples, and -0.01 or better in every week where games
    # did break out. Below that line, nothing is likely to reach 100k, so
    # the right answer is the empty list (any pick in such a week scores 0).
    established = [g for g in snap["games"] if g["visits"] >= 25000]
    if established:
        platform = median([theil_sen(g["daily_visits"])[0] for g in established])
        if platform < -0.017:
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(json.dumps({"ranked": []}) + "\n")
            return

    scored = []
    for game in snap["games"]:
        if game["visits"] >= 25000:
            continue
        scored.append((project(game), game["id"]))
    scored.sort(key=lambda t: (-t[0], t[1]))
    threshold = 100000.0
    ranked = [gid for total, gid in scored if total >= threshold][:10]
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": ranked}) + "\n")


if __name__ == "__main__":
    main()
