# LDCI — chaîne logique du front (d'après l'archive du 21/12/2026)

## 1. Vue d'ensemble

```
[navigateur mobile]  --HTTPS-->  Cloudflare  -->  serveur origine (PHP, style ThinkPHP)
      |                                              |
      |-- pages HTML rendues serveur (/ , /me/*,    |-- MySQL (comptes, soldes, équipe, produits, jeux)
      |   /wallet/*, /product/*, /game/*, ...)      |
      |-- AJAX JSON (/index/.../*.html) ----------->|
      |-- chat.ldcition.cc (widget externe, token)  |
      |-- api.ldcition.cc (app mobile / API v2)
```

- Front : HTML mobile (MUI + jQuery 3.4.1), CSS dans `/static/css/`, JS dans `/static/js/`.
- Les pages sont rendues côté serveur (le HTML contient déjà les données du compte : solde, équipe, etc.).
- Les parties interactives (listes, jeu, historique) rappellent des endpoints `/index/...` en AJAX.
- Pas de framework front (pas de React/Vue) : liens classiques + `$.post` avec le helper `TokenSubmit()` (défini dans `/static/js/base.en.js`) qui envoie le formulaire en AJAX, affiche `data.msg` et redirige vers `data.url`.

## 2. Authentification et session

1. `GET /auth/sign` → page avec formulaire `#sign-form` :
   - champs : `account` (mobile **sans le 0 initial**, ex. `965875252`), `password`, `__token__` (jeton anti-CSRF caché, régénéré à chaque affichage).
2. `POST /auth/sign` (AJAX, même URL) :
   - succès → `{"code":1,"msg":"Connecté avec succès","url":"/"}`
   - échec → `{"code":0,"msg":"Account is incorrect","data":{"token":"<nouveau>"}}`
   - les cookies posés sont : `uid` (577033 pour ce compte), `token` (uuid), `PHPSESSID`, et `server_session_3ea6ce33` (cookie de session WAF/application). C'est cet ensemble qui ouvre toutes les pages `/me/*`, `/wallet/*`, `/pay/*`, `/product/*`.
3. `GET /auth/signup` → formulaire `#signup-form` : `mobile`, `password`, `cpassword`, `invitecode` (code de parrainage), `code` (code de vérification), `__token__`, + captcha `index.php?s=/captcha`.
   - envoi des codes : `/index/sms/send` et `/index/email/send` (dans `base.en.js`).
4. Déconnexion : `/me/logout`.
5. Changement de mot de passe : `POST /me/resetpassword` (`oldpassword`, `newpassword`, `renewpassword`).
6. Le jeton `__token__` est propre à la session : après chaque POST réussi/échoué, la réponse JSON renvoie un `data.token` à réinjecter.

## 3. Carte de navigation

```
/  (dashboard: solde, Recharge, Retrait, Service, Référer, Cadeau, Agent VIP)
├── /pay/index               → formulaire #pay-form (money, type) : demande de recharge
├── /wallet/withdraw         → formulaire #Withdraw-form (money, __token__) : demande de retrait
│   ├── /wallet/record       → AJAX /index/wallet/getrecord.html (historique retraits)
│   ├── /wallet/details      → AJAX /index/wallet/getdetails.html (transactions)
│   └── /wallet/mybank       → POST /index/wallet/editbank.html (username, bankname, bankno, phone)
├── /product/index           → AJAX /index/product/getlist.html (catalogue)
│   └── /product/myproduct   → AJAX /index/product/getmyproduct.html + /index/product/getreceive.html
├── /me/index                → profil / menu "Moi"
│   ├── /me/team             → équipe (liens vers /me/friends, /me/teamdetails)
│   │   ├── /me/friends      → amis/parrainés
│   │   └── /me/teamdetails  → AJAX /index/account/getteam.html
│   ├── /me/gift             → formulaire #gift-form (code, __token__) : échange de récompense
│   ├── /me/services         → pages services (/me/1, /me/18082063342)
│   ├── /me/coupons          → coupons
│   ├── /me/resetpassword    → changement de mot de passe
│   └── /me/logout
├── /game/nine               → tirage au sort (AJAX /index/game/gameDo), /game/record (AJAX /game/getrecord.html)
├── /message/article/170, /message/article/173  → articles d'aide
└── /app/download.html       → téléchargement app (liens Android/iOS/xxx.mobileprovision)
```

### Endpoints AJAX / POST repérés

| Page | Appel | Rôle |
|---|---|---|
| `/` (dashboard) | liens vers `/pay/index`, `/wallet/withdraw`, `/product/index`, `/me/team`, `/me/gift`, `/me/friends` | navigation |
| `/auth/sign` | `POST /auth/sign` | connexion |
| `/auth/signup` | `POST /auth/signup`, `/index/sms/send`, `/index/email/send`, `index.php?s=/captcha` | inscription |
| `/wallet/withdraw` | `POST /wallet/withdraw` (`money`, `__token__`) | demande de retrait |
| `/pay/index` | `POST /pay/index` (`money`, `type`) | demande de recharge |
| `/me/gift` | `POST /me/gift` (`code`, `__token__`) | échange de code cadeau |
| `/me/resetpassword` | `POST /me/resetpassword` | mot de passe |
| `/wallet/mybank` | `POST /index/wallet/editbank.html` | coordonnées bancaires |
| `/wallet/record` | `/index/wallet/getrecord.html` | historique des retraits |
| `/wallet/details` | `/index/wallet/getdetails.html` | transactions |
| `/product/index` | `/index/product/getlist.html` | produits |
| `/product/myproduct` | `/index/product/getmyproduct.html`, `/index/product/getreceive.html` | mes produits / gains |
| `/me/teamdetails` | `/index/account/getteam.html` | arbre d'équipe |
| `/game/nine` | `/index/game/gameDo` | jeu |
| `/game/record` | `/game/getrecord.html` | historique jeu |

## 4. Liens externes / hors front

- `chat.ldcition.cc/?token=agt_...&uid=577033` : widget de chat intégré (token d'agent propre au compte) ; le script `entry-badge.js` charge des badges.
- `api.ldcition.cc` : API de l'app mobile (référencée dans la page download).
- `static.cloudflareinsights.com/beacon.min.js` : analytics Cloudflare (retiré de l'archive).
- Liens sociaux dans les pages (WhatsApp `api.whatsapp.com`, Telegram `t.me`, etc.) : simples liens externes.

## 5. Correspondance avec l'archive

- Chaque URL ci-dessus correspond à un fichier dans `site/` (`/me/friends` → `site/me/friends.html`, `/` → `site/index.html`).
- `serve.py` fait le mapping inverse pour que les liens d'origine marchent en local sur http://127.0.0.1:8099.
- Détails bruts : `map_logic.txt` (formulaires, endpoints, graphe) et `manifest.json` (URLs, codes, tailles).
- Ne figurent pas dans l'archive : code PHP serveur, schéma et contenu de la base (soldes, utilisateurs), logique de calcul des commissions, réponses live des endpoints AJAX (elles nécessitent le serveur).
