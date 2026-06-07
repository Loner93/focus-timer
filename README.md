# 🍅 Focus Timer

Un timer Pomodoro en ligne de commande, écrit en Python.

## Fonctionnalités

- Sessions de travail de 25 minutes avec pauses courtes (5 min) et longues (15 min)
- Barre de progression colorée en temps réel
- Pause / reprise / skip à tout moment
- Notifications macOS à la fin de chaque session
- Statistiques sauvegardées (sessions totales, minutes de focus, résumé du jour)

## Utilisation

```bash
python3 timer.py
```

### Raccourcis clavier

| Touche | Action       |
|--------|--------------|
| `p`    | Pause/reprise |
| `s`    | Passer la session |
| `q`    | Quitter      |

## Configuration

Modifiez les durées en haut de `timer.py` :

```python
CONFIG = {
    "work": 25,           # durée de travail (minutes)
    "short_break": 5,     # pause courte (minutes)
    "long_break": 15,     # pause longue (minutes)
    "cycles_before_long": 4,  # sessions avant une pause longue
}
```

## Statistiques

Les stats sont enregistrées automatiquement dans `stats.json` après chaque session complète.
