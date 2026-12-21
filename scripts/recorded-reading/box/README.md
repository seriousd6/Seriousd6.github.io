# Recorded Bible reading (this box only)

`souer/` holds Bob Souer's reading of the Berean Standard Bible, one Opus file per chapter
(16 kbps, mono, about 600 MB in all), with verse start times in `souer/times/<book>.json`.

- **Licence:** public domain. Berean's terms (https://berean.bible/terms.htm) dedicate every file
  offered on BereanBible.com, OpenBible.com and their other listed sites to the public domain,
  audio files included. Source: https://openbible.com/audio/souer/ (MP3, 5.2 GB, re-encoded here).
- **Why only here:** the public site is on GitHub Pages, which is too small for it. Nothing in this
  folder belongs in a repository; the site repository ignores `data/audio/`.
- **Verse times** were made on the PC by aligning the BSB text to the audio with a speech model
  (wav2vec2, offline). A chapter starting at verse 1 plays from the top, so Souer's own
  "Genesis chapter one" is kept.

The site offers the reading as "Bob Souer (recorded, BSB)" in the voice list, for the BSB only
(recorded-voice.js in the site repository). When `data/audio/souer/index.json` is missing, the
site simply does not offer it.

Run `sh apply.sh` after every refresh of the site: a refresh replaces the whole site folder.
`sh apply.sh --remove` takes it out of the site and leaves this folder alone.
