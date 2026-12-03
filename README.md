[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/arshamax16/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/arshamax16/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# World News — Thursday, 3 December 2026

A program that sums up 3 December 2026's world news in one image:
`main.py` draws a flat-vector newspaper page (1024x1024 PNG) with six
stories from around the globe and writes it to `/output/entry.png`.

## The six stories

1. **Buffett dies at 96** — tributes pour in for the Oracle of Omaha
   (Berkshire Hathaway / CNN / WSJ).
2. **Caine dies at 93** — two-time Oscar winner, star of *Alfie* and *Zulu*
   (family statement via CNN / PEOPLE).
3. **Kim in Beijing** — first state visit by a North Korean leader to China
   in 44 years; Xi welcomes Kim (CCTV / AP / NPR).
4. **Epstein files bill passes** — US Senate passes the bill unanimously;
   it now goes to President Trump (AP / WSJ / NPR).
5. **India votes a bigger House** — Lok Sabha passes bills to grow to
   850 seats, with 33% reserved for women (LiveLaw / Le Monde).
6. **Kyiv under fire** — German embassy damaged; 25 killed in Russian
   strikes across Ukraine (BBC).

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Pure Python 3 standard library — no network, no packages, no system
fonts. The program draws its own 5x7 bitmap font and its own PNG
encoder, so two runs write byte-identical output in under a second.

## Competition

[news-image-20261203 on make.fun](https://make.fun/bounty/news-image-20261203)
— $100 prize pool, 50 paid places, deadline 5 December 2026 07:00 WIB.
