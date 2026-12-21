# Arhiva workflow-urilor (disabled)

Aceste 113 workflow-uri GitHub Actions au fost mutate din `.github/workflows/`
in `_archived-workflows/workflows/` la cererea proprietarului repo-ului.

GitHub Actions rulează DOAR workflow-urile din `.github/workflows/`.
Prin urmare, după această mutare:

- nu mai rulează niciun check (`check-*`),
- nu mai rulează niciun deploy Falix (`deploy-*`) — inclusiv mașini
  instalate pe serverul Horizon; serverul nu se mai actualizează automat la push.

Fișierele sunt păstrate aici doar pentru istoric / referință.
Pentru reactivare: mută fișierul dorit înapoi în `.github/workflows/`
și fă push — el va rula din nou.
