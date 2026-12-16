"""Build cu: Einfache Oberfläche (Schritt 1 – Schalter, Menü, Startseite).

Der Nutzer: „Für einige User ist die Oberfläche und Bedienung zu kompliziert … eine Experten Oberfläche
und … eine Basic Oberfläche." Entscheidungen: Standard für alle = einfach; Organisatoren dürfen den
Modus für andere setzen. EIN Code: `ui_einfach` blendet aus.
"""
import unittest

from tests.base import AppTestCase, appmod, db
import models as M


class UiModeTest(AppTestCase):
    def setUp(self):
        super().setUp()
        for u in M.User.query.all():
            u.ui_mode = None
        db.session.commit()

    def test_standard_ist_einfach(self):
        self.assertTrue(db.session.get(M.User, self.mem.id).ui_einfach)
        self.login_member()
        html = self.client.get('/').get_data(as_text=True)
        self.assertIn('class="ui-einfach"', html.replace('class="big-text ui-einfach"', 'class="ui-einfach"'))
        self.assertIn('Alle Funktionen', html)                 # Umschalter im Konto-Menü
        self.assertNotIn('>Gastro<', html.replace('</span>', '<'))   # kein Gastro-Menüpunkt (Archiv seit cy wieder da)
        self.assertNotIn("url_for('gastro_list')", html)
        # einfache Startseite: je nach Zusage-Stand „Ich fahre mit“ oder „Du bist dabei“
        self.assertTrue('Ich fahre mit' in html or 'Du bist dabei' in html, html[:300])
        self.assertNotIn('hero-banner-v2', html)

    def test_umschalten_auf_komplett(self):
        self.login_member()
        r = self.client.post('/profil/ansicht', data={}, headers={'Referer': 'http://localhost/touren'})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers['Location'].endswith('/touren'))
        self.assertEqual(db.session.get(M.User, self.mem.id).ui_mode, 'komplett')
        html = self.client.get('/').get_data(as_text=True)
        self.assertNotIn('ui-einfach"', html)
        self.assertIn('Einfache Ansicht', html)
        self.assertIn('hero-banner-v2', html)
        self.assertIn('Archiv', html)
        # zurück
        self.client.post('/profil/ansicht', data={'mode': 'einfach'})
        self.assertEqual(db.session.get(M.User, self.mem.id).ui_mode, 'einfach')
        self.assertEqual(self.client.post('/profil/ansicht', data={'mode': 'x'}).status_code, 400)

    def test_einfache_startseite_zusage_und_fahren(self):
        import datetime as dt
        t = db.session.get(M.Tour, self.t_plan.id)
        t.tour_date = dt.date.today()
        db.session.commit()
        self.login_member()
        html = self.client.get('/').get_data(as_text=True)
        self.assertIn('Heute', html)
        self.assertIn('🚴 Fahren', html)
        self.assertIn(f'/touren/{t.id}/live?share=1', html)
        self.client.post(f'/touren/{t.id}/rsvp', data={'status': 'attending'})
        html = self.client.get('/').get_data(as_text=True)
        self.assertIn('Du bist dabei', html)
        self.assertIn('Doch nicht', html)

    def test_organisator_setzt_modus_fuer_mitglied(self):
        self.login_org()
        html = self.client.get('/mitglieder').get_data(as_text=True)
        self.assertIn('→ alle Funktionen', html)
        r = self.client.post(f'/mitglieder/{self.mem.id}/ansicht', data={'mode': 'komplett'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(db.session.get(M.User, self.mem.id).ui_mode, 'komplett')
        html = self.client.get('/mitglieder').get_data(as_text=True)
        self.assertIn('→ einfach', html)
        # Mitglied darf nicht; fremde Gruppe 404
        self.login_member()
        self.assertEqual(self.client.post(f'/mitglieder/{self.org.id}/ansicht', data={'mode': 'einfach'}).status_code, 403)
        self.assertNotIn('Ansicht:', self.client.get('/mitglieder').get_data(as_text=True))
        self.login_org()
        self.assertEqual(self.client.post(f'/mitglieder/{self.fremd.id}/ansicht', data={'mode': 'einfach'}).status_code, 404)

    def test_organisator_sieht_neue_tour_und_admin_im_einfachen_menue(self):
        self.login_org()
        html = self.client.get('/').get_data(as_text=True)
        self.assertIn('Neue Tour', html)
        self.login_admin()
        html = self.client.get('/').get_data(as_text=True)
        self.assertIn('>Admin<', html.replace('</span>', '<'))

    def test_build_stempel(self):
        self.assertGreaterEqual(appmod.APP_BUILD, '2026-11-13 cu')
