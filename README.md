# transcrire-addons

Catalogue public d'addons pour l'application **transcrire** :

- `providers/` : fournisseurs IA (`providers/index.json`, définitions JSON et icônes) ;
- `exports/` : profils d'export GEDCOM (`exports/index.json` et un fichier JSON par profil).

Aucune clé API, aucun `config.json` et aucune donnée personnelle ne sont stockés dans ce dépôt.

## URL des catalogues

```text
https://raw.githubusercontent.com/PhilippeBrangier/transcrire-addons/main/providers/index.json
https://raw.githubusercontent.com/PhilippeBrangier/transcrire-addons/main/exports/index.json
```

Ces adresses sont les URL par défaut utilisées par l'application pour télécharger ou mettre à jour les fournisseurs et les profils d'export.

## Structure

```text
providers/
├── index.json          # liste des fournisseurs du catalogue
├── <id>.json           # définition d'un fournisseur
└── icons/              # icônes référencées par les définitions
exports/
├── index.json          # liste des profils d'export du catalogue
├── <id>.json           # profil d'export GEDCOM
└── icons/              # icônes SVG/PNG des profils d'export
.github/
├── scripts/
│   └── build_exports_index.py   # validation et régénération de exports/index.json
└── workflows/
    └── validate-exports.yml     # validation automatique sur push / pull request
```

## Fournisseurs IA (`providers/`)

Chaque entrée de `providers/index.json` contient :

- `id` : identifiant technique du fournisseur ;
- `name` et `description` : libellés affichés ;
- `config` : chemin relatif du JSON de définition ;
- `icon` : chemin relatif de l'icône ;
- `website_url` : site officiel du fournisseur.

Chaque définition `providers/<id>.json` décrit le pilote générique à utiliser (`openai_compatible`, `anthropic`, `gemini` ou `ollama`), l'authentification, les URL d'API, les modèles connus, les modèles par défaut et les capacités déclarées.

### Versionnement des fournisseurs

Chaque définition et chaque entrée de l'index portent un numéro de version entier (`"version": 1`). `schema` décrit le format du JSON ; `version` identifie la révision du contenu du fournisseur (modèles, valeurs par défaut, réglages, description, icône, etc.).

- Toute modification d'un fournisseur ou de son icône doit incrémenter `version` **à la fois** dans `providers/<id>.json` et dans son entrée de `providers/index.json`.
- Les deux valeurs doivent être identiques.
- L'application ne télécharge une mise à jour que si la version de l'index est supérieure à la version locale.

### Ajouter ou modifier un fournisseur

1. Ajouter ou modifier `providers/<id>.json`.
2. Ajouter son icône dans `providers/icons/`.
3. Mettre à jour l'entrée correspondante dans `providers/index.json`.
4. Vérifier que les chemins relatifs sont valides et qu'aucune clé API n'apparaît.
5. Commiter et pousser sur la branche `main`.

## Profils d'export GEDCOM (`exports/`)

Chaque entrée de `exports/index.json` contient :

- `id` : identifiant technique du profil (unique, `[a-z0-9_]+`, identique au nom du fichier sans `.json`) ;
- `nom`, `groupe`, `description` : libellés affichés dans l'application ;
- `version` : version entière du profil (à incrémenter à chaque modification) ;
- `auteur`, `reference`, `teste_avec`, `date_maj` : métadonnées facultatives ;
- `icon` : chemin relatif d'une icône dans `exports/icons/` (SVG, PNG, JPG ou WebP), téléchargée et mise en cache par l'application ;
- `fichier` : chemin relatif au dossier `exports/` (généralement `<id>.json`) ;
- `sha256` : empreinte SHA-256 des octets exacts du fichier de profil, vérifiée par l'application avant installation.

Chaque fichier `exports/<id>.json` reprend le schéma des profils de l'application : `id`, `nom`, `groupe`, `description`, `version_profil`, `auteur`, `reference`, `teste_avec`, `commentaire`, `date_maj`, `icon`, `version_gedcom`, `variante`, `encodage`, `bom`, `fin_ligne`, `longueur_ligne`, `conc`, `notes`, `medias`, `dossier_medias`, `gedzip`, `tri_entites`, `extensions`, `tag_schema`, `marc_vers_marr`, `destination`, `langue`, `emetteur`, `emetteur_nom`, `format_chemins_medias`, `media_prefix`, `media_suffix`, `separateur_notes`, `normalisation_ids7`.

### Proposer ou modifier un profil d'export

1. Dans Transcrire, onglet **5 Exporter**, sélectionner un profil, ajuster les **Options avancées**, puis **Enregistrer le profil**.
2. Copier le JSON produit depuis `transcrire_data\profils_export\<id>.json` vers `exports/<id>.json` dans ce dépôt.
3. Renseigner les métadonnées : `version_profil` (entier ≥ 1, à incrémenter en cas de modification), `auteur`, `reference`, `teste_avec`, `commentaire`, `date_maj`, `icon` (chemin relatif dans `exports/icons/`, icône à ajouter si nouvelle).
4. Régénérer l'index :
   ```bash
   python3 .github/scripts/build_exports_index.py
   ```
5. Vérifier localement :
   ```bash
   python3 .github/scripts/build_exports_index.py --check
   ```
6. Ouvrir une Pull Request. Le workflow GitHub Actions **Valider les profils d'export** vérifie le schéma, l'unicité des `id`, les champs obligatoires et la cohérence de `exports/index.json`.

L'application stocke les profils téléchargés dans `transcrire_data\profils_export\catalogue\` ; les profils personnalisés locaux restent dans `transcrire_data\profils_export\`. Priorité : intégré < téléchargé < personnalisé local.

## Icônes et marques

Les icônes appartiennent à leurs fournisseurs respectifs et sont utilisées uniquement pour identifier les services dans l'application. Chaque définition de fournisseur contient les champs `icon_source_url` et `icon_terms_url` permettant de retrouver la source et les conditions d'utilisation de la marque. Si un fournisseur demande le retrait de son icône, elle pourra être remplacée ou supprimée.

Pour les profils d'export, `exports/icons/` contient les icônes/logos officiels des logiciels de généalogie concernés (récupérés depuis leurs sites ou leurs applications), utilisées uniquement pour identifier chaque logiciel dans Transcrire. L'icône générique `exports/icons/autres.svg` et l'icône par défaut `exports/icons/defaut.svg` proviennent de Bootstrap Icons (licence MIT, voir `exports/icons/LICENSE-bootstrap-icons.txt`). Si un éditeur demande le retrait de son icône, elle pourra être remplacée ou supprimée.

## Licence

Les définitions JSON et les profils d'export de ce dépôt sont distribués sous licence **GPL-3.0-or-later**. Voir le fichier `LICENSE`. Les icônes et marques tierces restent la propriété de leurs détenteurs respectifs.
