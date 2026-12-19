// library-labels.mjs — the Library's words for traditions, years and lengths, shared by the
// opening page, the subject pages and the document list.
export const TRADITION = {
  ecumenical: 'Ecumenical', patristic: 'Early Church', reformed: 'Reformed', lutheran: 'Lutheran',
  anglican: 'Anglican', baptist: 'Baptist', catholic: 'Roman Catholic', 'roman-catholic': 'Roman Catholic',
  medieval: 'Medieval', orthodox: 'Orthodox', congregationalist: 'Congregationalist',
  methodist: 'Methodist', anabaptist: 'Anabaptist', jewish: 'Jewish', muslim: 'Muslim',
  classical: 'Classical', skeptic: 'Sceptic', evangelical: 'Evangelical',
};
export const LEVEL = { Easier: 'Easier reading', Moderate: 'Moderate reading', Demanding: 'Demanding reading' };

export function year(y) {
  return !y ? '' : y < 0 ? `c. ${-y} BC` : y < 500 ? `c. ${y} AD` : String(y);
}

// Reading time in words a person would use. Past a day's reading, minutes tell nobody anything.
export function readingTime(min) {
  if (min < 60) return `${min} minute${min === 1 ? '' : 's'}`;
  if (min < 90) return 'about an hour';
  if (min < 600) return `about ${Math.round(min / 60)} hours`;
  return 'a long book';
}
