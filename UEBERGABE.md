# Übergabe – Stand Build `cy`

> **Zweck:** Diese Datei ist der Einstieg für einen frischen Chat. Sie beschreibt, wie in
> diesem Projekt gearbeitet wird, was zuletzt passiert ist und was als Nächstes ansteht.
> **Bei jedem neuen Build aktuell halten** (Abschnitt 3 und 6).
>
> Stand: 2026-11-12, Build `2026-11-13 cy`, Branch `arena/cf89d938-dejungenolen` (Fortsetzung von `arena/9599fe55-dejungenolen`),
> HEAD siehe `git log -1`, Arbeitsbaum sauber.

---

## 1. So wird hier gearbeitet (die wichtigste Regel)

Der Nutzer meldet einen Fehler per **Screenshot + einem Satz**. Der Ablauf ist immer:

1. **Am echten Code nachmessen** – nicht raten. Die Ursache wird im Quelltext belegt.
2. **Mit echten Daten nachstellen** – ein kleines Skript, das den Fehler *vorher* zeigt
   und *nachher* nicht mehr. Erst wenn der Fehler reproduzierbar ist, wird er behoben.
3. **Beheben** – möglichst klein, an der Ursache, nicht am Symptom.
4. **Gegenprobe** – der Fix darf nichts anderes kaputt machen (Randfälle mitprüfen).
5. **Tests** – `tests/test_build_<buchstabe>.py` anlegen, volle Suite grün.
6. **Dokumentieren** – `CHANGELOG.md` mit Ursache, Nachstellung, Vorher/Nachher-Tabelle.
7. **Ausliefern** – Build-Buchstabe hochzählen, Deploy-ZIPs bauen, prüfen, committen, pushen.
8. **Antworten auf Deutsch**, mit Zahlen belegt, ruhig und knapp.

Wichtig: **Meldungen wörtlich zitieren** und die Akzeptanzkriterien im Code prüfen, nicht
„gefühlt erledigen". Wenn eine Meldung mehrdeutig ist, erst messen – meist zeigt sich
dann, dass hinter dem Symptom zwei Ursachen stecken (so war es bei Build `ca`).

### Fachliche Schutzregeln (aus Fehlern gelernt)

- **Breite CSS-Selektoren sind tabu.** Ein `<style>`-Block in einem Template gilt für die
  *ganze* Seite. Regeln immer an eine Container-Klasse binden (`.format-wahl`), nie an
  `.row .col-4`. Ein Test prüft das.
- **Inline-`display: …` neben `d-none` ist verboten** (zweimal passiert). Ebenso Inline-
  `bottom` am Hinweiskasten – das bricht das Vollbild-Layout.
- **Globale Lockerungen meiden.** `.btn { white-space: nowrap; }` in `static/css/style.css`
  wird an vielen Stellen als Container genutzt – nicht anfassen.
- **`word-break: break-word` ist veraltet** – stattdessen `overflow-wrap: anywhere`.
- **ZIPs nie von Hand bauen.** Immer `make_deploy_zip.py` benutzen, sonst greift die
  Datums-Warnung nicht und ein falscher Build-Stempel rutscht durch (ist passiert).
- **Build-Stempel = tatsächliches Datum des Baus.** Der Nutzer hat das ausdrücklich
  verlangt („Wir haben den 12.11."). `DatumTest` in `tests/test_build_bz.py` prüft:
  Build-Datum ≤ heute und ≥ heute − 2 Tage, Format `^\d{4}-\d{2}-\d{2} [a-z]{2}$`.
- **`AppTestCase` hat kein `self.app`** – `from tests.base import app` benutzen.
- **Nach Template-Änderungen** den Dev-Server neu starten (`stop_process` + `start_process`).

### Umgebung

```bash
cd /home/user/DejungenOlen
.venv/bin/python -m unittest discover -s tests -q      # volle Suite, ~115 s
.venv/bin/python -m unittest tests.test_build_cy -q    # nur ein Build
.venv/bin/python -m pyflakes app.py tests/             # Lint
```

- Python 3.11, Flask, Pillow, pyflakes im `.venv`; Node v22 (nur für jsdom-Proben).
- Tests importieren `tests.base`, das `DATABASE_URL` und alle Upload-Ordner auf ein
  Temp-Verzeichnis umbiegt – die echte DB wird **nie** angefasst.
- `ffmpeg` ist gitignored (77 MB) und liegt nur lokal/auf dem Server.

---

## 2. Was das Projekt ist

Selbst gehostete Web-App für eine Fahrradgruppe: Flask + SQLite + Leaflet, Multi-Tenancy
(mehrere Gruppen pro Installation). Live: `djo.wulmstorf.net`.

Kernbereiche: Touren (mit/ohne Termin, RSVP, Gäste, Einkehr-Stopps), GPX-Tracks,
Fotos, **Video-Export** (serverseitig mit ffmpeg – darum ging es zuletzt fast immer),
Live-Tracking, Gastronomie-Datenbank (mit OSM-Import), Rangliste/Badges, Push/Telegram.

**Der Video-Export ist der Schauplatz der letzten Builds.** `tour_video_render` in
`app.py` (ab Zeile ~3445) ist eine große Route, die viele verschachtelte Zeichen-Funktionen
enthält (`make_title_frame`, `_avatar_row_layer`, `build_gastro_frames`,
`build_track_frames`, `_draw_stats_canvas`, …). Diese Closures greifen auf lokale Variablen
der Route zu (`W`, `H`, `SAFE`, `photos`, `logo_rgba`, `tmpdir`, `fps`). Das erschwert das
isolierte Testen: Will man eine dieser Funktionen einzeln rendern, muss man sie per AST aus
`app.py` schneiden und die Closure-Variablen selbst bereitstellen. **Genau das ist der
schnellste Weg, Bilder zu prüfen** – siehe Rezept in Abschnitt 5.

---

## 3. Stand jetzt: Build `2026-11-13 cy` (fertig, ausgeliefert)

### 3.0 Build `cy` – Einfach: Archiv + einfache Rangliste ✅
> Menü einfach: Start · Touren · Archiv · Rangliste · Mitglieder; untere Leiste Start · Touren · Archiv · Rangliste · Profil.
`rangliste.html`: `{% if ui_einfach %}` Makro `einfach_liste` (Jahr/Gesamt) … `{% else %}` alte Tabs `{% endif %}`.
Archiv-Downloads `ue-weg`. Tests, die Rangliste-Tabs prüfen, müssen vorher `POST /profil/ansicht mode=komplett`.

### 3.0q Build `cx` – Einfache Oberfläche, Schritt 4: Profil ✅ (Serie cu–cx komplett)
> `profil_edit.html`: Kalender-Abo + Tracker-App `ue-weg`; Häkchen `ui_komplett` im Formular → `profil_edit` POST setzt
`ui_mode`. Übersicht Einfach-Modus: `users.ui_mode` · `User.ui_einfach` · Context `ui_einfach` · `html.ui-einfach` ·
Regel `html.ui-einfach .ue-weg {display:none}` (base.html) · Routen `/profil/ansicht`, `/mitglieder/<id>/ansicht`.
Neue Elemente ausblenden = Klasse `ue-weg` setzen. Nichts mehr offen aus der Serie.

### 3.0p Build `cw` – Einfache Oberfläche, Schritt 3: Tourseite ✅
> Mechanismus: Klasse `ue-weg` (oder `data-ue="weg"`) + Regel in `base.html` (`html.ui-einfach .ue-weg {display:none}`).
In `touren/detail.html` markiert: Vorlesen, Karten-Ebenen-Knöpfe, GPX-Upload/-Download, Liste drucken, Fahrgemeinschaft,
Wetter-Verlauf, place-on-track, Videos. **Offen:** Schritt 4 Profil (`profil_edit.html`) – gleiche Technik.

### 3.0o Build `cv` – Einfache Oberfläche, Schritt 2: Live-Karte ✅
> Nur CSS (`html.ui-einfach …` am Ende des `<style>`-Blocks in `touren/live.html`): Pause, Alle, Bildschirm-an,
Stromspar, GPX-Download, ⓘ-Texte und `.live-info-grid` weg; Folgen/Vollbild 44 px. **Offen:** Schritt 3 Tourseite
(`touren/detail.html`), Schritt 4 Profil (`profil_edit.html`).

### 3.0n Build `cu` – Einfache Oberfläche, Schritt 1 ✅
> Standard **einfach** für alle (`users.ui_mode` NULL/einfach/komplett, `User.ui_einfach`, Context `ui_einfach`,
`html.ui-einfach`). `POST /profil/ansicht` (Toggle), `POST /mitglieder/<id>/ansicht` (Orga setzt Modus für andere).
Menü einfach: Start · Touren · Mitglieder; einfache Startseite in `index.html` (`{% if ui_einfach %}` … `{% else %}` altes Dashboard).
**Offen (Stand cu):** Schritt 2 Live-Karte einfach (`touren/live.html`), 3 Tourseite (`touren/detail.html`), 4 Profil (`profil_edit.html`).
Prinzip: nur Sichtbarkeit, nie Rechte.

### 3.0m Build `ct` – Fahrt beenden bei laufendem Tracker ✅
> Knopf im Tracker-Modus rot „⏹ Fahrt beenden · 📡 Tracker vor X min" → `trackerStopFrage()` →
`forceStopTracker()`. Server: `live_stops.hold_until` (+30 min, `TRACKER_HOLD_MIN`) sperrt neue
Traccar-Fahrt; resume hebt auf. Knopf-Klassen: `btn-danger` bei `sharing || trk`, kein `btn-info` mehr.

### 3.0l Build `cs` – Rückfrage „Traccar öffnen?" ✅
> Vor dem Browser-Start, wenn `TRACKER_SEEN_TXT` gesetzt: Traccar öffnen (Android-Intent) oder
trotzdem Browser (je Tour gemerkt). `startShare(force)` – Tests, die den Funktionskopf greifen,
brauchen `startShare(force)`.

### 3.0k Build `cr` – Push je Gerät sichtbar ✅
> „Desktop ja, Handy nein": Push ist je Gerät. Geräteliste im Profil (`push_subscriptions.label/
last_ok_at/last_error`), `/push/test` antwortet je Gerät, „dieses Gerät"-Markierung, Anmelde-Hinweis.

### 3.0j Build `cq` – Audit 10 + Doku ✅
> `docs/AUDIT_BERICHT.md` (Audit 10, Scope cg–cp): kein Befund im Code; Doku-Lücken (README, Profil
`#tracker`, diese Datei) geschlossen. Profil zeigt jetzt den Tracker-Status („letzter Punkt …").

### 3.0i Build `cp` – Traccar-Rückfall-Tour für Organisatoren ✅
> Live-Karte öffnen (Organisator, can_share) → `users.tracker_tour_id/_at`; `/api/traccar` nimmt sie,
wenn Tourtag ±1 nichts findet (12 h). Mitglieder: weiter nur per Termin.

### 3.0h Build `co` – Akku, valid, Höhe aus Traccar ✅
> `live_locations.batt/charging` (Liste/Tooltip „🔋 23 % ⚡", rot < 15 %, Eigenwarnung),
`valid=false` verworfen, `live_track_points.ele` → GPX `<ele>` + Spalte „Hm" (`_live_track_ascent`,
Schwelle 10 m). Offen (Vorschlag 4): `motion` für Pausenerkennung.

### 3.0g Build `cn` – Traccar-Neustart nach Siegel + Diagnose-Notiz ✅
> `TRACKER_NEUSTART_MIN` 10 → 2 (Siegel = Tracker war aus; jeder spätere Punkt = neue Fahrt).
`users.tracker_note` = Schicksal des letzten Punkts, sichtbar im Zuschauer-Hinweis der Live-Karte.
**Erster Blick bei „Traccar sendet, aber nichts passiert":** diese Notiz lesen.

### 3.0f Build `cm` – Traccar-Hinweis im Zuschauer-Zustand ✅
> `users.tracker_seen_at` (je ein Traccar-Punkt angekommen) → Live-Karte: „📡 Traccar ist eingerichtet
(zuletzt gesendet …): Dienst in der Traccar-App einschalten … Oder Fahrt starten". `_tracker_seen_txt()`.

### 3.0e Build `cl` – „Tracker läuft" obwohl beendet ✅
> Traccar meldet kein Ende → 15-min-Frist. Knopf „📡 Tracker-App · vor X min", Hinweis „gilt bis
HH:MM als aktiv", Link „Tracker beendet? Fahrt jetzt abschließen" → `/api/location/stop` `force=1`
(Siegel sofort; Nachzügler-Regeln aus cg greifen). Frist unverändert 15 min.

### 3.0d Build `ck` – Tourstrecke sichtbar ✅
> „in der live Karte ist er immer noch blau" – gemeint war die GPX-Tourstrecke, nicht die Live-Spur.
`TRACK_COLOR = '#C2185B'` (Magenta) + weißer Saum. Farbschema: Magenta Strecke · Orangerot eigene
Spur · Palette Mitfahrer. **Lehre:** „Track" kann beim Nutzer die Planstrecke meinen – Chip ohne km
= noch keine Live-Spur.

### 3.0c Build `cj` – eigene Spur sichtbar ✅
> „man kann den gefahrenen Track in blauer Farbe kaum erkennen" → `TRAIL_ME = '#FF3D00'`, 5 px/95 %,
weißer Saum (`trailCasing`) unter jeder Spur (live.html `addTrails`).

### 3.0b Build `ci` – „Tracker hat Vorfahrt" ✅

> „Wenn Traccar Client aktiv ist kann man trotzdem die Knöpfe drücken. Das muss entwirrt werden?"

Aktiv = `LiveLocation.tracker_at` < 15 min (`TRACKER_ACTIVE_S`, `_tracker_ago/_tracker_active`).
Dann: Server verwirft Browser-Punkte (`tracker: true`), „Beenden" setzt kein Siegel; Live-Karte
zeigt „📡 Tracker-App läuft" (`trackerAktiv/refreshTrackerUi` in live.html), Tourseite „Tracker
läuft". Rückfall nach 15 min Stille. (Feldtest am 12.11. bestanden.)

### 3.0a Build `cg` – Hintergrund-Tracking über Traccar Client ✅

> „Wird noch getrackt wenn Display aus ist oder eine andere App genutzt wird?" → nein (Browser-
> Grenze). „Hintergrund Tracking wäre schon gut zu haben" · „traccar client habe ich eh schon installiert"

`/api/traccar` (OsmAnd-Protokoll, `id` = `users.tracker_token`), Tour automatisch aus dem Datum
des Punktes (`_tracker_tour_for`), gleiche Aufzeichnung/Live-Karte, Beenden-Siegel: vor Ende
`late`, bis 10 min danach ignoriert, später neue Fahrt. Profil → Karte „Tracker-App" mit URL,
Token, Anleitung. **Speed kommt in Knoten** (×0,514444). Antwort bei bekanntem Token immer 200.
Feldtest am 12.11. bestanden (Fahrt Wulmstorf–Langwedel).

### 3.0z Build `cf` – Audit 9, sechs Lücken im Tracking ✅

> „Mache ein komplettes Audit, gibt es irgendwo Lücken in den Funktionen? Check auch ob das
> Tracken mit und ohne Stromsparmodus optimal funktioniert"

Bericht: `docs/AUDIT_BERICHT.md` (Audit 9, oben). Kern: Der Sendepfad aus `live.html` wurde
**unverändert** in Node gegen simulierte Fahrten laufen gelassen (beide Modi). Gefunden und
behoben: (1) Aussetzer-Filter maß Fix gegen *Sendung* → Normalmodus bei 1-s-GPS ab ~22 km/h
**1 Punkt auf 4 km** (jetzt `lastFixPos`); (2) Nachsenden nur 60 Punkte je Aufwachen (jetzt bis
leer, mehr Auslöser); (3) nach „Beenden" Puffer verloren (Server nimmt Punkte mit `at` vor dem
Ende als `late` ohne Standort); (4) 403/409 blockierte den Lauf (Punkt fliegt raus);
(5) Server-Dublettenfilter 3 s → 1 s, Nachzügler werden einsortiert; (6) `at=1e30` → 500.
Simulationsharness steht in `tests/test_build_cf.py` (HARNESS / NACHSEND) – wiederverwendbar.

### 3.1 Build `ce` – Wetter am Tourtag in Vorschau + MP4

> „Die Wetterinfo am Tourtag vermisse ich bei beiden, Vorschau und Video.“

**Befund:** Seite und Renderer riefen `_tour_day_weather(tour)` ohne Ersatz-Ort auf → ohne
Treffpunkt nie Wetter (Detailseite nimmt GPX-Start). **Fix:** `_video_weather(tour, gpx_points,
photos)` – Treffpunkt → GPX-Start → Foto-GPS → Gruppen-Standard; im Renderer nach dem
GPX-Parsen. Tests mit Open-Meteo-Attrappe (`mock.patch.object(appmod.http_requests, 'get')`).

### 3.1b Build `cd` – Browser-Vorschau = MP4

Seite bekommt dieselben Daten wie der Renderer (`_video_attending_users`, `_video_page_einkehr`,
`logo_url`); JS: `drawAvatarRow`, `drawLogoCentered`/`drawWatermark`, `drawGastroFrame`,
Einkehr-Marker. **Regel:** Wer eine MP4-Folie ändert, zieht `video.html` mit –
`tests/test_build_cd.py::VorschauSkriptTest` zeichnet die Folien mit Stub-Canvas in Node.

### 3.1a Build `cc` (davor) – WhatsApp-Einladung

Karte wechselt per Klick mit dem Mitglied (`.js-invite-pick`, Delegation), Senden-Link per
UA: mobil `wa.me`, PC `web.whatsapp.com/send`.

### 3.1b Build `cb` (davor, ausgeliefert) – Einkehr-Folie nur eingetragene Einkehr

`tour_video_render`: `_near_spots = _planned_einkehr_entries(...)`, kein `gastro_near_track`
im Video; Unterzeile „Unsere Einkehr auf dieser Tour“; Häkchen „Einkehr-Folie (eingetragene
Einkehr)“. Streckenfunde nur noch auf der Tour-Seite (Build u).

### 3.2 Stand `ca` (davor, ausgeliefert)

- Einkehr-Dublette (OSM-Import + Handanlage) → `_einkehr_merge_dedup`, durch `cb` in der
  Video-Route nicht mehr relevant.
- Gäste im Einstiegsbild: `_attending_users` = Mitglieder + Gäste, `make_title_frame`
  zeichnet Avatar-Zeile (`max_shown=12`, Umbruch ab 9).

### 3.3 Auslieferung

| | |
|---|---|
| `APP_VERSION` | `1.5.0` |
| `APP_BUILD` | `2026-11-13 cy` (app.py Z. 93) |
| Tests | `tests/test_build_cy.py` **5**, volle Suite **790 grün** (~140 s) |
| Pakete | `deploy/deploy_v1.5.0_2026-11-13ct_aenderungen.zip` · `…_komplett.zip` |
| Geprüft | Simulation vorher/nachher (Node, echter Template-Code), ZIP entpackt + Tests darin |

**Hinweis zur Paket-Probe:** Zwei Tests (`test_az_deploy_date_freshness`,
`test_n_ffmpeg_aus_git_aber_lokal_da`) schlagen im entpackten Paket an, weil sie
`make_deploy_zip.py` und `.gitignore` lesen – beides gehört nicht ins Serverpaket. Kein Fehler.

## 4. Offene Punkte (bewusst liegen gelassen)

Diese stehen im Kopf von `CHANGELOG.md` und wurden vom Nutzer **absichtlich** vertagt
(„erst fahren und schauen"):

- **Auto-Pause, Anfahren:** Die Aufzeichnung setzt erst ~27–30 m nach dem Losfahren wieder
  ein (18 km/h: 3 s · 11 km/h: 6 s · 7 km/h: 12 s · Schieben 4 km/h: 21 s). Kosmetik, kein
  Datenverlust. Fix wäre: Anker 25 → 10 m.
- **Auto-Pause, Stand-Punkte:** Im Stand werden weiter Punkte im 20-s-Takt gesendet → die
  Spur „knäuelt" bis ±20 m um den Pausenort. Kosmetik. Fix wäre: Stand-Punkte nur bei
  ≥ 5 m echter Bewegung.

Beides in `templates/…/live.html` (Pausen-Block), klein und unabhängig voneinander.
**Nur auf Zuruf machen** – der Nutzer wollte erst echte Fahrten abwarten.

**Traccar (Stand Audit 10, alle nur auf Zuruf):**
- `TRACKER_NEUSTART_MIN` 2 → 0 (der Nutzer fragte nach „Standort senden" sofort; Angebot steht).
- `TRACKER_ACTIVE_S` 15 min → 10 min (erst mit Feld-Erfahrung zu Pausen ohne Punkte).
- `motion` aus Traccar für die Pausenerkennung (Vorschlag 4 aus Build co).
- Akku-Warnung (`battCheckMe`) überschreibt den Tracker-Hinweis einmalig; könnte als Chip statt Status kommen.
- Organisator-Pin (cp) gilt auch für Touren weit in der Zukunft – entspricht der Browser-Regel, bewusst so.
- **Neu aus Audit 9 (Anmerkung, nicht geändert):** Bei normalverteiltem Stand-Rauschen σ = 12 m
  (Einkehr im Gebäude) erkennt die Simulation **keine** Pause – einzelne Fixe springen > 25 m
  und setzen den Anker zurück. Kostet keine Kilometer, gehört zum selben Pausen-Thema.

---

## 5. Rezepte (sparen viel Zeit)

### Ein Video-Standbild prüfen, ohne ein Video zu rendern

Die Zeichen-Funktionen sind Closures in `tour_video_render`. Per AST herausschneiden und
mit den nötigen Variablen in einen eigenen Namensraum legen:

```python
import ast, textwrap
src = open('app.py', encoding='utf-8').read()
lines = src.splitlines(keepends=True)
tree = ast.parse(src)
want = ['_pil_font', '_centered_text', '_logo_scaled', 'paste_watermark',
        '_avatar_row_layer', '_cover_photo_bg', 'make_title_frame', '_draw_weather_icon']
found = {n.name: n for n in ast.walk(tree)
         if isinstance(n, ast.FunctionDef) and n.name in want}
body = '\n\n'.join(''.join(lines[found[w].lineno-1:found[w].end_lineno]) for w in want)

ns = dict(os=os, _PIL=_PIL, _ID_MOD=_ID_MOD, app=app, W=1080, H=1920, SAFE=40, PIL_OK=True,
          _IFO=__import__('PIL.ImageFont', fromlist=['x']),
          _ILF=__import__('PIL.ImageFilter', fromlist=['x']),
          photos=[], logo_rgba=None, _group_name='x',
          __file__='/home/user/DejungenOlen/app.py')
exec(compile('def _inner():\n' + textwrap.indent(textwrap.dedent(body), '    ')
             + '\n    return locals()\n', '<f>', 'exec'), ns)
loc = ns['_inner']()
# dann loc['make_title_frame']('/tmp/x.jpg') aufrufen, mit ns['tour'], ns['_weather'], …
```

Häufige Stolpersteine dabei: `__file__`, `_IFO`, `_ILF`, `logo_rgba`, `photos`, `fps`,
`tmpdir`, `GASTRO_NEAR_M` müssen im Namensraum liegen. Danach das JPEG mit dem
Bild-Betrachter ansehen – **nicht** mit Zeichenbreiten schätzen (das ging schon schief).

Zum Testen echter Datenmodelle: eigenes SQLite in `/tmp`, `db.create_all()` +
`migrate_db()`, `app.config.update(SERVER_NAME='localhost', TESTING=True)` – sonst
scheitert `url_for` außerhalb eines Request-Kontexts.

### Deploy-Paket bauen und prüfen

```bash
git add -A && git commit -m "Build <xx>: …"
.venv/bin/python make_deploy_zip.py --since <letzter-build-commit>
.venv/bin/python make_deploy_zip.py --deployed      # LAST_DEPLOY.txt setzen
git add -A && git commit -m "deploy: Server-Stand auf Build … gesetzt"
git push origin arena/cf89d938-dejungenolen
```

Vorher **immer** prüfen: `APP_BUILD` trägt das heutige Datum. `make_deploy_zip.py` warnt
sonst. Probe: ZIP nach `/tmp` entpacken, App starten, Footer prüfen.

---

## 6. Als Nächstes

Traccar ist im Feld (12.11.: echte Fahrt Wulmstorf–Langwedel mit Tracker, Screenshots bestätigen
Vorfahrtsknopf, Spurfarben, Notiz). Offen ist nur, was der Nutzer meldet – zuerst immer die
**Tracker-Notiz** lesen (Live-Karte Zuschauer-Hinweis oder Profil `#tracker`, Status-Zeile).
Hinweis: `origin/main` auf GitHub steht noch auf Build `af` (15.10.) – alle neueren Builds
liegen nur auf den Arena-Branches; `main` nur auf Zuruf nachziehen.

Wenn eine neue Meldung kommt:
1. Wörtlich zitieren, Akzeptanz im Code prüfen.
2. Nachstellen (Skript, das den Fehler zeigt).
3. Beheben, Gegenprobe, Tests, CHANGELOG.
4. Buchstabe hochzählen: nach `cy` kommt `cz`, `da`, … (immer Kleinbuchstaben, `z` → `aa`).
5. `APP_BUILD` auf das **heutige** Datum + neuen Buchstaben setzen.
6. Deploy-Pakete, Probe, Commit, Push.
7. **Diese Datei aktualisieren** (Abschnitt 3, 4 und 6).

---

## 7. Projekt-Landkarte (wo was liegt)

| Datei / Bereich | Inhalt |
|---|---|
| `app.py` (12.474 Zeilen) | fast alles: Routen, Video-Export, GPX, Gastro, Push |
| ↳ `tour_video_render` ~3445 | die große Video-Route mit allen Zeichen-Closures |
| ↳ `_avatar_row_layer` 3976 | Avatar-Zeile (Kreise + Namen), `max_shown`, Umbruch |
| ↳ `make_title_frame` 4082 | Einstiegsbild (Titel, Datum, Wetter, **Avatare**) |
| ↳ `build_gastro_frames` ~4341 | Folie „Einkehr unterwegs" – seit `cb` nur eingetragene Einkehren |
| ↳ `_attending_users` 4814 | Mitglieder **+ Gäste**, deutsch sortiert |
| ↳ `_planned_einkehr_entries` 8910 | geplante Stopps als Folien-Einträge (inkl. Freitext) |
| ↳ `_einkehr_merge_dedup` ~8958 | entdoppelt geplante Stopps ↔ Streckenfunde (seit `cb` von der Video-Route nicht mehr genutzt) |
| ↳ `gastro_near_track` 1990 | Gastro-Einträge ≤ `GASTRO_NEAR_M` neben dem Track |
| ↳ `_gastro_match_known` 6972 | Vorbild für die Duplikat-Regel (25 m / 100 m / osm_id) |
| ↳ `tour_headcount` 8279 | Mitglieder **+ Gäste** – die verbindliche Kopfzahl |
| ↳ `_de_name_key` 7260 | Telefonbuch-Sortierung (Ä→A, Ö→O, Ü→U, ß→ss) |
| ↳ `traccar_push` ~5986 | `/api/traccar` (OsmAnd): Token → Nutzer, Zeit, Tour (`_tracker_tour_for` Tourtag ±1, Rückfall `_tracker_pinned_tour`), Siegel-Regeln, `_note()` = `users.tracker_note` |
| ↳ `TRACKER_*` ~5646/5895–5923 | `ACTIVE_S` 15 min (Vorfahrt), `MAX_ALTER_H` 12, `NEUSTART_MIN` 2, `HOLD_MIN` 30 (ct), `TOUR_PIN_H` 12 |
| ↳ `location_update` / `location_stop` ~5736/5855 | Browser-Sendepfad; bei aktivem Tracker `recorded:false, tracker:true` bzw. kein Siegel (außer `force=1`) |
| ↳ `_live_locations_payload` ~5621 | Standorte inkl. `tracker_ago`, `batt`, `charging` |
| ↳ `_live_track_ascent` ~5482 | Höhenmeter (Schwelle 10 m) aus `live_track_points.ele` |
| `templates/touren/live.html` | Live-Karte: Farben `TRACK_COLOR` (Strecke, magenta) / `TRAIL_ME` (eigene Spur, orangerot) ~802/984; Tracker-Block `trackerAktiv`/`refreshTrackerUi`/`trackerStatusHtml`/`trackerIdleHtml`/`forceStopTracker` ~1160–1230; Akku `battTxt`/`battCheckMe` ~866 |
| `templates/profil_edit.html` `#tracker` | Server-URL, Token, Anleitung, **Status + Regeln (cq)**; Push-Karte mit Geräteliste (cr), `send_push`/`_push_mark`/`push_test` ~440/10413 |
| `models.py` | `Tour` (inkl. `gastro_spot_id`, `einkehr2/3_*`), `TourGuest`, `TourParticipant`, `GastroSpot`; `User.tracker_token/_seen_at/_note/_tour_id/_tour_at`; `LiveLocation.tracker_at/batt/charging`; `LiveTrackPoint.ele` |
| `templates/admin/dashboard.html` | Admin-Dashboard; WhatsApp-Einladungskarte + Liste (Build cc) |
| `templates/touren/video.html` | Video-Seite: Format-Auswahl (`.format-wahl`, Build bz) + JS-Vorschau (seit `cd` paritätisch zum MP4: `drawAvatarRow`, `drawGastroFrame`, Logo) |
| ↳ `_video_attending_users` / `_video_page_einkehr` / `_video_weather` | gemeinsame Daten für Seite und Renderer (Build cd/ce) |
| ↳ `_tour_day_weather` ~2081 | Open-Meteo (Prognose/Archiv), braucht lat/lng; Cache `tours.weather_json` |
| `static/css/style.css` | globales CSS – `.btn { white-space: nowrap; }` Z. 650 **nicht** anfassen |
| `tests/base.py` | `AppTestCase`, Seed-Daten, Attrappen für Netz-Zugriffe |
| `tests/test_build_*.py` | ein Testpaket pro Build; `test_build_ag.py` ist das große Sammelpaket |
| `make_deploy_zip.py` | baut beide ZIPs, warnt bei veraltetem Build-Datum, setzt `LAST_DEPLOY.txt` |
| `deploy/` | aktuelle ZIPs + `LAST_DEPLOY.txt` (nur der aktuelle Build bleibt liegen) |
| `CHANGELOG.md` | je Build: Meldung, Ursache, Nachstellung, Vorher/Nachher |

### Build-Historie (neueste zuerst)

| Build | Datum | Thema |
|---|---|---|
| `ct` | 2026-11-13 | Fahrt beenden bei laufendem Tracker: roter Knopf, Rückfrage, 30-min-Sperre (`hold_until`) |
| `cs` | 2026-11-13 | Live-Karte: Rückfrage „Traccar öffnen / trotzdem Browser" vor dem Start, wenn Traccar eingerichtet |
| `cr` | 2026-11-13 | Push je Gerät: Geräteliste im Profil, Testnachricht-Ergebnis je Gerät |
| `cq` | 2026-11-13 | Audit 10 (cg–cp): kein Code-Befund; README/Profil/UEBERGABE nachgezogen; Profil zeigt Tracker-Status |
| `cp` | 2026-11-12 | Traccar-Rückfall-Tour: Organisator öffnet Live-Karte → 12 h Ziel, auch ohne Termin |
| `co` | 2026-11-12 | Traccar: Akku in Liste/Tooltip, `valid=false` verworfen, Höhe → GPX/Hm |
| `cn` | 2026-11-12 | Neustart-Frist 2 min; `users.tracker_note` (Schicksal des letzten Traccar-Punkts) |
| `cm` | 2026-11-12 | `users.tracker_seen_at`; Live-Karte nennt Traccar im Zuschauer-Zustand |
| `cl` | 2026-11-12 | Tracker-Knopf mit „vor X min", Link „Fahrt jetzt abschließen" (`force=1`) |
| `ck` | 2026-11-12 | Tourstrecke (GPX) magenta mit weißem Saum – das war die „blaue" Linie |
| `cj` | 2026-11-12 | Eigene Spur orangerot mit weißem Saum (war blau, auf Radkarte unsichtbar) |
| `ci` | 2026-11-12 | „Tracker hat Vorfahrt": Browser-Punkte/Beenden bei aktivem Tracker, Knöpfe wechseln |
| `ch` | 2026-11-12 | Traccar-Anleitung an neue App-Version angepasst (Entfernung 10 m statt Frequenz) |
| `cg` | 2026-11-12 | Hintergrund-Tracking: `/api/traccar` für Traccar Client, Profilkarte mit Token |
| `cf` | 2026-11-12 | Audit 9: sechs Tracking-Lücken (Aussetzer-Filter, Nachsenden, Beenden, 409-Blockade, 3-s-Filter, at-500) |
| `ce` | 2026-11-12 | Wetter am Tourtag in Vorschau + MP4 (Ersatz-Ort: GPX-Start/Foto/Gruppe) |
| `cd` | 2026-11-12 | Browser-Vorschau = MP4 (Avatare, Logo, Einkehr-Folie/-Marker) |
| `cc` | 2026-11-12 | WhatsApp-Einladung: Karte wechselt mit Mitglied, PC → WhatsApp Web |
| `cb` | 2026-11-12 | Einkehr-Folie nur noch eingetragene Einkehr (keine Streckenfunde im Video) |
| `ca` | 2026-11-12 | Einkehr doppelt im Video · Gäste fehlen im Einstiegsbild |
| `bz` | 2026-11-12 | Format-Kacheln im Video-Export: Text lief in Nachbarkacheln |
| `by` | 2026-11-11 | (siehe CHANGELOG) |
| `bx` | 2026-11-11 | (siehe CHANGELOG) |
| `bw` | 2026-11-11 | (siehe CHANGELOG) |
| `bv` | 2026-11-11 | Auto-Pause untersucht → bewusst vertagt |
| `bk`–`bu` | 2026-11-09 | siehe CHANGELOG |

---

## 8. Text zum Einfügen in den neuen Chat

> Wir machen mit der App „DejungenOlen" weiter. Lies bitte zuerst `UEBERGABE.md` im
> Projektordner – dort steht der komplette Stand. Kurzfassung: Build `2026-11-13 ct` ist
> fertig und ausgeliefert (Traccar-Hintergrund-Tracking komplett, Audit 10 ohne Code-Befund), Arbeitsbaum
> sauber, alle 768 Tests grün. Arbeite weiter wie dort beschrieben: Meldung wörtlich
> nehmen, am echten Code nachmessen, mit echten Daten nachstellen, beheben, Gegenprobe,
> Tests, CHANGELOG, neuer Build-Buchstabe (nach `ct` kommt `cu`), Deploy-Pakete, Push.
