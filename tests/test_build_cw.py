"""Build cw: Einfache Oberfläche, Schritt 3 – Tourseite.

Allgemeiner Mechanismus in base.html: `html.ui-einfach .ue-weg` / `[data-ue="weg"]` → display:none.
Auf der Tourseite markiert: Vorlesen, Karten-Ebenen (OSM/Rad/Satellit/Höhe/Fotos/Gastro/OSM-Gastro),
GPX-Upload, GPX/ZIP-Download, Teilnehmerliste drucken, Fahrgemeinschaften, Wetter-Verlauf,
„Fotos auf Track platzieren“, Videos. Es bleiben: Fahren, Anmeldung, Karte (+Vollbild/Live),
Beschreibung, Treffpunkt, Teilnehmer, Wetter, Live-Aufzeichnung, Fotos, Kommentare.
"""
import unittest

from tests.base import AppTestCase, appmod, db
import models as M


class TourseiteEinfachTest(AppTestCase):
    def setUp(self):
        super().setUp()
        for u in M.User.query.all():
            u.ui_mode = None
        db.session.commit()

    def test_build(self):
        self.assertGreaterEqual(appmod.APP_BUILD, '2026-11-13 cw')

    def test_regel_in_base(self):
        self.login_member()
        h = self.client.get('/touren').get_data(as_text=True)
        self.assertIn('html.ui-einfach .ue-weg, html.ui-einfach [data-ue="weg"] { display: none !important; }', h)

    def test_markierungen_auf_tourseite(self):
        self.login_org()
        h = self.client.get(f'/touren/{self.t_plan.id}').get_data(as_text=True)
        self.assertIn('ue-weg" id="btn-read-aloud"', h)
        for bid in ('btn-osm', 'btn-cyc', 'btn-sat', 'btn-elev', 'btn-photos', 'btn-gastro', 'btn-osm-gastro'):
            if f'id="{bid}"' in h:                       # Fotos/Gastro-Knöpfe gibt es nur mit Daten
                self.assertIn(f'ue-weg" id="{bid}"', h, bid)
        self.assertIn('ue-weg" id="btn-elev"', h)        # t_plan hat einen Track
        h2 = self.client.get(f'/touren/{self.t_open.id}').get_data(as_text=True)   # ohne Track → Upload-Feld
        if 'id="gpx-form"' in h2:
            self.assertIn('<form id="gpx-form" class="ue-weg"', h2)
        self.assertIn('class="card mb-3 ue-weg" id="fahrgemeinschaft"', h)
        self.assertIn('id="verlauf-btn" data-ue="weg"', h)
        # bleibt sichtbar (keine Markierung)
        self.assertIn('id="fs-btn"', h)
        self.assertIn('id="live-btn"', h)
        self.assertIn('id="teilnehmer"', h)
        self.assertNotIn('ue-weg" id="teilnehmer"', h)
        self.assertIn('id="kommentare"', h)
        self.assertNotIn('ue-weg" id="kommentare"', h)

    def test_komplett_unveraendert_im_dom(self):
        """Komplett-Ansicht: gleiche Elemente, nur ohne html-Klasse – die Regel greift dann nicht."""
        self.login_org()
        self.client.post('/profil/ansicht', data={'mode': 'komplett'})
        h = self.client.get(f'/touren/{self.t_plan.id}').get_data(as_text=True)
        self.assertNotIn('ui-einfach"', h.split('<head>')[0])
        self.assertIn('id="fahrgemeinschaft"', h)


if __name__ == '__main__':
    unittest.main()
