"""Writes Docs/OverhaulV2/CHARACTER_DIVERSITY_CATALOG.md from the catalogue data (katalog.py, neu.py): python dokument.py"""
import collections, os
import katalog as K, neu as N
OUT = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../Docs/OverhaulV2/CHARACTER_DIVERSITY_CATALOG.md'); ALT = [i for i in K.K if i in N.U]
def m(x): return f'{x:g}'.replace('.', ',')+' m'
def slug(i, n): t = f'{i}_{n}'.lower(); return i+t[len(i):].translate(str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss', ' ': '-'}))
def main():
    v = collections.Counter(N.U[i][0] for i in ALT); h = collections.Counter(N.U[i][1] for i in ALT); hum = h[3]+h[2]; keep = [i for i in ALT if N.U[i][0] in ('behalten', 'ändern')]; hk = sum(N.U[i][0] == 'behalten' and N.U[i][1] >= 2 for i in ALT); ch = sum(N.U[i][0] == 'ändern' and N.U[i][1] >= 2 for i in ALT); tot = v['behalten']+v['ändern']+len(N.K); car = collections.Counter(c for i in N.K for c in N.get(i)['carry']); un = [i for i in N.K if N.get(i)['neu']]
    o = [f'''# Vielfalt der Wesen: Katalog zur Auswahl

Stand: 24.12.2026. **Konzepte mit Bildern, keines davon ist im Spiel.** Welche Wesen gebaut werden, entscheidest du. Namen sind Arbeitstitel.

- **Alles auf einen Blick, vier Bögen:** neue Wesen [1](figuren/uebersicht_1.jpg) und [2](figuren/uebersicht_2.jpg), erste 56 [3](figuren/uebersicht_3.jpg) und [4](figuren/uebersicht_4.jpg)
- **Die acht empfohlenen Piloten** im gleichen Maßstab neben einem Menschen: [figuren/piloten_massstab.jpg](figuren/piloten_massstab.jpg)
- **Einzeln ansehen und auswählen:** [figuren/uebersicht.html](figuren/uebersicht.html) (Doppelklick genügt, auch ohne Internet)
- Sechs Prüffragen, Aufwand und Ähnlichkeit der ersten 56: [figuren/PRUEFTABELLE.md](figuren/PRUEFTABELLE.md)
- Größen von 0,25 m bis 60 m: [figuren/groessentafel.jpg](figuren/groessentafel.jpg)
- Früherer Katalog mit den ausführlichen Texten der 56: [archiv/CHARACTER_AND_TRANSFORMATION_CONCEPTS.md](archiv/CHARACTER_AND_TRANSFORMATION_CONCEPTS.md). Das Kapitel „Verwandlungssystem“ daraus geht in TRANSFORMATION_ARCHITECTURE.md über.

## Das Wichtigste

| | Zahl |
|---|---|
| Erste 56 Konzepte: Mensch oder Menschenbau | **{hum} von 56** ({h[3]} Menschen, {h[2]} stark verändert) |
| davon ohne jede Menschenform | {h[0]} |
| Urteil über die 56 | {v['behalten']} behalten, {v['ändern']} ändern, {v['zusammenlegen']} zusammenlegen, {v['ruhen']} ruhen |
| Neue Konzepte | {len(N.K)} in {len(N.FAM)} Familien, **keines mit Menschenform** |
| Auswahl nach dem Urteil | {tot} Wesen, davon {hk} mit Menschenbau ({round(100*hk/tot)} %) |
| Davon ist uns kein Vorbild bekannt | {len(un)}: {', '.join(N.K[i][0] for i in un)} |

Ehrlich: Die erste Runde war zu menschlich. Viele der 56 unterscheiden sich in Kleidung, Beruf und Material, aber nicht in der Art zu sein. Nichts wird gelöscht: „ruhen“ heißt, Bild und Text bleiben, es geht nur nicht weiter damit.

„Kein Vorbild bekannt“ heißt: Uns ist keine Figur eingefallen, der es ähnelt. Eine Markenprüfung ist das nicht; die braucht es vor der Produktion.

## Urteil über die ersten 56

Menschlich: 3 Mensch, 2 Menschenbau stark verändert, 1 nur Andeutung, 0 keine.

| | Name | Urteil | menschlich | spielt anders | Grund |
|---|---|---|---|---|---|''']
    for i in ALT: a = N.U[i]; o.append(f'| {i} | {K.K[i][0]} | {"**"+a[0]+"**" if a[0] == "behalten" else a[0]} | {a[1]} | {a[2]} | {a[3]} |')
    o.append(f'''
## Die {len(N.K)} neuen Wesen

**Tragen** benutzt die gemeinsamen Wörter: *Hand* hält, *Mount* trägt an sich, *Orbit* lässt kreisen, *Manifest* erschafft, *Absorb* nimmt in sich auf. Verteilung: {', '.join(f'{k} {n}' for k, n in car.most_common())}. Aufwand: 1 klein, 4 sehr groß.''')
    for q, (fn, _) in N.FAM.items():
        o.append(f'\n### {q}  {fn}\n\n[Alle auf einem Blatt](figuren/familie_{q}.jpg)')
        for i in N.K:
            if i[0] != q: continue
            g = N.get(i); o.append(f'''
**{i} {g['name']}** · {g['art']} · {m(g['gr'])} · Aufwand {g['aufwand']}{' · **kein Vorbild bekannt**' if g['neu'] else ''} · [Bild](figuren/{slug(i, g['name'])}.jpg)
- Umriss: {g['umriss']}. Bewegung: {g['gang']}.
- Tragen ({', '.join(g['carry'])}): {g['trag']}.
- Gefühl: {g['gefuehl']}. Treffer: {g['treffer']}.
- Fähigkeiten: {g['koennen']}. Ohne Kampf: {g['sonst']}.
- Risiko: {g['risiko']}. Nähe zu Bekanntem: {g['nah']}.''')
    o.append('''
## Empfehlung: acht Piloten, so verschieden wie möglich

Vorschlag, keine Festlegung. Sieben der acht haben kein Menschenskelett. Ihre Bewegung lässt sich voraussichtlich rechnen statt aufnehmen; geprüft ist das noch nicht. Zusammen prüfen sie alle fünf Arten des Tragens und Größen von 0,25 m bis 60 m.

| | Pilot | Warum dieses Wesen | Prüft im Spiel | Bilder |
|---|---|---|---|---|''')
    for i, (a, b) in N.P.items(): n = K.K[i][0] if i in K.K else N.K[i][0]; o.append(f'| {i} | {n} | {a} | {b} | [Ansichten](figuren/pilot_{i}_ansichten.jpg), [Verwandlung](figuren/pilot_{i}_verwandlung.jpg) |')
    o.append('\n**Reserve:** '+'; '.join(f'{i} {K.K[i][0] if i in K.K else N.K[i][0]} ({t})' for i, t in N.RESERVE.items())+'.\n\n**Reihenfolge, wenn du zustimmst:** erst H3 oder K2 (feste Teile, schnell zu sehen, ob ein Körper ohne Kopf und Hand Spaß macht), dann L2 und L6, dann J2 und N3, M1 zuletzt, weil ein begehbarer Riese für mehrere Spieler die meiste neue Technik braucht. A1 läuft als Vergleich mit.')
    o.append('''
## Was die neuen Wesen vom Bau verlangen

| Bauart | Wesen | Bewegung | Stand |
|---|---|---|---|
| Menschenskelett | A, C, F und Teile der anderen alten Familien | vorhandene Bewegungen | im Spiel für die heutigen Figuren |
| feste Teile auf Bahnen oder an Seilen | H1, H3, H5, K4, L6, L3 | gerechnet | geplant |
| Kette | K2, H4, J2, J6, M1 | gerechnet entlang einer Linie | geplant |
| Rollkörper | H2, J3 | gerechnet aus dem Boden | geplant |
| viele Körper | H6, K1, K3, G4 | gerechnet, je Entfernung vereinfacht | geplant |
| weiche Hülle | J1, J4, M2, N2, N4, P2 | Verformung im Shader | geplant |
| Wirkung ohne Körper | L1, L2, L4, L5, P1, P3 | Effekt plus einfache Treffform | geplant |

Jedes Wesen braucht eine einfache Treffform, eine Höhe für die Kamera und mindestens einen benannten Platz für Gerät. Wo ein Platz fehlt, gilt die Ersatzregel aus UNIVERSAL_CHARACTER_ARCHITECTURE.md.

## Grenzen

- Konzeptbilder sind gerechnet, nicht im Spiel aufgenommen. Durchsichtiges, Nebel und feine Zweige sehen im Spiel, besonders auf Handys, einfacher aus.
- Keine Zahl zu Tempo, Schaden oder Leben ist hier festgelegt.
- Für gemeinsame Szenen liegen einige Wesen als Netze vor; das sind Bildvorlagen, keine Spielmodelle.
''')
    open(OUT, 'w', encoding='utf8', newline='\n').write('\n'.join(o)); print(OUT, sum(x.count('\n')+1 for x in o), 'lines'); return dict(hum=hum, h=dict(h), v=dict(v), tot=tot, hk=hk, ch=ch)
if __name__ == '__main__': print(main())
