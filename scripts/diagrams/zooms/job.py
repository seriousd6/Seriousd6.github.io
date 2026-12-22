# Job: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py job
BLURB = "Job's own shape: a prose frame, three rounds of speeches with Eliphaz, Bildad and Zophar, Job's last words, Elihu, then the LORD out of the whirlwind."
ZOOM = zoom("job", "Job", "job-book-of", "wisdom", "Job: the shape of the book",
    "The shape of Job, drawn from its own repeated words. Prose opens and closes the book (1:1 to 2:13; 42:7-17). In between, "
    "speeches are opened by \"Then Eliphaz the Temanite replied\" (4:1) and the like: Eliphaz speaks three times, Bildad three "
    "and Zophar twice, and Job answers each of those eight speeches, as in \"Then Job answered\" (12:1). "
    "Zophar does not speak in the third round. Job's last words close with \"Thus conclude the words of Job\" (31:40). Elihu then "
    "speaks four times, and the LORD answers Job \"out of the whirlwind\" twice (38:1; 40:6). Boxes are to scale in verses within "
    "their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read "
    "it; the phrases are the Berean Standard Bible's.",
    [{"label": "The frame", "short": "Frame", "quote": "\"blameless and upright, fearing God and shunning evil\" (1:1)", "end": "2:13",
      "blocks": [("Job", "1:1", "blameless and upright"), ("First test", "1:6", "sons of God", "accent"),
                 ("Second test", "2:1", "On another day"), ("The friends", "2:11", "three friends")],
      "brackets": [("\"blameless and upright\"", 0, 2, "1:1 1:8 2:3", "blameless and upright")]},
     {"label": "First round", "short": "Round 1", "quote": "\"Then Eliphaz the Temanite replied\" (4:1)", "end": "14:22",
      "blocks": [("Job laments", "3:1", "opened his mouth"), ("Eliphaz", "4:1", "Eliphaz"), ("Job", "6:1", "Then Job"),
                 ("Bildad", "8:1", "Bildad"), ("Job", "9:1", "Then Job"), ("Zophar", "11:1", "Zophar"), ("Job", "12:1", "Then Job")],
      "brackets": [("\"Then Job\" answers", 2, 6, "6:1 9:1 12:1", "Then Job")]},
     {"label": "Second round", "short": "Round 2", "quote": "\"Then Eliphaz the Temanite replied\" (15:1)", "end": "21:34",
      "blocks": [("Eliphaz", "15:1", "Eliphaz"), ("Job", "16:1", "Then Job"), ("Bildad", "18:1", "Bildad"),
                 ("Job", "19:1", "Then Job"), ("Zophar", "20:1", "Zophar"), ("Job", "21:1", "Then Job")],
      "brackets": [("\"I know that my Redeemer lives\"", 3, 3, "19:25", "my Redeemer lives")]},
     {"label": "Third round", "short": "Round 3", "quote": "\"Then Eliphaz the Temanite replied\" (22:1)", "end": "26:14",
      "blocks": [("Eliphaz", "22:1", "Eliphaz"), ("Job", "23:1", "Then Job"), ("Bildad", "25:1", "Bildad"),
                 ("Job", "26:1", "Then Job")]},
     {"label": "Job's last words", "short": "Last words", "quote": "\"Thus conclude the words of Job\" (31:40)", "end": "31:40",
      "blocks": [("Job goes on", "27:1", "continued his discourse"), ("Wisdom", "28:1", "mine for silver"),
                 ("Job goes on", "29:1", "continued his discourse", "accent")],
      "brackets": [("\"the fear of the Lord, that is wisdom\"", 1, 1, "28:28", "fear of the Lord"),
                   ("\"Thus conclude the words of Job\"", 2, 2, "31:40", "words of Job")]},
     {"label": "Elihu", "short": "Elihu", "quote": "\"So Elihu son of Barachel the Buzite declared\" (32:6)", "end": "37:24",
      "blocks": [("Three stop", "32:1", "stopped answering"), ("Elihu", "32:6", "Elihu"), ("Elihu", "34:1", "Elihu"),
                 ("Elihu", "35:1", "Elihu"), ("Elihu", "36:1", "Elihu")]},
     {"label": "The LORD answers", "short": "The LORD", "quote": "\"Then the LORD answered Job out of the whirlwind\" (38:1)", "end": "42:17",
      "blocks": [("The LORD", "38:1", "out of the whirlwind", "accent"), ("Job", "40:3", "Then Job answered"),
                 ("The LORD", "40:6", "out of the whirlwind"), ("Job", "42:1", "Then Job replied"),
                 ("Verdict", "42:7", "After the LORD had spoken"), ("Restored", "42:10", "restored his prosperity", "hope")],
      "brackets": [("\"out of the whirlwind\"", 0, 2, "38:1 40:6", "out of the whirlwind")]}],
    articles=["job-book-of"], refs=["Job 1:1", "Job 19:25", "Job 38:1", "Job 42:5"])
