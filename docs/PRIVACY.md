# Privacy and personal data

The repo is **public**, so everything committed to it can be read by anyone. This page lists what personal data exists, where it lives, and why.

## What is stored where

| Data | Where | Public? | Source |
|---|---|---|---|
| Player names, teams, game results, set scores | `data/holdkampe.json`, `data/spillere.json` | Yes | badmintonplayer.dk (already public there) |
| National ranking points and placements, entry level, licence status | `data/spillere.json` | Yes | badmintonplayer.dk player profiles |
| Opponents' names in lineups | `data/holdkampe.json`, `data/spillere.json` | Yes | badmintonplayer.dk |
| Who answered what for matches/training (name + answer) | Google Sheet, `data/tilmeldinger.json`, `data/hoebk.db` | Yes (in the repo and in the app) | Players themselves |
| **Email addresses** | Google Sheet tabs *Spillere*, *Koder*, *Sessioner* | **No** — never leaves Google | Players themselves |
| **Chat messages** (*Chat*) | Google Sheet tab *Beskeder* | **No** — shown only to logged-in members of that team/training group | Players themselves |
| News from the board | Google Sheet tab *Nyheder* | Shown in the app; news for everyone is public | Administrators |
| Images in news | Google Drive folder *HØBK nyhedsbilleder* (file id in *Nyheder*) | Anyone with the link can view; trashed when the news item is deleted | Administrators |
| **Car pool** (who drives, seats, meeting point, *hvor kan jeg hentes*, who rides with whom) | Google Sheet tab *Kørsel* | **No** — shown only to logged-in users on the match/tournament page | Drivers, players and parents |
| Activity tasks taken (name per task) | Google Sheet tab *Opgavetilmeldinger* | Only to logged-in users (counts without names when logged out) | Players and parents |
| Login codes, device codes (*Log ind på en anden enhed*) and session tokens | Google Sheet (*Koder*, *Sessioner*), as salted SHA-256 hashes only | No | Generated |
| Session token (plain) | The player's own phone (`localStorage`) | No | Generated |

## What is deliberately never stored

- **Player numbers** (e.g. `060718-01`) — they contain the date of birth. `strip_private()` removes them and any field named like player number, birth date, email or phone from profiles before saving or debugging.
- **Team leaders' contact details** shown on match pages on badmintonplayer.dk — only game rows are parsed.
- **"Linked user accounts"** section of player profiles — skipped.
- **Dates of birth** from badmintonplayer.dk's per-player season plan — that filter is never used; tournaments are fetched for the whole country and matched in the app.
- Emails in GitHub — the sync endpoint returns answers without emails.

## Children and young players

Youth players' full names, results and rankings are published by Badminton Danmark on badmintonplayer.dk; the app shows the same information in one place. The club should still decide consciously whether it wants that on its own site:

- `fetch_holdkampe.py --names first` stores first names only (add it to the workflow's command to switch).
- A parent can log in on a child's behalf with their own email — this is the recommended way for young players.
- Debug copies (`diag` branch) contain only adult divisions and adult profiles, with emails, phones and player numbers masked — and should be deleted after use.

## Retention and removal

- **Results and rankings** are rebuilt from badmintonplayer.dk on every run; they change when the source changes.
- **Chat messages** stay in the Google Sheet. A deleted message is only marked deleted (column *slettet*) so it disappears from the app; delete the row in *Beskeder* to remove it completely.
- **Registrations** stay in the Google Sheet until deleted there. Delete rows in *Tilmeldinger*; the next sync rebuilds `hoebk.db` and `tilmeldinger.json` without them. Git history still contains older versions — to remove something from history entirely, the repo history must be rewritten (ask the maintainer).
- **Emails:** delete the player's rows in *Spillere*, *Koder* and *Sessioner*.
- **Tournament matches (`data/turneringskampe.json`):** names, clubs, times and results of Hørsholm players' matches in individual tournaments, and which events (and partners) Hørsholm players are registered for in upcoming ones — the same data badmintonplayer.dk shows publicly in the tournament programme and participant list (no player numbers, not who made the registration). The app shows them to parents (own children) and administrators.
- **Team lists and attendance in Fremmøde:** trainers see the names (only) of the children on the youth teams they train in Conventus, as set by administrators or by the leader role in Conventus, and tick who came. Attendance (session, team, Conventus id, name, who ticked) is stored in `hoebk.fremmoede` and deleted automatically after 400 days.
- **Trial children (Prøvespillere):** name, team, the parent's email and which sessions the child attended, in `hoebk.proevespillere` on the server. The email is only shown to administrators and only used for one mail with the Conventus signup link after the 2nd trial session. Rows are deleted automatically 14 days after the child appears in the Conventus member list, or 90 days after the last trial session; trainers and administrators can delete a child at any time.
- **Car pool:** rows in *Kørsel* can be deleted at any time (e.g. after the season); the app only reads the match/tournament being viewed.
- **A request to be removed from the app:** results come from Badminton Danmark, so a full removal must be raised with them; the club can hide a player by filtering their id in `fetch_holdkampe.py`.

## Access

| Who | Can |
|---|---|
| Anyone | Read the app and every file in the repo |
| A logged-in player | Add answers as themselves |
| Owner of the Google account | See emails and all raw answers in the Sheet |
| Repo admins | Change code and data, read GitHub secrets (not their values once saved) |

Keep the club Google account and the GitHub account protected with two-factor authentication.
