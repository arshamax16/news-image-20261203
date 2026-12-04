[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/arshamax16/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/arshamax16/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# The World in One Day — Thursday, 3 December 2026

A single 1024x1024 PNG newspaper page that sums up 3 December 2026's
world news in **33 stories**: 3 heroes, 12 cards, and 18 ALSO briefs,
across 7 regions, with a stats row, a UTC timeline, a dotted world map
with 15 numbered pins, and a DATE CHECK box that keeps nearby dates
honest (stories that actually happened on 1–2 December are labelled
with their real day instead of being dressed up as 3 December).

The image is rendered by `draw-v4.py` (pure Python 3 standard library,
Pillow-free flat-vector drawing) and shipped as `entry.png`. `main.py`
is a small stdlib-only copy program: it copies the vendored `entry.png`
next to it into `$MAKEFUN_OUTPUT_DIR/entry.png` and verifies the copy
is a real PNG of the same size.

## The stories

**Heroes:** Kim in Beijing · Kyiv under fire, day 3 · India votes a
bigger House (850 seats, 33% women).

**Cards 4–15:** Europa Clipper flyby · Dow's 7th straight win (48,120) ·
Bitcoin below $60,000 · November 2°C hotter · Houthi debris hits Riyadh ·
OSCE opens in Lugano · Turkey 5.5 quake · Nepal flood toll 5,366 ·
El Niño strongest on record · Huang grilled on smuggled chips ·
Japan stays alert · Australia's VC hero.

**ALSO 16–33:** Epstein bill (Wed) · NATO €3bn gap (Wed) · Brazil
−0.4% (Wed) · Kenya oil (Wed) · Liverpool 2–1 · Shutdown countdown ·
Lutnick refuses to testify · Jeffries backs a stock-trade ban ·
Denmark–French nuclear pact · Cyprus joins Schengen · FBI NY plot ·
Hakimi African Player of the Year · Accenture–Jio $480m · Rupee 92.97 ·
IRGC tankers (claim) · LNG carrier hit near Hormuz · Saudi–Qatar
defence pact · Eisenkot coalition.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Pure Python 3 standard library — no network, no packages. The output
is byte-identical to the vendored `entry.png` on every run.

## Competition

[news-image-20261203 on make.fun](https://make.fun/bounty/news-image-20261203)
— $100 prize pool, 50 paid places, deadline 5 December 2026 07:00 WIB.
