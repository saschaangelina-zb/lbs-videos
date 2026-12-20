# Last Ball Standing – Erkenntnisse (Wochenauswertung, neueste zuerst)

## 2026-12-20 – Wochenauswertung (Slots 13.12. 21 Uhr bis 20.12. 12 Uhr, 14 Slots)
Zahlen (Buffer, Stand 19./20.12.; 19./20.12. erst teilweise gemessen):
- TikTok: 3'115 Views / 14 Posts (Ø 222), 35 Likes, 3 Kommentare, 1 Share, Ø Wiedergabe 7.0 s. Vorwoche 4'462 / 15 (Ø 297, 6.1 s) → −30 %.
  Delle 15.–17.12.: 5 Videos nur 66–95 Views (Ring und Spiele gleich) → Konto-/Plattform-Effekt, nicht Inhalt. Peglas hatte ab 15.12. denselben Einbruch. Ab 17.12. wieder ~260.
- YouTube: 3'492 Views / 7 Posts (Ø 499), 12 Likes, 0 Kommentare. Vorwoche 16'209 / 15 (Ø 1'081) → −78 %.
  Gründe: nur noch 1 Upload/Tag (Limit) und 2 Plinko-Shorts mit 0 Views (16.12. jS4Mm-RGh28 nach 3 Tagen, 18.12. nach 1 Tag) – wie «music» am 10.12. (16 Views) und Nomi Tag 8 (34): YouTube spielt einzelne Shorts gar nicht aus. Sascha soll im YouTube Studio prüfen (Einschränkung/Verarbeitung?).
- Top (gesamt): plinko 14.12. 1'343 (YT 1'111), zodiac_b 13.12. 1'267 (TT 693, aber nur 3.5 s), ocean 17.12. 1'125 (TT 7 Likes). Flop: maze 15.12. 66 (nur TT, YT error), plinko 16.12. 78 (+ YT 0), flowers 15.12. 966 (TT 79).
- Spielarten (2 Wochen, TikTok Ø Views / Ø Wiedergabe; YouTube): Maze 295 / 7.4 s (YT 1'201, 1'018); Plinko 247 / 6.8 s (YT 1'108, 1'400, 1'111, 0, 0); Flaggen-Ring 244 / 6.3 s (YT Ø 1'290); Emoji-Ring 261 / 6.1 s (YT Ø ~1'000).
  → Experiment LBS 2.0 (Hypothese: Spiele > Ring) nach 12 Spiel-Videos: neutral. Maze leicht vorne, Plinko leicht hinten; Kommentare trotz «Comment your country» nicht mehr (TT 3, YT 0 in der Woche). Sascha hat am 19.12. «nur Länder, Rotation Plinko → Maze → Ring» festgelegt.
- Experiment «erster Rauswurf ≤ 1 s» (Ring, ab 13.12.): TT-Wiedergabe der Ring-Videos 6.6–7.8 s (Ø 7.1 ohne zodiac_b 3.5 s) statt 6.2 s → Hypothese (≥ 7 s) erfüllt, aber Tage mit wenig Views heben die Wiedergabe (kleineres, interessierteres Publikum). Bleibt.
- Rundenlänge: Plinko erster Rauswurf ~4.0 s (alle 7), Maze 1.7 s – Maze hat die bessere Wiedergabe → Plinko-Experiment unten.
- Melodien/Hintergründe: Ring nur noch mit Flaggen; stars (dinos, breakfast, drinks) TT 6.9–7.8 s, bokeh (zodiac_b, flowers, ocean) 3.5–7.2 s → bokeh weiter schwächster, dünne Basis.
- Posting-Zeiten TikTok: 12 Uhr Ø 186 (Median 243), 21 Uhr Ø 259 (Median 232) – Delle verzerrt, kein klarer Unterschied → 12/21 bleiben. YouTube nur noch 21 Uhr.
- Kommentare: Texte über Buffer nicht abrufbar (YouTube-Seite braucht Freigabe). 3 TT-Kommentare (dinos 2, plinko 20.12. 1), YouTube 0.

Zuverlässigkeit: TikTok 14/14 pünktlich (1–3 Min.). YouTube 7 gesendet: 3 pünktlich (14., 15., 16.12.), 4 zu spät (13.12. +22, 17.12. +15, 18.12. +20, 19.12. +25 Min.), 1 Fehler (15.12. 12 Uhr «daily posting limit», 2 Nachhol-Versuche, liegt als error), 6× bewusst ausgelassen (12-Uhr-Slots). Keine Kanal-Trennung, alle Aufgaben-Läufe «succeeded».
- Ursache: Limit ist seit 15.12. 1 Upload / rollende 24 h. Die Läufe planten YouTube auf «letzter Upload + 24 h + ~5 Min.» → Drift +5 Min./Tag (21:05 → 21:25), gen/yt_due.py rechnete noch mit 2/24 h.
- Behebung: yt_due.py neu (Limit 1/24 h, nur 21-Uhr-Slot, letzter Upload + 24 h + 30 s → Drift ~1 Min./Tag; ab > 10 Min. Verspätung 1 Tag YouTube auslassen, dann wieder 21:00). Heute Abend greift das zum ersten Mal: YouTube 20.12. ausgelassen, ab 21.12. 21:00. RUNBOOK angepasst.

### Änderungen ab 2026-12-20
1. Experiment Plinko-Hook: Runde 1 läuft 1.6× schneller (games/plinko.py SPEED1) → erster Rauswurf ~2.6 s statt ~4 s. Hypothese: Plinko-TT-Wiedergabe ≥ 7.4 s und Views auf Maze-Niveau (~295). Messen an Plinko-Videos ab 21.12. (first_out im Log).
2. Neue Flaggen-Themen für den Ring: xmasmarkets (saisonal), bigpop (bevölkerungsreichste), tricolor (Dreifarbige), sunny. Bringen auch neue Länder in die Spiele (NGA, MEX, ROU …). Saudi-Flagge bewusst nicht verwendet (Glaubensbekenntnis auf einem Ball, der «OUT» geht). Kein Thema entfernt (keines mit 3 schwachen Läufen; Emoji-Themen ruhen ohnehin).

## Kanal-Vergleich (2026-12-20)
- TikTok-Plateau überall: LBS ~230–290, Peglas ~250 (seit 15.12., −55 %), Tiny Kingdoms 210–250, Nomi ~75. Alle Kanäle hatten Mitte Dezember eine Delle → Plattform-/Saison-Effekt; Inhalte allein brechen das Plateau nicht.
- YouTube ist auf allen Kanälen die stärkere Plattform, aber «Null-Ausspielungen» kommen überall vor (LBS 3×, Nomi Tag 8: 34 Views). Nomi: ein fehlender Tag kostete Schwung → bei LBS lieber 1 YouTube-Short täglich verlässlich als Nachhol-Posts.
- Kommentare: Nur Aufrufe mit konkreter, sichtbarer Folge (It lives: «Comment a water drop to save it» 14.6/100 Views) oder leichte Ein-Wort-Fragen (Nomi «Can YOU touch your toes?», Peglas A-oder-B) bringen Antworten. LBS «Comment your country» bringt ~0.1/100 – die Folge («might join») ist zu vage und wird nicht sichtbar eingelöst.
- Normville: Projekt-Dokument in diesem Lauf nicht lesbar (kein Projects-Tool).
- Übertragbar: (1) Kommentar-Länder wirklich ins nächste Video holen und im Video zeigen («Requested by viewers») – braucht Kommentarzugriff; (2) Plinko-Hook schneller (umgesetzt); (3) YouTube-Kanal verifizieren, damit wieder 2 Shorts/Tag gehen.

## 2026-12-13 – Wochenauswertung (Slots 6.12. 12 Uhr bis 13.12. 12 Uhr)
Zahlen (Buffer, Stand 12./13.12.; 12.12. erst ~1 Tag alt, 13.12. noch ohne Werte):
- TikTok: 3'388 Views / 15 Posts (Ø 226), 19 Likes, 3 Kommentare, 1 Share, Ø Wiedergabe ~6.2 s. Vorwoche 5'149 / 16 (Ø 322, 7.35 s) → −34 %.
- YouTube: 14'161 Views / 14 Posts (Ø 1'012; ohne «music» 1'088), 77 Likes, 9 Kommentare. Vorwoche 19'326 / 15 (Ø 1'288) → −27 %.
  (Vorwoche enthielt noch ältere, von Hand gepostete Videos mit längerer Laufzeit; Trend trotzdem klar negativ.)
- Top: islands 1'668 (YT 1'453), footballfans 1'639 (TT 274, 8.2 s, 1 Share), worldcup 1'445 (YT 5 Kommentare). Alle drei = Flaggen-Ring.
- Flop: music 237 (YouTube nur 8 Views – Video wurde nicht ausgespielt, Ursache unbekannt, kein Themen-Urteil), asianfood 1'237 (TT 4.7 s, 0 Likes), bugs 1'271 (TT 4.7 s).

Themen-Arten:
- Flaggen-Ring (4 Videos): Ø 1'522 gesamt; TT Ø 243, YT Ø 1'279. Emoji-Ring (5 reife Videos): Ø 1'295; TT Ø 248, YT Ø 1'053.
  → Auf TikTok kein Unterschied, auf YouTube Flaggen ca. +20 %. Bestätigt Vorwoche (Westeuropa).
- Spiele (LBS 2.0, 2 reife Videos: plinko 10.12. 1'344, maze 11.12. 1'406): TT 260/319 (maze = bester TikTok-Wert der Woche, 6.8 s), YT 1'084/1'087.
  Zwischenstand Experiment: TikTok leicht besser als Flaggen-Ring, YouTube ca. 15 % schlechter; 0 Kommentare trotz CTA «Comment your country». Noch zu wenig Daten (Ziel ~6), weiterlaufen lassen.
Rundenlänge/erster Rauswurf (TikTok Ø Wiedergabe, Emoji/Flaggen-Ring): erster Rauswurf ≤ 0.9 s → 7.1 s (footballfans, desserts, treasure); ≥ 1.5 s → 5.6 s (asianfood, snacks, music, bugs). Rundenlänge 16–20 s überall gleich.
Tempo-Experiment (ab 6.12.: Runde 16–22 s, Video 22–28 s): TikTok-Wiedergabe absolut 6.2 s statt 7.35 s, relativ ca. 25 % statt 22 % der Länge, Views nicht besser → neutral, Tempo bleibt.
Hintergründe (TikTok Ø Wiedergabe, je 2–3 Videos): dots 6.7 s, both 7.0, stars 6.4, bokeh 5.2 → bokeh schwächster, noch dünne Basis, beobachten.
Melodien: jede nur 1–2× → keine Aussage.
Posting-Zeiten: TikTok 12 Uhr Ø 252 / 21 Uhr Ø 255; YouTube 12 Uhr Ø 1'208 / 21 Uhr Ø 1'126 (pünktliche Posts). Kein Unterschied → Zeiten bleiben 12/21.
Kommentare: Texte über Buffer nicht abrufbar. 12 Kommentare (TT 3, YT 9) vs. 16 Vorwoche. Meiste Kommentare bei worldcup (YT 5) und pets (3) – Identitäts-Themen («deins»).

Zuverlässigkeit: 25 von 30 Posts pünktlich (≤ 10 Min.). TikTok 15/15 (1–3 Min. nach Slot). YouTube 10/15: 11.12. 12 Uhr (19:31), 11.12. 21 Uhr (+18 Min.), 12.12. 12 Uhr (19:35), 12.12. 21 Uhr (+18 Min.), 13.12. 12 Uhr (19:37 geplant). Kein Post fehlt, kein Kanal getrennt. Alt: Nordic-YouTube-Entwurf vom 5.12. liegt weiter als Entwurf (nicht nachposten).
- Ursache: Buffer erlaubt max. 2 YouTube-Uploads im rollenden 24-h-Fenster. Bei 2 festen Slots pro Tag liegt der vorletzte Upload genau 24 h ± Sekunden zurück → Münzwurf. Ab 11.12. Kaskade.
- Behebung: neues gen/yt_due.py + RUNBOOK-Regel: YouTube = max(Slot, vorletzter Upload + 24 h + 3 Min.); würde das > 2 h nach dem Slot liegen, YouTube einmal auslassen (Reset). Morgen 14.12. 12 Uhr wird deshalb nur auf TikTok gepostet, danach wieder 12/21 Uhr (Drift ca. 4 Min./Tag, Reset ca. alle 4–5 Wochen).
- Den Auftrags-Prompt konnte dieser Lauf nicht ändern (Änderungen an Aufgaben brauchen Saschas Bestätigung). Der Posting-Lauf liest RUNBOOK.md; Sascha soll die Regel zusätzlich in den Auftrag übernehmen lassen.

### Änderungen ab 2026-12-13
1. Erster Rauswurf ≤ ~1 s bevorzugt (make_video.py: 1.1-s-Grenze, frühere Rauswürfe werden höher bewertet). Hypothese: TikTok-Wiedergabe steigt von ~6 s auf ≥ 7 s. Messen an TT avg_watch der Ring-Videos.
2. Neue Themen: zodiac_a, zodiac_b («Find your sign» – Identitäts-Thema für Kommentare), farm, pizzatoppings (Streitfrage Ananas). Keines entfernt (kein Thema hat 3 Läufe).

## Kanal-Vergleich (2026-12-13)
- Tiny Kingdoms (Simulation, 2/Tag): YouTube 1.1–1.4k, TikTok 210–250 pro Video – fast identisch mit LBS. Beide Simulations-Kanäle mit 2 Posts/Tag hängen auf TikTok bei ~230 fest.
- Peglas (1/Tag): TikTok-Test-Pool 650–700, also ca. 3× LBS; dort brach Verteilung bei > 1 Post/Tag ein. YouTube auch dort stärkste Plattform; Loops → > 100 % Wiedergabe.
- Nomi: YouTube weit vorne, TikTok ~75 (altes Konto). Kurze Loops (8 s) → 125–207 % Wiedergabe; Fragen, die eine Meinung/einen Tipp verlangen, bekommen Antworten.
- It lives: Aufruf mit konkreter, sichtbarer Folge («Comment a water drop to save it») → 14.6 Kommentare / 100 Views; LBS mit allgemeinem Aufruf ~0.1 / 100.
- Normville: Projekt-Dokument in diesem Lauf nicht lesbar (kein Projects-Tool).
- Übertragbar: (1) TikTok 1 Post/Tag testen (YouTube bleibt 2), (2) kürzere Loop-Version (12–15 s) testen, (3) CTA mit konkreter Folge, die wir auch einlösen («Meistgenannte Land/Zeichen spielt morgen mit») – braucht Kommentarzugriff.

Hinweise zu den Daten: `views/likes/comments` in log.json = TikTok + YouTube zusammen, Aufteilung in `by_channel`.
`partial: true` = ein Kanal fehlt oder ist noch nicht gemessen (nächste Woche nachtragen); zählt nicht für die Themenwahl.
Buffer liefert keine Wiedergabedauer für YouTube und keine Kommentartexte.

## 2026-12-06 (Posts seit 29.11. abends)
- Total 22'880 Views (TikTok 4'797 / 16 Posts, YouTube 18'083 / 15 Posts), 181 Likes, 15 Kommentare, 2 Shares. Davon sind 10 Videos automatisch erzeugt, der Rest ältere, von Hand gepostete.
- Top: Westeuropa 2'447, K-Pop «Every winner» 1'876 (von Hand gepostet), Tiere 1'865.
- Themen-Art: Westeuropa klar vorne (TikTok 12.9 s Wiedergabe, 6 Kommentare, 2 Shares). Aber Nordic (250 / 6.8 s) und Asien (226 / 6.0 s) waren auf TikTok nur Durchschnitt. «Länder gewinnen» ist also noch eine Vermutung, gestützt auf ein Video. Auf YouTube lagen alle 3 Länder-Videos (1'168–1'715) über dem Schnitt der Emoji-Videos.
- Wiedergabedauer TikTok: meist 5–8 s von rund 33 s.
- Videolänge: alle 30–34 s, also noch kein Vergleich möglich.
- Zeiten (Schnitt TikTok / YouTube): 12 Uhr 360 / 890, 18 Uhr 390 / 1'157, 21 Uhr 435 / 1'292. 12 Uhr etwas schwächer, aber nur 3–4 Videos pro Slot, und das 21-Uhr-Plus kommt vor allem von Westeuropa. Zeiten bleiben 12/21.
- Melodie/Hintergrund: nur 1 Video mit Melodie im Log, Hintergrund wurde nicht geloggt. Noch keine Aussage.
- Fehler: Nordic auf YouTube (5.12., 18 Uhr) nicht gesendet, «daily posting limit» bei 3 Posts pro Tag. Liegt als Entwurf in Buffer und geht nicht von selbst raus.

### Änderungen ab 2026-12-06, 21 Uhr
1. Tempo: Runde 16–22 s statt 24–33 s, erster Rauswurf unter 2 s statt 3 s (Video ca. 22–28 s). Messen an: TikTok avg_watch, absolut und als Anteil der Länge.
2. Themenwahl: pro Tag 1 Flaggen- und 1 Emoji-Thema, das Zeitfenster wechselt täglich. Messen an: Views nach Themen-Art und Slot getrennt.
- Neue Themen: centraleurope, foodnations, travel, footballfans, hearts. Keine entfernt (noch keines mit 3 Läufen).
- Log speichert neu `bg`, `round_s`, `first_out`.
- Technik: temporäre Renderdateien (bis 65 MB) wurden mit ins Repo geladen, GitHub blockiert ab 100 MB. Jetzt per .gitignore ausgeschlossen.

## 2026-12-10 – Experiment LBS 2.0 (Spielmodi)
- Hypothese: Abwechslungsreiche Spiele (Plinko Drop, Maze Race) mit Hook «FIND YOUR COUNTRY», Effekten und CTA «Comment your country – it might join the next game!» bringen mehr Aufrufe, Wiedergabedauer und Kommentare als der klassische Ring.
- Aufbau: Der Flaggen-Slot jedes Tages ist ein Spiel (abwechselnd Plinko/Maze, Log-Feld `game`), der andere Slot bleibt Ring mit Emoji-Themen. Vergleich: Spiele vs. frühere Flaggen-Ring-Videos (gleiche Slot-Zeit) und vs. Emoji-Ring derselben Woche; zusätzlich Plinko vs. Maze.
- Auswerten nach ca. 6 Spiel-Videos. Wenn Spiele klar besser: auch den zweiten Slot umstellen und weitere Spiele bauen (Obstacle Run, Tower Fall, King of the Hill, Battle Royale) – vorher Sascha fragen.

## 2026-12-11 – Fehler: YouTube «daily posting limit» (Kontrolllauf 12:17)
- Slot 11.12. 12:00 (Maze, «The lava monster eats the last one»): TikTok gesendet 12:02, YouTube status error «The daily posting limit for this channel has been reached». Nicht erneut gesendet.
- In den 24 h davor nur 2 YouTube-Posts (10.12. 12:00 + 21:00). Am 4.12. gingen 3 Posts an einem Kalendertag durch, am 5./6.12. scheiterte der 3. – Limit wirkt also nicht strikt pro Kalendertag, vermutlich rollendes 24-h-Fenster oder Upload-Kontingent (Buffer-Plan / YouTube-Kanal, z. B. nicht verifizierter Kanal).
- Zu prüfen in der Wochenauswertung: Wiederholt sich der Fehler? Falls ja: Slots weiter auseinander legen oder YouTube-Post zeitversetzt planen; ggf. YouTube-Kanal verifizieren (Telefon) bzw. Buffer-Limits prüfen. Sascha informiert.

## 2026-12-11 – Fehler wiederholt: YouTube «daily posting limit» (Kontrolllauf 21:17)
- Slot 11.12. 21:00 (Bugs, «Which bug survives?»): TikTok gesendet 21:02, YouTube error «daily posting limit». Um 21:18 per shareNow erneut gesendet → online (youtube.com/shorts/D3KJaZhlkcg).
- Bestätigt: Limit = 2 YouTube-Uploads im rollenden 24-h-Fenster. Weil der 12-Uhr-Post heute erst um 19:31 nachgeholt wurde, lagen um 21:00 zwei Uploads im Fenster (10.12. 21:00:24 + 11.12. 19:31). Die Verspätung verschiebt sich so von Slot zu Slot (Kaskade); jeder Tag mit festen Slots liegt nur Sekunden innerhalb des Fensters.
- Dauerhafte Lösung für die Wochenauswertung: YouTube-Post jeweils ca. 5–10 Min. NACH dem TikTok-Slot einplanen (z. B. 12:10 / 21:10) und sicherstellen, dass zwischen zwei YouTube-Uploads immer > 24 h zum vorletzten liegen; nach einem verspäteten Nachhol-Post den nächsten YouTube-Slot entsprechend nach hinten schieben. Alternativ Kanal verifizieren / Buffer-Limit prüfen.

## 2026-12-12 – Slot 12: YouTube bewusst verschoben
- TikTok 12:00 wie geplant. YouTube auf 19:35 geplant (statt 12:00), weil die beiden letzten YouTube-Uploads (11.12. 19:31 + 21:18) sonst im rollenden 24-h-Fenster gelegen hätten.
- Folge für den 21-Uhr-Slot heute: YouTube frühestens ca. 21:20 (> 24 h nach 11.12. 21:18), sonst «daily posting limit».

## 2026-12-12 – Slot 21: YouTube wieder «daily posting limit» (Kontrolllauf 21:17)
- TikTok 21:01 gesendet. YouTube (Plinko, «Every round the red bins change») war trotz Hinweis oben auf 21:00 geplant → error. Um 21:18:34 per shareNow erneut gesendet → online.
- Kaskade läuft weiter: letzte YouTube-Uploads 12.12. 19:35 + 21:18. Morgen 13.12. 12:00 wird YouTube erneut scheitern; frühestens ca. 19:36 möglich, 21-Uhr-Slot frühestens ca. 21:19.
- Dauerhafte Ursache: Der Posting-Auftrag plant YouTube fix zur Slot-Zeit und berücksichtigt das rollende 24-h-Fenster (max. 2 Uploads) nicht. Fix für die Wochenauswertung: Posting-Auftrag soll vor dem Einplanen die letzten 2 YouTube-Sendezeiten lesen und YouTube auf max(Slot, vorletzter Upload + 24 h + 2 Min.) legen – oder die Slots auf z. B. 12:00/21:00 TikTok und YouTube einmalig um einige Stunden zurücksetzen (z. B. YouTube 1×/Tag auslassen), damit die Kaskade endet.

## 2026-12-13 – Slot 12: YouTube auf 19:37 verschoben
- TikTok 12:00. YouTube (Maze) auf 19:37 geplant, da letzte Uploads 12.12. 19:35 + 21:18 (rollendes 24-h-Limit). 21-Uhr-Slot heute: YouTube frühestens ca. 21:20.

## 2026-12-15 – Slot 12: YouTube «daily posting limit» trotz nur 1 Upload in 24 h (Kontrolllauf 12:17)
- TikTok (Maze, «The lava monster eats the last one») gesendet 12:02. YouTube error «daily posting limit». Um 12:18 per shareNow erneut gesendet → wieder «daily posting limit». Post liegt mit status error in Buffer (ID 6b2118fb87992a32f8356081).
- Letzte YouTube-Uploads laut Buffer: 13.12. 19:37, 13.12. 21:22, 14.12. 21:00 (am 14.12. gab es keinen 12-Uhr-YouTube-Post). Im 24-h-Fenster lag also nur 1 Upload – die Annahme «max. 2 Uploads im rollenden 24-h-Fenster» stimmt NICHT (mehr).
- Mögliche Ursachen: Limit ist enger (z. B. 1/24 h oder Kontingent über 48 h), Buffer zählt auch fehlgeschlagene Versuche, oder YouTube-Kanal unverifiziert. Fix für die Wochenauswertung: YouTube vorerst nur 1×/Tag posten (z. B. nur 21-Uhr-Slot) oder Kanal verifizieren (youtube.com/verify) und Buffer-Limits prüfen.

## 2026-12-15 – Slot 21: 12-Uhr-YouTube-Post erneut gescheitert (Kontrolllauf 21:17)
- Slot 21 (Flowers) ok: TikTok 21:02, YouTube 21:07 gesendet.
- Liegengebliebener 12-Uhr-YouTube-Post (Maze, 6b2118fb87992a32f8356081) um 21:18 per shareNow nochmals gesendet → wieder «daily posting limit», obwohl im 24-h-Fenster nur 1 Upload lag (15.12. 21:07). Post bleibt status error.
- Datenlage passt jetzt zu: Limit = 1 YouTube-Upload im rollenden 24-h-Fenster (21:07 ging durch, weil der vorherige Upload 14.12. 21:00:40 gerade >24 h zurücklag; alle Versuche mit 1 Upload im Fenster scheiterten).
- Dauerhafte Lösung (Wochenauswertung / Posting-Auftrag): YouTube nur noch 1×/Tag (21-Uhr-Slot) einplanen, TikTok weiter 2×; 12-Uhr-Video nicht mehr an YouTube schicken. Alternativ Kanal verifizieren (youtube.com/verify) und prüfen, ob dann wieder 2/Tag gehen. Nachhol-Posts vermeiden, sie verschieben das Fenster für den nächsten Slot.

## 2026-12-16 – Slot 12: YouTube bewusst ausgelassen
- TikTok (Breakfast) auf 12:00 geplant. YouTube ausgelassen, da letzter Upload 15.12. 21:07 und Limit laut Befund vom 15.12. = 1 Upload / 24 h; so bleibt der 21-Uhr-Slot heute für YouTube frei.

## 2026-12-16 – Slot 21: YouTube auf 21:10 gelegt
- TikTok (Plinko) 21:00. YouTube 21:10, da letzter Upload 15.12. 21:07 und Limit 1 Upload / 24 h (yt_due.py rechnet noch mit 2 und hätte 21:00 geliefert → würde scheitern; Skript in der Wochenauswertung anpassen).

## 2026-12-17 – Slot 12: YouTube bewusst ausgelassen
- TikTok (Maze) auf 12:00 geplant. YouTube ausgelassen, da letzter Upload 16.12. 21:10 und Limit 1 Upload / 24 h; 21-Uhr-Slot heute: YouTube frühestens ca. 21:12.

## 2026-12-17 – Slot 21: YouTube auf 21:15 gelegt
- TikTok (Ocean) 21:00. YouTube 21:15, da letzter Upload 16.12. 21:10 und Limit 1 Upload / 24 h. 12-Uhr-Slot morgen: YouTube auslassen.

## 2026-12-18 – Slot 12: YouTube bewusst ausgelassen
- TikTok (Drinks) auf 12:00 geplant. YouTube ausgelassen, da letzter Upload 17.12. 21:15 und Limit 1 Upload / 24 h; 21-Uhr-Slot heute: YouTube frühestens ca. 21:18.

## 2026-12-19 – Slot 12: YouTube bewusst ausgelassen
- TikTok (Maze) auf 12:00 geplant. YouTube ausgelassen, da letzter Upload 18.12. 21:20 und Limit 1 Upload / 24 h; 21-Uhr-Slot heute: YouTube frühestens ca. 21:22.

## 2026-12-19 – Slot 21: YouTube auf 21:25 gelegt
- TikTok (Plinko) 21:00. YouTube 21:25, da letzter Upload 18.12. 21:20 und Limit 1 Upload / 24 h. 12-Uhr-Slot morgen: YouTube auslassen.

## 2026-12-20 – Slot 12: YouTube bewusst ausgelassen
- TikTok (Plinko) auf 12:00 geplant. YouTube ausgelassen, da letzter Upload 19.12. 21:25 und Limit 1 Upload / 24 h; 21-Uhr-Slot heute: YouTube frühestens ca. 21:27.
