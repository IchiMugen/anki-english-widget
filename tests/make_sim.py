"""Generate dist/sim.html: simulates Anki Desktop (pycmd, same page) and AnkiDroid
(AnkiDroidJS, page reload for the answer) to test the auto-grade flow end-to-end.

    python tests/make_sim.py
    msedge --headless=new --virtual-time-budget=15000 --dump-dom "file:///.../dist/sim.html?sc=D1"
The final <pre id="simlog"> contains the commands sent to "Anki".
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

js, css, front, back = build.load_sources()
templates = build.build_templates(js, front, back)
note = next(r for r in build.read_rows(ROOT / "data" / "words.csv") if r["English"] == "reluctant")
t = templates[0]  # RU -> EN
q = build.render_mustache(t["qfmt"], note).replace("{{tts", "")
a = build.render_mustache(t["afmt"], note)
tc = templates[2]  # context card
qc = build.render_mustache(tc["qfmt"], note)
ac = build.render_mustache(tc["afmt"], note)

page = """<!doctype html><html><head><meta charset="utf-8"><style>%(css)s</style></head>
<body class="card card1"><div id="qa"></div><pre id="simlog"></pre>
<script>
var P = new URLSearchParams(location.search), SC = P.get('sc'), SIDE = P.get('side') || 'front';
var Q = SC[0] === 'C' ? %(qc)s : %(q)s, A = SC[0] === 'C' ? %(ac)s : %(a)s;
var host = SC[0] === 'A' ? 'ankidroid' : 'desktop';
function log(x) {
  var l = JSON.parse(sessionStorage.getItem('simlog') || '[]'); l.push(x);
  sessionStorage.setItem('simlog', JSON.stringify(l));
  document.getElementById('simlog').textContent = JSON.stringify(l);
}
function show(html) {  // like Anki: set HTML, then re-create scripts so they execute
  var qa = document.getElementById('qa'); qa.innerHTML = html;
  [].slice.call(qa.querySelectorAll('script')).forEach(function (s) {
    var n = document.createElement('script'); n.text = s.text; s.parentNode.replaceChild(n, s);
  });
}
if (SIDE === 'front' && !P.get('keep')) { sessionStorage.clear(); try { localStorage.clear(); } catch (e) {} }
if (P.get('autooff')) localStorage.setItem('et-auto', '0');
if (P.get('mode')) localStorage.setItem('et-mode2', P.get('mode'));
if (P.get('addon')) window.ET_CARD = { type: 0, ivl: 0 };   // the add-on is installed (desktop)
var shown = 'front';
if (host === 'desktop') {
  window.pycmd = function (c) {
    log(c);
    if (c === 'ans') { if (shown !== 'front') return; shown = 'back'; show(A); window.__backAct(); }
    else if (c.indexOf('et_auto_ease') === 0) { return; }   // the add-on answers later, after the audio
    else if (c.indexOf('ease') === 0) { if (shown !== 'back') { log('IGNORED:not-answer-state'); return; } shown = 'next'; show('<p>NEXT CARD</p>'); }
  };
} else {
  // AnkiDroid: answer side = page reload. A4: no JS API, only "signal:" links. A5: API answers {success:false}.
  var toBack = function () { location.search = '?sc=' + SC + '&side=back&keep=1'; };
  var next = function () { document.getElementById('qa').innerHTML = '<p>NEXT CARD</p>'; };
  document.documentElement.classList.add('android');
  window.__etSignal = function (s) {
    log('signal:' + s);
    if (s === 'show_answer') { if (SIDE === 'front') toBack(); } else next();
  };
  if (SC !== 'A4') {
    // declared like AnkiDroid's js-api.js would make it reachable as a bare name
    window.AnkiDroidJS = function (o) { if (o.version !== '0.0.3' || !o.developer) log('BAD-INIT'); };
    var fail = SC === 'A5';
    AnkiDroidJS.prototype.ankiShowAnswer = function () {
      log('api:showAnswer'); if (fail) return Promise.resolve({ success: false }); toBack(); return Promise.resolve({ success: true });
    };
    [1, 2, 3, 4].forEach(function (n) {
      AnkiDroidJS.prototype['ankiAnswerEase' + n] = function () {
        log('api:ease' + n); if (fail) return Promise.resolve({ success: false }); next(); return Promise.resolve({ success: true });
      };
    });
  }
}
document.getElementById('simlog').textContent = sessionStorage.getItem('simlog') || '[]';
show(SIDE === 'back' ? A : Q);
function $(s) { return document.querySelector(s); }
function opt(right) {
  return [].slice.call(document.querySelectorAll('.et-opt')).filter(function (o) {
    return (o.querySelector('.et-opt-text').textContent === 'reluctant') === right; })[0];
}
function key(k) {  // keydown into the desktop key trap
  var t = $('.et-keytrap'); if (!t) { log('NO-TRAP'); return; }
  t.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true }));
}
function tap(sel) { var b = $(sel); if (b) b.click(); else log('MISSING ' + sel); }
// [front action, answer-side action]
var ACT = {
  D1: [function () { opt(true).click(); }, null],                                    // ans, ease3 (auto)
  D2: [function () { opt(false).click(); }, function () { retry('relevant'); setTimeout(function () { retry('Reluctant'); }, 400); }], // wrong retry: nothing; right retry: ease1
  D3: [function () { $('#et-input').value = 'reluctent'; $('#et-check').click(); }, function () { tap('[data-ease="2"]'); }], // typo -> Hard
  D4: [function () { tap('[data-act="reveal"]'); }, function () { tap('[data-ease="3"]'); }],  // recall -> "Вспомнил"
  D5: [function () { opt(false).click(); }, function () { tap('[data-ease="1"]'); }], // wrong -> "Пропустить" -> Again
  D6: [function () { $('#et-input').value = 'reluctent'; $('#et-check').click(); }, function () { key(' '); key('1'); }], // Space ignored on typo, "1" -> Again
  D7: [function () { $('#et-input').value = ' Reluctant '; $('#et-check').click(); }, null], // ans, ease3 (auto)
  D8: [function () { $('#et-skip').click(); }, function () { tap('[data-ease="1"]'); }],
  D9: [function () { opt(true).click(); }, function () { tap('.et-res'); }],         // tap during "Верно" -> ease3 once
  E1: [function () { opt(true).click(); }, null],                                    // addon=1: et_auto_ease3 (add-on waits for audio)
  E2: [function () { opt(true).click(); }, function () { setTimeout(function () { tap('.et-res'); }, 3000); }], // addon=1: tap while waiting -> ease3 once
  A1: [function () { opt(true).click(); }, null],
  A2: [function () { $('#et-input').value = 'relevant'; $('#et-check').click(); }, function () { tap('[data-ease="1"]'); }],
  A3: [function () { tap('[data-act="reveal"]'); }, function () { tap('[data-ease="1"]'); }],
  A4: [function () { opt(true).click(); }, null],
  C1: [function () { opt(true).click(); }, null],                                    // context, choice right -> ease3
  C2: [function () { $('#et-input').value = 'reluctant'; $('#et-check').click(); }, null], // context, typing -> ease3
  C3: [function () { opt(false).click(); }, function () { retry('reluctant'); }],    // context, wrong -> retry -> ease1                                    // no API: signal:show_answer, signal:answer_ease3
  A5: [function () { opt(false).click(); }, function () { retry('reluctant'); }]     // API fails -> signal fallback, once
};
function retry(v) {
  var i = $('#et-retry'); if (!i) { log('NO-RETRY'); return; }
  i.value = v; tap('[data-act="retry"]'); log('retry:' + v + (i.classList.contains('is-correct') ? ':ok' : ':no'));
}
window.__backAct = function () { var f = ACT[SC][1]; if (f) setTimeout(f, 600); };
if (SIDE === 'front') setTimeout(ACT[SC][0], 200); else window.__backAct();
</script></body></html>""" % {"css": css, "q": json.dumps(q).replace("</", "<\\/"), "a": json.dumps(a).replace("</", "<\\/"),
       "qc": json.dumps(qc).replace("</", "<\\/"), "ac": json.dumps(ac).replace("</", "<\\/")}

(ROOT / "dist" / "sim.html").write_text(page, encoding="utf-8")
print("dist/sim.html written")
