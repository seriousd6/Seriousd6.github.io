# 1 Corinthians 13: without love, nothing; what love is and is not; what ends and what remains.
# Teaching drawings survey item 36. The marks are grouped by the reader; the verses give them as one run.
ORDER = 26
BLURB = "The love chapter, 1 Corinthians 13: gifts without love are nothing, what love is and is not, and what ends while love remains."

DIAGRAM = cards(
    "love-chapter", "The love chapter",
    "Paul's chapter on love has three parts. First, no gift counts for anything without love (1 Corinthians 13:1-3). Then comes a run of marks that say what "
    "love is and is not (13:4-7), fifteen in the BSB if each is counted. Last, some gifts will end while \"faith, hope, and love\" remain (13:13). "
    "The groups of marks below are ours, to make them easier to read.",
    [
        ("Without love, nothing", "1 Corinthians 13:1-3", [
            card("mouth", "Tongues without love", "If I speak in the tongues of men and of angels, but have not love, I am only a ringing gong or a clanging cymbal", "1 Corinthians 13:1",
                 a="tongues-gift-of", tone="a"),
            card("scroll", "Prophecy, knowledge, faith", "If I have the gift of prophecy and can fathom all mysteries and all knowledge, and if I have absolute faith so as to move mountains, but have not love, I am nothing", "1 Corinthians 13:2",
                 a="prophecy", tone="a"),
            card("hand", "Giving all", "If I give all I possess to the poor and exult in the surrender of my body, but have not love, I gain nothing", "1 Corinthians 13:3", tone="a"),
        ]),
        ("What love is", "1 Corinthians 13:4-7", [
            card("heart", "Patient and kind", "Love is patient, love is kind", "1 Corinthians 13:4", tone="b", a="love"),
            card("eye", "Rejoices in the truth", "Love takes no pleasure in evil, but rejoices in the truth", "1 Corinthians 13:6", tone="b"),
            card("staff", "Bears, believes, hopes, endures", "It bears all things, believes all things, hopes all things, endures all things", "1 Corinthians 13:7", tone="b"),
        ]),
        ("What love is not", "1 Corinthians 13:4-5", [
            card("crown", "Not self-exalting", "It does not envy, it does not boast, it is not proud", "1 Corinthians 13:4", tone="c"),
            card("fire", "Not harsh or grasping", "It is not rude, it is not self-seeking, it is not easily angered, it keeps no account of wrongs", "1 Corinthians 13:5", tone="c"),
        ]),
        ("What ends, and what remains", "1 Corinthians 13:8-13", [
            card("star", "Love never fails", "Love never fails", "1 Corinthians 13:8",
                 [("But", "\"where there are prophecies, they will cease; where there are tongues, they will be restrained; where there is knowledge, it will be dismissed\"", "1 Corinthians 13:8")], tone="d"),
            card("scales", "The partial and the perfect", "when the perfect comes, the partial passes away", "1 Corinthians 13:10",
                 [("Before it", "\"we know in part and we prophesy in part\"", "1 Corinthians 13:9")], tone="d"),
            card("son", "A child, then a man", "When I was a child, I talked like a child, I thought like a child, I reasoned like a child", "1 Corinthians 13:11",
                 [("Then", "\"When I became a man, I set aside childish ways\"", "1 Corinthians 13:11")], tone="d"),
            card("eye", "Mirror, then face to face", "Now we see but a dim reflection as in a mirror; then we shall see face to face", "1 Corinthians 13:12",
                 [("Also", "\"Now I know in part; then I shall know fully, even as I am fully known\"", "1 Corinthians 13:12")], tone="d"),
            card("lamp", "These three remain", "And now these three remain: faith, hope, and love; but the greatest of these is love", "1 Corinthians 13:13", tone="d"),
        ]),
    ],
    legend={"a": "Without love", "b": "What love is", "c": "What love is not", "d": "What ends and what remains"},
    views=[{"title": "What is \"the perfect\"?",
            "text": "Christians read \"when the perfect comes\" (1 Corinthians 13:10) in more than one way. Many take it to mean the return of Christ and the world to come, "
                    "when we shall \"see face to face\" (1 Corinthians 13:12). Some take it to mean the completed New Testament, or the full maturity of the church. "
                    "The reading bears on whether prophecy and tongues continue today; see the picture of the lists of gifts."}],
    refs=["1 Corinthians 13:1-13"],
    links=[{"label": "The lists of gifts", "href": "biblepedia/?cat=diagrams#diagram-gifts-lists"}],
    articles=["love", "charity", "corinthians-first-epistle-to-the"],
    first_on=[],
    members=["tongues-gift-of", "prophecy", "knowledge", "faith", "hope"],
)
