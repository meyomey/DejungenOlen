"""Build cx: Einfache Oberfläche, Schritt 4 – Profil.

Ausgeblendet (`ue-weg`): Kalender-Abo, Tracker-App. Neu: Häkchen „🧰 Alle Funktionen anzeigen“ im
Profil-Formular (speichert `ui_mode`), damit Einsteiger den Weg zur Komplett-Ansicht finden.
Bleiben: Profilbild, Name, Notfallkontakt, Fahrrad, Große Schrift, Passwort, Benachrichtigungen.
"""
import unittest

from tests.base import AppTestCase, appmod, db
import models as M


class ProfilEinfachTest(AppTestCase):
    def setUp(self):
        super().setUp()
        for u in M.User.query.all():
            u.ui_mode = None
        db.session.commit()

    def test_build(self):
        self.assertGreaterEqual(appmod.APP_BUILD, '2026-11-13 cx')

    def test_markierungen(self):
        self.login_member()
        h = self.client.get('/profil/bearbeiten').get_data(as_text=True)
        self.assertIn('class="card mb-3 ue-weg" id="kalender"', h)
        self.assertIn('class="card mb-3 ue-weg" id="tracker"', h)
        self.assertIn('id="notfall"', h)
        self.assertNotIn('ue-weg" id="notfall"', h)
        self.assertIn('id="push-toggle-btn"', h)
        self.assertIn('name="ui_komplett"', h)
        self.assertNotIn('id="ui_komplett" checked', h)      # Standard einfach → Häkchen aus

    def test_haekchen_speichert_modus(self):
        self.login_member()
        u = db.session.get(M.User, self.mem.id)
        form = dict(name=u.name, bicycle_type=u.bicycle_type or 'trekking', ui_komplett='on')
        self.client.post('/profil/bearbeiten', data=form)
        self.assertEqual(db.session.get(M.User, self.mem.id).ui_mode, 'komplett')
        h = self.client.get('/profil/bearbeiten').get_data(as_text=True)
        self.assertIn('id="ui_komplett" checked', h)
        self.assertNotIn('ui-einfach"', h.split('<head>')[0])
        form.pop('ui_komplett')
        self.client.post('/profil/bearbeiten', data=form)
        self.assertEqual(db.session.get(M.User, self.mem.id).ui_mode, 'einfach')


if __name__ == '__main__':
    unittest.main()
