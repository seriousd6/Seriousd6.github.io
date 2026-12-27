# Biblepedia articles checklist

Guide: [biblepedia-articles.md](biblepedia-articles.md). One line per piece: picked, built, live (commit), checked on the box.

## Done

- [x] Subject list `data/biblepedia/subjects.json` (2026-12-16): 71,792 headwords joined into 43,097 subjects; report
      [../plans/biblepedia-subjects.md](../plans/biblepedia-subjects.md)
- [x] Merges (2026-12-16): of 47 live doubled pairs, 33 merged and 14 kept apart as different subjects; 137 left-over files
      removed; 32 folded subjects findable again; old addresses forward
- [x] Missing Bible subjects (2026-12-16, c2d1b5cc5): the 950 sorted by hand; 194 articles written, 185 titles forward to the
      article that covers them, 9 left to the modern questions
- [x] Short articles, the first 50 (2026-12-16, f7464bb34), approved by David 2026-12-19 ("look good, continue with the rest")
- [x] Short articles, the other 1,474 (batches 0-55 of `enrich-queue.json`, finished 2026-12-20, master 48df158ac); only
      `isidore-of-pelusium` stays short, for want of reliable sources
- [x] Table sweep (2026-12-20): tables-01 (nine tables, af576474b), linked tables on five older articles, tables-02 (routes
      for Paul, Abraham and the Exodus linking the time-lapse; Noah's and David's sons; the captivity and return)
- [x] Navigation and search review (2026-12-20/21): every entry listed with a letter bar, in-page moves change the address,
      site search has a Biblepedia section and follows other names, 3,732 encyclopedia entries link back, source sections
      repaired (`scripts/repair-biblepedia-source-ids.py`), Nave's and Torrey's topic views
- [x] The first 23 article diagrams (2026-12-20/21); the work moved to B - Visuals on 2026-12-21
- [x] Refs and concepts, A3 (B - Reader, 2026-12-27): 194 new articles in `rc-01`..`rc-10` (Tiers 1 and 2 complete, Tier 3 under way),
      each read by N - theology; ~340 aliases from the sorted list and the new articles; the list and tiers are in
      [../plans/refs-and-concepts-tiers.md](../plans/refs-and-concepts-tiers.md)

## Next (nothing scheduled; each waits on David or B - Mgr)

- [ ] **Church history subjects** (about 960): treated at length (1,000 words or more) and by two or more of Wace, the Catholic
      Encyclopedia and the Schaff-Herzog, with no article of ours: Arianism, the Crusades, Calvinism, Thomas Aquinas, the
      Waldenses and the rest (job 3 in biblepedia-subjects.md). David's open question from 2026-12-16: how far to write from
      the subject list. Ask before starting.
- [ ] **Section J, points 2-5** of the site plan: one page per subject (our article first, then each older work's article with
      its date and point of view); one shape for every article; writing in order of use; every article on named sources
      with references checked by script. Not scheduled.
- [ ] **Apologetics, Phase 6** (docs/plans/apologetics.md): Biblepedia articles for the arguments (cosmological, design,
      moral) and the apologists (Justin, Origen, Aquinas, Pascal, Butler, Paley), so the encyclopedia links into the hub.
      Not in the first edition (docs/plans/apologetics-first-edition.md); check the register (apologetics-pages.md) before
      writing, since the apologist may cover some of them.
- [ ] `isidore-of-pelusium`: rewrite only if a reliable public-domain source turns up.
