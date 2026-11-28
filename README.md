# The World Today — Saturday, 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/jinan86/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/jinan86/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Entry for [make.fun bounty `news-image-20261128`](https://make.fun/bounty/news-image-20261128)
— "Sum up 28 November's world news in one image". $100 in prizes, 50 paid places.
Deadline 2026-11-30 07:00 WIB.

## What it is

`main.py` (Python 3.13, standard library only, no network) draws a newspaper
front page — **The World Today** — that sums up the world's news of
**Saturday, 28 November 2026** in a single 1024×1024 PNG. It implements its
own tiny 5×7 bitmap font, vector drawing primitives and PNG encoder, so the
output is fully deterministic: two runs write byte-identical files.

![The World Today — 28 November 2026](entry.png)

## The day's news on the page

All stories were reported on Saturday 28 November 2026 (Reuters, BBC):

- **Lead — Myanmar:** military airstrikes kill dozens, including a strike on
  a school and monastery in Sinbaungwe (at least 30 dead, among them
  schoolchildren and an infant) and a strike on a wedding.
- **Israel:** Netanyahu offers a unity deal to rival Eisenkot after the
  inconclusive 27 October election.
- **Gaza:** two MSF staff killed in an Israeli strike on a medical clinic.
- **Ukraine:** Zelensky calls the Trump–Putin friendship "strange" (BBC).
- **Afghanistan:** explosives-depot blast kills 10 students, injures 100+.
- **Iran:** the rial hits a record low near 3,000,000 to the US dollar.
- **Tech:** OpenAI counter-sues Apple over trade secrets.
- **Also today:** Spain votes Sunday; 14 dead on a migrant boat off the
  Canary Islands; smaller crowds at French marches; Albania student protest
  turns violent; Falklands oil drilling goes ahead; Trump-linked World
  Liberty token halves overnight; 41 migrants rescued off Crete; Peru
  helicopter crash kills eight.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` — a valid PNG, 1024×1024, 23,458 bytes
(under the 1 MiB cap). Verified: two runs produce the same sha256
(`44be86868e7e86b5ba28b9347fa24e417f6c0c579a52afc36288f1769571390f`).

## Layout

- `main.py` — the whole entry: font, canvas, PNG writer, page layout.
- `entry.png` — the image the program writes (kept in the repo for reference;
  the program redraws it from scratch on every run).

## License

MIT — see `LICENSE`.
