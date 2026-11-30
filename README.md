# aoc-tools
Scripts used to pull Advent of Code inputs and generate day projects.

Used as the `Tools/` submodule of a year repo (next to `Templates/` and `lib/`).
Only `GenerateDayMac.sh` and `DownloadDay.py` are maintained; the other
`Generate*` scripts and the leaderboard scripts are legacy and untouched.

## Session token
`DownloadDay.py` needs your adventofcode.com `session` cookie, read from:

1. the `AOC_SESSION` environment variable, else
2. the file `~/.config/aoc/session` (just the token; `chmod 600` it).

The token is never printed. It is not needed if `DayNN/DayNN.txt` already exists.

## Usage (from the year repo root)
```
./Tools/GenerateDayMac.sh <day> <year> [--no-open]
python3 ./Tools/DownloadDay.py <day> <year>
```

- `DownloadDay.py` (stdlib only, input only) creates `DayNN/` and `DayNN/bootstrap/`,
  downloads `DayNN/DayNN.txt` atomically (errors such as an expired cookie or a
  puzzle that isn't unlocked exit non-zero and leave no file), and writes
  `DayNN/CMakeVars.txt`.
- `GenerateDayMac.sh` downloads the input first, generates the day's sources from
  `Templates/`, adds `add_subdirectory(...)` to the root `CMakeLists.txt` (once),
  and creates an Xcode project in `DayNN/xcode` (built and opened unless
  `--no-open`). It refuses to run if `DayNN/CMakeLists.txt` already exists.
