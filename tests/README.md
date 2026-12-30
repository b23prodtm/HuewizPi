# Tests unitaires HuewizPi (préparés localement, non poussés)

Stdlib uniquement (`unittest`), aucun matériel, aucun secret, aucun daemon Docker,
aucun accès réseau/GPIO/UART : les commandes externes des entrypoints sont stubées.

```bash
# depuis la racine du dépôt, après copie de ce dossier en tests/
python3 -m unittest discover -s tests -v
# dans le dossier d'audit local (snapshot dans ../src) :
cd tests && python3 -m unittest discover -v
# HUEWIZPI_REPO=/chemin/vers/HuewizPi python3 -m unittest discover -s tests
```

Proposition d'ajout CI (job séparé, rapide, avant les builds ARM) — non appliqué :

```yaml
  unit-tests:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v4
      - name: Unit tests (no hardware, no secrets)
        run: python3 -m unittest discover -s tests -v
```

Et dans `package.json`, remplacer le placeholder qui échoue toujours :
`"test": "python3 -m unittest discover -s tests -v"`
