/* version-languages.js — the "Other languages" submenu of the version pickers.
 *
 * INTENT: A <select> cannot hold a submenu, and 16 language groups would bury the English
 *   versions. Each picker therefore lists the English versions plus one "Other languages…"
 *   entry, which opens this panel of languages. The chosen version is then shown in the
 *   picker as an ordinary option, so code that reads select.value is unaffected.
 * CHANGE? Pickers: core.js populateVersionPicker, reader.js (browse bar and compare headers),
 *   modal.js. Set a picker's version with showVersion(), never with select.value alone: a
 *   foreign version has no option until it is chosen.
 * VERIFY: In the reader's version menu pick "Other languages…", then 日本語; the menu shows the
 *   Japanese version and the passage changes. Esc closes the panel and changes nothing.
 */
'use strict';

var MORE = '__other-languages__';
var _dlg = null;

function _others(versions) {
  return (versions || []).filter(function (v) { return v.lang && !v.stub && v.group !== 'apocrypha'; });
}

// Name a language in English too, so that a menu opened by mistake can still be read.
function _englishName(code) {
  try { return new Intl.DisplayNames(['en'], { type: 'language' }).of(code.split('-')[0]); } catch (e) { return ''; }
}

// showVersion: make `id` the picker's current version, adding its option when it is a foreign one.
export function showVersion(sel, versions, id) {
  if (!sel) return;
  var old = sel.querySelector('option[data-other-language]');
  if (old && old.value !== id) old.remove();
  var v = _others(versions).filter(function (x) { return x.id === id; })[0];
  var more = sel.querySelector('option[value="' + MORE + '"]');
  if (v && more && !(old && old.value === id)) {
    var opt = document.createElement('option');
    opt.value = v.id;
    opt.textContent = v.langName + ' — ' + v.name;
    opt.title = v.name;
    opt.setAttribute('data-other-language', v.lang);
    more.parentNode.insertBefore(opt, more);
  }
  sel.value = id;
  sel._shownVersion = sel.value;
}

// addOtherLanguages: give a filled picker its "Other languages…" entry. Call after the English
// options are in place and before anything else listens for "change".
export function addOtherLanguages(sel, versions, current) {
  var list = _others(versions);
  if (list.length) {
    var more = document.createElement('option');
    more.value = MORE;
    more.textContent = 'Other languages…';
    sel.appendChild(more);
    if (!sel._otherLanguagesWired) {
      sel._otherLanguagesWired = true;
      // Capture phase: the picker's own listeners must never see the MORE value.
      sel.addEventListener('change', function (e) {
        if (sel.value !== MORE) {
          var picked = sel.value;
          showVersion(sel, versions, picked);
          return;
        }
        e.stopImmediatePropagation();
        sel.value = sel._shownVersion;
        _open(sel, versions, list);
      }, true);
    }
  }
  showVersion(sel, versions, current);
}

function _open(sel, versions, list) {
  if (_dlg) _dlg.remove();
  var dlg = _dlg = document.createElement('dialog');
  dlg.className = 'version-langs';
  dlg.setAttribute('aria-label', 'Bibles in other languages');

  var head = document.createElement('div');
  head.className = 'version-langs__head';
  head.innerHTML = '<span>Other languages</span><button type="button" class="version-langs__close" aria-label="Close">✕</button>';
  dlg.appendChild(head);

  var ul = document.createElement('ul');
  ul.className = 'version-langs__list';
  var rows = {};
  list.forEach(function (v) {
    var row = rows[v.lang];
    if (!row) {
      row = rows[v.lang] = document.createElement('li');
      var eng = _englishName(v.lang);
      row.innerHTML = '<div class="version-langs__lang"><b></b> <span></span></div>';
      row.querySelector('b').textContent = v.langName;
      row.querySelector('b').lang = v.lang;
      row.querySelector('span').textContent = eng === v.langName ? '' : eng;
      ul.appendChild(row);
    }
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'version-langs__ver';
    b.value = v.id;
    b.lang = v.lang;
    b.textContent = v.name;
    if (v.id === sel.value) b.setAttribute('aria-current', 'true');
    b.addEventListener('click', function () {
      dlg.close();
      showVersion(sel, versions, v.id);
      sel.dispatchEvent(new Event('change', { bubbles: true }));
    });
    row.appendChild(b);
  });
  dlg.appendChild(ul);

  head.querySelector('button').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });  // outside the panel
  dlg.addEventListener('keydown', function (e) { e.stopPropagation(); });  // Esc closes only this panel
  dlg.addEventListener('close', function () { dlg.remove(); if (_dlg === dlg) _dlg = null; if (sel.isConnected) sel.focus(); });
  document.body.appendChild(dlg);
  dlg.showModal();

  // Open beside the picker, kept inside the window.
  var r = sel.getBoundingClientRect(), w = dlg.offsetWidth, h = dlg.offsetHeight;
  dlg.style.left = Math.max(8, Math.min(r.left, window.innerWidth - w - 8)) + 'px';
  dlg.style.top  = Math.max(8, Math.min(r.bottom + 4, window.innerHeight - h - 8)) + 'px';
  (dlg.querySelector('[aria-current]') || dlg.querySelector('.version-langs__ver')).focus();
}
