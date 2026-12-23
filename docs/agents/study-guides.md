# Step 6b: group study guides in the second shape

This is the working guide for the study-guide lane (session "N - Bible Study" since 2026-12-23; "B - Reader" before). An agent new to the lane can pick it up
cold from this file. Progress for every book is in [study-guides-checklist.md](study-guides-checklist.md), which
`scripts/study-guides/status.py` generates from [study-guides-units.json](study-guides-units.json) and git. The
tools are in `scripts/study-guides/`.

## Where it stands (2026-12-22)

**2026-12-23: every book.** David: "focus on the study guides and complete treatment for each book". The lane now
writes a guide for every book not yet covered, by how often groups study it: 1 and 2 Corinthians and 1 and 2
Thessalonians (live 2026-12-23), then 1–2 Timothy and Titus, then the rest. The Full Treatments beside them have their own guide,
[treatments.md](treatments.md). The 24 books David asked for on 2026-12-21 are all live:

| Book | Slug(s) | Sessions |
|---|---|---|
| John | `john-1-12`, `john-13-21` | 12 + 11 |
| Mark | `mark-1-8`, `mark-8-16` | 8 + 10 |
| Genesis | `genesis-1-11`, `genesis-12-50` | 7 + 10 |
| James | `james` | 7 |
| Isaiah | `isaiah` | 13 |
| Ephesians | `ephesians` | 8 |
| Psalms | `psalms` | 8 |
| Romans | `romans-1-8`, `romans-9-16` | 9 + 8 |
| Sermon on the Mount | `sermon-on-the-mount` | 7 |
| Luke | `luke-1-9`, `luke-9-24` | 10 + 12 |
| Acts | `acts-1-12`, `acts-13-28` | 11 + 11 |
| Philippians | `philippians` | 7 |
| 1 John | `1-john` | 7 (no map) |
| Galatians | `galatians` | 8 |
| Hebrews | `hebrews-1-7`, `hebrews-8-13` | 7 + 10 |
| 1 Peter | `1-peter` | 7 |
| Colossians | `colossians` | 6 |
| Matthew | `matthew-1-13`, `matthew-14-28` | 10 + 12 |
| Exodus | `exodus-1-18`, `exodus-19-40` | 10 + 10 |
| Proverbs | `proverbs` | 12 (no map) |
| Daniel | `daniel` | 10 |
| Revelation | `revelation` | 12 |
| Ruth | `ruth` | 4 |
| Jonah | `jonah` | 4 |

Retired, with redirects in `src/pages/study-guides/`: `john`, `mark` and `genesis`, the old one-guide versions,
which now send each old `#s-N` link to the right part. `hebrews` is an older redirect, from the 2026-07-20 Studies
reshape. James, Isaiah, Ephesians, Psalms, Romans
1–8 and the Sermon on the Mount were rebuilt at their old addresses; `old_sessions` sends old `#s-N` links to the
new session.

## What and why

- **2026-12-20.** Step 6 of the site plan: group study guides kept as data and drawn by the site. David chose to have
  them written by hand by this session. Drafts from the 12B local model proved unusable and were all rewritten, so
  GPU drafting stopped. N - theology reads the doctrine of every guide before it goes live.
- **2026-12-21.** Before more guides, David asked for an evaluation of Bible-study practice (pacing, kinds and order
  of questions, maps, charts), so that a study is "a useful tool and not a mountain of words". The findings are in
  [../plans/study-guides-teaching.md](../plans/study-guides-teaching.md); David approved changes A–F the same day.
  That is the second shape:
  - one session to a page;
  - Look / Think / Live questions;
  - a map only where a question needs one;
  - a chart the group fills in;
  - a leader's page that says what each passage plainly teaches.
- **2026-12-21.** David approved the shape on reading the John 1–12 pilot. He then said go for each book in turn:
  John 13–21, Mark, Genesis, James, Isaiah; then the four hand-built guides (Ephesians, Psalms, Romans 1–8, Sermon on
  the Mount); then Luke.
- **2026-12-21.** David asked to "continue in a sensible order from highest priority books based on frequency of
  study". The order: Acts, Philippians, 1 John, Galatians, Hebrews, 1 Peter, Colossians, Matthew, Exodus, Proverbs,
  Daniel, Revelation, Romans 9–16, Ruth and Jonah. All were live on 2026-12-22 (the last six in 3b8de8f12).
- David said to ignore an earlier question about recording the guides with a voice: no audio work.

## Who does what

- **This lane** writes the guide, its maps and its chart, wires it into the site, runs every check and pushes.
- **N - theology** reads the doctrine before the push.
  - Send them the scratch file's path and a list of the places where Catholic, Orthodox and Protestant readings
    differ, quoted.
  - Their rules: set out each tradition fairly; never present one as "the church's answer"; be firm where Scripture
    and the historic faith are firm. A group that approves what Scripture calls sin is never shown as a Christian
    option.
  - Apply their changes word for word, then send them the master commit once it is live. They record each sign-off
    in [doctrine-review-log.md](doctrine-review-log.md).
- **B - Mgr** refreshes the NOMAD box after a push. Send them:
  - the master commit;
  - the new slugs with session counts;
  - the files added and removed (guide JSON, map webps, books-content, index.astro, offline-manifest).

  When they report the refresh, run `box-check.sh` (below) and tell them the result.

## The shape

A guide is `data/study-guides/<slug>.json` with `"shape": 2`. It is drawn by `src/pages/study-guides/[guide]/`
through `src/lib/study-guides2.mjs` and the components in `src/components/study/` (GuideFront2, GuideSession,
GuideChart, GuideMap). The pages are:
- the front page;
- `<n>/`, one page per session;
- `all/`, the print page;
- `leader/`, the leader's page.

Copy an existing guide as the model: `daniel.json` (one part, chosen chapters), `ruth.json` (a short book, a chapter
to a session) or `exodus-1-18.json` with `exodus-19-40.json` (two parts).

- **Guide:** `shape`, `slug`, `book`, `title`, `sessions_line`, `part`, `intro`, `key_verse`, `overview[3]`,
  `chart`, `maps` (`{}` if none), `related` (`[[title, url], …]`: copy the titles exactly from
  `src/pages/study-guides/index.astro`), `sessions[]`. Add `old_sessions` when a guide replaces an old one at the
  same address; it maps an old `#s-N` link to the new session number, and GuideFront2 redirects.
- **Session:** `title`, `ref` (one continuous range), `readings` (`[[ref, label], …]`, adding up exactly to `ref`),
  `recall` (every session but the first), `setting`, `start`, `look[]`, `think[]`, `live[]`, `pray`, `week`,
  `leader {purpose, firm, misread[]}`.
- **Question:** `q`, and as needed:
  - `core` (●);
  - `note` (for the leader);
  - `teach[]` (one short paragraph the leader can read out);
  - `map` (a map id);
  - `chart` (row ids).
- **Chart:** `{id, title, intro, columns[2], groups: [[label, [[row id, name, ref], …]], …]}`. Each row is two
  boxes on the front page, so the check-pages box count is 2 × rows.
- **Map:** `{title, box: [[south, west], [north, east]], regions, places, labels, caption}`, plus `sheet` for any
  sheet other than the Levant (`world.webp`, `jerusalem.webp`). The sheets and their bounds are in
  `data/maps/base/base.json`. The box must lie inside its sheet.
  - **Region:** an id from `data/maps/regions.json`, or `[id, lat, lon]`, or `[id, lat, lon, "Short name"]`.
  - **Place:** `[id, label, side]`, with the id in `data/maps/place-coords.json` under `places` (for example
    `pergamos` for Pergamum, `spain`), or `[id, label, side, lat, lon]`. The side is `left`, `right`, `above` or
    `below`.
  - **Label:** `[text, lat, lon, "water" | "river"]`. Every label is drawn in italic blue, so a land name belongs in
    a region or a place.
  - **Ids and caption:** map ids are file names shared by all guides, so prefix them (`isa-`, `ex-`, `rv-`). The
    caption is plain text, with no `{references}` in it.

`scripts/check-study-guides.py` enforces these rules:
- **Questions:**
  - 3–4 Look, 3–4 Think and 1–2 Live questions, 8–10 in all, 3–5 of them core (●);
  - at least half of them point to verses;
  - none opens with a yes/no word ("Is", "Does", "Can", …).
- **Sessions:**
  - at most 50 verses each;
  - `ref` is one continuous range, and the readings add up to it exactly;
  - setting + pray + week come to at most 150 words.
- **Maps:** every map is used by a question; every place and region resolves.
- **Quotations and references:**
  - every phrase in curly quotes “…” is the BSB's own wording, case included, within one verse;
  - use ‘…’ for anything that is not BSB text;
  - every `{Book c:v}` and `{Book c:v|label}` is a real passage. One-chapter books take a chapter number
    (`{Jude 1:9}`), and a range spanning chapters is `{Ezekiel 38:2}`-style single verses, not `{Ezekiel 38-39}`.

## One book, start to finish

How I worked:
- I wrote each guide as a Python build script in the session scratchpad, with small helpers:
  - `Q(q, note, core, map, chart, teach)` returns a question dict;
  - `S(title, ref, readings, setting, start, look, think, live, pray, week, purpose, firm, misread, recall)` returns
    a session dict.

  The script dumps the JSON with `json.dump(..., ensure_ascii=False, indent=2)`.
- Review changes were applied by small Python fix scripts that assert each old text occurs exactly once, then
  replace it.
- The site wiring was done by a "wire" script, using the same assert-once replacement.

None of this is required, but it makes word-for-word changes and rebuilds safe.

1. **Plan.** Decide the sessions:
   - at most 50 verses each, one continuous range each, so a long chapter is split or a book is taken in chosen
     chapters;
   - parts: two guides when a book needs more than about 12 sessions (Exodus, Matthew, Acts);
   - one chart that runs through the book;
   - a map only where a question turns on a place.
2. **Print the text.** `PYTHONUTF8=1 python scripts/study-guides/bsb.py "Daniel 1" "Romans 16:1-23" …`, for every
   passage and every verse you will quote. Quote from that output only. A verse the BSB leaves out (Romans 16:24,
   Matthew 18:11 and 23:14) makes bsb.py fail with a KeyError: print the ranges on either side of it.
3. **Write** the JSON, with every session's leader block. Put the places where the traditions differ in `misread`,
   each one fair to all. A guide that does not belong to the site yet lives outside the repo (scratchpad).
4. **Check.** `PYTHONUTF8=1 python scripts/check-study-guides.py <absolute path to the scratch .json>` until it
   says ok. With no arguments it checks every guide in `data/study-guides/`; with slugs, just those.
5. **Send the doctrine** to N - theology now; they read while you do the rest. Apply their changes word for word
   and check again.
6. **Wire it in** (repo, worktree up to date with origin/master):
   - Copy the JSON to `data/study-guides/<slug>.json`, then run `node scripts/study-guides/crlf.mjs <file>`.
   - `data/books-content.json`: the book's `group_guide` (`{exists, url, sessions, covers}`), or a list of two for
     a two-part book. Edit it by load, change and dump; that round-trips exactly:
     `json.dumps(d, indent=2, ensure_ascii=False).replace("\n", "\r\n") + "\r\n"`.
   - `src/pages/study-guides/index.astro`: one card per guide.
   - A retired guide: delete its JSON and add redirect pages `src/pages/study-guides/<old>/index.astro` and
     `<old>/leader/index.astro`, as for mark/ and genesis/. For a guide rebuilt at its own address, use
     `old_sessions` instead.
   - `tools/check-pages.mjs`:
     - **The session check.** Add one check of a session page that has a map. It tests that the place is on the
       map, that the chart row is under its question, the passage's verse count, the front page's session count
       and chart box count, and the leader's page. Copy the Daniel or Revelation check and insert it before the
       line `// The thirteen-session Genesis guide retired 2026-12-21`.
     - **A guide with no map** (1 John, Proverbs) needs a different `ready` condition,
       `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`, and a test that no map
       is drawn.
     - **The site-menu list.** Add the front page and one session page to the URL list that ends
       `'/study-guides/jonah/4/'])`.
     - **Then** run `node scripts/study-guides/parse-checks.mjs`, which must say `0 bad`.
   - `docs/agents/study-guides-units.json`: the unit's `slugs` and N - theology's read in `review`.
   - `docs/TODO.md` (the Step 6b entry) and `docs/STATUS.md` (a dated line at the top), in the same commit.
7. **Maps.** `node tools/make-guide-maps.mjs` cuts every map's picture into
   `data/study-guides/maps/<id>.webp`. It stops with "Expected integer … for left" if a box goes past its sheet's
   edge.
8. **Validate and build.**
   - `python scripts/build-offline-manifest.py`
   - `python scripts/validate-data.py` must say "all data checks passed".
   - `python scripts/check-study-guides.py <slugs>`
   - `npm run build` must exit 0.

   Run every Python step with `PYTHONUTF8=1`.
9. **Look.**
   - Start the preview server with `node scripts/study-guides/serve.mjs`. Run it in the background and leave it
     running; it serves `dist/`.
   - For each guide, run `node scripts/study-guides/shots.mjs <slug> <outdir> http://127.0.0.1:8765`. It takes
     about 100 seconds per guide and must print `page errors: none`.
   - Open every map picture. Look for:
     - a label clipped at an edge;
     - two labels on top of each other;
     - a place outside the box.

     Fix it by changing a label's side, giving a region a short name, moving a label, or widening the box. Then run
     `make-guide-maps.mjs` and the build again, and shoot again.
10. **Status.** `git fetch`, then `PYTHONUTF8=1 python scripts/study-guides/status.py` regenerates the checklist.
    Commit it with the guide; it shows the new guide as "in progress" until it is on master. Regenerate and commit
    it again later, in a docs commit.
11. **Commit** the files by name (never `git add -A`), with the trailer
    `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
12. **Publish.** Run `sh scripts/study-guides/push-when-green.sh <logdir>` in the background; it takes about 25
    minutes.
    - **What it does:** rebases onto origin/master (regenerating `data/offline-manifest.json` on a conflict), runs
      the validators and the build, runs the full page check `tools/check-pages.mjs`, and pushes to master only if
      everything is green. If master moves during the page check, it rebases and rebuilds, up to four tries.
    - **How it ends:** `PUSHED <commit>`, `CHECK-PAGES FAILED` (read `<logdir>/check-pages.log`), or
      `PUSH GAVE UP`. On `PUSH GAVE UP`, run it again: it starts from the rebase.
    - **Docs-only commits** (nothing the site builds) can be pushed with `git fetch`,
      `git rebase origin/master` and `git push origin HEAD:master`.
13. **Tell** N - theology and B - Mgr the master commit (see Who does what).
14. **Box check.** When B - Mgr reports the refresh, run `box-check.sh` and send them the result.

## Checking the box

`scripts/study-guides/box-check.sh` is read-only. It checks, for each slug:
- the front page, with its title;
- the number of session pages;
- the leader page;
- the data file;
- every map.

Run it from Git Bash:

```
export MSYS_NO_PATHCONV=1
tr -d '\r' < scripts/study-guides/box-check.sh | wsl -d nomad -u root -- bash -c "cat > /root/box-check.sh"
wsl -d nomad -u root -- sh /root/box-check.sh daniel revelation ruth -gone mark
```

The `tr` strips the CRLF endings this clone gives every file; the box's `sh` fails on them ("Syntax error: word
unexpected"). Copy the script again only when it changes. The box's site is at
`/opt/project-nomad/storage/bible-study/site`. Make no wsl call at all while the NOMAD manager has asked for none
(a disk shrink): any wsl command restarts WSL.

## Tools

| Path | What it does |
|---|---|
| `scripts/check-study-guides.py` | The rules above; BSB wording of every curly quote; references resolve. |
| `scripts/study-guides/bsb.py` | Prints BSB passages, one verse to a line. Quote only from its output. |
| `scripts/study-guides/crlf.mjs` | Gives files the CRLF line endings the working tree uses. |
| `scripts/study-guides/parse-checks.mjs` | Compiles every check-pages `ready`/`test` string, in seconds. |
| `scripts/study-guides/serve.mjs` | Preview of `dist/` on port 8765. |
| `scripts/study-guides/shots.mjs` | Phone-width screenshots: each map, the front page and the leader page. |
| `scripts/study-guides/push-when-green.sh` | Rebase, validate, build, page check, push. |
| `scripts/study-guides/status.py` | Writes the checklist (`--check` exits 1 if it is stale). |
| `scripts/study-guides/box-check.sh` | Read-only check of guides on the NOMAD box. |
| `tools/make-guide-maps.mjs` | Cuts each guide map's picture from its sheet. |
| `tools/check-pages.mjs` | The site's full page check (headless Chrome), run by push-when-green. |
| `src/lib/study-guides2.mjs` | Loads guides, resolves places and regions, lays out the maps. |

## Gotchas

- **BSB wording.**
  - Most failed checks were quotations from memory: Luke 11:32 is “One greater than Jonah is here”, not
    “something greater”, and Genesis 6:8 is “Noah, however, found favor”.
  - A quote cannot run across two verses: split it, “…” (1:17). “…” (1:18).
  - Case must match: a quote that starts mid-verse starts lowercase, so rephrase around it.
  - Avoid quoting across the double spaces some BSB verses carry (for example Matthew 27:37, Revelation 1:4) and
    verses with "...." in them. Never put “…” inside “…”.
- **Too many core questions.** The commonest failure on a first draft is 6 core (●) questions in a session. Mark at
  most two Look questions core.
- **Yes/no questions.** "Is your name written…?", "Is there a…?": turn them into "How…?", "Which…?" or "What…?".
- **Line endings.** The working tree is CRLF. A Python edit must read and write with `newline=''` and match `\r\n`;
  a file written whole must go through `crlf.mjs`.
- **check-pages messages.** A check's test is JavaScript inside a template string. An apostrophe inside a
  `bad.push('…')` message breaks it, and the push fails only after 25 minutes. Write `\\'` (as in "the leader\\'s
  page") or reword it, and run `parse-checks.mjs` before every push.
- **Maps.**
  - Labels clip at the picture's edge, collide, or a place falls outside the box (Jerusalem below a Romans box);
    only a screenshot shows it.
  - On a very wide map (Jonah: Spain to Nineveh), put labels at the edges `left`/`right`, inward, not
    `above`/`below`.
  - A box far from the Levant needs `"sheet": "world.webp"`, and must stay inside the sheet's bounds (the world
    sheet starts at 12.02° W).
  - Places a few kilometres apart (Jerusalem and Bethany) crowd at small scales: put them on the wider map.
- **related titles.** Copy them from `index.astro`; titles from memory were wrong twice.
- **The units file.** It already has an entry for every planned book (some with `"slugs": []`). Fill in the
  existing entry; don't add a second one.
- **The push race.** Other sessions push every few minutes, faster than the page check runs. Never push by hand
  after a long check; `push-when-green.sh` rebases and revalidates. `data/offline-manifest.json` conflicts on nearly
  every rebase: take master's and regenerate it (the script does). Never hand-edit the cache versions in `sw.js`:
  the build stamps them.
- **A stale `dist/`.** A page check run on an old build reports the newest pages as failing (missing menu, missing
  guide rows). Before reporting or chasing a failure, run `npm run build` at current master and check again.
- **Retiring a guide** leaves its name in the offline list: regenerate the manifest, or validate-data fails.
- **The template's reading label** once said "In two parts" for every session; it now counts the readings (fixed
  with Isaiah). When you change GuideSession, look at a one-reading session and a three-reading one.
- **Helpers.** At most two helper agents at once (David's rule). This session writes the guides; no local model
  drafts them.
