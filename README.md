# Concours ECG 2027 — suivi

Page statique (GitHub Pages) : calendrier des concours BCE / ECRICOME / SIGEM, actions à cocher et conseils, d'après la réunion FCPE Louis-le-Grand du 28 novembre 2026.

## Fichiers

| Fichier | Rôle |
|---|---|
| `data.json` | **Source unique** : calendrier, actions (`"fait": true/false`), conseils, repères |
| `index.html` | Page (onglets Calendrier / Actions / Conseils), lit `data.json` |
| `calendar.ics` | Agenda à importer, généré depuis `data.json` |
| `scripts/build_ics.py` | Régénère `calendar.ics` |

## Mettre à jour

1. Modifier `data.json` (cocher une action : `"fait": true` ; changer une date ; ajouter un conseil ; mettre à jour `meta.maj`).
2. `python3 scripts/build_ics.py` si le calendrier a changé.
3. Commit + push : GitHub Pages republie.

## Agenda

Boutons d'abonnement en haut de la page (Google Agenda, iPhone/Outlook). À la main dans Google Agenda : « Autres agendas » → « À partir de l'URL » → `https://syloehatim.github.io/Prepa-Consours/calendar.ics`.

Google ignore les rappels intégrés au fichier : régler les notifications par défaut de l'agenda « Concours ECG 2027 » dans ses paramètres. Google relit un agenda abonné toutes les 12 à 24 h environ.

## Aperçu local

```
python3 -m http.server 8000
```
puis ouvrir http://localhost:8000 (la page ne fonctionne pas ouverte directement en `file://`).
