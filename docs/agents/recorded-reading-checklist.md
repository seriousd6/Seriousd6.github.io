# Recorded reading checklist

The guide is [recorded-reading.md](recorded-reading.md). Update this file with every push in this lane.

| # | Item | Status | Commit or note |
|---|---|---|---|
| 1 | Licence checked: public domain (berean.bible/terms.htm) | done 2026-12-21 | credited on the About page, 6072925b2 |
| 2 | Site code: recorded voice for BSB, offered only where `data/audio-recordings.json` lists it | live 2026-12-21 | 6072925b2; box at de4539392 (empty list, nothing offered) |
| 3 | Download, 1,189 MP3s (5.2 GB) | done 2026-12-21 | fetch.py |
| 4 | Encode to Opus 16 kbps, 1,189 webm (563 MB) | done 2026-12-21 | convert.py, 0 failures |
| 5 | Verse times, 1,189 chapters | done 2026-12-21 | align.py with ALIGN_Q8=1; a kill at 17:19 left Romans 15 empty, redone; align.py now writes atomically |
| 6 | Pack and spot-check (200 verse starts) | done 2026-12-21 | 1,189 packed, 0 poor; 196 of 200 heard right, the 4 misses are names spelled differently by the model (times right) |
| 7 | Tar to B - Mgr, unpacked under `bible-study/audio/`, apply.sh run once | done 2026-12-21 (561 MB, sha256 f530e92e…a28c) | B - Mgr's refresh hook runs apply.sh after each refresh (nomad-pantry 6c80a561) |
| 8 | Checked on the box: list, 200 and 206 answers, plays in the reader | done 2026-12-21 | box at 1236ed785: list names souer, 1,189 linked, 200 and 206 direct; files byte-identical to the pack, which played John 3 and Revelation 22 in a browser |
| 9 | David told | done 2026-12-21 | the PC's MP3s (5.2 GB) and tar deleted; fetch.py gets them again |
| 10 | Scripts and guide in the repo | done 2026-12-21 | this commit |
