# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Harisminol/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Harisminol/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

THE WORLD — Saturday 5 December 2026, in one image. A newspaper front
page drawn procedurally by `main.py` (Python 3.13, standard library only,
no network, no randomness): masthead with the date, four lead stories with
drawn scenes (the Fort Hood firing-squad execution, the Sarov nuclear-centre
blast, the Papua unrest, the Hormuz blockade standoff), a world-map strip
marking ten fronts, and a dense grid of thirty-eight more stories across
regions and fields, with a date check and sources. 42 stories in all,
6 continents.

Text is a built-in 5x7 bitmap font, kept short, large and high-contrast so
the day reads from the image alone. News researched from Reuters, AP, BBC,
USA Today, ICC and TNT Sports for 5 December 2026 (events of the day itself
plus stories first reported 3–4 December that define it, including the
Supreme Court clearing the Fort Hood execution, F1 qualifying in Abu Dhabi
and Premier League matchday 14).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG). Two runs write byte-identical output.

## License

MIT — see LICENSE.
