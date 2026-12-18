# Scan recto verso

Réunit deux scans PDF faits sur une imprimante qui ne lit qu'une face.

## Utilisation

1. Scanner tous les recto (pages 1 à n) dans un premier PDF.
2. Retourner la pile et scanner tous les verso (pages n à 1) dans un second PDF, y compris les verso blancs.
3. Ouvrir `ScanRectoVerso.exe` (à construire, voir plus bas), choisir les deux fichiers, puis « Sortie… » pour le nom et le dossier du résultat, et cliquer sur « Fusionner ».

Si les verso sortent la tête en bas, cocher « Tourner les verso de 180° ».

## Développement

Le projet utilise [uv](https://docs.astral.sh/uv/), qui installe lui-même Python et les dépendances.

Lancer l'application :

```powershell
uv run scan.py
```

Lancer les tests :

```powershell
uv run test_scan.py
```

Construire `dist\ScanRectoVerso.exe` :

```powershell
uv run pyinstaller --noconfirm --onefile --windowed --name ScanRectoVerso scan.py
```
