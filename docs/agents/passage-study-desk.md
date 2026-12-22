# Passage Study and the Desk (plan Step 4)

This is the working guide for the Passage Study panel, the study drawer and the Desk. Any session can
pick it up from here. Status is in [passage-study-desk-checklist.md](passage-study-desk-checklist.md).
The plan's section is "D. Passage Study and the Desk" in
[../plans/site-evaluation-and-improvement.md](../plans/site-evaluation-and-improvement.md). The Desk's
older design notes are in [../plans/OL-DESK-PLAN.md](../plans/OL-DESK-PLAN.md).

**What and why.**
- **The evaluation (2026-12-15):** Passage Study is the nearest thing to a guided study, but:
  - a passage opens as a list of everything found;
  - key words are ranked by count, so John 3 leads with "God", "come", "say" and "is";
  - the Desk asks the reader to build their own layout.
- **Done when:** a beginner can take John 3 from reading to a saved page in the notebook along one
  path, and the Desk's linked panels are tested.
- **Built 2026-12-19 (c6848183b):**
  - "Study this chapter" in the reader's bar;
  - a one-line "what to do" at the top of the panel;
  - "Your notes" right after the key words, kept as a note in My Study;
  - a Bible panel on the Desk opens at the last passage read.

  It was used as a reader would, on a computer and a phone.
- **Built 2026-12-22 (David's go that day):** the study path, seven stops (Read · Observe · Words ·
  Compare · Hear the church · Apply · Save). Each stop has a line saying what to do, three or four
  questions, and buttons that open the sections and tabs that answer them. "Put these questions in my
  notes" adds them to Your notes, and the stop reached is kept per chapter (`bsw_study_path`).
- **Built 2026-12-22:** key words ranked by how unusual they are in the passage (keyness against the
  whole Testament), so John 3 leads with "born" and "believe". Each card shows "×8 of 97": 8 times here,
  97 in the Testament.
- **Built 2026-12-22:** ready-made Desk layouts. "Start with" in the Desk's toolbar offers Read (Bible +
  Passage Study), Word study (Bible + Word Dossier + Original Language), Sermon or lesson (Bible + Passage
  Study + My Notes) and Compare versions (Bible + Compare). They are also in the Layouts menu. Each
  opens at the last passage read with the passage panels linked; saved and shared layouts now keep
  which panels are linked.
- **Built 2026-12-22:** the side tabs in whole words (Summary, Commentary, Versions, Biblepedia, which
  were Synth, Comm., Vers., Pedia), with the rail widened from 52 to 70 px to hold them.
- **All four of the plan's improvements are built.** Anything further in this lane needs David's go.

**Roles.**
- **N - Bible Study** owns these pages.
- **B - Reader** keeps out of Step 4's files until N - Bible Study reports.
- **B - Mgr** refreshes the box after a push.

## Files

| File | What it does |
|---|---|
| `assets/js/study-desk.js` | The Passage Study panel: the study path (`_PATH`), outline, speakers, key words, places, setting, cross-references, echoes, commentary by section, Your notes |
| `assets/css/reader-study.css` | Its styles |
| `assets/js/reader-rail.js`, `assets/js/reader.js` | "Study this chapter" (button; on a phone, the first chip above the chapter) |
| `scripts/build-word-counts.py` | Writes `data/strongs/counts-greek.json` and `counts-hebrew.json` (each word's count across the Testament, and the Aramaic total) from data/interlinear; `--check` says if they are stale |
| `assets/js/notebook.js`, `assets/js/notes-db.js` | Passage notes are the My Study note `n_ch_<book>_<ch>` (old `bsw_study_notes_*` moved in) |
| `assets/js/desk.js`, `assets/js/desk-frame.js`, `src/pages/desk/` | The Desk: panels in iframes, linking, ready-made layouts (`READY`), named and shared layouts (`bsw_desk_layouts_v1`) |
| `src/pages/study/passage/` | The stand-alone Passage Study page, also used as a Desk panel |

## How to make one change, start to finish

1. Change the panel or the Desk.
2. Build, then run `node tools/check-pages.mjs --study`. It tests:
   - the path from reading John 3 to My Study, on a computer and a phone;
   - five linked Desk panels: two Bibles, Passage Study, the map and the Word Dossier follow a
     passage change, and an unlinked panel stays.
3. Use it by hand as a reader: John 3, read, study, write a note, open My Study, and back. Check a
   phone width too.
4. Validate the usual way: the full validate.sh, `node tools/check-bible-versions.mjs` and the full
   `node tools/check-pages.mjs`.
5. Commit by path, push master, and send B - Mgr the commit. Update the checklist.

## Gotchas

- **Passage notes are saved** as you type, on blur, on a chapter change and on pagehide. The old
  copy is removed only once the new one is kept.
- **My Study opens a passage note** with `&panel=study`: only the study panel, nothing else switched
  on.
- **A new chapter shows "Loading"** until its data arrives, not the last chapter's study under the
  new heading.
- **Speakers and places once were wrong (Step 0).** These are facts a beginner cannot check: change
  their data only from a source.
- **Key words:** a function word that slips into the top of the list goes in `_KW_EXCLUDE`. Aramaic words
  are measured against the Bible's Aramaic (`_aramaic` in counts-hebrew.json), and an Aramaic word that
  stands for an excluded Hebrew word is dropped. After the interlinear changes, run
  `python scripts/build-word-counts.py`, then `scripts/build-offline-manifest.py`.
- **The study path's questions are about method only.** "Hear the church" asks where commentators
  differ and why; it never gives an answer. N - theology reads any change to their wording.
- **The Bible version is one setting for the whole site**, not per panel, so "Compare versions" pairs a
  Bible panel with the Compare page rather than two Bibles in different versions.
- **The Desk's panels are iframes.** Test linking through the real Desk, not by opening a panel's
  page alone.
