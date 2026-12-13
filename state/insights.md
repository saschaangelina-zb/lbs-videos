# Last Ball Standing – Erkenntnisse (Wochenauswertung, neueste zuerst)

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
