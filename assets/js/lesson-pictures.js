/* lesson-pictures.js — small drawn scenes for the language lessons.
 *
 * picture("field sheep@110,150*1.2 dog@215,150") → an SVG string. The first word is the scene; each other
 * word is a thing at x,y (its feet or base; the canvas is 320 × 180) and *size, with *-size turned to face left. Things are drawn in order,
 * so a person standing in a boat comes before the boat's hull.
 *
 * CHANGE? A new thing goes in THINGS, drawn around 0,0 with up as negative y. scripts/build-lessons.py does not
 *   look at pictures, so a misspelt name shows up only as a gap: tools/check-pages.mjs looks for data-missing.
 * VERIFY: /learn/greek/#what-is-it → seven pictures, the fourth a boat on the sea.
 */
'use strict';

var INK = '#3b3a33';
var SCENES = {
  field: '<rect width="320" height="180" fill="#dcebef"/><circle cx="272" cy="34" r="15" fill="#f3cf6b"/><path d="M0 112Q80 84 170 106T320 98V180H0z" fill="#b9cf8d"/><path d="M0 130Q110 108 220 128T320 122V180H0z" fill="#9dbb6c"/>',
  room: '<rect width="320" height="180" fill="#efe1c6"/><rect y="138" width="320" height="42" fill="#c9a67a"/><path d="M0 138H320" stroke="#a98458" stroke-width="2"/><rect x="24" y="30" width="44" height="40" rx="3" fill="#cfe6ee" stroke="#a98458" stroke-width="4"/><path d="M46 30v40M24 50h44" stroke="#a98458" stroke-width="3"/>',
  sea: '<rect width="320" height="180" fill="#dcebef"/><circle cx="46" cy="36" r="15" fill="#f3cf6b"/><rect y="116" width="320" height="64" fill="#6fa9c0"/><path d="M0 120q20-9 40 0t40 0 40 0 40 0 40 0 40 0 40 0 40 0v60H0z" fill="#5c99b3"/><path d="M24 152q10-5 20 0M110 164q10-5 20 0M226 154q10-5 20 0M284 168q10-5 20 0" stroke="#a9d0de" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
  storm: '<rect width="320" height="180" fill="#7f8b96"/><path d="M0 0h320v34q-30 16-60 2t-64 6-70-4-66 6-60-8z" fill="#5b6570"/><path d="M0 120q26-34 54-4t54-4 54 4 54-4 54 4 54-4v68H0z" fill="#3f6d84"/><path d="M0 142q26-22 54-2t54-2 54 2 54-2 54 2 54-2v46H0z" fill="#345e74"/><path d="M60 60l-8 22M120 52l-8 22M190 58l-8 22M260 50l-8 22M292 72l-8 22M28 76l-8 22" stroke="#c9d6dd" stroke-width="2" stroke-linecap="round"/>',
  under: '<rect width="320" height="180" fill="#5c99b3"/><path d="M0 0h320v18q-20 8-40 0t-40 0-40 0-40 0-40 0-40 0-40 0-40 0z" fill="#dcebef"/><path d="M0 162q80-14 160 0t160-4v22H0z" fill="#d8c08c"/><path d="M40 164q-10-22 2-40M50 164q8-16 0-32M276 162q-10-24 2-44M286 162q8-18 0-34" stroke="#4d8a5d" stroke-width="5" fill="none" stroke-linecap="round"/><g fill="none" stroke="#cfe6ee" stroke-width="2"><circle cx="246" cy="66" r="5"/><circle cx="256" cy="48" r="3.5"/><circle cx="92" cy="60" r="4"/></g>',
  pond: '<rect width="320" height="180" fill="#dcebef"/><path d="M0 92Q60 78 150 96L128 120 0 150z" fill="#9dbb6c"/><path d="M0 118Q90 92 150 106T320 98V180H0z" fill="#6fa9c0"/><path d="M0 92Q70 80 140 104Q96 108 0 122z" fill="#9dbb6c"/><path d="M190 128q10-5 20 0M246 148q10-5 20 0M160 166q10-5 20 0M278 118q10-5 20 0" stroke="#a9d0de" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
  shore: '<rect width="320" height="180" fill="#dcebef"/><circle cx="60" cy="34" r="15" fill="#f3cf6b"/><rect y="104" width="320" height="76" fill="#5c99b3"/><path d="M0 104H120Q170 128 196 180H0z" fill="#e0c893"/><path d="M220 130q10-5 20 0M270 150q10-5 20 0M236 166q10-5 20 0M180 120q10-5 20 0" stroke="#a9d0de" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
  hills: '<rect width="320" height="180" fill="#dcebef"/><path d="M110 150L214 70 318 150z" fill="#a39b83"/><path d="M184 93L214 70 244 93 228 98 214 88 200 99z" fill="#f3f1e8"/><path d="M0 130Q110 112 220 132T320 126V180H0z" fill="#9dbb6c"/>',
  field2: '<rect width="320" height="180" fill="#dcebef"/><path d="M0 112Q80 84 170 106T320 98V180H0z" fill="#b9cf8d"/><path d="M0 130Q110 108 220 128T320 122V180H0z" fill="#9dbb6c"/>',
  night: '<rect width="320" height="180" fill="#34415c"/><path d="M262 22a17 17 0 1 0 16 24a14 14 0 1 1-16-24z" fill="#f2e6b8"/><g fill="#e9e4cf"><circle cx="40" cy="30" r="1.800"/><circle cx="86" cy="54" r="1.400"/><circle cx="124" cy="22" r="1.800"/><circle cx="170" cy="46" r="1.400"/><circle cx="210" cy="18" r="1.600"/><circle cx="300" cy="76" r="1.400"/><circle cx="20" cy="78" r="1.400"/></g><path d="M0 116Q80 94 170 112T320 104V180H0z" fill="#586b63"/><path d="M0 134Q110 114 220 132T320 126V180H0z" fill="#66796a"/>',
  dusk: '<rect width="320" height="180" fill="#f0c79a"/><path d="M0 0h320v44Q160 66 0 44z" fill="#d99b8a"/><circle cx="252" cy="104" r="20" fill="#ee9a4d"/><path d="M0 112Q80 92 170 108T320 104V180H0z" fill="#98a071"/><path d="M0 132Q110 112 220 130T320 124V180H0z" fill="#838f5e"/>',
  dawn: '<rect width="320" height="180" fill="#f6dfc3"/><path d="M0 0h320v36Q160 56 0 36z" fill="#b9cbdc"/><circle cx="52" cy="104" r="19" fill="#f3c25f"/><path d="M0 112Q80 92 170 108T320 102V180H0z" fill="#b5c48a"/><path d="M0 132Q110 112 220 130T320 124V180H0z" fill="#9dbb6c"/>',
  roads: '<rect width="320" height="180" fill="#dcebef"/><circle cx="272" cy="30" r="14" fill="#f3cf6b"/><path d="M0 92Q90 70 180 88T320 82V180H0z" fill="#b9cf8d"/><path d="M0 112Q110 96 220 108T320 104V180H0z" fill="#9dbb6c"/><path d="M118 180Q142 148 132 130Q100 108 40 84L54 81Q120 100 154 122Q196 100 252 82L268 85Q206 108 178 134Q176 152 204 180z" fill="#dcc596"/>',
  city: '<rect width="320" height="180" fill="#dcebef"/><path d="M0 62h30v-14h16v14h60V40h34v22h44V48h16v14h40V36h30v26h50v76H0z" fill="#cdb489"/><path d="M0 74h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h12v8h12v-8h20v72H0z" fill="#dfc9a0"/><path d="M196 138V104q0-18 18-18t18 18v34z" fill="#8d6b44"/><g fill="#a98e63"><rect x="116" y="48" width="8" height="10" rx="4"/><rect x="258" y="44" width="8" height="10" rx="4"/></g><path d="M0 136H320V180H0z" fill="#d8c08c"/>',
  cave: '<rect width="320" height="180" fill="#8d8573"/><path d="M0 0H320V180H292Q310 60 230 36T90 34Q10 70 30 180H0z" fill="#6f6858"/><path d="M0 144Q160 134 320 144V180H0z" fill="#a89d84"/><rect x="120" y="112" width="80" height="26" rx="3" fill="#b9ae95"/><path d="M128 112q20-9 44-2 14-5 22 2z" fill="#fdfcf5"/>',
  seadusk: '<rect width="320" height="180" fill="#f0c79a"/><path d="M0 0h320v40Q160 60 0 40z" fill="#d99b8a"/><circle cx="232" cy="104" r="24" fill="#ee9a4d"/><rect y="104" width="320" height="76" fill="#5d7f96"/><path d="M214 116h36M208 126h48M218 136h28" stroke="#f0b277" stroke-width="3" stroke-linecap="round"/><path d="M0 104H120Q170 128 196 180H0z" fill="#c2a877"/>',
  plain: '<rect width="320" height="180" fill="#f3ead6"/><path d="M0 150Q160 140 320 150V180H0z" fill="#e2d3b1"/>'
};

function person(robe, hair, o) {
  o = o || {};
  return '<path d="M-13 0L-9-38Q0-46 9-38L13 0z" fill="' + robe + '"/><path d="M-9-34l-8 16M9-34l8 16" stroke="' + robe + '" stroke-width="6" stroke-linecap="round"/>' +
    (o.veil ? '<path d="M-11-34Q-13-62 0-63Q13-62 11-34z" fill="' + hair + '"/>' : '') +
    '<circle cy="-50" r="9.5" fill="#d9a47a"/>' +
    (o.veil ? '<path d="M-10-50Q-9-62 0-62Q9-62 10-50Q4-57 0-57T-10-50z" fill="' + hair + '"/>' : '<path d="M-10-49Q-11-62 0-62Q11-62 10-49Q5-55 0-55T-10-49z" fill="' + hair + '"/>') +
    (o.beard ? '<path d="M-9-49Q-8-37 0-37Q8-37 9-49Q5-44 0-44T-9-49z" fill="' + hair + '"/>' : '<path d="M-3-46q3 2.500 6 0" stroke="' + INK + '" stroke-width="1.200" fill="none" stroke-linecap="round"/>') +
    '<circle cx="-3.500" cy="-51" r="1.200" fill="' + INK + '"/><circle cx="3.500" cy="-51" r="1.200" fill="' + INK + '"/>' + (o.staff ? '<path d="M18 0V-58q0-9 8-8" stroke="#7b5a36" stroke-width="3.500" fill="none" stroke-linecap="round"/>' : '');
}
var HULL = '<path d="M-46-22H46Q40 0 22 2H-22Q-40 0-46-22z" fill="#9a6a3c"/><path d="M-46-22H46l-2 7H-44z" fill="#7d5229"/>';
var SAIL = '<path d="M0-22V-80" stroke="#7d5229" stroke-width="3.500"/><path d="M3-78Q36-60 34-30H3z" fill="#f4ecd8" stroke="#c9b58c"/><path d="M-3-70Q-24-52-24-30H-3z" fill="#e8dcc0" stroke="#c9b58c"/>';
var DOG = '<path d="M-24-18q-12-6-10-20" stroke="#b07a45" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-20-8v8M-11-8v8M10-8v8M18-8v8" stroke="#9a6838" stroke-width="5" stroke-linecap="round"/><rect x="-26" y="-26" width="48" height="20" rx="10" fill="#b07a45"/><path d="M14-16L20-40Q34-46 38-32L46-29Q47-22 38-22L26-14z" fill="#b07a45"/><path d="M21-40q-8 4-5 18q8 0 10-14z" fill="#7d5229"/><circle cx="32" cy="-33" r="1.800" fill="' + INK + '"/><circle cx="46" cy="-28" r="2.200" fill="' + INK + '"/>';

var THINGS = {
  child: '<g transform="scale(.74)">' + person('#d98f4e', '#5a3d25') + '</g>',
  man: person('#5f7f9c', '#4a3626', { beard: 1 }),
  shepherd: person('#8a9a5b', '#4a3626', { beard: 1, staff: 1 }),
  woman: person('#b0677a', '#7c4356', { veil: 1 }),
  house: '<rect x="-30" y="-34" width="60" height="34" fill="#e8d3ab" stroke="#a98458" stroke-width="1.500"/><path d="M-36-34L0-60 36-34z" fill="#b5654a"/><rect x="-7" y="-22" width="14" height="22" rx="1" fill="#7d5229"/><rect x="14" y="-25" width="10" height="10" fill="#6f8f9c"/><rect x="-24" y="-25" width="10" height="10" fill="#6f8f9c"/>',
  boat: SAIL + HULL,
  sail: SAIL,
  hull: HULL,
  sheep: '<path d="M-12-10v10M-5-9v9M6-9v9M13-10v10" stroke="#4a463c" stroke-width="3.600" stroke-linecap="round"/><g fill="#f7f4ea" stroke="#cfc8b4" stroke-width="1.200"><circle cx="-15" cy="-18" r="8"/><circle cx="-7" cy="-26" r="9"/><circle cx="5" cy="-27" r="9"/><circle cx="14" cy="-19" r="8"/><circle cx="-4" cy="-14" r="8"/><circle cx="6" cy="-14" r="8"/></g><ellipse cy="-20" rx="15" ry="9" fill="#f7f4ea"/><ellipse cx="24" cy="-27" rx="7.500" ry="6" fill="#4a463c" transform="rotate(18 24 -27)"/><path d="M18-31l-5-2" stroke="#4a463c" stroke-width="3" stroke-linecap="round"/><circle cx="26" cy="-29" r="1.300" fill="#fff"/>',
  dog: DOG,
  mirror: '<g transform="translate(0 34) scale(1.200 -.8)" opacity=".5">' + DOG + '<path d="M28-23h16q4 5-1 9H30q-5-4-2-9z" fill="#d59a4f"/></g>',
  bread: '<path d="M-20 0Q-28-8-18-16Q0-26 18-16Q28-8 20 0z" fill="#d59a4f" stroke="#a96f2e" stroke-width="1.500"/><path d="M-10-15l5 8M0-18l5 8M10-15l4 7" stroke="#a96f2e" stroke-width="2" stroke-linecap="round"/>',
  fish: '<path d="M-14 0L-30-10Q-26 0-30 10z" fill="#d9793f"/><ellipse rx="22" ry="11" fill="#e8955a"/><path d="M-4-10Q4-20 10-9z" fill="#d9793f"/><path d="M6-9q-5 9 0 18" stroke="#c4662f" stroke-width="1.500" fill="none"/><circle cx="14" cy="-3" r="2.200" fill="' + INK + '"/>',
  tree: '<rect x="-5" y="-34" width="10" height="36" fill="#8a6239"/><circle cx="-13" cy="-44" r="17" fill="#6f9350"/><circle cx="13" cy="-46" r="17" fill="#7ba35a"/><circle cy="-60" r="18" fill="#7ba35a"/>',
  door: '<rect x="-25" y="-92" width="50" height="92" rx="3" fill="#8a5a33" stroke="#6b4324" stroke-width="4"/><path d="M-8-88v84M9-88v84" stroke="#6b4324" stroke-width="1.500"/><circle cx="-16" cy="-44" r="3.500" fill="#e3c26b"/>',
  opendoor: '<rect x="-27" y="-92" width="54" height="92" rx="3" fill="#dcebef" stroke="#6b4324" stroke-width="4"/><path d="M-27-20Q0-30 27-22V0H-27z" fill="#9dbb6c"/><path d="M27-92L52-100V8L27 0z" fill="#8a5a33" stroke="#6b4324" stroke-width="3"/>',
  basket: '<path d="M-22-18Q0-52 22-18" stroke="#8a6239" stroke-width="3.500" fill="none"/><g transform="translate(-9 -14) scale(.55)"><path d="M-20 0Q-28-8-18-16Q0-26 18-16Q28-8 20 0z" fill="#d59a4f" stroke="#a96f2e" stroke-width="2"/></g><g transform="translate(9 -15) scale(.55)"><path d="M-20 0Q-28-8-18-16Q0-26 18-16Q28-8 20 0z" fill="#d59a4f" stroke="#a96f2e" stroke-width="2"/></g><path d="M-26-18H26L19 2H-19z" fill="#b98a52"/><path d="M-24-11H24M-22-4H22" stroke="#8a6239" stroke-width="1.500"/>',
  ask: '<circle r="20" fill="#fffdf6" stroke="#b9ad90" stroke-width="2"/><path d="M-6-5Q-6-12 0-12T6-5Q6-1 0 2V5" stroke="#8c3f22" stroke-width="3.600" fill="none" stroke-linecap="round"/><circle cy="11" r="2.300" fill="#8c3f22"/>',
  think: '<g fill="#fffdf6" stroke="#b9ad90" stroke-width="2"><ellipse rx="36" ry="27"/><circle cx="-30" cy="33" r="5.500"/><circle cx="-39" cy="44" r="3"/></g>',
  knock: '<g stroke="#8c3f22" stroke-width="3.500" stroke-linecap="round"><path d="M0 0l12-5M0-14l8-12M1 13l11 5"/></g>',
  wind: '<g stroke="#eef3f5" stroke-width="4" fill="none" stroke-linecap="round"><path d="M-40 0H10q16 0 14-12t-15-8M-30 12H30q12 0 11 9t-12 6M-44-12h20"/></g>',
  splash: '<path d="M-42 4Q0-16 42 4Q30 14 0 14T-42 4z" fill="#8fc0d1"/><path d="M-30-6q-6-14-16-16M30-6q8-14 18-14M-12-12" stroke="#8fc0d1" stroke-width="4" fill="none" stroke-linecap="round"/>',
  manb: person('#a56b4a', '#2f251d', { beard: 1 }),
  manc: person('#6b6f55', '#7a5a36', { beard: 1 }),
  oldman: person('#7a6f8c', '#dcd8cf', { beard: 1, staff: 1 }),
  angel: person('#fdfcf5', '#b98a3c'),
  youth: person('#7d9a6a', '#5a3d25'),
  cloakman: '<path d="M-19 0L-13-38Q0-48 13-38L19 0z" fill="#a8473a"/>' + person('#5f7f9c', '#4a3626', { beard: 1 }) + '<path d="M-20 0L-13-39Q-4-44-4-40L-7 0zM20 0L13-39Q4-44 4-40L7 0z" fill="#a8473a"/>',
  king: '<path d="M-19 0L-13-38Q0-48 13-38L19 0z" fill="#8a5a9c"/>' + person('#c9a24a', '#4a3626', { beard: 1 }) + '<path d="M-10-58L-12-72-5-65 0-75 5-65 12-72 10-58z" fill="#f0c649" stroke="#b98f22" stroke-width="1.200"/>',
  lying: '<g transform="translate(-26 -9) rotate(90) translate(0 -2) scale(.92)">' + person('#5f7f9c', '#4a3626', { beard: 1 }) + '</g>',
  lyingb: '<g transform="translate(-26 -9) rotate(90) translate(0 -2) scale(.92)">' + person('#a56b4a', '#2f251d', { beard: 1 }) + '</g>',
  fox: '<path d="M-22-14Q-48-8-50-26Q-40-20-24-26z" fill="#c9682c"/><path d="M-50-26q-1 8 6 10l2-7z" fill="#f4ecd8"/><path d="M-15-8v8M-7-8v8M9-8v8M16-8v8" stroke="#7a3d1c" stroke-width="4" stroke-linecap="round"/><rect x="-24" y="-25" width="44" height="18" rx="9" fill="#c9682c"/><path d="M12-18L16-34 14-46 23-38 31-45 31-34 44-26Q40-19 30-20L22-14z" fill="#c9682c"/><path d="M44-26Q38-18 27-22L31-28z" fill="#f4ecd8"/><circle cx="28" cy="-32" r="1.700" fill="' + INK + '"/><circle cx="43" cy="-26" r="2" fill="' + INK + '"/>',
  wolf: '<path d="M-24-20Q-44-18-44-2" stroke="#6d7077" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M-19-8v8M-11-8v8M10-8v8M18-8v8" stroke="#54575e" stroke-width="5" stroke-linecap="round"/><path d="M-27-18Q-24-32 0-30L20-32V-8H-20Q-28-10-27-18z" fill="#7b7e86"/><path d="M12-14L16-36 17-49 25-41 32-48 33-37 49-29Q48-21 37-21L26-12z" fill="#7b7e86"/><path d="M48-26L34-23 38-19z" fill="#f4ecd8"/><circle cx="31" cy="-34" r="1.800" fill="#f0c649"/><circle cx="48" cy="-29" r="2.200" fill="' + INK + '"/>',
  lion: '<path d="M-26-24Q-46-26-44-42" stroke="#d9a84e" stroke-width="4" fill="none" stroke-linecap="round"/><circle cx="-44" cy="-44" r="5" fill="#8c5a2b"/><path d="M-20-8v8M-11-8v8M8-8v8M17-8v8" stroke="#c08f39" stroke-width="6" stroke-linecap="round"/><rect x="-28" y="-30" width="50" height="23" rx="11" fill="#d9a84e"/><circle cx="24" cy="-36" r="20" fill="#8c5a2b"/><circle cx="27" cy="-36" r="12.500" fill="#e3b860"/><circle cx="18" cy="-48" r="4" fill="#d9a84e"/><circle cx="36" cy="-48" r="4" fill="#d9a84e"/><circle cx="23" cy="-39" r="1.700" fill="' + INK + '"/><circle cx="32" cy="-39" r="1.700" fill="' + INK + '"/><path d="M25-34h5l-2.500 3zM27.500-31v2q-3 3-5 0M27.500-29q3 3 5 0" fill="' + INK + '" stroke="' + INK + '" stroke-width="1"/>',
  hen: '<path d="M-5-4v5M4-4v5" stroke="#d59a2f" stroke-width="2.500" stroke-linecap="round"/><path d="M-24-28Q-16-22-8-22L8-34Q18-34 16-20Q14-3-2-3Q-18-4-24-28z" fill="#b5623c"/><path d="M-14-20Q-4-10 6-18Q2-8-6-9t-8-11z" fill="#8f4a2b"/><circle cx="12" cy="-32" r="7" fill="#b5623c"/><path d="M8-38q1-6 4-2q3-5 5 1z" fill="#c8372d"/><path d="M18-33l7 2-7 2z" fill="#e3b03b"/><path d="M16-28q3 4 0 6q-3-2 0-6z" fill="#c8372d"/><circle cx="14" cy="-33" r="1.300" fill="' + INK + '"/>',
  whale: '<path d="M-74-6Q-92-26-104-22Q-98-8-86 0Q-98 8-102 22Q-88 24-72 8z" fill="#39607c"/><path d="M-80 0Q-40-46 30-42Q84-36 84 2Q82 34 24 38Q-40 38-80 0z" fill="#43708f"/><path d="M-40 22Q20 34 82 10Q74 34 24 38Q-18 38-40 22z" fill="#cfdfe6"/><path d="M84 4Q62 16 42 8" stroke="#2c4a60" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="54" cy="-10" r="4.500" fill="#f4f7f8"/><circle cx="55" cy="-10" r="2.500" fill="' + INK + '"/><path d="M4 20Q-8 44-26 44Q-18 28-12 16z" fill="#39607c"/>',
  cloth: '<path d="M-24 0Q-28-9-16-12Q-2-18 10-13Q26-12 24 0z" fill="#a8473a"/><path d="M-14-3Q-6-11 2-12M6-2Q10-8 16-9" stroke="#7f3127" stroke-width="2" fill="none" stroke-linecap="round"/>',
  cloak: '<path d="M-8-58H8L28-30 18-22 15-28V0H-15V-28L-18-22-28-30z" fill="#a8473a"/><path d="M-8-58Q0-48 8-58M0-52V0" stroke="#7f3127" stroke-width="2" fill="none"/>',
  fruit: '<circle cy="-9" r="9" fill="#c8503a"/><path d="M0-17q0-5 3-7" stroke="#6b4324" stroke-width="2" fill="none" stroke-linecap="round"/><path d="M3-20q7-4 10 0q-5 4-10 0z" fill="#6f9350"/><circle cx="-3" cy="-12" r="2" fill="#e58c76"/>',
  fruittree: '<rect x="-5" y="-34" width="10" height="36" fill="#8a6239"/><circle cx="-13" cy="-44" r="17" fill="#6f9350"/><circle cx="13" cy="-46" r="17" fill="#7ba35a"/><circle cy="-60" r="18" fill="#7ba35a"/><g fill="#c8503a"><circle cx="-17" cy="-40" r="4"/><circle cx="-3" cy="-48" r="4"/><circle cx="15" cy="-39" r="4"/><circle cx="8" cy="-62" r="4"/><circle cx="-10" cy="-63" r="4"/><circle cx="20" cy="-54" r="4"/></g>',
  sun: '<circle r="17" fill="#f3c74f"/><g stroke="#f3c74f" stroke-width="3.500" stroke-linecap="round"><path d="M0-23v-8M0 23v8M23 0h8M-23 0h-8M16-16l6-6M-16-16l-6-6M16 16l6 6M-16 16l-6 6"/></g>',
  stone: '<path d="M-20 0Q-26-14-14-24Q2-32 15-22Q25-12 20 0z" fill="#a39b8a"/><path d="M-12-17Q-4-24 6-22M8-8q5-2 7-6" stroke="#857d6c" stroke-width="2" fill="none" stroke-linecap="round"/>',
  table: '<path d="M-34-28V0M34-28V0" stroke="#7d5229" stroke-width="5" stroke-linecap="round"/><rect x="-42" y="-34" width="84" height="8" rx="2" fill="#9a6a3c"/>',
  chest: '<path d="M-24-20Q-24-34 0-34T24-20z" fill="#a9743f" stroke="#6b4324" stroke-width="2"/><rect x="-24" y="-20" width="48" height="20" fill="#8a5a33" stroke="#6b4324" stroke-width="2"/><rect x="-4" y="-24" width="8" height="10" rx="1.500" fill="#e3c26b"/>',
  hole: '<ellipse rx="20" ry="7" fill="#5f4a30"/><path d="M14-2Q24-16 38 0Q28 5 14 3z" fill="#8a6b43"/>',
  wheat: '<g stroke="#b98f2e" stroke-width="2" fill="none" stroke-linecap="round"><path d="M-8 0Q-9-18-13-30M0 0V-36M8 0Q9-18 13-30"/></g><g fill="#e0b443"><ellipse cx="-14" cy="-36" rx="4" ry="9" transform="rotate(-14 -14 -36)"/><ellipse cy="-43" rx="4" ry="9"/><ellipse cx="14" cy="-36" rx="4" ry="9" transform="rotate(14 14 -36)"/></g>',
  coin: '<ellipse rx="6" ry="5.500" fill="#d5d8da" stroke="#8d9499" stroke-width="1.400"/><ellipse rx="3" ry="2.700" fill="none" stroke="#a5acb0" stroke-width="1"/>',
  lamp: '<circle cx="14" cy="-18" r="17" fill="#f6dc8c" opacity=".35"/><path d="M-14-10Q-12 0 2 0Q12 0 18-11L10-9Q0-14-14-10z" fill="#b9733f"/><path d="M-13-9q-9-2-7 5q4 3 9 0" stroke="#b9733f" stroke-width="2.500" fill="none"/><path d="M16-11q-5-7 1-15q6 8-1 15z" fill="#f09a2c"/>',
  mat: '<path d="M-34 0L-26-9H34L28 0z" fill="#c9905a" stroke="#97622f" stroke-width="1.500"/><path d="M-20-8l-6 7M-6-8l-5 7M8-8l-4 7M22-8l-4 7" stroke="#97622f" stroke-width="1.200"/>',
  rolled: '<rect x="-22" y="-9" width="44" height="14" rx="7" fill="#c9905a" stroke="#97622f" stroke-width="1.500"/><circle cx="17" cy="-2" r="4" fill="none" stroke="#97622f" stroke-width="1.500"/><path d="M-10-9v14M4-9v14" stroke="#7d5229" stroke-width="2"/>',
  tablet: '<rect x="-26" y="-36" width="52" height="38" rx="3" fill="#8a5a33"/><rect x="-21" y="-31" width="42" height="28" fill="#e8d3ab"/><path d="M-15-24h28M-15-17h24M-15-10h16" stroke="' + INK + '" stroke-width="1.800" stroke-linecap="round"/>',
  sack: '<path d="M-17 0Q-26-18-10-31L-13-39Q0-35 13-39L10-31Q26-18 17 0z" fill="#d1b27c" stroke="#a2824c" stroke-width="1.500"/><path d="M-10-31H10" stroke="#7d5229" stroke-width="3"/><g fill="#e0b443"><ellipse cx="22" cy="-2" rx="3" ry="2"/><ellipse cx="28" cy="0" rx="3" ry="2"/><ellipse cx="24" cy="2" rx="3" ry="2"/></g>',
  grapes: '<g fill="#6d4a86"><circle cx="-8" cy="-8" r="5"/><circle cy="-8" r="5"/><circle cx="8" cy="-8" r="5"/><circle cx="-4" cy="0" r="5"/><circle cx="4" cy="0" r="5"/><circle cy="8" r="5"/></g><path d="M0-13v-6" stroke="#6b4324" stroke-width="2.500" stroke-linecap="round"/><path d="M1-16q9-7 13 0q-7 6-13 0z" fill="#6f9350"/>',
  vine: '<path d="M-22 0V-64M22 0V-64M-28-62H28" stroke="#8a6239" stroke-width="4" stroke-linecap="round"/><path d="M0 0Q-8-24 2-40T0-62" stroke="#6b4324" stroke-width="4" fill="none" stroke-linecap="round"/><g fill="#6f9350"><circle cx="-20" cy="-64" r="10"/><circle cx="-6" cy="-69" r="11"/><circle cx="10" cy="-68" r="11"/><circle cx="23" cy="-63" r="9"/></g><g fill="#6d4a86"><circle cx="-17" cy="-52" r="3"/><circle cx="-11" cy="-52" r="3"/><circle cx="-14" cy="-47" r="3"/><circle cx="8" cy="-54" r="3"/><circle cx="14" cy="-54" r="3"/><circle cx="11" cy="-49" r="3"/><circle cx="-2" cy="-55" r="3"/><circle cx="2" cy="-51" r="3"/></g>',
  tomb: '<path d="M-58 0Q-62-46-22-58Q12-70 42-50Q64-34 58 0z" fill="#a39b83"/><path d="M-20 0V-22Q-20-40 0-40T20-22V0z" fill="#3f3a31"/><path d="M-44-22q6-12 18-18M34-40q10 6 12 18" stroke="#857d6c" stroke-width="2.500" fill="none" stroke-linecap="round"/>',
  stick: '<path d="M-18 8L18-8" stroke="#8a6239" stroke-width="4.500" stroke-linecap="round"/><path d="M4-2l5-8" stroke="#8a6239" stroke-width="3" stroke-linecap="round"/>',
  sticks: '<g stroke="#8a6239" stroke-width="4" stroke-linecap="round"><path d="M-30-8L30 2M-30-3L30-4M-30 2L30-9M-29 6L29 5"/></g><path d="M0-9V8" stroke="#b5654a" stroke-width="5" stroke-linecap="round"/>',
  scroll: '<rect x="-24" y="-20" width="48" height="36" fill="#f4e8c8" stroke="#b79a63" stroke-width="1.200"/><rect x="-29" y="-24" width="8" height="44" rx="4" fill="#d9bd84" stroke="#a98458" stroke-width="1.200"/><rect x="21" y="-24" width="8" height="44" rx="4" fill="#d9bd84" stroke="#a98458" stroke-width="1.200"/><path d="M-15-12h30M-15-5h27M-15 2h30M-15 9h18" stroke="#6a5f49" stroke-width="1.600" stroke-linecap="round"/>',
  eye: '<path d="M-34 0Q0-34 34 0Q0 30-34 0z" fill="#fffdf6" stroke="' + INK + '" stroke-width="2.500"/><circle r="12" fill="#6f8f5c"/><circle r="5.500" fill="' + INK + '"/><circle cx="-4" cy="-4" r="2.500" fill="#fff"/>',
  bowl: '<path d="M-14-12H14Q12 0 4 0H-4Q-12 0-14-12z" fill="#b9733f"/><path d="M-14-12H14" stroke="#8c5230" stroke-width="2.500" stroke-linecap="round"/>',
  bars: '<rect x="-30" y="-58" width="60" height="58" fill="none" stroke="#5b5f66" stroke-width="4"/><path d="M-18-58V0M-6-58V0M6-58V0M18-58V0" stroke="#5b5f66" stroke-width="3.500"/>',
  net: '<path d="M-28-14Q0-26 28-14Q22 14 0 18Q-22 14-28-14z" fill="none" stroke="#d8c9a0" stroke-width="2"/><path d="M-20-17L10 16M-8-20L20 8M8-20L24-2M20-17L-10 16M8-20L-20 8M-8-20L-24-2" stroke="#d8c9a0" stroke-width="1.300"/>',
  goright: '<path d="M-18 0H14M4-9l12 9-12 9" stroke="#8c3f22" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  goleft: '<path d="M18 0H-14M-4-9l-12 9 12 9" stroke="#8c3f22" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
};

export function picture(spec) {
  var parts = spec.split(' '), missing = [], body = SCENES[parts[0]];
  if (!body) missing.push(parts[0]);
  parts.slice(1).forEach(function (p) {
    var m = /^([a-z]+)@(-?\d+),(-?\d+)(?:\*(-?)([\d.]+))?$/.exec(p);
    if (!m || !THINGS[m[1]]) { missing.push(p); return; }
    body += '<g transform="translate(' + m[2] + ' ' + m[3] + ')' + (m[5] ? ' scale(' + m[4] + m[5] + ' ' + m[5] + ')' : '') + '">' + THINGS[m[1]] + '</g>';
  });
  return '<svg class="ll-pic" viewBox="0 0 320 180" aria-hidden="true" focusable="false"' + (missing.length ? ' data-missing="' + missing.join(' ') + '"' : '') + '>' + (body || '') + '</svg>';
}
