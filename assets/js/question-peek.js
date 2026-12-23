/* question-peek.js — on a Question page (/biblepedia/q/<slug>/), what a linked Biblepedia page is, shown beside the link
 * while the pointer rests on it or the keyboard is on it. The page carries the facts (#bp-peek-data, written at build
 * time), so nothing is fetched. A tap on a touch screen opens the link as usual: no preview gets in its way.
 */
'use strict';

var BADGE = { question: 'question', people: 'people', places: 'place', regions: 'place', events: 'event', names: 'name',
  father: 'father', commentator: 'commentator' };

function esc(s) {
  return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
}

export function wirePeeks(root) {
  var el = document.getElementById('bp-peek-data');
  var data;
  try { data = el ? JSON.parse(el.textContent) : null; } catch (e) { data = null; }
  if (!data) return;
  var box = null, timer = 0, owner = null;

  function hide() {
    clearTimeout(timer);
    if (box) { box.remove(); box = null; }
    if (owner) { owner.removeAttribute('aria-describedby'); owner = null; }
  }
  function show(a) {
    var d = data[a.getAttribute('href')];
    if (!d || owner === a) return;
    hide();
    owner = a;
    box = document.createElement('div');
    box.className = 'bp-peek';
    box.id = 'bp-peek';
    box.setAttribute('role', 'tooltip');
    box.innerHTML = '<div class="bp-peek__head">' + esc(d.t) +
      ' <span class="bp-cat-badge bp-cat-badge--' + (BADGE[d.k] || 'concept') + '">' + esc(d.l) + '</span></div>' +
      (d.b ? '<p class="bp-peek__brief">' + esc(d.b) + '</p>' : '');
    document.body.appendChild(box);
    a.setAttribute('aria-describedby', 'bp-peek');
    place();
  }
  // Beside its link: below it, or above when there is no room below.
  function place() {
    if (!box || !owner) return;
    var r = owner.getBoundingClientRect(), w = box.offsetWidth, h = box.offsetHeight;
    var left = Math.max(12, Math.min(r.left + window.scrollX, window.scrollX + document.documentElement.clientWidth - w - 12));
    var below = r.bottom + 8 + h < window.innerHeight;
    box.style.left = left + 'px';
    box.style.top = (below ? r.bottom + 8 : r.top - h - 8) + window.scrollY + 'px';
  }
  function linkOf(e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    return a && root.contains(a) && data[a.getAttribute('href')] ? a : null;
  }
  root.addEventListener('pointerover', function (e) {
    if (e.pointerType !== 'mouse') return;
    var a = linkOf(e);
    if (!a) return;
    clearTimeout(timer);
    timer = setTimeout(function () { show(a); }, 250);
  });
  root.addEventListener('pointerout', function (e) {
    if (e.pointerType === 'mouse' && linkOf(e) && !(e.relatedTarget && owner && owner.contains(e.relatedTarget))) hide();
  });
  root.addEventListener('focusin', function (e) { var a = linkOf(e); if (a) show(a); });
  root.addEventListener('focusout', hide);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
  // Scrolling moves a preview the keyboard opened (focusing a link scrolls it into view) and closes one the mouse opened.
  window.addEventListener('scroll', function () { if (owner && owner === document.activeElement) place(); else hide(); }, { passive: true });
}
