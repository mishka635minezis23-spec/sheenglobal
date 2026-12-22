# Liste 100 — images + produits.json

Ce dossier contient les **100 produits** de la liste, dans l'ordre exact.

## Structure

- `images/001.webp` ... `images/100.jpg` : **une image principale par produit**, numerotee dans l'ordre.
- `produits.json` : tableau de **100 objets**, dans le meme ordre que les images.

## Champs de `produits.json`

| Champ | Exemple |
|---|---|
| `ordre` | `1` |
| `image` | `images/001.webp` |
| `nom` | `Bonnet Bebe en Maille Cotelee...` |
| `nom_en` | nom anglais |
| `categorie` | `Enfants & Bebe > Vetements Bebe` |
| `categorie_racine` | `Enfants & Bebe` |
| `prix_reel` | `1.99` (nombre) |
| `devise` | `USD` |
| `prix_original` | `5.99` |
| `boutique` | `Yiluo baby products` |
| `moq` | `50` |
| `slug` | `bonnet-bebe...` |
| `produit_id` | UUID Zandofy |
| `url` | URL fiche produit |

## Exemple d'exploitation

```js
import produits from './produits.json' with { type: 'json' };
// ou fetch('produits.json')

for (const p of produits) {
  console.log(p.ordre, p.image, p.nom, p.categorie, p.prix_reel, p.devise);
}
```

L'ordre est donne par `ordre` et par le prefixe numerique du fichier image (`001`, `002`, ...).
