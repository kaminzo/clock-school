# Clock School: notes for working on this repo

A children's app for learning to read an analogue clock. Live at https://kaminzo.github.io/clock-school/
(GitHub Pages from `main`, root folder). Used mainly on an iPad, installed to the Home Screen.

## Files
- `index.html`: the whole app (HTML, CSS and one script). This is the single source of truth.
- `sw.js`: offline cache. After any change to the app, run `python3 tools/release.py` so devices pick up the new version.
- `manifest.webmanifest`, icons: Home Screen install. `fonts/`: Fredoka (headings, numbers) and Andika (text), self-hosted.
- `LICENSE`: all rights reserved (free to use, not to copy); fonts keep their OFL licences. Keep the notice comment
  at the top of `index.html`.
- `tools/make-claude-artifact.py OUT.html`: builds the Claude artifact version (same code, Google Fonts, no offline parts).
  That artifact (slug `7cd1e599-d330-4db1-925a-1f736b5ba1a4`) is public and declares the `tts`, `db` and `user` capabilities.

## Rules that matter
- One screen, no scrolling, at every size from 375x600 phones to desktops. Portrait stacks header, tabs, clock, card;
  landscape puts the clock on the left. The card's views (explore, read, set, learn, lesson) share one grid cell, so the card
  height is the tallest view and the clock size doesn't jump between questions. Sheets (dialogs) may scroll only on
  landscape phones.
- Copy is British English, short and kind, for young readers. Never use the em dash character anywhere.
- Themes are plain CSS variables on `:root`. `applyCs()` sets `data-mode` (light or dark) from the Colours switch (`data-cs`),
  the Claude viewer's `data-theme` and the device setting, and re-checks when the app comes back to the screen.
  A `prefers-color-scheme` rule covers the moment before the script runs. Don't use `light-dark()`: it didn't switch on iPad.
- Values from storage, backup codes or other devices are text, never markup: escape with `esc()` or use textContent.

## How it works (script sections, in order)
- Words and time: `words()` (British phrasing: "quarter to four", "nine minutes to four"), `dig`, `dig24`, `dap`.
- `LV`: the 24 journey levels (minute set `ms`, face options `ring`, `half`, `nums`, format `fmt`, lesson `ls`, `tip`).
  Level 24 "My day" (`day:1`) asks about the player's own routine (`DAY` defaults, overridden per player) for 3 in 4
  of its questions: "Show when you go to bed", "Bedtime! What time is it?".
  My day is off per player until a grown-up turns it on (`p.myDay`) in Settings, My day, behind a grown-up check
  (a two-digit multiplication, asked again each time Settings opens). While off, the journey's top is level 23
  (`topL(p)`): finishing it gives "Clock master!" and the crown (`p.master` keeps the crown if the top changes), level
  24 shows a padlock in the ladder with "opens when a grown-up sets it up", and the My day lesson is hidden in Learn.
  Turning it on moves a finished player to level 24; turning it off moves a level 24 player back to 23, finished.
  `cleanP` keeps players already on 24 there only if a grown-up had changed times or they had finished it.
  Remembering: `p.dk` counts how well each routine time is known (+1 first-try right without a hint, -1 otherwise,
  0 to 5). From 2, questions are often asked from memory (`Q.mem`): set "When do you go to bed?" with a Hint pill
  that shows the time, or read "What happens at this time?" with event names as the options. Changing a time in
  Settings resets that event's count.
- Conversions (levels 20 to 23, and review questions from them): 4 in 10 questions at level 20, 3 in 10 at 21 to 23,
  check digital and words without the clock (`Q.conv`). "d2w": the face becomes a digital display (`#cv`), options in
  words ("Five to eight"). "w2d": the face shows a word card ("Five to eight in the evening"), options digital
  (7:55, 7:55 pm or 19:55 by level). Hints explain the step (take away 12, "55 past 7 is 5 to 8"); a right answer
  brings the clock back showing that time. Players already at 20 to 23 see the updated Digital lesson once (`p.dw`).
- `LS`: short lessons; the big clock demonstrates while the card explains. `climb` is the Challenge Climb intro.
  `day` builds its steps from the player's times (a getter); steps can carry `labs` (one caption per time).
- Rewards: `AV` (12 SVG animal avatars, unlocked by level) and `BD` (16 SVG badges with rules `r(p)`).
- My look (Progress, then My look): `ITEMS` to wear in 4 slots (hat, face, neck, sky), bought with stars. Stars to
  spend = `p.stars - p.spent`; the header still shows stars earned. `ANC` holds each animal's hat base, eye and chin
  positions so one drawing fits every animal; `avSVG(id, wear)` draws the outfit (round crop via `svg.avs`).
  The crown is earned (finish every level), not bought. Tapping an item you don't own tries it on; Buy confirms.
  Shopping nudge (in `awards()`): a "Stars to spend!" pop-up with up to 3 affordable items the first time something is
  affordable, then at most once per 30 stars and only if My look hasn't been opened since (`p.shopAt`). Tapping a
  tile opens My look with it tried on. The finish pop-up includes the crown with "Wear it".
- Modes are tabs: Journey (default), Explore, Learn (lesson list; lessons play on the big clock).
- Clock options (the sliders button in Explore) holds only the Explore clock face. Settings (Progress, then Settings)
  holds voice, speed, sound effects, colours and, behind the grown-up check, the "My day" times and on/off switch.
- Data: `DB` = {ver, mode, cur, players[], snd, voice, slow, cs, bkAt, E (explore settings)} in localStorage key
  `clock-school-v3`. Each player: {id, name (unique, case-insensitive), av, upd, p (progress)}. `p.day` holds only the
  routine times a grown-up changed: {key: {t (minutes), on}}; `p.dk` = {key: 0 to 5};
  `p.own` (bought item ids), `p.wear` {slot: id}, `p.spent`, `p.shopAt` (stars at last nudge or visit),
  `p.myDay` (My day switched on), `p.master` (has finished the journey at some point).
- Account sync (Claude artifact only, when signed in): one private doc per player in `data/users/<id>`; newer `upd` wins,
  practice days merge by max, same-name players merge keeping more stars. Standalone uses device storage only.
- Clock face per question: `nextQ` stores the level's face in `Q.face`, and `faceNow()` uses it, so unlocking a
  level, a climb step or calibration never changes the face before the child moves on.
- Journey: questions alternate read ("What time?") and set ("Set the clock"); 25% bonus review questions weighted
  to weak five-minute sectors (`P.sect`, the heatmap).
- Challenge Climb (placement): 6 steps, `CPS` = [3,7,11,15,19,23]. One right answer passes a step; two misses on a step end
  the climb. A miss shows the answer and still gives a star. The child starts just above the last passed step.
- Calibration: in the first 6 questions after placement, 3 first-try misses move back one level (by design).
- Unlock: 8 of the last 10 first-try answers right at the level, or the first 4 right and quick.
- Wrong answers: read options turn red with a cross; each wrong Check shakes the card and changes the red hint;
  "Show me" appears after 3 tries. Hints detect past/to mix-ups.
- Practice time: each gap between taps in the game counts, capped at 45 s; pauses when the app is hidden.
- Voice: Claude `tts` voices when available, else the best en-GB device voice (`vScore`). Never fall back to the
  device voice after the viewer turned Claude reading off (`not_granted`). On iPhone and iPad, web pages only see the
  built-in voices, never downloaded Enhanced or Premium ones (a WebKit limit, not ours).
- Explore: "Snap to 5" is off by default (dragging moves by the minute); the -5/+5 buttons always move 5 minutes.
- Day and night: a small sun, sunrise, sunset or moon picture (`DNI`, `setDn`) sits beside am/pm and 24-hour times.
- 24-hour numbers (`#h24n`): purple bubbles 13 to 23 and 00 inside the red hour numbers. Shown in the 24-hour lesson,
  in Explore with the "13 to 00" switch, and at level 22 while the child has fewer than 5 right in their last 10
  (`Q.r24`, fixed per question). At levels 22 and 23 a wrong answer brings them back for that question (`Q.hint24`),
  with hints like "Find 19 in the purple numbers" or "It's in the evening, so use the purple numbers".
- Install guide (`#insd`): shown once (`DB.inst`) on the first visit in a phone or tablet browser tab, before
  "Who's playing", with steps for iPhone and iPad (Safari, Chrome, others; on iOS 26 Share is under the ••• menu) and
  Android (Chrome's own Install button when `beforeinstallprompt` fires, else menu steps). Never shown in the Home
  Screen app (display-mode standalone) or the Claude version (no manifest, inside a frame). "Add Clock School to your
  Home Screen" in Who's playing opens it again. On iOS the Home Screen app keeps its own players, separate from Safari.
- Backup codes: `CLOCK1.` + base64url(deflate(JSON of players)) (or `CLOCK0.` uncompressed). Restore merges, never loses progress.
  Backup sheet ("Keep progress safe"): Save backup uses the share sheet when there is one, Copy code otherwise; restore
  pulls the code out of pasted text. An orange dot on "Back up" (progress panel) and "Back up or move players" (Who's
  playing) shows when any player has 30+ stars and there's been no backup for 30 days (`DB.bkAt`).
- Keeping progress safe: "Start again" and removing a player go through `grownUp(why, fn)` (`#gkd`, the same
  two-digit sum as My day). Boot asks for persistent storage. On iPhone and iPad in a Safari tab, Who's playing warns
  that Safari can clear progress after a week away (its 7-day storage rule doesn't apply to Home Screen apps).

## Testing
Serve the folder (`python3 -m http.server`) and drive it with Playwright/Chromium. Check: no console errors, the
one-screen fit at several sizes, and a journey run from the climb to the top level.
