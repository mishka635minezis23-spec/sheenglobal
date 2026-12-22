# LDCI — projet de référence (front-end)

Archive du **front-end** de ldcition.com capturée le 21/12/2026 avec le compte uid 577033,
conservée comme **projet de référence / source d'inspiration** pour un futur site e-commerce.
Le backend (code serveur, base de données) n'est PAS inclus : il n'est pas accessible depuis le navigateur.

## Organisation du dépôt

| Élément | Rôle |
|---|---|
| `site/` | code HTML/CSS/JS et assets de toutes les pages capturées |
| `contenu-pages.md` | contenu texte lisible de chaque page (titres, liens, textes, champs) |
| `rapport-liens.md` | chaîne logique : auth, session, arborescence, formulaires, endpoints AJAX |
| `map_logic.txt` | sortie brute : formulaires, endpoints, graphe de navigation |
| `manifest.json` | toutes les URLs capturées (statut HTTP, taille, fichier local) |
| `README.md` | ce fichier |
| `serve.py` + `Copie LDCI (hors-ligne).bat` | consultation hors-ligne sur http://127.0.0.1:8099 |
| `crawl.py`, `finalize.py`, `extract_content.py`, `map_logic.py`, `find_endpoints.py`, `check_*.py` | outils d'archivage et d'analyse |
| `check-home.png`, `check-friends.png` | aperçus de rendu |

`cookies.txt` (session du compte) est exclu du dépôt via `.gitignore` — ne jamais le committer.

## Lancer la copie

Double-clique sur le fichier sur le Bureau : `Copie LDCI (hors-ligne).bat`
(ou dans un terminal : `python serve.py` depuis ce dossier).
Puis ouvre http://127.0.0.1:8099/ dans ton navigateur.

Le petit serveur local (`serve.py`) permet de garder les URLs d'origine
(`/me/friends`, `/wallet/withdraw`, `/product/index`, ...).

## Contenu

- `site/` : le site sauvegardé
  - `index.html` : tableau de bord (accueil connecté)
  - `me/` : profil, amis, équipe, cadeaux, services, coupons, mot de passe
  - `wallet/` : retrait, historique, banques, détails
  - `pay/` : recharge
  - `product/` : produits / mes produits
  - `game/` : jeu « nine » et historique
  - `message/article/` : articles
  - `app/download.html` : page téléchargement applis
  - `auth/sign.html` et `auth/signup.html` : pages publiques de connexion/inscription
  - `static/`, `uploads/` : CSS, JS, images, polices
- `manifest.json` : liste de toutes les URLs capturées avec code HTTP et taille
- `crawl.py` : le script qui a fait la capture (session authentifiée)
- `finalize.py` : nettoyage (pages login publiques + retrait des scripts externes Cloudflare/chat)
- `cookies.txt` : cookies de session utilisés (contient la session du compte : à garder privé)
- `login.html`, `home.html`, `sign.html`, `base.en.js` : fichiers de travail

## Limites

- Les parties dynamiques qui appellent une API en ligne (chat, jeu, classements, etc.)
  ne fonctionneront pas hors-ligne.
- Quelques images référencées par le site lui-même étaient déjà en 404 sur le site en ligne
  (par ex. `/static/img/fondo.png`, `/static/img/re2.png`, `/static/nine/images/my.png`).
- Les sessions/tokens stockés dans l'archive sont ceux du compte : ne pas partager le dossier.
