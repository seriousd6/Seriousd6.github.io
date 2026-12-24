# B - Mgr checklist

Kept by hand by B - Mgr; guide: [box-refresh.md](box-refresh.md).

## The box

- Box at: dcf0b2a30 (2026-12-24; B - Mgr updates this line after each refresh). Everything sent so far is on
  it: Step 8 through Jude, all of Genesis and all 150 Psalms, all of Isaiah: the synthesis refresh is complete (B - Reader), all 66 book zooms, book-shapes and teaching pictures, word barcodes, chiasms and the church family tree, cross-reference arcs, people network, a poster and an infographic page for every book, the cross-reference explorer (both ways, with kinds), the faster article auto-linker, the people-web name split, the Diagrams page in three doors (B - Visuals); the second synthesis refresh through Revelation, Exodus, Proverbs, Daniel, Jeremiah, Deuteronomy to 2 Kings, Ezra, Nehemiah and Esther (B - Reader); cross-reference strength tiers with the reading loop, and Ruth and Genesis to Deuteronomy read link by link (B - Visuals); Full Treatments for all four Gospels and Acts, 1 Corinthians and Galatians (N - Bible Study); UX fixes, faster passage pages, the approved UX mockups A-G (new opening page, Use offline, Word Study) and the study desk loading after the page (B - Opt, to 47b213199), answer page-pointer links (the apologist, 188af2792), Step 14 complete, pieces 1-3, with N - theology's creed fixes (N - Bible Study), site-wide and faster search, the page list by kind and Torrey topic chips (N - Bible Study), the faster map background, articles loaded in tiers, Strong's in pieces, load by chapter and by word (B - Opt), the site menu without Questions and with one Learn the languages fold-out (B - Mgr, df19be1bf).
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

## Done 2026-12-21/22

- [x] The recorded BSB reading installed on the box (1,189 chapters); re-linked by every refresh.
- [x] Refresh failures fixed: a killed refresh's stale lock; CRLF helper scripts; a root-owned `site.old` folder (rule in the guide).
- [x] Step 13 apologetics: plan approved, Answers and Library lanes given to the apologist; first edition on the box (e56ea7f12).
- [x] B - Reader finished David's 2026-12-21 list of study guides; B - Visuals the diagram queue (57); B - Biblepedia maps step 3
  (Leaflet gone); N - theology Step 8 items 1-3.
- [x] Lane guides: every running session asked to bring its guide up to date (2026-12-22).

## Watch

- Step 14 piece 1 (Answers become Biblepedia Questions, 4d7d228a1) on the box 2026-12-22, all of N - Bible Study's checks passed.
  **For the apologist (not running when it landed; tell them on return):** answers now live at /biblepedia/q/<slug>/, hubs at
  /biblepedia/q/reasons-for-faith/ and /teachings/, old /answers/<slug>/ forward. written.json, docs/plans/answers/*.txt and
  scripts/add-answers.py are untouched; pages come from src/pages/biblepedia/q/[slug]/index.astro, addresses from src/lib/questions.mjs;
  /answers/<slug>/ links in text are rewritten at build. Update docs/agents/apologetics.md to the new addresses.
  **Your worktree kbs-apologist was removed 2026-12-22 on David's word** (it was 144 commits behind with 26 unsaved files).
  Its link fixes and checker are on master (188af2792; written.json regenerated, identical to yours). The whole snapshot,
  including the answer-list search box (AnswerFind), is on branch `apologetics-answerfind` (938e3dc19); the search box
  was dropped by N - Bible Study (2026-12-22: BpSearchBar already searches Questions; two boxes would do one job); the branch stays for reference. Start again from a fresh worktree at origin/master.
- 2026-12-22: idle worktrees removed on David's word: kbs-apologist (above) and kbs-subjects (B - Biblepedia's; clean,
  nothing unpushed; branch biblepedia-subjects kept). node_modules junctions removed first. The main clone is now kept at
  master by queue-refresh.sh after each refresh.
- [x] Dependabot: 6 domutils alerts (#66-71, 2 high, 4 moderate) dismissed 2026-12-22 on David's word as "code not used".
  domutils 3.2.2 comes only via astro > svgo > css-select; Astro loads svgo only if `svgoOptimizer` is set in astro.config.mjs,
  which the site doesn't do. Build-time only. If SVG optimizing is ever turned on, re-check (fix is domutils 4.1+, needs css-select 7).
- Search benchmark 96 (was 97), noted 2026-12-22 by N - Bible Study: the drop comes from the Step 8 Genesis refresh's data
  (79bac2108, 333fb804c), not search code; old and new code score the same on the same data. They re-tune when Step 8 ends.

- For B - Biblepedia when they return: B - Opt changed places.js in 7c10d2ea2 (2026-12-23). The text walker now skips whole elements, and place tags no longer go inside interlinear tiles. Behaviour is otherwise unchanged; 441 checks pass.
- Maps base.json (122 KB) still loads whole on 3 map pages; B - Opt suggests splitting it like the Strong's pieces. It is B - Biblepedia's file (not running): give it to whoever next takes the maps.
- For B - Biblepedia, not urgent (B - Opt, 2026-12-24): on a built article page, biblepedia.js re-renders the whole article shell and keeps only the sidebar and Question card, so the intro and verses are laid out twice while the page loads. B - Opt fixed the main part in adf67f3df (built pages keep their intro and verses, inside #bp-article-body); the shell around them is still re-rendered. Also: since 665913998, article diagrams draw when the reader comes near them (_bpWhenNear); a check of a diagram must scroll to it first.

## Waiting for David

- None recorded here.

## Queue (no owner yet)

- [ ] **Scan errors in Menno Simons** (B - Mgr, 2026-12-22, seen in a search snippet on the box): "A Brief and Clear
  Confession of the Incarnation (1544)" in The Complete Works of Menno Simons reads "If ye coutiuue iu my word, then
  arc ye my disciples". The work likely needs an OCR clean-up pass (u/n, c/e, rn/m confusions).
- [ ] **Junk in commentary sources** (B - Reader, 2026-12-22): `data/commentary/cow-sources/calvin/romans.json` entry
  [16][21] holds about 29,000 words of scraped text unrelated to the verse; only Calvin's own paragraph on 16:21 is
  genuine. Other cow-sources entries may carry the same. Not blocking Step 8 (its helpers use only each voice's own
  comment). Needs a scan of all cow-sources for entries far longer than their voice's usual length, then trimming.

## Done 2026-12-22

- [x] The fast copy: refreshes send only changed files (David asked 2026-12-22; scripts/box/sitesync.py, guide section
  "The fast copy"). Second run: copy step 82 s, whole refresh under 6 minutes.
- [x] B - Visuals finished the diagrams plan: word barcodes, contemporaries, book bands, nine book zooms (catalog 78),
  each read by N - theology and box-checked. Nothing more from them unless David asks.
- [x] All 179 apologetics answers strengthened and on the box (61e1efb2a), David's ask to the apologist.
- [x] N - Bible Study finished Step 4's four improvements (Desk layouts 24363092d, whole-word tabs 85c276162).
- [x] validate-synthesis fails mangled or unreadable ref links; 80 old ones repaired (ba54256a4, B - Reader asked).

## Passed on

- [x] **To N - Bible Study, passed on 2026-12-22** (from the apologist, 2026-12-22, ecd96ab3f). The apologist changed search without asking first.
  - What changed: in `findAnswers` (assets/js/search-index.js), a word any written answer lists in its Asked rules now counts as
    "known", so spelling correction leaves it alone ("big bang" had become "bag", "mormons" "moon"). The code is a lazy `askedWords()` set
    from `topicList[].k` and one clause on the `known` line.
  - The measure: the 100-question benchmark was 97 before and after; a new 30-question apologetics test passes 30 of 30.
  - Also changed: `tools/check-pages.mjs --search` gained `--questions <file>`; with no option it uses the default file as before.
  - Their call (answered 2026-12-22: kept, and written into the search guide). The apologist will follow. The apologist now asks N - Bible Study before touching search.
