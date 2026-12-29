# BCCC South Bay · Club Ride Stats

Members-only stats page for Beach Cities Cycling Club, South Bay: year and month leaderboards (most miles, most climbing), last week's top 10, a rider lookup, and a spreadsheet download.

**Site:** https://jedi36.github.io/bcccsb-stats/

## How the password works

The repo and the site are public, but the stats are not readable without the club password:

- `data.enc.json` holds the stats, encrypted (AES-256-GCM, with the key sealed by RSA-OAEP).
- `lock.json` holds the public key and the private key, the latter locked with the club password (PBKDF2-SHA256, 600,000 rounds).
- The page asks for the password, unlocks the private key in the browser, and decrypts the stats there. Nothing readable is ever stored in the repo.
- The weekly update only needs the public key, so it never needs to know the password.

Use a strong password (a short phrase of 12+ characters). Anyone who has it can see the stats, and anyone who saved an old copy of `data.enc.json` can read that copy with the password.

## Files

| File | What it is |
|---|---|
| `index.html` | The whole app |
| `logo.png`, `logo-small.png` | Club logo (used with the club's permission) |
| `lock.json` | Public key + password-locked private key |
| `data.enc.json` | Encrypted stats, replaced every Monday |
| `vendor/xlsx.full.min.js` | SheetJS, builds the spreadsheet download in the browser |
| `tools/set-password.html` | Set or change the club password (runs only in your browser) |
| `tools/encrypt.py` | Encrypts a stats JSON into `data.enc.json` (needs `pip install cryptography`) |

## Set or change the password

Open `tools/set-password.html` in Chrome or Safari (double-click it in Finder).

- **First time / new password:** makes a brand-new `lock.json`. The stats must be re-encrypted afterwards.
- **Change password:** pick the current `lock.json`, enter the old and new passwords. The stats keep working.

Put the downloaded `lock.json` in this folder (replacing the old one), then commit and push.

## Weekly data

Every Monday a scheduled Claude task reads the club's Strava leaderboard, adds it to the stats Sheet, writes the stats JSON, encrypts it with `tools/encrypt.py`, and pushes `data.enc.json`. A separate on-demand task ("BCCCSB app refresh") republishes the site with the week so far, without touching the Sheet.

Stats JSON shape:

```json
{
  "updated": "2026-12-21T18:00:00Z",
  "lastWeek": {"start": "2026-12-14", "end": "2026-12-20",
               "rows": [["Rider", 315.5, 10, 62.8, 9183, 13.7]]},
  "log": [["2026-12-14", "2026-12-20", "2026-12-01", "Rider", 315.5, 10, 62.8, 9183, "Full week", 13.7]]
}
```

Optional `"thisWeek": {"start", "end", "asOf", "rows"}` holds the week in progress (same row shape as `lastWeek`). It shows on a "This week" tab and is never added to the month/year totals or the Sheet.

`lastWeek.rows` = rider, miles, rides, longest ride (mi), elevation (ft), avg speed (mph). `log` = period start, period end, month, rider, miles, rides, longest, elevation, note, avg speed. For a month or year, a rider's speed is their highest weekly average in that period (no blending, no minimum miles). Never commit the plain stats JSON (`.gitignore` blocks `stats*.json`).

### Rides (Fastest ride · single ride)

`rides` is a list of `[date, rider, miles, movingMinutes, mph, activityId]`, one row per ride, read from the club's Recent Activity feed (which only keeps about the last 100 rides, so it's captured daily). Each panel ranks riders by their single fastest ride in that period. Ride-by-ride data starts Dec 21, 2026. Section 3 was renamed "Fastest week · avg speed".

### Most rides and Segments

Each period now also ranks **Most rides** (ride count, ties broken by miles).
`segments` = `{"list": [[segmentId, name, miles]], "efforts": [[date, segmentId, rider, elapsedSeconds, mph, activityId]]}` holds each rider's best club-leaderboard efforts on the tracked Strava segments (Kessel Run, The Flats, NPR lap, The Whale, The Hills); `"women": [names]` lists riders on the women's club leaderboards, used to split KOM and QOM. The Segments tab shows best time per rider for this week, last week, the month, the year and all time, plus club records.
