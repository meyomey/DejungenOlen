"""Build cs: Rückfrage vor „Fahrt starten", wenn Traccar eingerichtet ist (je ein Punkt kam).
Installiert kann der Browser nicht sehen; TRACKER_SEEN_TXT ist das Signal. „Traccar öffnen" (Android-
Intent, iOS Hinweis) oder „Trotzdem im Browser" (je Tour gemerkt). Ohne Traccar: unverändert.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from tests.base import ROOT, appmod

LIVE = os.path.join(ROOT, 'templates', 'touren', 'live.html')

HARNESS = r"""
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
function grab(name) { return src.match(new RegExp('function ' + name + '\\([^)]*\\) \\{[\\s\\S]*?\\n\\}'))[0]; }
// startShare nur bis zur Rückfrage – der Rest braucht Leaflet; wir schneiden am ersten „sharing = true“ ab
const ss = grab('startShare').split('  sharing = true')[0] + '  started++;\n}';
const code = [grab('traccarRueckfrageNoetig'), grab('traccarOeffnen'), ss].join('\n');
function run(seen, store, aktiv) {
  let log = [], mem = Object.assign({}, store);
  const body = `
    let started = 0, href = '';
    const TOUR_ID = 5, CAN_SHARE = true, TRACKER_SEEN_TXT = ${JSON.stringify(seen)};
    const TRACCAR_ASK_KEY = 'djo_traccar_ask_' + TOUR_ID;
    const sessionStorage = {getItem: k => mem[k] || null, setItem: (k, v) => { mem[k] = v; }};
    const navigator = {userAgent: 'Mozilla/5.0 (Linux; Android 14) Chrome/120', geolocation: {}};
    const location = {set href(v) { href = v; }};
    const setStatus = (t, k) => log.push([k, t]);
    const trackerAktiv = () => ${aktiv ? 'true' : 'false'};
    const refreshTrackerUi = () => {};
    ${code}
    startShare();
    const r1 = {started, warn: log.length ? log[log.length-1][0] : null, msg: log.length ? log[log.length-1][1] : ''};
    return r1;`;
  const r = new Function('mem', 'log', body)(mem, log);
  return r;
}
const out = {
  ohneTraccar: run('', {}),
  mitTraccar: run('Do 12.11., 17:44', {}),
  gemerktBrowser: run('Do 12.11., 17:44', {djo_traccar_ask_5: 'browser'}),
  trackerAktiv: run('Do 12.11., 17:44', {}, true),
};
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which('node'), 'node fehlt')
class RueckfrageTest(unittest.TestCase):
    def _run(self):
        fd, path = tempfile.mkstemp(suffix='.js'); os.write(fd, HARNESS.encode()); os.close(fd)
        try:
            r = subprocess.run(['node', path, LIVE], capture_output=True, text=True, timeout=60)
        finally:
            os.unlink(path)
        self.assertEqual(r.returncode, 0, r.stderr[:800])
        return json.loads(r.stdout.strip().splitlines()[-1])

    def test_rueckfrage_nur_mit_traccar(self):
        d = self._run()
        self.assertEqual(d['ohneTraccar']['started'], 1)
        self.assertEqual(d['mitTraccar']['started'], 0)
        self.assertEqual(d['mitTraccar']['warn'], 'warning')
        self.assertIn('Traccar öffnen', d['mitTraccar']['msg'])
        self.assertIn('Trotzdem im Browser starten', d['mitTraccar']['msg'])
        self.assertEqual(d['gemerktBrowser']['started'], 1, 'Wahl je Tour gemerkt')
        self.assertEqual(d['trackerAktiv']['started'], 0, 'Tracker aktiv → Vorfahrt, keine Rückfrage')
        self.assertIsNone(d['trackerAktiv']['warn'])

    def test_quelle(self):
        with open(LIVE, encoding='utf-8') as f:
            js = f.read()
        self.assertIn("package=org.traccar.client", js)
        self.assertIn("startShare(true)", js)
        self.assertIn("function startShare(force)", js)

    def test_build_stempel(self):
        self.assertGreaterEqual(appmod.APP_BUILD, '2026-11-13 cs')
