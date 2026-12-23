/* search-words.js — what the search knows about the way people ask.
 *
 * STOP      words that shape a question but do not say what it is about ("how", "should", "bible").
 * WEAK      words that are too common in Scripture to be the subject when the question has another one.
 * ASKED     a word people type → the topic that answers it, and words the text uses for it.
 * TRANSLIT  a Greek or Hebrew word in English letters → its Strong's number. tools/build-search-index.mjs adds every
 *           other transliteration in our dictionaries; this list holds the spellings people use that differ from them.
 *
 * The build reads this file too. CHANGE? Run `node tools/check-pages.mjs --search` before and after: it scores
 * the search against tools/search-questions.json. Do not add a word only because it is in that file's held-back part.
 */
'use strict';

export var STOP = new Set(('a an the and or but if of in on at to for from by with without into onto about as than then so ' +
  'is am are was were be been being do does did doing done has have had having can could may might must shall should will would ' +
  'i me my mine we us our you your he him his she her it its they them their this that these those there here ' +
  'what which who whom whose when where why how whether not no nor okay ok really actually ever also just any some all each other ' +
  'get got getting go going mean means meaning say says said tell talk talks teach teaches show give ' +
  'bible bibles biblical scripture scriptures verse verses passage passages chapter book testament quote quotes definition define explain ' +
  'someone somebody something anyone person people thing things way ways wrong right allowed need want know deal please ' +
  'im ive dont doesnt cant isnt whats whos ' + "i'm i've don't doesn't can't isn't what's who's").split(' '));

export var WEAK = new Set('god gods jesus christ lord christian christians believer believers man men life live real feel feeling feels happen happens time new good bad overcome treat support'.split(' '));

export var ASKED = {
  // life and feelings
  alone:      { t: ['loneliness'], w: ['lonely', 'forsaken', 'forsake'] },
  lonely:     { t: ['loneliness'], w: ['alone', 'forsaken', 'forsake'] },
  sad:        { t: ['depression', 'grief'], w: ['sorrow', 'downcast', 'mourn'] },
  depressed:  { t: ['depression'], w: ['downcast', 'despair', 'sorrow'] },
  grieving:   { t: ['grief'], w: ['mourn', 'brokenhearted', 'sorrow', 'comfort'] },
  grieve:     { t: ['grief'], w: ['mourn', 'sorrow'] },
  bereavement:{ t: ['grief'], w: ['mourn', 'comfort'] },
  scared:     { t: ['fear'], w: ['afraid', 'fear'] },
  worried:    { t: ['worry', 'anxiety'], w: ['worry', 'anxious'] },
  stressed:   { t: ['stress'], w: ['weary', 'burdened', 'anxious'] },
  angry:      { t: ['anger'], w: ['anger', 'wrath'] },
  forgive:    { t: ['forgiveness'], w: ['forgiven', 'pardon'] },
  forgiven:   { t: ['forgiveness'], w: ['forgive', 'pardon'] },
  forgivable: { t: ['forgiveness'], w: ['forgive', 'forgiven'] },
  unforgivable:{ t: ['blasphemy'], w: ['forgiven', 'blasphemy'] },
  unpardonable:{ t: ['blasphemy'], w: ['forgiven', 'blasphemy'] },
  revenge:    { t: ['retaliation'], w: ['avenge', 'vengeance'] },
  bully:      { t: ['retaliation', 'persecution'], w: ['persecute', 'evil'] },
  bullies:    { t: ['retaliation', 'persecution'], w: ['persecute', 'evil'] },
  tired:      { t: ['stress'], w: ['weary', 'rest'] },
  thankful:   { t: ['gratitude'], w: ['thanksgiving', 'thanks'] },
  hard:       { t: [], w: ['trouble', 'affliction', 'distress'] },
  suffer:     { t: ['suffering'], w: ['suffering', 'affliction'] },
  suffering:  { t: ['suffering'], w: ['suffer', 'affliction', 'trial'] },
  pain:       { t: ['suffering'], w: ['suffering', 'affliction'] },
  comfort:    { t: ['comfort'], w: ['comforts', 'console'] },
  // right and wrong
  alcohol:    { t: ['wine', 'drunkenness'], w: ['wine', 'drunk', 'strong'] },
  drinking:   { t: ['wine', 'drunkenness'], w: ['wine', 'drunk'] },
  drink:      { t: ['wine', 'drunkenness'], w: ['wine', 'drunk'] },
  drunk:      { t: ['drunkenness'], w: ['drunkenness', 'wine'] },
  tattoo:     { t: ['tattooing'], w: ['tattoo'] },
  tattoos:    { t: ['tattooing'], w: ['tattoo'] },
  slavery:    { t: ['servant'], w: ['slave', 'slaves', 'bondservant'] },
  slave:      { t: ['servant'], w: ['slaves', 'bondservant'] },
  tithe:      { t: ['tithes'], w: ['tithes', 'tenth'] },
  tithing:    { t: ['tithes'], w: ['tithe', 'tithes', 'tenth'] },
  giving:     { t: ['liberality', 'generosity'], w: ['give', 'generous'] },
  rich:       { t: ['riches'], w: ['riches', 'wealth', 'money'] },
  sex:        { t: ['adultery'], w: ['immorality', 'sexual'] },
  fornication:{ t: ['adultery'], w: ['immorality', 'sexual'] },
  sabbath:    { t: ['sabbath'], w: ['sabbaths'] },
  sunday:     { t: ['sabbath'], w: ['sabbath', 'first'] },
  murder:     { t: ['homicide'], w: ['kill', 'bloodshed'] },
  divorced:   { t: ['divorce'], w: ['divorce', 'divorces'] },
  remarriage: { t: ['divorce'], w: ['divorce', 'marries'] },
  // family and church
  husbands:   { t: ['husband'], w: ['husband'] },
  wives:      { t: ['wife'], w: ['wife'] },
  kids:       { t: ['children'], w: ['children', 'child'] },
  raise:      { t: [], w: ['train', 'discipline'] },
  parenting:  { t: ['children', 'parents'], w: ['children', 'discipline'] },
  babies:     { t: ['children'], w: ['infants', 'household', 'children'] },
  baptized:   { t: ['baptism'], w: ['baptism', 'baptize'] },
  baptised:   { t: ['baptism'], w: ['baptized', 'baptism'] },
  baptize:    { t: ['baptism'], w: ['baptized', 'baptism'] },
  pastor:     { t: ['minister-christian'], w: ['overseer', 'teach', 'elders'] },
  pastors:    { t: ['minister-christian'], w: ['overseer', 'teach', 'elders'] },
  preacher:   { t: ['minister-christian'], w: ['preach', 'teach'] },
  communion:  { t: ['eucharist-the-lords-supper'], w: ['bread', 'cup'] },
  // beliefs
  saved:      { t: ['salvation'], w: ['salvation', 'believe'] },
  save:       { t: ['salvation'], w: ['salvation', 'saved'] },
  salvation:  { t: ['salvation'], w: ['saved', 'save'] },
  lose:       { t: ['perseverance', 'backsliders'], w: ['fall', 'perish', 'snatch'] },
  die:        { t: ['death'], w: ['death', 'dead', 'died'] },
  died:       { t: ['death'], w: ['death', 'die'] },
  dying:      { t: ['death'], w: ['death', 'die'] },
  afterlife:  { t: ['immortality', 'death'], w: ['eternal', 'resurrection'] },
  trinity:    { t: ['trinity'], w: ['father', 'son', 'spirit'] },
  predestined:{ t: ['predestination'], w: ['predestined', 'chosen'] },
  predestination: { t: ['predestination'], w: ['predestined', 'chosen', 'foreknew'] },
  election:   { t: ['election', 'predestination'], w: ['elect', 'chosen'] },
  repent:     { t: ['repentance'], w: ['repentance'] },
  repentance: { t: ['repentance'], w: ['repent'] },
  justified:  { t: ['justification'], w: ['justification', 'righteousness'] },
  pray:       { t: ['prayer'], w: ['prayer', 'praying'] },
  praying:    { t: ['prayer'], w: ['prayer', 'pray'] },
  prayers:    { t: ['prayer'], w: ['prayer', 'pray'] },
  believe:    { t: ['faith'], w: ['faith', 'believes'] },
  return:     { t: [], w: ['coming', 'comes'] },
  lost:       { t: ['lost-the'], w: ['perish', 'sinners'] },
  rapture:    { t: ['second-coming'], w: ['caught', 'clouds', 'coming'] },
  devil:      { t: ['satan'], w: ['satan'] },
  demons:     { t: ['demons'], w: ['demon', 'spirits'] },
  angels:     { t: ['angel-a-spirit'], w: ['angel'] },
  angel:      { t: ['angel-a-spirit'], w: ['angels'] },
  beatitudes: { t: [], w: ['blessed'] },
  blessed:    { t: ['blessing'], w: ['blessing'] },
  tongues:    { t: ['tongues-the-gift'], w: ['tongue'] },
  gifts:      { t: ['charism'], w: ['gift'] },
  brothers:   { t: ['brother'], w: ['brother'] },
  hurt:       { t: [], w: ['sins', 'wrong', 'trespass'] },
  hurts:      { t: [], w: ['sins', 'wrong'] },
  crucifixion:{ t: ['crucifixion'], w: ['crucified', 'cross'] },
  noahs:      { t: ['noah'], w: ["noah's", 'noah'] },
  church:     { t: ['church'], w: ['assembly', 'gathered'] }
};

export var TRANSLIT = {
  // Greek
  agape: 'G26', agapao: 'G25', phileo: 'G5368', philia: 'G5373', philadelphia: 'G5360', logos: 'G3056', rhema: 'G4487', rema: 'G4487',
  charis: 'G5485', charisma: 'G5486', charismata: 'G5486', metanoia: 'G3341', metanoeo: 'G3340', pistis: 'G4102', pisteuo: 'G4100', pneuma: 'G4151',
  psyche: 'G5590', psuche: 'G5590', soma: 'G4983', sarx: 'G4561', kardia: 'G2588', nous: 'G3563', zoe: 'G2222', bios: 'G979', ekklesia: 'G1577', ecclesia: 'G1577',
  koinonia: 'G2842', diakonos: 'G1249', diakonia: 'G1248', doulos: 'G1401', kyrios: 'G2962', kurios: 'G2962', christos: 'G5547', theos: 'G2316',
  soter: 'G4990', soteria: 'G4991', sozo: 'G4982', hamartia: 'G266', dikaiosyne: 'G1343', dikaiosune: 'G1343', dikaios: 'G1342', aletheia: 'G225',
  eirene: 'G1515', elpis: 'G1680', chara: 'G5479', doxa: 'G1391', dunamis: 'G1411', dynamis: 'G1411', exousia: 'G1849', kairos: 'G2540', chronos: 'G5550',
  euangelion: 'G2098', evangelion: 'G2098', kerygma: 'G2782', didache: 'G1322', parakletos: 'G3875', paraclete: 'G3875', parousia: 'G3952', apokalypsis: 'G602',
  epiphaneia: 'G2015', mysterion: 'G3466', musterion: 'G3466', martys: 'G3144', martus: 'G3144', apostolos: 'G652', episkopos: 'G1985', presbyteros: 'G4245', presbuteros: 'G4245',
  baptizo: 'G907', eucharisteo: 'G2168', hagios: 'G40', hagiasmos: 'G38', teleios: 'G5046', tetelestai: 'G5055', teleo: 'G5055', telos: 'G5056', kenosis: 'G2758', kenoo: 'G2758',
  hilasterion: 'G2435', hilasmos: 'G2434', apolytrosis: 'G629', lytron: 'G3083', diatheke: 'G1242', kosmos: 'G2889', aion: 'G165', aionios: 'G166',
  hades: 'G86', gehenna: 'G1067', geenna: 'G1067', tartaros: 'G5020', basileia: 'G932', monogenes: 'G3439', eikon: 'G1504', hypostasis: 'G5287', sophia: 'G4678', gnosis: 'G1108', epignosis: 'G1922',
  splagchnizomai: 'G4697', praus: 'G4239', tapeinos: 'G5011', hupomone: 'G5281', hypomone: 'G5281', enkrateia: 'G1466', makarios: 'G3107', porneia: 'G4202', pharmakeia: 'G5331',
  arsenokoites: 'G733', malakos: 'G3120', authenteo: 'G831', kephale: 'G2776', theopneustos: 'G2315', poiema: 'G4161', maranatha: 'G3134', ephphatha: 'G2188', corban: 'G2878', mammon: 'G3126',
  // Hebrew
  hesed: 'H2617', chesed: 'H2617', checed: 'H2617', shalom: 'H7965', ruach: 'H7307', ruah: 'H7307', nephesh: 'H5315', nefesh: 'H5315', neshamah: 'H5397', elohim: 'H430', eloah: 'H433', adonai: 'H136',
  yahweh: 'H3068', yhwh: 'H3068', jehovah: 'H3068', shaddai: 'H7706', elyon: 'H5945', olam: 'H5769', torah: 'H8451', mitzvah: 'H4687', mitzvot: 'H4687', mishpat: 'H4941', tsedeq: 'H6664', tzedek: 'H6664', tsedaqah: 'H6666', tzedakah: 'H6666',
  emunah: 'H530', emet: 'H571', emeth: 'H571', berit: 'H1285', brit: 'H1285', berith: 'H1285', kavod: 'H3519', kabod: 'H3519', qadosh: 'H6918', kadosh: 'H6918', qodesh: 'H6944', kodesh: 'H6944',
  ahavah: 'H160', ahava: 'H160', ahav: 'H157', racham: 'H7355', rachamim: 'H7356', rahamim: 'H7356', chen: 'H2580', shuv: 'H7725', shub: 'H7725', nacham: 'H5162', kaphar: 'H3722', kippur: 'H3725',
  goel: 'H1350', gaal: 'H1350', yasha: 'H3467', yeshuah: 'H3444', yeshua: 'H3442', mashiach: 'H4899', moshiach: 'H4899', hallel: 'H1984', halal: 'H1984', hallelujah: 'H1984', todah: 'H8426', yadah: 'H3034', zamar: 'H2167', shachah: 'H7812', tehillah: 'H8416',
  shema: 'H8085', yada: 'H3045', lev: 'H3820', leb: 'H3820', levav: 'H3824', bara: 'H1254', bereshit: 'H7225', reshit: 'H7225', tov: 'H2896', chokmah: 'H2451', hokmah: 'H2451', hebel: 'H1892', hevel: 'H1892', selah: 'H5542', amen: 'H543',
  sheol: 'H7585', navi: 'H5030', nabi: 'H5030', kohen: 'H3548', cohen: 'H3548', mishkan: 'H4908', ephod: 'H646', pesach: 'H6453', shabbat: 'H7676', shavuot: 'H7620', sukkot: 'H5521', nephilim: 'H5303', seraphim: 'H8314', tselem: 'H6754', tzelem: 'H6754', almah: 'H5959', ebed: 'H5650', eved: 'H5650', qahal: 'H6951', kahal: 'H6951', herem: 'H2764', cherem: 'H2764', tehom: 'H8415', malak: 'H4397', malach: 'H4397', tikvah: 'H8615', tiqvah: 'H8615', emmanuel: 'H6005', immanuel: 'H6005'
};

/* Questions whose subject is in how the words stand together, not in any one of them: [words that must all be there, the topic].
   Each entry may give several spellings of one word, parted by "|". */
export var ASKED_TOGETHER = [
  ['jesus|christ|he|lord', 'return|returns|returning|coming|comes|come|back', 'when|will|again|signs|second', 'second-coming'],
  ['second', 'coming|advent', 'second-coming'],
  ['end', 'times|days|world', 'second-coming'],
  ['rapture', 'second-coming'],
  ['jesus|christ', 'god', 'is|was|claim|claimed|deity|divine|really', 'deity-of-christ'],
  ['deity|divinity', 'christ|jesus', 'deity-of-christ'],
  // "why did jesus die", "jesus died for our sins", "what was the purpose of christ's death": the atonement, not death.
  ['jesus|christ|christs|jesus\'', 'die|died|dies|death|crucified|crucifixion', 'why|for|purpose|reason|meaning|mean', 'atonement']
];
