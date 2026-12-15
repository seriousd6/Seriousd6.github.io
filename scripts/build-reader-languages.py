#!/usr/bin/env python3
"""Build data/languages/<lang>.json: the reader's book names and labels in each other language.

  python -I scripts/build-reader-languages.py USFM_ROOT

Book names are read from each translation's own USFM files (\\h or \\toc2), one folder per eBible.org
id under USFM_ROOT. NAMES below corrects typing slips and shortens very long titles to the usual
short form. LABELS holds the reader's own words; the key is the English the reader prints.
assets/js/reader-language.js reads the result.
The headings over parallel passages come from reader-titles.json beside this script: {English: {lang: text}}.
"""
import glob, json, os, re, sys, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CODES = ("GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM "
         "EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP "
         "COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV").split()
# site language -> (eBible id, USFM marker)
SOURCES = {'es': ('spaRV1909', 'h'), 'zh-Hans': ('cmncbs', 'h'), 'tl': ('tglulb', 'h'), 'vi': ('vie1934', 'h'),
           'ar': ('arb-vd', 'h'), 'fr': ('fraLSG', 'toc2'), 'ko': ('kor', 'h'), 'ru': None, 'ht': ('hatbsa', 'h'),
           'pt-BR': ('porbr2018', 'h'), 'hi': ('hin2017', 'h'), 'de': ('deu1912', 'h'), 'ur': ('urdoucv', 'h'),
           'ja': ('jpnm', 'h'), 'bn': ('benirv', 'h'), 'id': ('indayt', 'toc2')}
NAMES = {
    'es': {'MAT': 'Mateo', 'LUK': 'Lucas'},
    'tl': {'EZR': 'Ezra', 'JHN': 'Juan', 'SNG': 'Awit ni Solomon', '2CO': '2 Corinto', '2TH': '2 Tesalonica', 'EPH': 'Mga Taga-Efeso'},
    'fr': {'EZK': 'Ézéchiel', 'SNG': 'Cantique des Cantiques'},
    'ko': {'LAM': '예레미야애가', '1JN': '요한일서', '2JN': '요한이서', '3JN': '요한삼서'},
    'ht': {'1CO': 'I Korentyen Yo', '1PE': 'I Pierre', '3JN': 'III Jean'},
    'de': {'1CH': '1. Chronik'},
    'ja': {'1CH': '歴代誌第一', '2CH': '歴代誌第二', 'MAT': 'マタイの福音書', 'MRK': 'マルコの福音書', 'LUK': 'ルカの福音書',
           'JHN': 'ヨハネの福音書', '1CO': 'コリント人への手紙第一', '2CO': 'コリント人への手紙第二', '2TH': 'テサロニケ人への手紙第二',
           '2TI': 'テモテへの手紙第二', 'TIT': 'テトスへの手紙', '2PE': 'ペテロの手紙第二', 'JUD': 'ユダの手紙'},
    'ar': dict(zip("1SA 2SA 1KI 2KI 1CH 2CH MAT MRK LUK JHN ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split(),
           "صموئيل الأول|صموئيل الثاني|الملوك الأول|الملوك الثاني|أخبار الأيام الأول|أخبار الأيام الثاني|متى|مرقس|لوقا|يوحنا|رومية|1 كورنثوس|2 كورنثوس|غلاطية|أفسس|فيلبي|كولوسي|1 تسالونيكي|2 تسالونيكي|1 تيموثاوس|2 تيموثاوس|تيطس|فليمون|العبرانيين|يعقوب|1 بطرس|2 بطرس|1 يوحنا|2 يوحنا|3 يوحنا|يهوذا|رؤيا يوحنا".split('|'))),
    'ru': dict(zip(CODES, "Бытие|Исход|Левит|Числа|Второзаконие|Иисус Навин|Судей|Руфь|1 Царств|2 Царств|3 Царств|4 Царств|1 Паралипоменон|2 Паралипоменон|Ездра|Неемия|Есфирь|Иов|Псалтирь|Притчи|Екклесиаст|Песнь Песней|Исаия|Иеремия|Плач Иеремии|Иезекииль|Даниил|Осия|Иоиль|Амос|Авдий|Иона|Михей|Наум|Аввакум|Софония|Аггей|Захария|Малахия|От Матфея|От Марка|От Луки|От Иоанна|Деяния|Римлянам|1 Коринфянам|2 Коринфянам|Галатам|Ефесянам|Филиппийцам|Колоссянам|1 Фессалоникийцам|2 Фессалоникийцам|1 Тимофею|2 Тимофею|Титу|Филимону|Евреям|Иакова|1 Петра|2 Петра|1 Иоанна|2 Иоанна|3 Иоанна|Иуды|Откровение".split('|'))),
}
ORDER = 'es zh-Hans tl vi ar fr ko ru ht pt-BR hi de ur ja bn id'.split()
# A badge stands before a reference ("Fulfilled in Isaiah 40:3"); where a language would put the word
# after it, or decline the book name, the badge is a plain noun instead.
LABELS = '''
Bible|Biblia|圣经|Bibliya|Kinh Thánh|الكتاب المقدس|Bible|성경|Библия|Bib la|Bíblia|बाइबिल|Bibel|بائبل|聖書|বাইবেল|Alkitab
Intro|Introducción|简介|Panimula|Giới thiệu|مقدمة|Introduction|소개|Введение|Entwodiksyon|Introdução|परिचय|Einleitung|تعارف|はじめに|ভূমিকা|Pengantar
Go|Ir|前往|Pumunta|Đi|اذهب|Aller|이동|Перейти|Ale|Ir|जाएँ|Los|جائیں|移動|যান|Buka
Browse|Explorar|浏览|Mag-browse|Duyệt|تصفح|Parcourir|찾아보기|Обзор|Navige|Navegar|ब्राउज़ करें|Blättern|تلاش کریں|一覧|ব্রাউজ|Jelajahi
Book|Libro|书卷|Aklat|Sách|السفر|Livre|책|Книга|Liv|Livro|पुस्तक|Buch|کتاب|書|পুস্তক|Kitab
Ch|Cap.|章|Kab.|Ch.|الفصل|Ch.|장|Гл.|Chap.|Cap.|अध्याय|Kap.|باب|章|অধ্যায়|Pasal
2 Versions|2 versiones|双译本|2 Salin|2 bản dịch|ترجمتان|2 versions|두 번역본|2 перевода|2 vèsyon|2 versões|2 अनुवाद|2 Übersetzungen|2 ترجمے|2つの訳|২টি অনুবাদ|2 versi
Chapters|Capítulos|章节|Mga Kabanata|Các chương|الفصول|Chapitres|장|Главы|Chapit yo|Capítulos|अध्याय|Kapitel|ابواب|章|অধ্যায়গুলি|Pasal
Columns|Columnas|分栏|Mga Hanay|Cột|أعمدة|Colonnes|단|Колонки|Kolòn|Colunas|स्तंभ|Spalten|کالم|段組み|কলাম|Kolom
Reader|Lectura|阅读|Pagbasa|Chế độ đọc|القراءة|Lecture|읽기|Чтение|Lekti|Leitura|पठन|Lesemodus|مطالعہ|読書|পাঠ|Mode baca
Paragraphs|Párrafos|段落|Mga Talata|Đoạn văn|فقرات|Paragraphes|문단|Абзацы|Paragraf|Parágrafos|अनुच्छेद|Absätze|پیراگراف|段落|অনুচ্ছেদ|Paragraf
Study Tools|Herramientas de estudio|研读工具|Mga Kagamitan sa Pag-aaral|Công cụ học|أدوات الدراسة|Outils d’étude|연구 도구|Инструменты изучения|Zouti etid|Ferramentas de estudo|अध्ययन साधन|Studienhilfen|مطالعے کے اوزار|学習ツール|অধ্যয়নের উপকরণ|Alat studi
Interlinear|Interlineal|逐行对照|Interlinear|Đối chiếu nguyên ngữ|بين السطور|Interlinéaire|원어 대조|Подстрочник|Entèlineyè|Interlinear|अंतररेखीय|Interlinear|بین السطور|行間訳|আন্তঃপঙ্‌ক্তি|Interlinear
Book Info|Sobre el libro|书卷信息|Tungkol sa Aklat|Về sách này|عن السفر|À propos du livre|책 정보|О книге|Sou liv la|Sobre o livro|पुस्तक की जानकारी|Über das Buch|کتاب کی معلومات|書の情報|পুস্তকের তথ্য|Tentang kitab
Commentary|Comentario|注释|Komentaryo|Chú giải|تفسير|Commentaire|주석|Комментарий|Kòmantè|Comentário|टीका|Kommentar|تفسیر|注解|টীকা|Tafsiran
Verse commentary|Comentario por versículo|逐节注释|Komentaryo sa bawat talata|Chú giải từng câu|تفسير الآيات|Commentaire par verset|절별 주석|Комментарий к стихам|Kòmantè vèsè pa vèsè|Comentário por versículo|पदवार टीका|Vers-Kommentar|آیات کی تفسیر|節ごとの注解|পদভিত্তিক টীকা|Tafsiran per ayat
Cross Refs|Referencias|串珠|Mga Sanggunian|Tham chiếu|شواهد|Références|관주|Ссылки|Referans|Referências|संदर्भ|Querverweise|حوالہ جات|引照|সূত্র|Rujukan silang
Cross References|Referencias cruzadas|串珠经文|Mga Magkaugnay na Talata|Câu tham chiếu|شواهد كتابية|Références croisées|관주|Параллельные места|Referans kwaze|Referências cruzadas|संदर्भ पद|Querverweise|متعلقہ حوالہ جات|引照箇所|সম্পর্কিত পদ|Rujukan silang
Cross-references|Referencias cruzadas|串珠经文|Mga Magkaugnay na Talata|Câu tham chiếu|شواهد كتابية|Références croisées|관주|Параллельные места|Referans kwaze|Referências cruzadas|संदर्भ पद|Querverweise|متعلقہ حوالہ جات|引照箇所|সম্পর্কিত পদ|Rujukan silang
Notes|Notas|笔记|Mga Tala|Ghi chú|ملاحظات|Notes|메모|Заметки|Nòt|Notas|टिप्पणियाँ|Notizen|نوٹس|メモ|নোট|Catatan
No notes|Sin notas|暂无笔记|Walang tala|Chưa có ghi chú|لا توجد ملاحظات|Aucune note|메모 없음|Нет заметок|Pa gen nòt|Sem notas|कोई टिप्पणी नहीं|Keine Notizen|کوئی نوٹ نہیں|メモはありません|কোনো নোট নেই|Belum ada catatan
View all notes|Ver todas las notas|查看全部笔记|Tingnan ang lahat ng tala|Xem mọi ghi chú|عرض كل الملاحظات|Voir toutes les notes|모든 메모 보기|Все заметки|Wè tout nòt yo|Ver todas as notas|सभी टिप्पणियाँ देखें|Alle Notizen ansehen|تمام نوٹس دیکھیں|すべてのメモを見る|সব নোট দেখুন|Lihat semua catatan
Verse-specific notes: click the verse number ↑|Para anotar un versículo, pulse su número ↑|给某节写笔记：点击节号 ↑|Tala sa isang talata: pindutin ang bilang nito ↑|Ghi chú cho một câu: bấm số câu ↑|لملاحظة على آية: اضغط رقمها ↑|Pour noter un verset, cliquez sur son numéro ↑|절에 메모하려면 절 번호를 누르세요 ↑|Заметка к стиху: нажмите его номер ↑|Pou note yon vèsè, klike sou nimewo li ↑|Para anotar um versículo, clique no número ↑|किसी पद पर टिप्पणी: पद संख्या दबाएँ ↑|Notiz zu einem Vers: Versnummer anklicken ↑|آیت پر نوٹ: آیت کا نمبر دبائیں ↑|節にメモ：節番号をクリック ↑|পদে নোট: পদের সংখ্যায় চাপুন ↑|Catatan untuk satu ayat: klik nomornya ↑
Add a note|Añadir una nota|添加笔记|Magdagdag ng tala|Thêm ghi chú|أضف ملاحظة|Ajouter une note|메모 추가|Добавить заметку|Ajoute yon nòt|Adicionar uma nota|टिप्पणी जोड़ें|Notiz hinzufügen|نوٹ شامل کریں|メモを追加|নোট যোগ করুন|Tambah catatan
Save|Guardar|保存|I-save|Lưu|حفظ|Enregistrer|저장|Сохранить|Anrejistre|Salvar|सहेजें|Speichern|محفوظ کریں|保存|সংরক্ষণ|Simpan
Footnotes|Notas al pie|脚注|Mga Talababa|Cước chú|حواشٍ|Notes de bas de page|각주|Сноски|Nòt anba paj|Notas de rodapé|पाद टिप्पणियाँ|Fußnoten|حواشی|脚注|পাদটীকা|Catatan kaki
Connections|Conexiones|关联经文|Mga Kaugnayan|Liên kết|روابط|Liens|연결 구절|Связи|Koneksyon|Conexões|संबंध|Verbindungen|روابط|関連箇所|সংযোগ|Keterkaitan
Connections for|Conexiones:|关联经文：|Mga kaugnayan:|Liên kết:|روابط:|Liens :|연결 구절:|Связи:|Koneksyon:|Conexões:|संबंध:|Verbindungen:|روابط:|関連箇所：|সংযোগ:|Keterkaitan:
Parallels|Paralelos|平行经文|Mga Katulad na Talata|Đoạn song song|نصوص متوازية|Parallèles|병행 구절|Параллели|Pasaj paralèl|Paralelos|समानांतर पद|Parallelstellen|متوازی آیات|並行箇所|সমান্তরাল পদ|Ayat paralel
Parallel|Paralelo|平行|Katulad|Song song|موازٍ|Parallèle|병행|Параллель|Paralèl|Paralelo|समानांतर|Parallel|متوازی|並行|সমান্তরাল|Paralel
Study|Estudio|研读|Pag-aaral|Học|دراسة|Étude|연구|Изучение|Etid|Estudo|अध्ययन|Studium|مطالعہ|学び|অধ্যয়ন|Studi
Passage Study|Estudio del pasaje|经文研读|Pag-aaral ng Talata|Học phân đoạn|دراسة المقطع|Étude du passage|본문 연구|Изучение отрывка|Etid pasaj la|Estudo da passagem|अंश का अध्ययन|Textstudium|حوالے کا مطالعہ|箇所の学び|অংশের অধ্যয়ন|Studi perikop
Outline|Bosquejo|大纲|Balangkas|Dàn ý|مخطط|Plan|개요|План|Plan|Esboço|रूपरेखा|Gliederung|خاکہ|概要|রূপরেখা|Garis besar
Speakers|Quiénes hablan|说话者|Mga Nagsasalita|Người nói|المتكلمون|Qui parle|말하는 이|Кто говорит|Moun k ap pale|Quem fala|वक्ता|Sprecher|بولنے والے|話し手|বক্তা|Pembicara
Key words|Palabras clave|关键词|Mahahalagang Salita|Từ chính|كلمات رئيسية|Mots clés|핵심 단어|Ключевые слова|Mo kle|Palavras-chave|मुख्य शब्द|Schlüsselwörter|کلیدی الفاظ|重要な言葉|মূল শব্দ|Kata kunci
Echoes & allusions|Ecos y alusiones|呼应与暗引|Mga Alingawngaw at Pahiwatig|Âm vang và ám chỉ|أصداء وإشارات|Échos et allusions|반향과 암시|Отголоски и аллюзии|Eko ak alizyon|Ecos e alusões|प्रतिध्वनियाँ और संकेत|Anklänge und Anspielungen|بازگشت اور اشارے|響きと暗示|প্রতিধ্বনি ও ইঙ্গিত|Gema dan kiasan
Listen|Escuchar|收听|Makinig|Nghe|استمع|Écouter|듣기|Слушать|Koute|Ouvir|सुनें|Anhören|سنیں|聞く|শুনুন|Dengarkan
Pause|Pausa|暂停|I-pause|Tạm dừng|إيقاف مؤقت|Pause|일시정지|Пауза|Poz|Pausar|रोकें|Pause|روکیں|一時停止|বিরতি|Jeda
Resume|Continuar|继续|Ituloy|Tiếp tục|متابعة|Reprendre|계속|Продолжить|Kontinye|Continuar|जारी रखें|Fortsetzen|جاری رکھیں|再開|চালিয়ে যান|Lanjutkan
Study resources|Recursos de estudio|研读资源|Mga Mapagkukunan sa Pag-aaral|Tài liệu học|مصادر الدراسة|Ressources d’étude|연구 자료|Материалы для изучения|Resous etid|Recursos de estudo|अध्ययन संसाधन|Studienmaterial|مطالعے کے وسائل|学習資料|অধ্যয়নের উৎস|Sumber studi
Book Guide|Guía del libro|书卷指南|Gabay sa Aklat|Hướng dẫn sách|دليل السفر|Guide du livre|책 안내|Путеводитель по книге|Gid liv la|Guia do livro|पुस्तक मार्गदर्शिका|Buchführer|کتاب کی رہنمائی|書のガイド|পুস্তক নির্দেশিকা|Panduan kitab
Bible Study Guide|Guía de estudio bíblico|查经指南|Gabay sa Pag-aaral ng Bibliya|Hướng dẫn học Kinh Thánh|دليل دراسة الكتاب المقدس|Guide d’étude biblique|성경 공부 안내|Руководство по изучению Библии|Gid etid biblik|Guia de estudo bíblico|बाइबिल अध्ययन मार्गदर्शिका|Bibelstudienführer|بائبل کے مطالعے کی رہنمائی|聖書の学びガイド|বাইবেল অধ্যয়ন নির্দেশিকা|Panduan studi Alkitab
Places|Lugares|地点|Mga Lugar|Địa danh|أماكن|Lieux|장소|Места|Kote|Lugares|स्थान|Orte|مقامات|地名|স্থান|Tempat
Previous|Anterior|上一章|Nakaraan|Trước|السابق|Précédent|이전|Назад|Anvan|Anterior|पिछला|Zurück|پچھلا|前へ|পূর্ববর্তী|Sebelumnya
Prev|Anterior|上一页|Nakaraan|Trước|السابق|Précédent|이전|Назад|Anvan|Anterior|पिछला|Zurück|پچھلا|前へ|পূর্ববর্তী|Sebelumnya
Next|Siguiente|下一章|Susunod|Tiếp|التالي|Suivant|다음|Далее|Pwochen|Próximo|अगला|Weiter|اگلا|次へ|পরবর্তী|Berikutnya
Mark chapter as read|Marcar capítulo como leído|标记本章为已读|Markahan ang kabanata bilang nabasa|Đánh dấu đã đọc chương này|ضع علامة مقروء على الفصل|Marquer le chapitre comme lu|이 장을 읽음으로 표시|Отметить главу прочитанной|Make chapit la kòm li|Marcar capítulo como lido|अध्याय को पढ़ा हुआ चिह्नित करें|Kapitel als gelesen markieren|باب کو پڑھا ہوا نشان زد کریں|この章を既読にする|অধ্যায়টি পঠিত হিসেবে চিহ্নিত করুন|Tandai pasal sudah dibaca
✓ Read|✓ Leído|✓ 已读|✓ Nabasa|✓ Đã đọc|✓ مقروء|✓ Lu|✓ 읽음|✓ Прочитано|✓ Li deja|✓ Lido|✓ पढ़ लिया|✓ Gelesen|✓ پڑھ لیا|✓ 既読|✓ পঠিত|✓ Sudah dibaca
Loading|Cargando|加载中|Naglo-load|Đang tải|جارٍ التحميل|Chargement|불러오는 중|Загрузка|Ap chaje|Carregando|लोड हो रहा है|Wird geladen|لوڈ ہو رہا ہے|読み込み中|লোড হচ্ছে|Memuat
Not available in this version|No disponible en esta versión|此译本中没有|Wala sa saling ito|Không có trong bản dịch này|غير متوفر في هذه الترجمة|Non disponible dans cette version|이 번역본에는 없음|Нет в этом переводе|Pa disponib nan vèsyon sa a|Não disponível nesta versão|इस अनुवाद में उपलब्ध नहीं|In dieser Übersetzung nicht vorhanden|اس ترجمے میں دستیاب نہیں|この訳にはありません|এই অনুবাদে নেই|Tidak tersedia dalam versi ini
Source|Fuente|来源|Pinagmulan|Nguồn|المصدر|Source|출처|Источник|Sous|Fonte|स्रोत|Quelle|ماخذ|出典|উৎস|Sumber
Expand all|Abrir todo|全部展开|Buksan lahat|Mở tất cả|توسيع الكل|Tout ouvrir|모두 펼치기|Развернуть всё|Louvri tout|Expandir tudo|सब खोलें|Alle öffnen|سب کھولیں|すべて開く|সব খুলুন|Buka semua
Collapse all|Cerrar todo|全部收起|Isara lahat|Thu gọn tất cả|طي الكل|Tout fermer|모두 접기|Свернуть всё|Fèmen tout|Recolher tudo|सब बंद करें|Alle schließen|سب بند کریں|すべて閉じる|সব বন্ধ করুন|Tutup semua
Quotes|Cita a|引用|Sinisipi|Trích dẫn|يقتبس من|Cite|인용|Цитата|Site|Cita|उद्धरण|Zitiert|اقتباس|引用|উদ্ধৃতি|Mengutip
Cites|Cita a|引用|Sinisipi|Trích dẫn|يقتبس من|Cite|인용|Цитата|Site|Cita|उद्धरण|Zitiert|اقتباس|引用|উদ্ধৃতি|Mengutip
Cited in|Citado en|被引用于|Sinipi sa|Được trích trong|مقتبس في|Cité dans|인용된 곳|Где цитируется|Site nan|Citado em|यहाँ उद्धृत|Zitiert in|یہاں مقتبس|引用先|যেখানে উদ্ধৃত|Dikutip dalam
Alludes to|Alude a|暗指|Tumutukoy sa|Ám chỉ|يشير إلى|Fait allusion à|암시|Намёк|Fè alizyon ak|Alude a|संकेत|Spielt an auf|اشارہ|暗示|ইঙ্গিত|Menyinggung
Fulfilled in|Cumplido en|应验于|Natupad sa|Ứng nghiệm trong|تم في|Accompli dans|성취된 곳|Исполнение|Akonpli nan|Cumprido em|पूर्ति|Erfüllt in|تکمیل|成就した箇所|পূর্ণতা|Digenapi dalam
Fulfills|Cumple|应验了|Tinutupad|Làm ứng nghiệm|يتمم|Accomplit|성취|Исполнение пророчества|Akonpli|Cumpre|भविष्यवाणी की पूर्ति|Erfüllt|پیش گوئی کی تکمیل|成就|ভবিষ্যদ্বাণীর পূর্ণতা|Menggenapi
Prefigures|Prefigura|预表|Sumasagisag sa|Hình bóng của|يرمز إلى|Préfigure|예표|Прообраз|Prefigire|Prefigura|पूर्वरूप|Vorbild für|پیش نمونہ|予型|পূর্বরূপ|Melambangkan
Foreshadows|Anticipa|预示|Nagpapahiwatig ng|Báo trước|ينبئ بـ|Annonce|예고|Предвестие|Anonse davans|Prenuncia|पूर्वाभास|Deutet voraus auf|پیش خبری|予示|পূর্বাভাস|Membayangkan
Theme in|Tema en|主题见于|Tema sa|Chủ đề trong|موضوع في|Thème dans|주제|Тема|Tèm nan|Tema em|विषय|Thema in|موضوع|主題|বিষয়|Tema dalam
'''
def title(s):                    # SÁNG THẾ -> Sáng Thế, GIÔ-SUÊ -> Giô-suê, II SA-MU-ÊN -> II Sa-mu-ên
    return ' '.join(w if re.fullmatch('I+', w) else w[0] + w[1:].lower() for w in s.split())
def plain_arabic(s):             # drop the vowel marks, which crowd a small heading
    return ''.join(c for c in s.replace('ٱ', 'ا') if not unicodedata.combining(c))

def main():
    books = json.load(open(os.path.join(ROOT, 'data/bible/books.json'), encoding='utf-8'))
    books = books if isinstance(books, list) else books['books']
    assert len(books) == 66
    rows = [r.split('|') for r in LABELS.strip().splitlines()]
    for r in rows: assert len(r) == 17 and all(r), r[0]
    titles = json.load(open(os.path.join(ROOT, 'scripts/reader-titles.json'), encoding='utf-8'))
    for i, lang in enumerate(ORDER):
        names = {}
        if SOURCES[lang]:
            folder, mark = SOURCES[lang]
            for f in glob.glob(os.path.join(sys.argv[1], folder, '*.usfm')):
                t = open(f, encoding='utf-8-sig').read(8000)
                m = re.search(r'\\' + mark + r' +(.+)', t)
                if m: names[re.search(r'\\id (\w{3})', t).group(1)] = unicodedata.normalize('NFC', m.group(1).strip())
        if lang == 'vi': names = {k: title(v) for k, v in names.items()}
        if lang == 'ar': names = {k: plain_arabic(v) for k, v in names.items()}
        names.update(NAMES.get(lang, {}))
        out = {b['id']: names[c] for b, c in zip(books, CODES)}
        assert len(set(out.values())) == 66, lang
        json.dump({'lang': lang, 'books': out, 'ui': {r[0]: r[i + 1] for r in rows},
                   'titles': {t: v[lang] for t, v in titles.items()}},
                  open(os.path.join(ROOT, 'data/languages', lang + '.json'), 'w', encoding='utf-8', newline='\n'),
                  ensure_ascii=False, indent=1)
        print(lang, len(out), 'books,', len(rows), 'labels')
main()
