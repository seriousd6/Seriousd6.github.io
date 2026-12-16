/* name-words.js — names that are also everyday words.
 *
 * So was a king of Egypt, On and No were cities there, Put and Ram were men; but "so", "on" and "no" stand in nearly
 * every chapter, and a capital proves nothing, because they also open sentences. The Hebrew and Greek behind each
 * verse settles it: these are all the verses where the word is the name (from data/interlinear, by Strong's number:
 * H5471, H204, H4996, H6316, H7410, G3138, H2581).
 */
'use strict';

var NAME_VERSES = {
  so: ['2 Kings 17:4'],
  on: ['Genesis 41:45', 'Genesis 41:50', 'Genesis 46:20', 'Ezekiel 30:17'],
  no: ['Jeremiah 46:25', 'Ezekiel 30:14', 'Ezekiel 30:15', 'Ezekiel 30:16', 'Nahum 3:8'],
  put: ['Genesis 10:6', '1 Chronicles 1:8', 'Jeremiah 46:9', 'Ezekiel 27:10', 'Ezekiel 30:5', 'Ezekiel 38:5', 'Nahum 3:9'],
  ram: ['Ruth 4:19', '1 Chronicles 2:9', '1 Chronicles 2:10', '1 Chronicles 2:25', '1 Chronicles 2:27', 'Job 32:2'],
  mark: ['Acts 12:12', 'Acts 12:25', 'Acts 15:37', 'Acts 15:39', 'Colossians 4:10', '2 Timothy 4:11', 'Philemon 1:24', '1 Peter 5:13'],
  hen: ['Zechariah 6:14']
};

// Whether `word`, as printed, may open the article on the person or place of that name.
// ref is its verse ("2 Kings 17:4"), or empty outside the Bible text; before is the text that stands before the word.
// Outside the Bible, a capital in the middle of a sentence is taken for the name.
export function mayBeName(word, ref, before) {
  var verses = NAME_VERSES.hasOwnProperty(word.toLowerCase()) && NAME_VERSES[word.toLowerCase()];
  if (!verses) return true;
  if (!/^[A-Z]/.test(word)) return false;
  if (ref) return verses.indexOf(ref) >= 0;
  return /[A-Za-z0-9,)’']\s+$/.test(before || '');
}
