# transcrire-providers

Catalogue public de fournisseurs IA pour l’application **transcrire**.

Il contient uniquement des définitions de fournisseurs (JSON) et leurs icônes. Aucune clé API, aucun `config.json` et aucune donnée personnelle ne sont stockés dans ce dépôt.

## URL du catalogue

```text
https://raw.githubusercontent.com/PhilippeBrangier/transcrire-providers/main/providers/index.json
```

Cette adresse est l’URL par défaut utilisée par l’application pour télécharger ou mettre à jour les fournisseurs.

## Structure

```text
providers/
├── index.json          # liste des fournisseurs du catalogue
├── <id>.json           # définition d’un fournisseur
└── icons/              # icônes référencées par les définitions
```

Chaque entrée de `providers/index.json` contient :

- `id` : identifiant technique du fournisseur ;
- `name` et `description` : libellés affichés ;
- `config` : chemin relatif du JSON de définition ;
- `icon` : chemin relatif de l’icône ;
- `website_url` : site officiel du fournisseur.

Chaque définition `providers/<id>.json` décrit le pilote générique à utiliser (`openai_compatible`, `anthropic`, `gemini` ou `ollama`), l’authentification, les URL d’API, les modèles connus, les modèles par défaut et les capacités déclarées.

## Ajouter ou modifier un fournisseur

1. Ajouter ou modifier `providers/<id>.json`.
2. Ajouter son icône dans `providers/icons/`.
3. Mettre à jour l’entrée correspondante dans `providers/index.json`.
4. Vérifier que les chemins relatifs sont valides et qu’aucune clé API n’apparaît.
5. Commiter et pousser sur la branche `main`.

## Versionnement des fournisseurs

Chaque définition et chaque entrée de l’index portent un numéro de version entier :

```json
"version": 1
```

- `schema` décrit le format du JSON ; il ne change qu’en cas d’évolution incompatible du schéma.
- `version` identifie la révision du contenu du fournisseur (modèles, valeurs par défaut, réglages, description, icône, etc.).
- Toute modification d’un fournisseur ou de son icône doit incrémenter `version` **à la fois** dans `providers/<id>.json` et dans son entrée de `providers/index.json`.
- Les deux valeurs doivent être identiques ; l’application refuse une définition dont la version diffère de celle de l’index.
- L’application ne télécharge une mise à jour que si la version de l’index est supérieure à la version locale ; un fournisseur déjà à jour affiche **À jour**.

## Icônes et marques

Les icônes appartiennent à leurs fournisseurs respectifs et sont utilisées uniquement pour identifier les services dans l’application. Chaque définition contient les champs `icon_source_url` et `icon_terms_url` permettant de retrouver la source et les conditions d’utilisation de la marque. Si un fournisseur demande le retrait de son icône, elle pourra être remplacée ou supprimée.

## Licence

Les définitions JSON de ce dépôt sont distribuées sous licence **GPL-3.0-or-later**. Voir le fichier `LICENSE`. Les icônes et marques tierces restent la propriété de leurs détenteurs respectifs.
