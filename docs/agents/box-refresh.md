# B - Mgr lane: the plan, coordination, and NOMAD box refreshes

Any session can pick this lane up from here. Kept by B - Mgr; update it with every change to how the lane works.

## What and why

- **The plan.** B - Mgr keeps [../plans/site-evaluation-and-improvement.md](../plans/site-evaluation-and-improvement.md):
  each step's state, David's asks with dates, and which session holds which lane.
- **Box refreshes** (since 2026-12-20). The site also runs offline on David's NOMAD box (WSL distro `nomad`,
  container `nomad_custom_bible_study`). Sessions push to master and send B - Mgr the commit; B - Mgr refreshes the
  box, and the session that wrote the work then checks the box copy.
- **Lane docs** (David, 2026-12-21): every session keeps a guide, a checklist and its scripts in the repo
  (this folder, `scripts/`), so another agent can pick up its lane cold. Index: [README.md](README.md).

## Who does what (2026-12-22)

| Session | Lane | Guide |
|---|---|---|
| B - Mgr | plan file, box refreshes, coordination, refresh scripts | this file |
| N - theology | Step 8 commentary; reads doctrine for study guides, diagrams and apologetics before they go live | [step8-gospels-acts.md](step8-gospels-acts.md), [doctrine-review.md](doctrine-review.md) |
| N - Bible Study | search, Passage Study and the Desk, the recorded BSB reading | [search.md](search.md), [passage-study-desk.md](passage-study-desk.md), [recorded-reading.md](recorded-reading.md) |
| B - Reader | Step 6b study guides | [study-guides.md](study-guides.md) |
| B - Biblepedia | Biblepedia articles; the map engine | [biblepedia-articles.md](biblepedia-articles.md), [maps-engine.md](maps-engine.md) |
| B - Visuals | article and Answers diagrams | [biblepedia-diagrams.md](biblepedia-diagrams.md) |
| the apologist ("Apologetics plan current state") | Step 13 apologetics: Answers groups, `scripts/add-answers.py`, its Library imports | [apologetics.md](apologetics.md) |
| N - Opt | NOMAD manager: the box, GPU slots, heavy jobs that slow WSL (nomad-pantry, not this repo) | nomad-pantry `plan/manager-handoff.md` |

Search files are N - Bible Study's: other sessions ask before changing them.

## Refreshing the box

1. A session sends a pushed commit.
2. Run the scripts from a copy of origin/master's, in a folder of your own, never from kbs-box (refresh-box.sh resets
   kbs-box under itself) and never from a stale clone:
   `T=$(mktemp -d); for f in queue-refresh refresh-box box-check; do git show origin/master:scripts/box/$f.sh > $T/$f.sh; done`
   then, in the background: `bash $T/queue-refresh.sh COMMIT`. It waits for GitHub's runs, refuses unless Validate
   passed, waits for the box's lock, then refreshes. A refresh takes the **newest master when it starts** and prints
   that commit as its 4th line; check with `git merge-base --is-ancestor COMMIT <that commit>` whether a commit is in it.
   - A commit that missed a running refresh: queue one more (`sleep 120; bash $T/queue-refresh.sh COMMIT`, in the
     background). One queued refresh is enough for every commit pushed before it starts; do not queue a second.
   - Docs-only commits need no refresh (`git diff --stat <box commit> origin/master`).
3. Pass: `refresh_rc=0`, "Pages answer: / 200 /biblepedia/ 200 /answers/ 200", "AYT: 66 of 66 books".
   Then tell each session whose commits landed, and give the commit.
4. Validate failed: tell the commit's owner the failing check (`gh run view ID --log-failed | grep FAIL`).

A refresh takes 10-20 minutes: the build, then about 2.3 GB (85,000 files) copied through wsl.exe's pipe. Copying only
changed files would be faster; not built (offered to David 2026-12-21).

**A refresh cut off** (session ended, process killed): if it died before the swap, the site is unchanged, but the lock
`/opt/project-nomad/storage/bible-study/.refresh-lock` stays. Check that no refresh runs on the PC (no bash/npm from
refresh-box.sh), then `wsl -d nomad -u root -- rmdir <lock>` and queue again. The recorded reading and its link script
live in `storage/bible-study/audio/` and are re-linked by every refresh.

What the refresh script does (`scripts/box/refresh-bible-site.sh`, in this repository since 2026-12-21; before that
nomad-pantry's `ops/refresh-bible-site.sh`, now retired): it takes the box's lock, checks docker is the box's own, builds, copies `dist/`
and `data/` into `site.new`, swaps, **restarts the container at once**, then counts the files, re-adds the box-only private
Bible versions (AYT) and the recorded reading (`audio/apply.sh` when present), and checks the pages.

## Rules that cost a refresh when broken

- **The source is `GitHub/kbs-box`**, a detached worktree only B - Mgr uses, reset to origin/master each time.
  Before 2026-12-21 refreshes built from the main clone, and any edit there while tar ran failed the refresh
  ("tar: data: file changed as we read it"). Nobody works in the main clone; every session uses its own worktree.
- **Never `npm ci` in a worktree** whose node_modules is a junction to the main clone's: it wipes the shared copy.
  Before deleting a worktree, delete the junction alone first: `(Get-Item X\node_modules).Delete()`.
- **bash reads a script as it runs.** refresh-box.sh therefore runs a copy of `refresh-bible-site.sh` from a temporary
  folder; a push to master during a refresh does not change the running copy.
- **Never run anything inside `site/` as root** (2026-12-21). The refresh runs as the box's user `nomad` and deletes the
  previous copy (`site.old`) each time; a root-owned folder there stops the next refresh before its swap ("An old copy is in
  the way"). The audio install ran `audio/apply.sh` as root once and left `site.old/data/audio` owned by root. Run box
  scripts that touch the site as `nomad` (`wsl -d nomad -u nomad`); if it happens, `rm -rf site.old` as root and refresh again.
- **Scripts the box runs must have LF line endings.** `.gitattributes` keeps `*.sh` LF (2026-12-21), but a checkout made
  before that keeps CRLF until the file is rewritten (`rm F && git checkout -- F`). A CRLF box-check.sh fails with
  "Syntax error: word unexpected (expecting "do")".
- **wsl.exe prints its own errors on stdout** with exit 127 (Wsl/Service/WSAETIMEDOUT); the script searches both streams.
  WSL timeouts usually mean a heavy job on the box: ask N - Opt.
- **Hold refreshes when N - Opt asks** (box maintenance), and say when the round is done and no lock is held.
- **Box-only material never enters this repo**: licensed Bible versions live in `storage/bible-study/private/` on the box.

## Before any push (every session)

`bash scripts/prepush-check.sh` (add `--ci` only in a clone with its own node_modules). Last line must be `FINAL rc=0`.
Then fetch, rebase on origin/master, push. Data cache versions are stamped by the build: never hand-edit `APP_CACHE_V`
or `DATA_VERSIONS` in sw.js (see sw.js's header). New data files need `python scripts/build-offline-manifest.py`.

## Checklist

[box-refresh-checklist.md](box-refresh-checklist.md): what is waiting for the box, and open questions for David.
