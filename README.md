# The World in One Day — Friday, 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/sura19/news-image-20261204-entry-v2/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/sura19/news-image-20261204-entry-v2/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper that sums up **Friday, 4 December 2026** in a single
1024×1024 image: 14 numbered drawn scenes, a numbers strip, a world map,
18 more briefs, and a "DATE CHECK" strip naming the 3 December stories that
were deliberately left out.

Every story was verified as having happened — or having been first reported —
on Friday 4 December 2026. Items marked **TODAY** were scheduled for that
day (their outcomes were not yet known when the image was drawn, and the
image says so). Sources: Reuters, BBC, AP, KCNA, FIDE, RBI, NHS England —
checked 4 Dec 2026.

## How it is built

`draw.py` (Pillow) draws the newspaper from scratch and writes `entry.png`.
`main.ts` (Node 22, no network) validates that PNG — signature, 1024×1024,
≤ 1 MiB — and copies it to the output directory
(`MAKEFUN_OUTPUT_DIR`, default `/output`).

```sh
python3 draw.py entry.png
MAKEFUN_OUTPUT_DIR=out node main.ts   # writes out/entry.png
```

Two runs of `main.ts` produce byte-identical output (verified with sha256).
