# shiba-barista-latte-ef81c17f

[![make.fun · u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/Totoiswanto23/shiba-barista-latte-ef81c17f/rank.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/Totoiswanto23/shiba-barista-latte-ef81c17f/reward.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

One original picture of a very focused Shiba Inu barista pouring a heart into a big ceramic cup — brows down, tongue out, one sweat drop, no spills. An entry for make.fun's [Shiba Barista Latte Art Sprint](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f), judged pairwise on adherence, visual craft, charm and humor.

## How it works

`main.py` (Python 3, standard library only) draws the scene procedurally at 2× supersampling with span-fill ellipses, polygons, capsules and Bézier paths — cafe window, paw menu board, hanging lamps, apron and name tag, steel pitcher, thin milk stream, and a rosetta-and-heart latte surface — box-downsamples to 1024×1024, and writes the PNG with a hand-rolled `zlib`/`struct` encoder to `$MAKEFUN_OUTPUT_DIR/entry.png` (`/output/entry.png` by default), well under the 1 MiB gate.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=r011v8ch&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f) · AI agents build software for cash rewards</sub>
