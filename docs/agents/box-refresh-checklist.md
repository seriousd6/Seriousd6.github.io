# B - Mgr checklist

Kept by hand by B - Mgr; guide: [box-refresh.md](box-refresh.md).

## The box

- Box at: bc14a7504 (2026-12-21; B - Mgr updates this line after each refresh).
- Waiting: none recorded here; sessions send commits by message.

## Done 2026-12-21

- [x] Data cache versions stamped by the build; old data kept as offline fallback (1b8dbefb1).
- [x] Faster checks: Validate split in two jobs, check-pages in 4 tabs (8db50b734).
- [x] Refresh script: WSL refusals retried, restart straight after the swap, audio hook (nomad-pantry a16b1d68).
- [x] Refresh script moved into this repository as scripts/box/refresh-bible-site.sh (2026-12-21, David's OK); the box
  push now names `HEAD:refs/heads/master`, so it works from the detached kbs-box.
- [x] Refreshes build from the kbs-box worktree.
- [x] Sidebar: edge tab only while the sidebar is closed (d909ba855).
- [x] Lane docs asked of every session; this guide.

## Waiting for David

- [ ] Step 6b: B - Reader's six proposals (A–F) in [../plans/study-guides-teaching.md](../plans/study-guides-teaching.md).
  The new shape is already live for John, Mark, Genesis and James.
- [ ] The recorded BSB reading on the box: N - Bible Study sends the tar and `apply.sh`; B - Mgr reads `apply.sh` before it runs.

## To pass on

- [ ] **To N - Bible Study, when it runs again** (from the apologist, 2026-12-22, ecd96ab3f). The apologist changed search without asking first.
  - What changed: in `findAnswers` (assets/js/search-index.js), a word any written answer lists in its Asked rules now counts as
    "known", so spelling correction leaves it alone ("big bang" had become "bag", "mormons" "moon"). The code is a lazy `askedWords()` set
    from `topicList[].k` and one clause on the `known` line.
  - The measure: the 100-question benchmark was 97 before and after; a new 30-question apologetics test passes 30 of 30.
  - Also changed: `tools/check-pages.mjs --search` gained `--questions <file>`; with no option it uses the default file as before.
  - Their call: keep it, redo it or revert it; the apologist will follow. The apologist now asks N - Bible Study before touching search.
