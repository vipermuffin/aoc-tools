#!/usr/bin/env bash
# Generate a new day in a year repo.  Run from the year repo root:
#   ./Tools/GenerateDayMac.sh <day> <year> [--no-open]
set -euo pipefail

usage() {
  echo "Usage: ./Tools/GenerateDayMac.sh <day> <year> [--no-open]" >&2
  exit 2
}

open_xcode=1
args=()
for a in "$@"; do
  case "$a" in
    --no-open) open_xcode=0 ;;
    -*) echo "Unknown option: $a" >&2; usage ;;
    *) args+=("$a") ;;
  esac
done
[[ ${#args[@]} -eq 2 ]] || usage
day="${args[0]}"
year="${args[1]}"
[[ "$day" =~ ^[0-9]{1,2}$ ]] || { echo "Invalid day: $day" >&2; usage; }
[[ "$year" =~ ^[0-9]{4}$ ]] || { echo "Invalid year: $year" >&2; usage; }
day=$((10#$day))
(( day >= 1 && day <= 25 )) || { echo "Day must be 1-25" >&2; usage; }

for p in ./Templates ./Tools ./CMakeLists.txt; do
  if [[ ! -e "$p" ]]; then
    echo "Error: $p not found. Run this script from the year repo root." >&2
    exit 1
  fi
done

inputDay="$(printf "Day%02d" "$day")"
if [[ -e "./$inputDay/CMakeLists.txt" ]]; then
  echo "Error: ./$inputDay/CMakeLists.txt already exists; refusing to regenerate $inputDay." >&2
  exit 1
fi

# Download first: a failure (e.g. expired cookie) stops everything here.
python3 ./Tools/DownloadDay.py "$day" "$year"

cp ./Templates/BootstrapCMakeLists.txt.in "./$inputDay/CMakeLists.txt"
mkdir -p "./$inputDay/bootstrap"
if ! ( cd "./$inputDay/bootstrap" && cmake .. ); then
  # Remove the bootstrap copy so the guard above doesn't block a retry.
  rm -f "./$inputDay/CMakeLists.txt"
  echo "Error: bootstrap cmake failed for $inputDay; fix the problem and re-run." >&2
  exit 1
fi
rm -Rf "./$inputDay/bootstrap"
cp ./Templates/CMakeLists.txt.in "./$inputDay/CMakeLists.txt"

addSubTxt="add_subdirectory(\"\${PROJECT_SOURCE_DIR}/$inputDay/\")"
if ! grep -qF -- "$addSubTxt" ./CMakeLists.txt; then
  # make sure the file ends in a newline before appending
  if [[ -s ./CMakeLists.txt && -n "$(tail -c1 ./CMakeLists.txt)" ]]; then
    echo >> ./CMakeLists.txt
  fi
  echo "$addSubTxt" >> ./CMakeLists.txt
fi

mkdir -p "./$inputDay/xcode"
cmake -G Xcode -S "./$inputDay" -B "./$inputDay/xcode"
if (( open_xcode )); then
  xcodebuild -project "./$inputDay/xcode/${year}_AoC_VM_${inputDay}.xcodeproj" -scheme ALL_BUILD build
  open -a Xcode "./$inputDay/xcode/${year}_AoC_VM_${inputDay}.xcodeproj"
fi
