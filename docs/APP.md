# The app (`index.html`)

One self-contained file: HTML, CSS and vanilla JavaScript, no build step and no libraries. Fonts (Archivo, Inter) load from Google Fonts. It runs on GitHub Pages at `https://app.hoebk.dk/`.

## Files it reads

| File | Used for | Required |
|---|---|---|
| `data/holdkampe.json` | Teams, matches, lineups, standings | yes |
| `data/spillere.json` | Players, stats, rankings, club ranking | yes |
| `data/traening.json` | Weekly training in calendar and Min side | no (calendar shows matches only) |
| `config.json` | `registrationUrl` — turns login on | no (Min side shows "Login åbner snart") |
| `data/turneringer.json` | Individual tournaments | no (tournament screens say it isn't fetched yet) |
| Apps Script `?action=status` | Who's coming (live) | falls back to `data/tilmeldinger.json` |

Requests add `?t=<minute>` so phones never show data older than a minute.

**Own start page.** Logged-in users see a ☆ in the top bar on most screens; tapping it (*Gør til min forside*) makes that screen the one the app opens on (stored per phone, `hoebk_home`; for the calendar the view, not the date). Tap the filled ★ again to go back to Nyt. Logging out clears it.

**App updates.** Phones (especially the iPhone home-screen app) keep `index.html` cached and resume it without reloading. The app therefore compares a fingerprint of its own code (all `<style>` + the main `<script>`) with a fresh `index.html?t=…` from the server — 1.5 s after start, every time the app comes back to the foreground, and when the refresh button is pressed. If they differ it reloads via `?v=<timestamp>` (removed from the address bar afterwards) and keeps the current screen. Returning to the app after 10+ minutes also refetches the data. A guard in `sessionStorage` stops reload loops while GitHub Pages is still rolling out.

## Screens and routes

Navigation uses the URL hash, so the browser's back button works and every screen can be shared as a link.

| Route | Screen |
|---|---|
| `#/hold` | Team list (latest result or next match per team) |
| `#/hold/<i>` | Team: tabs *Kampe / Stilling / Spillere* (`<i>` = position in the sorted team list) |
| `#/hold/<i>/kamp/<m>` | Played match: score, every game with players and sets. Upcoming match: details, availability buttons (team members/selected players, and parents for their children), who's coming, **Samkørsel** (car pool) and the selected squad |
| `#/kalender/<view>/<YYYY-MM-DD>` | Calendar; `view` = `liste`, `dag`, `uge`, `maaned`, `aar`. Month and year views list their events under the grid |
| *(first visit)* | **Welcome screen** shown once to logged-out users before any page: *Spiller* (→ player list), *Spiller og forælder* (→ player list, then *Mine børn* right after login), *Forælder* (→ parent registration) or *Fortsæt som gæst*. The choice is stored on the device (`hoebk_welcome`); guests keep the *Registrér dig* buttons on Nyt and Min side |
| `#/nyt` | **Start page** and first tab (*Nyt*): latest news, matches and activities in the next 14 days, and results from the last 30 days |
| *(15 Dec 2026, 2)* | **Children's training from Conventus.** `me`/`children` return each child's Conventus training teams (`kids[].groups`, server 2026-12-15.1, matched on full name, else first + last name if unique). A child's *Kommer / Kommer ikke* row appears only on trainings of their own team(s), and those trainings are in the parent's Program automatically. The training picker shows them pre-ticked under *Dine børns træning* (not editable — they follow Conventus) and *Andre hold og træninger* for anything else; holds picked earlier that are now automatic don't count as extra (`extraHolds`, `groupAllAuto`). Children not found in Conventus behave as before. |
| *(15 Dec 2026)* | **Holdleder overview.** The Holdleder tab (under the shield) starts with one tile per team — administrators: all teams, with a summary (*N mangler udtagelse · udkast · klar · indtastet · N hold*); team leaders: their own teams. Each tile shows the team, its next match (date, time, opponent) and the selection status (*Ikke udtaget / Udkast / Klar / Indtastet / Ingen kamp*), plus *+N* for later upcoming matches without a selection. Tap → selection (`#/udtag`), or the lineup when one exists. The detailed list with players' replies follows below. |
| *(14 Dec 2026)* | **Min side vs. the shield.** Min side shows role tiles *Spiller, Program, Chat, Forælder* (forældrevisning: *Program, Mine børn, Chat*). The shield in the top bar opens *Holdleder, Træner, Admin* as role tiles on the same addresses (`#/tilmeld/holdleder|traener|admin`), with the role's name as title and no bottom tab marked; it remembers the last one (`hoebk_shield`) and its badge counts teams without a selection, unread trainer chat and — for administrators — unread admin chat and open feedback. Admin and Træner show their functions as a 3-column tile grid in the role's colour (shield on a tile = administrators only). Trænere/Trænerplan are only under Træner; *Besked til trænerne* is its own page `#/traenerbesked`. |
| `#/tilmeld` | Min side → **Program** (login flow when logged out). Tabs at the top: *Program* and *Chat* for everyone, then one per role the person has — *Spiller* (not for parent logins), *Forælder* (parents and players with children), *Holdleder*, *Træner*, *Admin*. Program covers the next month and shows only: matches of teams you follow, matches you are selected for (in the saved squad), all matches of your children's teams, tournaments you follow, your training groups/teams, and the app's activities aimed at your teams/groups or where you took a task — each tagged with why it's there. Training has *Kommer / Kommer ikke*: youth players answer themselves; for Ungdom training a parent gets one answer row per youth child (`youthKids()`, same in the calendar); parent logins don't answer for themselves on other training. Parent logins follow no training until they choose it: the *Vælg træning du vil følge* card goes to Forælder → *Træning jeg følger*. Logged out: *Registrér dig som forælder* at the top, *Har du en kode fra en anden enhed?*, then the player name list |
| `#/tilmeld/snak` | Min side → **Chat** |
| `#/tilmeld/spiller` | Your player card, training groups/teams, teams and tournaments you follow, *Turneringer for dit niveau*, *Er du også forælder?*, *Spiller du ikke i Hørsholm?* (players with children/administrators: become parent-only), settings (notifications, shop, *Log ind på en anden enhed*, log out) |
| `#/tilmeld/foraelder` | Each child with their next match and whether they're selected, *+ Tilføj barn*, the children's team chats; for parent logins also your name (editable), *Træning jeg følger* (group + the child's team), follows and settings |
| `#/tilmeld/holdleder` | Next match per team you lead with replies (*kan / til rådighed / kan ikke*) and *Udtag spillere* / *Opstilling*; badge = matches missing a selection |
| `#/tilmeld/admin` | Administrators: news, activities, admin chat, administrators and team leaders. The shield in the top bar opens this tab (team leaders: the Holdleder tab). `#/admin` and `#/holdleder` redirect here |
| `#/tilmeld/traener` | Trainers and administrators (`isTrainer()`): the trainer chats (*Trænere · Ungdom* / *Trænere · Senior*), administrators' *Besked til trænerne* (posts in the chosen trainer chat(s) → push to the trainers), and two cards: *Fremmøde* (next session with ✓/✕ counts) and *Øvelsesbanken*. The shield in the top bar opens it for trainers who are not leaders |
| `#/fremmoede` | Trainers: *Fremmøde* — the trainer's own sessions the next 14 days with who answered *Kommer / Kommer ikke* (administrators: all, filter by group). Opened from the Træner tab. Under each youth session (and the last 7 days' youth sessions) trainers tick off the team's *Prøvespillere* and can pick a registered child from another team (*Vælg fra listen*). Only administrators create new trial children (*+ Ny prøvespiller*), so names and parent emails come from one place. Each youth session (also the last 7 days') has *Holdet i Conventus · mødt X af N*: the children on the team in Conventus as chips — trainers tick who came, from the day of the session and up to 14 days back (replaces the paper lists; table `hoebk.fremmoede`, kept 400 days). Opens by itself on the day. Trainers see the teams administrators gave them under *Trænere*, or groups where Conventus lists them as leader (matched on e-mail); administrators see all. App team → Conventus youth group by title (*Bredde 1* → "1.0 Ungdom Bredde 1 – …", *Elite 1* → "Elite træning 1", *MiniTon* → "MiniTon – Begynder"); only groups with Ungdom/MiniTon in the title. Names only. Server actions `teamRoster/attSet/attStats` (script 2026-11-29.4) |
| `#/fremmoede/oversigt` | Trainers and administrators: *Fremmøde pr. barn* — per youth team, how many ticked-off sessions there were in the period (this month, the two before, or the whole season) and how many each child attended; children with 0 at the bottom |
| `#/proeve` | Trainers and administrators: *Prøvespillere* — children on trial (2 free sessions). Administrators register children here (*+ Registrér prøvespiller*: name, parent's email, team) when the parent writes — that list is what trainers pick from in Fremmøde. The page shows how many sessions each has been ticked off for, and the status of the parent mail. Administrators also see the parent's email, can stop the mail for one child, and edit *Mail til forældre* (subject, contact email, text with `{fornavn} {navn} {hold} {link} {kontakt} {app} {klub}`). Sending is off until an administrator has sent a test mail with the saved text and switched it on; changing the text switches it off again. The mail has the contact email as *Reply-To* (script 2026-11-29.2), so parents' replies go to the club, not the app's sender address. Server actions `trialList/trialSave/trialCheck/trialDel/trialSkip/trialMail` (script 2026-11-29.1) |
| `#/traenere` | Administrators: appoint trainers (search a player or add by e-mail; pick whole groups such as *Ungdom* or single training teams such as *Ungdom · Bredde 1*). Listed as *Ungdomstrænere* / *Seniortrænere*. Opened from Admin → *Trænere* and the Træner tab |
| `#/traenerplan` | Trainers and administrators: **Trænerplan** (Min side → Træner, and Admin → Personer). *Kommende træninger* (one week at a time, filter by group) shows who trains each session — regular trainers, or that day's change with *vikar*, who has the day off (*fri*) and a note; *Faste trænere* lists each weekly session's regular trainers. Administrators tap *Ret* / *Vikar / ændr* to pick from the appointed trainers (the team's own first, *Andre trænere* folded); a day change can be undone with *Tilbage til de faste*. Server `duty`/`dutySet` (script 2026-12-13.1, table `traenervagter`); trainers who come on or go off get a push or an inbox note. Being on the plan also gives the trainer that team's list and attendance in Fremmøde. The trainers are shown to everyone, also logged out (names only, from script 2026-12-14.1): the *Træner: …* line under trainings in the calendar, Program and Fremmøde, and after the time in the compact list rows |
| `#/oevelser` | Trainers: the exercise bank — search, filter by level (*Begynder børn … Elite senior, Motion/voksen, Veteran*) and focus; tap an exercise to read it; *Ret / Slet* on your own (administrators: all). `#/oevelser/ny` and `#/oevelser/<id>/ret`: the form with the fixed template — title, level(s), focus, players, minutes, setup, *Sådan gør man*, variations, link |
| `#/brugere` | Administrators: all registered users (players get *Gør til forælder* — for a parent who registered as their child) — search (name, email, child, team), filters *Alle / Spillere / Forældre / Holdledere / Admin*, role badges, children, last active, push devices. Opened from Min side → Admin → *Registrerede brugere* |
| `#/daekning` | Administrators: **app coverage per Conventus training team** — members, in the app (themselves / via a parent, matched on name or the Conventus e-mail), missing, %, lowest first. Tap teams to select them and **invite the members who don't use the app** by e-mail (subject + text with `{fornavn}`, `{navn}`, `{hold}`, `{link}`; *Send en prøve til mig*). One mail per address (siblings share), already invited addresses are skipped. The server queues them (`invitationer`) and sends at most 30 a day, 8–20, only while 45+ mails are left of the day's Gmail quota (login codes come first). *Stop køen* stops the rest. E-mails never reach the app. Below: the same coverage for the **league teams** (badmintonplayer.dk rosters, matched on player id: logged in as the player, or added as a child by a parent) — also shown as *in the app / on the team* on the *Hold* chips in the news form. Opened from Min side → Admin → *Appens dækning pr. hold* |
| `#/rangliste` | Club ranking with metric and All/Senior/Youth filters — opened from the top of *Spillere* (no tab of its own) |
| `#/spillere` | Player search with filter chips *Alle / Har spillet / Har rangering / Uden rangering* (remembered, `hoebk_pf`). Administrators also filter by source (*hvor findes spilleren?*, `hoebk_psrc`) and by **training team in Conventus** (*hold i Conventus*: member or leader of the team; not remembered) |
| `#/spiller/<id>` | Player profile (`id` = badmintonplayer.dk player id), incl. *Turneringer for dit niveau* |
| `#/turneringer` | All upcoming individual tournaments, chips per age group, sections per level (Elite, Mester, A–D) |
| `#/turnering/<id>` | One tournament: dates, entry deadline, follow, **HØBK players' matches** (parents: their children's; administrators: all — from `data/turneringskampe.json`), news, classes per day, **Samkørsel** (until it ends), Hørsholm players whose level fits |
| `#/turneringskampe` | Parents and administrators: *Turneringskampe* — matches, times, opponents and results in individual tournaments from the published programme on badmintonplayer.dk. Parents see their own children (card under Min side → Forælder with the next match); administrators can switch to *Alle HØBK-spillere* (card under Admin → Personer) and get a switch at the top: *Kommende* (upcoming tournaments with the programme status — *Tilmelding åben til …*, *Program ikke offentliggjort endnu*, *Program offentliggjort*, *I gang* — and, until the programme is out, the HØBK players registered with their class (e.g. *U11 B*), events and partners; then the matches without a result) / *Spillede* (with a result — or whose time is more than 3 hours ago, shown as *Resultat mangler* — newest tournament first), each with a count. Players without a parent in the app don't see it |
| `#/udtag[/<i>/<m>]` | Leaders: pick players for a team's upcoming match |
| `#/opstilling/<i>/<m>` | Leaders: lineup per game with rule warnings and status |
| `#/eksport/<i>/<m>` | Leaders: lineup ready to enter on badmintonplayer.dk |
| `#/admin` (also `#/holdleder`) | **Administration** — opened with the shield button in the top bar, which is only shown to team leaders and administrators. Administrators: *Skriv en nyhed*, *Alle nyheder*, *Ny aktivitet*, *Oversigt over opgaver*, *Alle aktiviteter*, *Administratorer og holdledere*. Everyone with the shield: next match per team with selection status (*Udtag spillere* / *Holdopstilling*) |
| `#/ledere` | Administrator: appoint/remove team leaders, user statistics |
| `#/aktiviteter` | All upcoming activities in date order, grouped by month: the app's own activities (with tasks) plus the club activities shown in the calendar (hoebk.dk/Conventus and `traening.json` events); *Afholdte* below. Opened from the top of every calendar view and from Min side |
| `#/aktivitet/<id>` | One activity: time, description, who it's for, tasks with *Tag opgaven* / *✓ Din opgave* and who has taken them |
| `#/aktiviteter/oversigt` | Overview of every upcoming activity's tasks: time, who took it, *n/need* coloured full / missing some / none yet; filters *Alle opgaver*, *Mangler folk*, *Mine* |
| `#/aktiviteter/ny`, `#/aktivitet/<id>/ret` | Administrator: create/edit an activity — name, description, start/end, *Vis i kalenderen*, recipients, tasks with a number needed (0 = unlimited) |
| `#/boern` | Parents: choose/change which players are your children |
| `#/snak` | All chat rooms the player is in (teams + training groups), newest activity first |
| `#/snak/<room>` | One chat room (`h:<leagueGroupTeamID>` or `g:<group>`, URL-encoded): messages, composer, *Lydløs* |
| `#/nyheder` | News from the club (logged out: only news for everyone). Administrators get *+ Skriv en nyhed* |
| `#/nyhed/<id>` | One news item; administrators can delete it |
| `#/nyheder/ny` | Administrator: write news to everyone, chosen teams and/or training groups, optionally as push |
| `#/notifikationer` | Push notifications on this phone and mail on/off, then **Tidligere notifikationer**: every push the person has received (server table `hoebk.indbakke`, filled by `queuePush_`, kept 90 days, newest 100 shown), plus messages to people without push (e.g. *Du er sat på en opgave*). Tap one to open it, ✕ deletes it, *Slet alle* empties the list (`inbox` / `inboxDel`, server 2026-12-12.1+). New ones since last visit are marked *ny*; Min side's one-line card shows *n nye*, and the 🔔 bell in the top bar (logged in only, between the shop badge and ?) opens the page and shows the unread count (red badge, 9+; checked at most once a minute and when the app comes back to the foreground). With the bell visible, the top bar icons and shop badge are a bit smaller on phones ≤420 px |

Team order is fixed in `ORDER` at the top of the script (seniors, motion, youth). A team not listed there goes last — add new team labels to `ORDER` when a new division appears.

## Parent view (Forældrevisning)

Logins with children (parents, or players who added children) get a switch at the top of Min side: **Forældrevisning** / **Hele appen**. The choice is stored on the device (`hoebk_simple` = `1`/`0`). Parent-only logins (id `p:…`) start in the parent view: the first time `applySimple()` sees one without a stored choice it sets `hoebk_simple=1`, switches the calendar to *Mit* (unless the user already chose a calendar filter) and shows a one-time notice on Nyt and Min side (*Nyt: Appen er gjort enklere for forældre* — *Fint* / *Vis hele appen*; `hoebk_simple_new`). Players with children start in the full app and applied by `applySimple()` in `route()` (body class `simple`).

In the parent view:
- The tab bar shows only **Nyt, Kalender, Min side** (Hold, Spillere and Sider are hidden; their pages still open from links).
- Min side has only **Program, Mine børn** (the Forælder page, incl. *Turneringskampe*) and **Chat**; other role tabs (Spiller, Holdleder, Træner, Admin) and the shield button are hidden. Settings and *Log ud* are shown at the bottom of *Mine børn* for players with children.
- **Nyt** lists only matches and results for the children's (and followed) teams (`myTeamLabels()`), plus club and app activities.
- Switching on sets the calendar to the *Mit* preset (children's teams, training and activities).

## Chat and news

**Rooms.** Every team has a room (`h:<leagueGroupTeamID>`) and every training group has one (`g:Senior` …). The server decides who is in a room: a team room is for players who have played for the team (from `data/holdkampe.json`), people who follow the team, its leaders and administrators; a training-group room is for everyone who picked that group under *Træning* on Min side (the app sends the chosen groups with every `rooms` call). Following a team is how parents and new players get in. Trainer rooms `x:tr-ungdom` / `x:tr-senior` are for trainers of that part (tab *Trænere*) — administrators can read and write in both but get no push from them; trainers are also members (and can write) in the training-group rooms of the groups they train.

**Where it shows.** Min side has *Nyheder fra klubben* (unread first, *Ny* tag) and *Chat* (4 most recent rooms with unread badges); the team page has a *💬 Holdets snak* button; the *Min side* tab gets a red dot when there's something unread. Unread is tracked per phone in `localStorage` (`hoebk_seen` = last seen message time per room, `hoebk_nseen` = news ids read). A room you see for the first time starts as read.

**Chat.** Messages load when a room opens and every 15 s while it is open and the app is in front. Links become clickable, line breaks are kept, max 1000 characters, max 10 messages a minute per person. You can delete your own messages; administrators and the team's leaders can delete any message in a team room. *🔔 Modtager nyt* (green) / *🔕 Lydløs* (red) switches push for that room on this account.

**News.** Administrators write news on `#/nyheder/ny` (also linked from *Holdleder → Administrator*): title, text and recipients — *Alle i klubben*, or any mix of training groups, **training teams in Conventus** (`c:<gruppeId>`, script 2026-11-17.1+; each chip shows *in the app / on the team*) and teams. A Conventus team reaches its members and leaders and the parents of members who use the app — the server matches app users and parents' children to Conventus members by name (full name, or first + last name when that is unique), since the Conventus copy holds no e-mails. News for everyone is visible before login too. *Send også som notifikation* pushes it to members' phones that have notifications on. News older than 120 days drops off the lists. The form has templates (*Arrangement*, *Aflysning*, *Resultater*, *Påmindelse*, *Praktisk info*), a *Forhåndsvis* preview, simple formatting (`**fed**`, lines starting with `-` become bullets, links) and an optional image: the phone shrinks it to max 1280 px JPEG, `newsSave` stores it in the Drive folder *HØBK nyhedsbilleder* (shared "anyone with the link"), and its file id goes in the *billede* column. Deleting the news item moves the image to the Drive trash. Images need script version 2026-11-04 or newer — the app checks `?action=version` first. Admins also get a *+ Skriv* shortcut next to *Nyheder fra klubben* on Nyt and Min side.

## Help and feedback

**The shop button** (Transocean Sport wordmark, `assets/transocean-sport.png`, in a white pill) in the header opens the Transocean club shop (`SHOP_URL`) in a new tab; a slim shop row also sits at the top of Min side → Spiller and → Forælder.

**The ? icon** in the header (next to refresh, on every screen) opens `#/hjaelp`: links to the app guide (`guide.html`) and the home-screen install guide (`kom-i-gang.html`) — both static pages in the repo root (`GUIDE_URL`, `INSTALL_URL` in index.html) — a *Log ind på en anden enhed* card (logged in) and a feedback form. Logged-in users pick a type (*Idé*, *Fejl*, *Spørgsmål*, *Andet*), write up to 2000 characters and send (`fbSend`, max 6 an hour). The screen they came from and app/browser + user agent are sent along. Admins get a push. Below the form, *Dine henvendelser* lists the user's own messages with status and replies (`fbMine`); a new reply puts a green dot on the ? icon until it has been seen (`hoebk_fbseen` in `localStorage`). Logged-out users see the guide and a link to log in.

**Admin inbox** `#/feedback` (Min side → Admin → *Feedback fra brugerne*, badge = unanswered): filter *Ubesvarede / Besvarede / Lukkede / Alle*; each item shows name, team, e-mail, screen and device. *Svar* sends a reply to the user (shown in the app + push, status → *besvaret*). *→ Admin-chat* posts the item (with an optional comment) to the admin chat as a message from the admin, so it joins the feature suggestions; the item is tagged *I admin-chat*. *Luk / Genåbn* sets the status. Admins also see the unanswered count as a dot on the ? icon. Stored in the *Feedback* sheet; needs script 2026-11-06.1.

## Activity planner

Administrators create activities from *Min side → Aktiviteter → + Ny aktivitet* (or *Holdleder → Administrator → Ny aktivitet*): name, description, start and end (local Danish time), whether it should appear in the calendar, who it's for (*Alle i klubben*, training groups and/or teams — same rules as news) and a list of tasks, each with how many people are needed and an optional start/end time (a time of day for one-day activities, date + time for multi-day ones; it must lie within the activity). Tasks with a time are listed in time order, tasks without after them. Optionally a push notification goes to those it's for. An optional **Link til tilmelding og betaling** (https only, column *link*, script 2026-11-05.1+) shows as the button *Tilmelding og betaling ↗* on the activity — used for activities where sign-up and payment happen in Conventus/hoebk.dk (e.g. Drengetræning).

**Søger hjælp** (checkbox in the form, needs at least one task): the activity is shown at the top of the front page (*Nyt*) as *Vi søger hjælp til <name>* with a progress bar, until every task has a helper; tapping it opens the activity. Every activity with tasks shows at the top *x ud af y opgaver har en hjælper* (orange, with progress bar) or *Alle opgaver har en hjælper* (green). A task counts as having a helper when it has the number of people needed (unlimited tasks: at least one).

Players and parents who can see the activity tap **Tag opgaven** on a task (and tap **✓ Din opgave** to withdraw). A task stops at its number (*Fuld*); 0 means unlimited. Everyone logged in sees who has taken each task (parents in dark green). Activities for everyone are visible before login too, but only with counts, not names. Activities are coloured by who they're for, with the player/team colours (`actColor()`: a team → its colour; training groups Ungdom → youth lime, Senior/Senior2 → senior blue, Voksenfjer → motion orange, Veteran → 4-player light blue); for everyone or a mix of colours they're raspberry (`--plan #C2255C`). A ◆ before the title marks them as the app's own, so team-coloured activities aren't mistaken for matches. With *Vis i kalenderen* the activity shows (kind `plan`, toggle *Appens aktiviteter*, option *Kun appens aktiviteter*) on each day it runs — separate from the purple activities that come from hoebk.dk/Conventus (kind `akt`, toggle *Fra hoebk.dk*) — with free task places, and opens the activity in the app. Editing keeps the tasks people have taken (matched by task id); deleting hides it everywhere.

**Administrators add people to a task** (server 2026-12-12.1+): under each task that isn't full there's *+ Tilføj person*. It searches the member list (`members` action): app users (*I appen — får en notifikation*: push + an entry under *Notifikationer*; a mail too if they have no phone with push and mail is on), Conventus members not in the app (*får en mail, hvis klubben har e-mailen*), or *Tilføj "<navn>"* for someone who isn't a member (no message). App users are stored under their own e-mail, so they see *✓ Din opgave* and can withdraw themselves; Conventus members as `c:<id>`, typed names as `x:<navn>`. Administrators can remove anyone with the ✕ on the name pill (app users get a *Du er taget af en opgave* notification). `taskSign` with `who: {u|c|x}` or `who: {rm: 1, p, n}`.

Stored in the sheet tabs **Aktiviteter** (tasks as JSON in the last column) and **Opgavetilmeldinger** (one row per take/withdraw — latest per person and task wins).

## Car pool (samkørsel)

Every upcoming team match (*Hold → kamp*) and every tournament that hasn't ended (*Kalender → turnering*) — except those in Hørsholm (venue or organiser contains "Hørsholm", `atHomeHall()`) — has a **Samkørsel** section for logged-in users (logged out: *Log ind for at køre med eller tilbyde et lift*). Each person chooses one of:

- **Jeg kører**: number of free seats (1–8, not counting yourself and your own children), pick-up (**Henter alle på vejen** or **Mødested** + text) and an optional departure time. Pressing *Jeg kører* again opens the form to change it; *Træk tilbud tilbage* withdraws.
- **Jeg mangler et lift**: you can then press **+ Kør med** on any car with free seats, until it is *Fuld*. You can optionally write where you can be picked up (shown next to your name when the driver picks everyone up on the way). *Jeg kører ikke med alligevel* frees the seat, and *Skift til denne bil* moves you.
- **Jeg kører selv**.

Parents answer for each of their children on the team (all children on tournaments) with **Mangler lift / Kommer selv** and **+ <name> kører med**, and can offer seats themselves. Children can't be drivers. Tapping the chosen option again removes it.

**Youth matches** (U-teams) **and youth tournaments** (every class is U…): the parents arrange it. A parent sees only **Jeg kører og har plads til flere** for themselves, plus the choices for each child. Youth players (only on U-teams, not parent/team leader/admin) see the car pool but can't choose. They get a note to ask a parent to register as a parent. The server enforces this from the match's team, not from the app. On senior matches, players choose for themselves, youth players included.

**Who is whose:** a parent is shown as *Per Hansen · forælder til Oliver* (children on that team, or all children on tournaments). A child the parent registered is shown as *Oliver Nørrelund (Per Hansen)*, also in the driver's push notification (*Oliver Nørrelund (Per Hansen) kører med dig*).

At the top: *x biler · y ledige pladser · z mangler lift*. Each car shows the driver, *n af m ledige* / *Fuld*, the pick-up point and departure, its passengers (yours in dark) and the empty seats.

Push notifications (to the person who registered, so parents get them for their children): the driver is told when someone takes or frees a seat (*Oliver kører med dig · 2 af 3 pladser taget*). Passengers are told when the driver changes pick-up or time, or stops driving, in which case they are back on *Mangler lift*. A driver can't lower seats below the number of passengers.

Stored in the sheet tab **Kørsel**: one row per person per match/tournament (`m:<matchID>` / `t:<turneringId>`), with choice (drive/need/own), seats, pick-up (`vej` = on the way), departure, the chosen driver's id and a note.

## Calendar

- **Views:** *Liste* (everything from today, 60 days, compact rows grouped by day), *Uge*, *Måned*, *År*; *Dag* opens from "Hele dagen ›" or a day in week/year view. `#/kalender/<liste|uge|maaned|aar|dag>/<YYYY-MM-DD>`.
- **Month view:** each day shows coloured **dots** — matches in their team colour, ◆-ringed dot for the app's activities, purple for hoebk.dk, green for tournaments, a dashed ring for training; holiday days are tinted. Tapping a day selects it (`#/kalender/maaned/<date>`) and lists that day's events below the grid.
- **Filter:** one button opens a bottom sheet with every option — presets *Alt* (default, the whole club) and *Mit* (my teams = played on, followed, leading, children's teams; my training teams; the app's activities; no hoebk.dk), the five types with on/off and their colours, *Holdkampe for* (Alle / Mine hold / Senior / 4 spillere / Motion / Ungdom / one team), training group and team (Bredde/Øvede/Elite), tournament level and region when tournaments are on, and the full colour key. The button reads **Filter** until the user picks something; then *Filter · Mit* or *Filter · n*, and the active choices show as removable chips. Stored per phone in `localStorage` `hoebk_calf`. *Alt* resets it.
- **Colour key** under the toolbar for the types shown (needed because *Mine hold* can mix youth and senior colours): Senior blue `#2F6FB3`, 4 players light blue `#7FD3F7`, Motion orange `#E58A2E`, Youth lime `#D4F25A`, training dashed grey, app activities raspberry `--plan` (or the team colour with ◆), hoebk.dk purple `--akt`, tournaments green `--tour`.
- Events are built once after load (`buildEvents()`): every match, each training session in `data/traening.json` for every matching weekday in the season (minus `skip` periods, shown as holidays), events from `traening.json`, the app's activities with *Vis i kalenderen*, and tournaments.
- **Aktiviteter fra hoebk.dk** come from Conventus (`kalender.php?…foreningsid=6493`, a `document.write` script), loaded on the phone and cached in `localStorage` (`hoebk_akt`, hourly). Only club activities are kept (`ACT_KEEP`), private hall rentals and team-match bookings dropped (`ACT_DROP`).


**Lists under the views:**
- **Måned:** the month's events are listed under the grid, grouped by day with the same rows as *Liste*. The current month starts from today, with a *Vis også tidligere i …* link to show the earlier days. Tapping a day highlights it in the list and scrolls down to it.
- **År:** the rest of the season is listed under the month grids by month, without training. *Vis også tidligere i sæsonen* shows the earlier part.
- **Uge:** is already a list of the week's days.

All the lists follow the filter.
## Drive time and directions

- Upcoming away matches show *ca. 35 min i bil* in the team list, calendar and Min side; the match page shows the drive time from Hørsholm and a **Rutevejledning i Google Maps** button.
- The button opens `https://www.google.com/maps/dir/?api=1&destination=<hall, town>&travelmode=driving` without a start point, so the phone routes from where you are.
- Level chips under the age chips (*Alle niveauer*, Elite, Mester, A–D with counts) — pick one or more; remembered per age group (`hoebk_tf.lv`).
- Tournament filters: region chips (pick one or more; *Hele landet* clears) and a distance select, remembered per phone (`hoebk_tf`).
- Tournaments show drive time instead of straight-line km once looked up; the tournament page has the same button (destination = organiser club + town — check the invitation for the exact hall).
- Wrong place? Add the organiser/venue to `data/steder_rettelser.json` (see [DATA.md](DATA.md)).

## Individual tournaments

- The list (`#/turneringer`) shows upcoming tournaments for one age group at a time, grouped by level; a tournament with classes on several levels appears under each. *Vis afholdte* includes past ones.
- The player profile and Min side show upcoming tournaments matching the player's level, taken from their ranking category (see [DATA.md](DATA.md)); the matching classes are highlighted.
- The entry deadline shows as *Frist 12. nov* while open and *Lukket* after.

## Following tournaments

- Tournament page: **☆ Følg turneringen** / **★ Følger** (needs login). Stored in Apps Script (`action: follow`), mirrored in `hoebk_me.follows`.
- Followed tournaments get a ★ in every list and their own section on Min side.
- Cards show the latest news from `data/turnering_nyt.json` (last 14 days) or what's published (*Program klar · Deltagerliste*); the tournament page lists all news.
- Mails are sent by the data workflow — see [TILMELDING.md](TILMELDING.md).

## Sider (content from hoebk.dk)

`fetch_sider.py` reads the club website's menu (and pages linked from menu pages, one level down), keeps only the content of `<main>` through a whitelist sanitizer (text, headings, lists, tables, images, links; scripts, menus, forms, cookie banner and sponsor-banner redirects removed; iframes become a link) and writes `data/sider.json` with a hash and `changed`/`added` dates per page. It runs once a day (step in the full run with `--once-a-day`, plus `sider.yml`). Links to other hoebk.dk pages become `#/side/<id>` (id = path with `/` → `~`). Joomla's spam-protected e-mails are kept base64-encoded (`a.hmail`, the repo is public) and decoded only when a page is shown.

The *Sider* tab groups pages by what members look for (`SIDE_GROUPS`: Nyheder, Bliv medlem & praktisk, Træning & trænere, Ungdom & forældre, Senior/Voksenfjer/Veteran, Om klubben, Historie, Sponsorer); new pages on hoebk.dk land in *Øvrige* until they're added to a group. Search covers titles and text; *Senest opdateret* lists pages changed within 14 days. `sideShortcuts()` adds links to the app's own live screens (calendar, teams, tournaments) on the matching pages.

## Club ranking

Computed from team-match lineups (all teams, current season), one fixed order (`rankCmp()`; `fetch_holdkampe.py` writes the same order to `clubRanking`):

1. **Share of matches won** (won ÷ played)
2. if tied: **share of sets won** (sets won ÷ sets played)
3. if tied: **share of rally points won** (points won ÷ points played)
4. then most matches played, then name

Shares instead of totals, so divisions with 3-set matches or longer sets (21 vs 15/11) get no advantage. The *Alle / Senior / Ungdom* filter remains.

## Login state

Stored in `localStorage` under `hoebk_me`: `{id, name, email, token, groups}`. `groups` are the training groups the player follows on Min side (defaulted from their teams, editable with chips). *Log ud* revokes the session on the server and clears it locally.


**Log ind på en anden enhed** (Min side → Spiller/Forælder → Indstillinger): *Lav kode* gives a one-time code like `98RF-EVQB` (8 characters, no 0/O/1/I, valid 10 minutes, only the newest code works). On the other device: Min side → *Har du en kode fra en anden enhed?* → type it (case and dash don't matter) → logged in as the same person, without an email code. Both devices stay logged in. Stored in the sheet tab **Koder** with email `enhed:<email>`; after 30 wrong codes in 10 minutes, device login pauses for 10 minutes.
## Player colours

A player's circle has the colour of the division they've played most team matches in — the same colours as the calendar (`teamColor()`): Senior blue, 4 players light blue, Motion orange, Youth lime. Parents (logged in as `p:…`) are dark Ungdom-green (`PARENT`); players without team matches or a level are grey (`NOLEVEL`). The legend is shown above the player list.

## Layout

The page is a fixed frame: `html, body` have no height or overflow rules (iOS would clip the frame at the too-small reported height) and no content in the flow; `.app` is `position: fixed; top: 0; bottom: 0` with header, `main` (the only scrolling element, `overflow-y: auto`) and the tab bar as normal flex children. This avoids iOS home-screen apps placing a `position: fixed` tab bar in the middle of the screen after resuming. The status bar style is `black` (not `black-translucent`): with a translucent status bar newer iOS versions make the web view shorter than the screen and leave a strip at the bottom. Changing this meta tag only takes effect after the app is removed from and re-added to the home screen. Scroll position is `$main.scrollTop`, not `window.scrollY`.

## Design tokens

Defined as CSS variables at the top: ink `#0E2236`, ground `#F7F7F2`, accent (lime) `#D4F25A`, loss `#F3D6D2`. Archivo for headings and numbers, Inter for text. Touch targets are at least 40–44 px; layout is phone-first, max width 560 px.

## Changing the app

1. Edit `index.html` (GitHub web editor works).
2. Commit to `main` — Pages republishes in about a minute.
3. Test on a phone, including *Add to Home Screen* if you touched `manifest.webmanifest` or icons.

To test locally: `python3 -m http.server` in the repo folder and open `http://localhost:8000`. Login needs the real Apps Script URL in `config.json` (or a local stand-in).
