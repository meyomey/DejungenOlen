"""Build ct: „wie beende ich eine Fahrt, wenn ich zuhause wieder angekommen bin. Geht irgendwie nicht so
einfach wenn der Tracker noch läuft, oder?"

Der große Knopf beendet jetzt auch im Tracker-Modus (rot, „⏹ Fahrt beenden · 📡 Tracker vor X min"):
Rückfrage → force-Abschluss → Hinweis Traccar ausschalten (Android-Link). Server: bewusster Abschluss
setzt LiveStop.hold_until = +30 min; Traccar-Punkte bis dahin eröffnen keine neue Fahrt. „Fahrt
starten" im Browser (resume) hebt die Sperre auf.
"""
import datetime as dt
import os
import unittest

from tests.base import AppTestCase, ROOT, appmod, db
import models as M

LIVE = os.path.join(ROOT, 'templates', 'touren', 'live.html')


def _ts(d):
    return int(d.replace(tzinfo=dt.timezone.utc).timestamp())


class HoldTest(AppTestCase):
    def setUp(self):
        super().setUp()
        for cls in (M.LiveTrackPoint, M.LiveStop, M.LiveLocation):
            cls.query.delete()
        self.plan = db.session.get(M.Tour, self.t_plan.id)
        self.hein = db.session.get(M.User, self.mem.id)
        self.plan.tour_date = dt.date.today()
        self.hein.tracker_token = 'tok-hein'
        db.session.commit()
        self.tid = self.plan.id

    def _tracker(self, lat=53.4, minutes_ago=1):
        return self.client.get('/api/traccar', query_string=dict(
            id='tok-hein', lat=lat, lon=9.8, accuracy=8,
            timestamp=_ts(dt.datetime.utcnow() - dt.timedelta(minutes=minutes_ago))))

    def _stop(self):
        return M.LiveStop.query.filter_by(tour_id=self.tid, user_id=self.mem.id).first()

    def test_force_setzt_30_min_sperre(self):
        self.login_member()
        self._tracker(minutes_ago=1)
        d = self.client.post('/api/location/stop', json={'tour_id': self.tid, 'force': 1}).get_json()
        self.assertEqual(d['hold_min'], 30)
        s = self._stop()
        self.assertIsNotNone(s.hold_until)
        self.assertAlmostEqual((s.hold_until - s.stopped_at).total_seconds(), 1800, delta=2)
        # Traccar sendet 5 min „später“ weiter (Siegel zurückdatieren) → ignoriert, keine neue Fahrt
        s.stopped_at -= dt.timedelta(minutes=5); s.hold_until -= dt.timedelta(minutes=5); db.session.commit()
        r = self._tracker(lat=53.401, minutes_ago=0).get_json()
        self.assertEqual(r.get('ignored'), 'Fahrt beendet')
        self.assertIsNone(M.LiveLocation.query.filter_by(tour_id=self.tid, user_id=self.mem.id).first())
        self.assertIn('neue Fahrt ab', db.session.get(M.User, self.mem.id).tracker_note)
        # nach Ablauf der Sperre → neue Fahrt
        s = self._stop(); s.stopped_at -= dt.timedelta(minutes=40); s.hold_until -= dt.timedelta(minutes=40); db.session.commit()
        self.assertTrue(self._tracker(lat=53.402, minutes_ago=0).get_json().get('recorded'))
        self.assertIsNone(self._stop())

    def test_normales_beenden_ohne_sperre(self):
        self.login_member()
        self.client.post('/api/location/update', json={'tour_id': self.tid, 'lat': 53.4, 'lng': 9.8, 'accuracy': 8})
        d = self.client.post('/api/location/stop', json={'tour_id': self.tid}).get_json()
        self.assertEqual(d['hold_min'], 0)
        self.assertIsNone(self._stop().hold_until)

    def test_resume_im_browser_hebt_sperre_auf(self):
        self.login_member()
        db.session.add(M.LiveStop(tour_id=self.tid, user_id=self.mem.id, stopped_at=dt.datetime.utcnow(),
                                  hold_until=dt.datetime.utcnow() + dt.timedelta(minutes=30)))
        db.session.commit()
        r = self.client.post('/api/location/update', json={'tour_id': self.tid, 'lat': 53.4, 'lng': 9.8, 'accuracy': 8, 'resume': True})
        self.assertEqual(r.status_code, 200)
        self.assertIsNone(self._stop())


class ClientTest(unittest.TestCase):
    def setUp(self):
        with open(LIVE, encoding='utf-8') as f:
            self.js = f.read()

    def test_knopf_rot_und_antippbar_im_tracker_modus(self):
        self.assertIn("b.classList.toggle('btn-danger', sharing || trk);", self.js)
        self.assertIn("b.setAttribute('aria-disabled', 'false');", self.js)
        self.assertIn("trackerStopFrage();", self.js)

    def test_rueckfrage_und_abschluss(self):
        self.assertIn('Ja, abschließen', self.js)
        self.assertIn('Dienststatus ausschalten', self.js)
        self.assertIn('package=org.traccar.client', self.js)
        self.assertIn("' + hold + ' min lang keine neue Fahrt", self.js)
        self.assertNotIn('Tracker beendet? Fahrt jetzt abschließen', self.js)

    def test_build_stempel(self):
        self.assertGreaterEqual(appmod.APP_BUILD, '2026-11-13 ct')
