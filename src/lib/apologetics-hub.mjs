// The Reasons for faith hub and the Teachings directory (docs/agents/apologetics.md).
// Each question lists answers by slug. A slug is shown only when its answer is live in
// data/answers/written.json, so the hub never links to an empty page and grows as pages are written.
import fs from 'node:fs';

const WRITTEN = JSON.parse(fs.readFileSync('./data/answers/written.json', 'utf8'));
const LIVE = new Map(WRITTEN.answers.map(a => [a.slug, a]));

export const HUB = [
  { q: 'Is there a God?', slugs: ['does-god-exist', 'big-bang', 'fine-tuning', 'moral-law', 'faith-and-reason', 'what-argument-cannot-do'] },
  { q: 'Is Jesus who he said he was?', slugs: ['jesus-is-god', 'did-jesus-exist', 'gospels-eyewitness'] },
  { q: 'Did he rise from the dead?', slugs: ['jesus-resurrection', 'resurrection-other-explanations', 'easter-accounts'] },
  { q: 'Can I trust the Bible?', slugs: ['can-the-bible-be-trusted', 'how-the-books-were-chosen', 'old-testament-violence'] },
  { q: 'Why does God allow evil and suffering?', slugs: ['why-suffering', 'pointless-suffering', 'good-people-suffer', 'hell'] },
  { q: 'What about other religions?', slugs: ['other-religions', 'never-heard', 'islam', 'mormons-and-jehovahs-witnesses', 'how-to-recognise-false-teaching'] },
  { q: 'Is the church\u2019s teaching harmful?', slugs: ['church-teaching-on-sex', 'slavery', 'church-abuse', 'church-hurt'] },
  { q: 'I am not sure I believe any more', slugs: ['doubt', 'taking-faith-apart', 'someone-left-the-faith', 'near-death-experiences'] },
  { q: 'What is the good news, and how do I respond?', slugs: ['gospel', 'romans-road', 'how-to-be-saved', 'first-steps'] },
  { q: 'How do I talk about this with others?', slugs: ['sharing-faith', 'explaining-the-gospel'] },
];

export function hub() {
  return HUB.map(g => ({ q: g.q, list: g.slugs.filter(s => LIVE.has(s)).map(s => LIVE.get(s)) }))
    .filter(g => g.list.length);
}

// Answers that already treat a movement or another faith, until each has its own page.
const EARLY = ['how-to-recognise-false-teaching', 'other-religions', 'islam', 'mormons-and-jehovahs-witnesses', 'prosperity-gospel', 'denominations'];

export function teachings() {
  const own = WRITTEN.answers.filter(a => a.group === 'teachings')
    .sort((a, b) => a.title.localeCompare(b.title));
  const early = EARLY.filter(s => LIVE.has(s) && !own.some(a => a.slug === s)).map(s => LIVE.get(s));
  return { own, early };
}
