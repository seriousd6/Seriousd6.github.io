# Recorded reading: Bob Souer's BSB, verse by verse, on the box

This is the working guide for the recorded reading. Any session can pick it up from here.
Progress is in [recorded-reading-checklist.md](recorded-reading-checklist.md); the tools are in
[scripts/recorded-reading/](../../scripts/recorded-reading/).

**What and why.**
- **2026-12-21:** David said the natural voice (Kokoro, Step 11.6) is very slow and asked whether
  recorded audio would be better. Kokoro on the processor takes about 20–40 s for one 9 s sentence,
  and browser threads gave only 15–25% (measured, then dropped).
- **David's asks, all on 2026-12-21:** "check the Souer licence"; "put the Souer recording on the
  box"; "tell me when it's on the box".
- **The recording:** Bob Souer reads the whole Berean Standard Bible, one MP3 per chapter.
- **Licence:** public domain. https://berean.bible/terms.htm dedicates every file on its listed
  sites, openbible.com included, and names audio files.
- **What we made of it:**
  - Opus at 16 kbps mono: 563 MB for 1,189 chapters.
  - Verse start times, so the reader can start at any verse and follow along.
- **Where it lives:** only on the household box. GitHub Pages is too small for it.

**Roles.**
- **N - Bible Study** owns the site code, the scripts and this lane.
- **B - Mgr** installs things on the box and runs the refreshes. They read apply.sh before it
  first runs.
- Bulk work runs on the PC's processor: no cloud and no GPU.

## How it fits together

**Site code (public; live since 6072925b2).**
- `assets/js/recorded-voice.js`
  - The probe: `data/audio-recordings.json` must list `"souer"`. The public copy lists none; the
    box's apply.sh writes `["souer"]`. Only then is `data/audio/souer/index.json` fetched, and the
    browser must play `audio/webm; codecs="opus"`.
  - The player: one `<audio>` element. It seeks to a verse's start and moves on at the next verse's
    start. A run that begins at a chapter's first verse plays from 0, which keeps Souer's
    "Genesis chapter one".
- `assets/js/speech.js` adds the voice-list group "Recorded reading (BSB only)". The reader is
  given the recording only when the version is BSB and they have chosen it (`bsw_tts_voice_en` is
  `recorded:souer`); otherwise the device voice reads.
- Where items get their verse refs: `reader-audio.js` and `daily.js`.
- `sw.js` never caches `/data/audio/`; the browser streams it with Range requests.
- What keeps the audio out of the public repo:
  - `.gitignore` has `/data/audio/`;
  - `scripts/build-offline-manifest.py` excludes `data/audio/`.
- `src/pages/about/index.astro` gives the credit and the licence (the Reading Aloud row).

**Box layout** (`/opt/project-nomad/storage/bible-study/`):

```
audio/apply.sh, audio/README.md     from scripts/recorded-reading/box/
audio/souer/index.json              narrator, version, licence, source, format, books
audio/souer/times/<book>.json       {"<ch>": {"d": duration_s, "v": {"<verse>": start_s}}}
audio/souer/<book>/<ch>.webm        Opus, 16 kbps, mono
site/data/audio/souer/              hard links to audio/souer/, made by apply.sh
site/data/audio-recordings.json     {"recordings": ["souer"]}, written by apply.sh
```

A refresh replaces the whole site folder. `refresh-bible-site.sh` therefore runs `audio/apply.sh`
after each refresh, beside the private versions (B - Mgr's hook, nomad-pantry 6c80a561).

## Making the recording, start to finish

The tools need Python 3 with `numpy`, `torch` (CPU), `transformers` and `imageio_ffmpeg`. The first
run downloads the speech model, `facebook/wav2vec2-base-960h` (about 360 MB).

1. Set up:
   - WORK is a folder **outside** the repo, with about 6.5 GB free.
   - DATA is the repo's `data/` folder.
   - Run everything from the repo root, with `PYTHONUTF8=1`.
2. **Download**, about 1 h; safe to run again:
   `python scripts/recorded-reading/fetch.py WORK`.
   The result is `WORK/mp3/BSB_NN_Abc_CCC.mp3`, 1,189 files.
3. **Encode**, about 40 min, 3 at a time; skips files already done:
   `python scripts/recorded-reading/convert.py DATA WORK/mp3 WORK/opus`.
4. **Verse times**, about 6–7x real time alone, so roughly 12–15 h for the Bible:
   `ALIGN_Q8=1 python scripts/recorded-reading/align.py DATA WORK/mp3 WORK/times > WORK/align.log 2>&1`
   - **Run it in the background, at low priority.** It prints one line per chapter, such as
     `genesis 1: 380s audio in 55s, score -0.05`, and `done N` at the end.
   - **To watch it:** `find WORK/times -name '*.json' | wc -l` against 1,189, or `tail WORK/align.log`.
   - **To resume:** start the same command again. Chapters that already have a times file are
     skipped, and a chapter that was cut off never left a file behind.
   - **For a few chapters:** add a file glob as a fourth argument, such as `'BSB_19_*_119.mp3'`.
     To redo a chapter, delete its times file first.
   - **`ALIGN_Q8=1`** quantizes the model to int8. Timings match the full model to within 0.02 s,
     at about twice the speed.
5. **Pack:**
   `python scripts/recorded-reading/pack.py DATA WORK/times WORK/opus WORK/pack --all`
   - It prints `1189 of 1189 chapters packed` and lists chapters whose alignment score is below
     −0.35.
   - `--all` makes it fail if any chapter is missing.
6. **Spot-check:**
   `python scripts/recorded-reading/verify.py DATA WORK/times WORK/mp3 200`
   - It decodes 2.5 s at 200 random verse starts and checks that the verse's first words are heard.
   - Expect 95% or more. A miss on a contraction ("They're" for "They are") still has the right
     time.
   - Listen to any other miss: open the chapter's webm at that second.
7. **Make the tar:** `sh scripts/recorded-reading/make-box-tar.sh WORK/pack WORK/souer-box.tar`.
   - It contains `audio/apply.sh`, `audio/README.md` and `audio/souer/`.
   - It refuses to run unless all 1,189 chapters are there.
8. **Hand it to B - Mgr.** Send the tar's path, the commands below, and apply.sh in full. Ask them
   to run apply.sh once now, because their refresh hook only runs it on later refreshes.

   ```
   cd /opt/project-nomad/storage/bible-study
   tar -xf /path/to/souer-box.tar          # makes audio/ beside site/ and private/
   chown -R nomad:nomad audio
   find audio -type d -exec chmod 755 {} +; find audio -type f -exec chmod 644 {} +
   sh audio/apply.sh
   ```

   `audio/` must be on the same filesystem as `site/`, because apply.sh uses hard links.
9. **Check the box** (read-only):
   - `site/data/audio-recordings.json` lists `souer`.
   - `index.json` answers 200.
   - A webm answers 206 to a Range request.
   - The reader at `/read/?ref=John+3&v=BSB` offers "Bob Souer (recorded, BSB)" and plays it.
10. Tell David it is on the box, and fill in the checklist.

## Checks before a site push

These are the usual ones: the full validate.sh, `node tools/check-bible-versions.mjs` and
`node tools/check-pages.mjs`.
- check-pages counts a 404 as a failed page, which is why the public site carries
  `data/audio-recordings.json` with an empty list. Never let the site fetch
  `data/audio/souer/index.json` unless that list names it.
- Local test with the recording: put `WORK/pack` at `data/audio/souer` (ignored by git), set the
  list to `["souer"]`, and serve with `node tools/check-pages.mjs --serve 4403`.
  - That server has no Range support, so seeking may be rough locally.
  - **Put the public list back afterwards:** `{"recordings": []}`.

## Gotchas

- **Never commit any audio.** `data/audio/` is ignored by git. Keep WORK out of the repo.
- **Phones start audio only from a real tap.** recorded-voice.js plays a short silent clip inside
  the tap to unlock the element; scripted `.click()` in a test does not count as a tap.
- **The Today page calls `hold()` right after `play()`.** The player therefore starts its first
  verse in a microtask; without that it saw an empty queue and stopped.
- **Some verses are absent from the BSB** (Matthew 17:21 and others). The audio has no reading
  for them either; such a verse takes the next verse's start.
- **Headings Souer reads, and the chapter intro,** are absorbed by the "other speech" states in
  align.py, so they do not drag the verse times.
- **Long chapters** (Psalm 119) use a banded Viterbi pass to keep memory down.
- **Changing the BSB text** means its verse times need a re-run. Delete the affected times files,
  run align.py again, pack, and make a new tar.
- **Never hand-bump `APP_CACHE_V` or `DATA_VERSIONS` in sw.js.** The build stamps them.
- **On the box, `$` inside `wsl ... sh -c "..."`** is expanded on the PC first. Use literal paths
  or a script file.
