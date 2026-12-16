"""Build cv: Einfache Oberfläche, Schritt 2 – Live-Karte.

Nur Sichtbarkeit (CSS über `html.ui-einfach`), keine Rechte: auf der Karte bleiben Folgen + Vollbild,
unten Fahrt starten/beenden + Foto. Pause, Alle, Bildschirm-an, Stromspar, GPX-Download und das
Kleingedruckte sind ausgeblendet. In der Komplett-Ansicht ändert sich nichts.
"""
import unittest

from tests.base import AppTestCase, appmod, db
import models as M


class LiveEinfachTest(AppTestCase):
    def setUp(self):
        super().setUp()
        for u in M.User.query.all():
            u.ui_mode = None
        db.session.commit()

    def _live(self):
        return self.client.get(f'/touren/{self.t_plan.id}/live').get_data(as_text=True)

    def test_build(self):
        self.assertGreaterEqual(appmod.APP_BUILD, '2026-11-13 cv')

    def test_regeln_vorhanden_und_elemente_bleiben(self):
        self.login_org()
        h = self._live()
        self.assertIn('class="ui-einfach"', h.replace('big-text ', ''))
        # Regeln blenden aus, die Knöpfe selbst bleiben im DOM (ein Code, kein Rechte-Unterschied)
        for sel in ('html.ui-einfach #btn-all', 'html.ui-einfach #btn-wake', 'html.ui-einfach #btn-saver',
                    'html.ui-einfach #btn-pause', 'html.ui-einfach .rec-info-btn', 'html.ui-einfach .live-info-grid'):
            self.assertIn(sel, h, sel)
        for el in ('id="btn-share"', 'id="btn-photo"', 'id="btn-follow"', 'id="btn-fs"', 'id="btn-pause"'):
            self.assertIn(el, h, el)
        # Folgen/Vollbild größer in der einfachen Ansicht
        self.assertIn('html.ui-einfach #live-tools .lt-btn { width: 44px; height: 44px; }', h)

    def test_komplett_ohne_klasse(self):
        self.login_org()
        self.client.post('/profil/ansicht', data={'mode': 'komplett'})
        h = self._live()
        self.assertNotIn('ui-einfach"', h.split('<head>')[0])

    def test_gpx_link_selektor_trifft_download_nicht_tourseite(self):
        self.login_org()
        h = self._live()
        self.assertIn('/live/aufzeichnung.gpx', h)             # Download-Link (wird ausgeblendet)
        self.assertIn('a[href*="/aufzeichnung"]', h)           # Selektor trifft nur den Download …
        self.assertIn('#live-aufzeichnung', h)                  # … nicht den Anker zur Tourseite


if __name__ == '__main__':
    unittest.main()
