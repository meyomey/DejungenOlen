"""Build cy: „das Archiv soll auch einsehbar sein und eine einfache Rangliste für einfache User“.

Einfaches Menü: Start · Touren · Archiv · Rangliste · Mitglieder (untere Leiste: Start · Touren · Archiv ·
Rangliste · Profil). Archiv: Download-/CSV-/GPX-ZIP-Knöpfe `ue-weg`. Rangliste einfach: zwei schlichte
Listen (dieses Jahr, alle Jahre) ohne Tabs/Podest/Abzeichen; Komplett-Ansicht unverändert.
"""
import unittest

from tests.base import AppTestCase, appmod, db
import models as M


class ArchivRanglisteEinfachTest(AppTestCase):
    def setUp(self):
        super().setUp()
        for u in M.User.query.all():
            u.ui_mode = None
        db.session.commit()

    def test_build(self):
        self.assertGreaterEqual(appmod.APP_BUILD, '2026-11-13 cy')

    def test_menue_einfach_hat_archiv_und_rangliste(self):
        self.login_member()
        h = self.client.get('/').get_data(as_text=True)
        self.assertIn('<span class="nav-label">Archiv</span>', h)
        self.assertIn('<span class="nav-label">Rangliste</span>', h)
        self.assertIn('<span>Rangliste</span>', h)            # untere Leiste
        self.assertNotIn('<span class="nav-label">Gastro</span>', h)

    def test_archiv_einfach_ohne_downloads(self):
        self.login_admin()
        h = self.client.get('/archiv').get_data(as_text=True)
        self.assertEqual(self.client.get('/archiv').status_code, 200)
        self.assertIn('btn-outline-djo ue-weg">', h)           # CSV (Admin) markiert
        if 'GPX-Track herunterladen' in h:
            self.assertIn('ue-weg" title="GPX-Track herunterladen"', h)

    def test_rangliste_einfach(self):
        self.login_member()
        h = self.client.get('/rangliste').get_data(as_text=True)
        self.assertIn('Dieses Jahr', h)
        self.assertIn('Alle Jahre', h)
        self.assertNotIn('id="tab-km"', h)
        self.assertNotIn('id="panel-gesamt"', h)
        self.assertIn('🥇', h)                                  # mem hat eine bestätigte Fahrt (t_done)
        self.assertIn('(du)', h)

    def test_rangliste_komplett_unveraendert(self):
        self.login_member()
        self.client.post('/profil/ansicht', data={'mode': 'komplett'})
        h = self.client.get('/rangliste').get_data(as_text=True)
        self.assertIn('id="tab-km"', h)
        self.assertNotIn('∞ Alle Jahre', h)


if __name__ == '__main__':
    unittest.main()
