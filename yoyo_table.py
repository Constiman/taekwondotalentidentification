"""
yoyo_table.py — Yo-Yo Intermittent Recovery Test Level 1 (IR1) level.shuttle -> distance table.

Source: theyoyotest.com official recording sheet notation (Level.Shuttle, e.g. "19.4")
cross-checked against the theyoyotest.com IR1 distance table. Every shuttle is a flat
40 m increment; distance = cumulative shuttle count * 40. Levels below 5 are not run
in the standard protocol (test starts at level 5).

VO2max conversion (Formalioni et al. 2020, matches norms_data.py):
    VO2max = distance_m * 0.0084 + 36.4
"""

# speed level -> number of shuttles run within that level, in protocol order
_LEVEL_SHUTTLE_COUNTS = [
    (5, 1), (9, 1), (11, 2), (12, 3), (13, 4),
    (14, 8), (15, 8), (16, 8), (17, 8), (18, 8),
    (19, 8), (20, 8), (21, 8), (22, 8), (23, 8),
]

# ordered list of "level.shuttle" labels, e.g. "19.4", matching the recording sheet
LEVELS = []
DISTANCE_BY_LEVEL = {}

_cum_shuttle = 0
for _level, _count in _LEVEL_SHUTTLE_COUNTS:
    for _shuttle in range(1, _count + 1):
        _cum_shuttle += 1
        _label = f"{_level}.{_shuttle}"
        _distance = _cum_shuttle * 40
        LEVELS.append(_label)
        DISTANCE_BY_LEVEL[_label] = _distance

del _cum_shuttle, _level, _count, _shuttle, _label, _distance


def distance_for_level(label):
    """Return cumulative distance (m) for a 'level.shuttle' label, e.g. '19.4' -> 2200."""
    return DISTANCE_BY_LEVEL[label]


def vo2max_from_distance(distance_m):
    """Formalioni et al. (2020) IR1-derived VO2max, matches norms_data.py formula."""
    return distance_m * 0.0084 + 36.4


if __name__ == "__main__":
    print(f"{len(LEVELS)} levels, {LEVELS[0]}..{LEVELS[-1]}")
    for lbl in ("5.1", "19.4", "23.8"):
        d = distance_for_level(lbl)
        print(f"{lbl}: {d} m -> VO2max {vo2max_from_distance(d):.2f}")
