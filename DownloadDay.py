#!/usr/bin/env python3
"""Download the puzzle input for one Advent of Code day (stdlib only).

Usage: DownloadDay.py <day> <year>     (run from the year repo root)

Creates DayNN/ and DayNN/bootstrap/ if missing, downloads DayNN/DayNN.txt
unless it already exists (no session needed in that case), then writes
DayNN/CMakeVars.txt if missing.

Session token: the AOC_SESSION environment variable, else the file
~/.config/aoc/session.  The token is never printed.

Originally based on https://github.com/willkill07
"""

import os
import sys
import tempfile
import urllib.error
import urllib.request

INPUT_URL = 'https://adventofcode.com/{year}/day/{day}/input'
USER_AGENT = 'github.com/vipermuffin/aoc-tools'
SESSION_FILE = os.path.join('~', '.config', 'aoc', 'session')
TIMEOUT = 30


def usage():
    print('Usage: {} <day 1-25> <year YYYY>'.format(sys.argv[0]), file=sys.stderr)
    sys.exit(2)


def fail(msg):
    print('Error: ' + msg, file=sys.stderr)
    sys.exit(1)


def parse_args(argv):
    if len(argv) != 3:
        usage()
    day_s, year_s = argv[1], argv[2]
    if not (day_s.isascii() and day_s.isdigit() and 1 <= int(day_s) <= 25):
        print('Invalid day "{}": must be 1-25'.format(day_s), file=sys.stderr)
        usage()
    if not (year_s.isascii() and year_s.isdigit() and len(year_s) == 4):
        print('Invalid year "{}": must be four digits'.format(year_s), file=sys.stderr)
        usage()
    return int(day_s), int(year_s)


def read_session():
    token = os.environ.get('AOC_SESSION', '').strip()
    if token:
        return token
    path = os.path.expanduser(SESSION_FILE)
    try:
        with open(path, 'r') as f:
            token = f.read().strip()
    except OSError:
        token = ''
    if token:
        return token
    fail('no Advent of Code session token found.\n'
         '  Set the AOC_SESSION environment variable, or put the value of your\n'
         '  adventofcode.com "session" cookie in {} (chmod 600).'.format(SESSION_FILE))


def create_dirs(day_dir):
    if os.path.isdir(day_dir) and os.path.isdir(os.path.join(day_dir, 'bootstrap')):
        print('Checking directory {}... Already exists'.format(day_dir))
        return
    os.makedirs(os.path.join(day_dir, 'bootstrap'), exist_ok=True)
    print('Checking directory {}... Created'.format(day_dir))


def download_input(day, year, input_path):
    if os.path.exists(input_path):
        print('Downloading input for Day {:02}... Already exists'.format(day))
        return

    token = read_session()
    print('Downloading input for Day {:02}...'.format(day), flush=True)
    url = INPUT_URL.format(year=year, day=day)
    req = urllib.request.Request(url, headers={
        'User-Agent': USER_AGENT,
        'Cookie': 'session=' + token,
    })
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            status = resp.status
            body = resp.read()
    except urllib.error.HTTPError as e:
        hint = ''
        if e.code == 400:
            hint = ' (the session cookie is missing, invalid or expired: log in to adventofcode.com again and update your session token)'
        elif e.code == 404:
            hint = ' (this puzzle is probably not unlocked yet, or the day/year is wrong)'
        elif e.code in (401, 403):
            hint = ' (access denied: check the session token)'
        elif e.code >= 500:
            hint = ' (server error: an invalid session cookie can also cause this; check the token, or retry later)'
        elif e.code == 429:
            hint = ' (rate limited: wait a while before retrying)'
        fail('HTTP {} from {}{}'.format(e.code, url, hint))
    except (urllib.error.URLError, OSError) as e:
        fail('network error fetching {}: {}'.format(url, getattr(e, 'reason', e)))

    if status != 200:
        fail('unexpected HTTP status {} from {}'.format(status, url))
    if not body.strip():
        fail('empty response from {}'.format(url))

    # Write to a temp file in the same directory, then rename on success.
    directory = os.path.dirname(input_path) or '.'
    fd, tmp = tempfile.mkstemp(prefix='.download-', suffix='.tmp', dir=directory)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(body)
        os.replace(tmp, input_path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    print('Done')


def create_cmake_vars(day, year, day_dir):
    path = os.path.join(day_dir, 'CMakeVars.txt')
    if os.path.exists(path):
        print('CMakeVars.txt... Already exists')
        return
    with open(path, 'w') as f:
        f.write('set (DAY {})\n'.format(day))
        f.write('set (DAY_PREFIX "Day{:02}")\n'.format(day))
        f.write('set (YEAR "{}")\n'.format(year))
    print('CMakeVars.txt... Created')


def main():
    day, year = parse_args(sys.argv)
    day_dir = os.path.join('.', 'Day{:02}'.format(day))
    input_path = os.path.join(day_dir, 'Day{:02}.txt'.format(day))
    create_dirs(day_dir)
    # If the download fails we exit here.  A leftover DayNN/ holding only
    # bootstrap/ is harmless: GenerateDayMac.sh guards on DayNN/CMakeLists.txt.
    download_input(day, year, input_path)
    create_cmake_vars(day, year, day_dir)


if __name__ == '__main__':
    main()
