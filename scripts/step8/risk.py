"""Flag sentences in a review dump (from dumpchg.py) that may take sides or misstate doctrine.
usage: python -X utf8 scripts/step8/risk.py DUMP"""
import re, sys
PAT = re.compile(r"(popish|papist|romanis|romish|superstiti|idolat|heres|heretic|error of the|the truth is|rightly|wrongly|in fact|of course|clearly|plainly shows|the correct|we must|we should|Protestant|Catholic|Orthodox|Reformed|Anabapt|Baptist|Arminian|Calvinis|free will|predestin|elect|baptism|baptiz|baptis|Supper|eucharist|transubstant|sacrament|Mary|virgin|Peter|rock|keys|papa|pope|bishop|priest|purgator|saints|merit|justif|faith alone|works|divorce|marri|hell|eternal punishment|annihil|universal|millenn|rapture|dispensation|Israel|Jews|sabbath|Lord.s day|tongues|women|homosex|sodom|evolution|myth|legend|contradict|mistake|error|slip|interpolat|spurious|not genuine)", re.I)
text = open(sys.argv[1], encoding='utf-8').read()
for e in text.split('=== ')[1:]:
    head, _, body = e.partition('\n')
    hits = []
    for s in re.split(r'(?<=[.;?!])\s+', body):
        if PAT.search(s) and re.search(r"(popish|papist|roman|superstiti|heres|the truth is|rightly|wrongly|we must|the correct|Protestant|Catholic|Orthodox|church(es)? (hold|differ|teach)|merit|faith alone|divorce|annihil|universal|millenn|rapture|myth|legend|contradict|mistake|slip|error|spurious|not genuine|interpolat|homosex)", s, re.I):
            hits.append(s.strip())
    if hits:
        print('##', head.split(' START')[0])
        for h in hits:
            print('  -', h[:400])
