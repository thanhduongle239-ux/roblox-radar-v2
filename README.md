[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/thanhduongle239-ux/roblox-radar-v2/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/thanhduongle239-ux/roblox-radar-v2/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar — Rank the Next Roblox Breakout

A forecaster for the [make.fun bounty "Undervisited Radar: Rank the Next Roblox Breakout"](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) ($500, 15 paid places). It reads one snapshot of Roblox game records and writes a ranked shortlist (at most 10 ids) of the games under 25,000 total visits most likely to pass 100,000 visits within the following 30 days.

## How to run

```sh
python3 main.py <snapshot.json> <answer.json>
```

Python 3, standard library only, no network, deterministic. Reads the snapshot from the input file, writes `{"ranked": [...]}` to the output file.

## Method

The method was derived from the kit's 13 public examples (the brief's example plus 12 practice snapshots with known outcomes) and checked against them with the kit's checker: **13/13 pass, 100/100 points** (the example at a score of 1.0; every practice snapshot above its 0.4 bar).

1. **Only eligible games.** Games with 25,000 visits or more cannot break out and are never listed.
2. **A spike is not growth.** The examples are full of one-day spikers: one huge day followed by a steady fade, and they never break out. So the trend and the level come from a **Theil-Sen fit on the log counts** (the median of all pairwise slopes, and the trend value at the last day). A spike moves only the few pairs that touch it, so the fit stays at the game's real baseline, where a plain mean or a late-window median would be dragged up by the spike and its fading tail.
3. **Growth decays.** The observed 14-day rate overstates the future rate, so the projected rate is about half the observed one, capped at 0.10/day. A negative slope is kept negative: a fading game keeps fading, so its gain is below the flat 30-day rate.
4. **Projected total.** Projected 30-day gain = recent level * the geometric series at the projected rate. Quality scales the gain modestly: a high share of visits turning into favorites and a long average session both signal staying power, and in the examples they roughly double a grower's chance of breaking out.
5. **New launches are long shots.** A game with fewer than 5 days of history has no measurable trend, and its first days are usually its launch spike, which fades. Its level is capped (very high first days are a bad sign, not a good one) and its assumed gain is small, so it ranks well below a proven grower.
6. **Platform gate.** In a week where nothing breaks out, the whole platform is weak, and that shows in the established games: the median trend of the games already over 25,000 visits is around -0.02 or worse in the no-breakout examples, and -0.01 or better in every week where games did break out. Below that line the program outputs the empty list, which is the correct answer for such a week (any pick there scores 0).
7. **Threshold.** Only games projecting at or above 100,000 total visits are listed (at most 10, best first). In a quiet week that means a short, confident list; in a viral week it means a full list of 10.

## Files

- `main.py` — the forecaster (the entrypoint).
- `LICENSE` — MIT.
- `.makefun/owner.json` — the payout wallet claim file.
