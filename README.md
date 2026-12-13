# SendRay

Serveur HTTP local rapide, sans dépendances externes, pour partager, organiser et téléverser des fichiers sur votre réseau Wi-Fi / LAN.

## Fonctionnalités

- **Code QR direct au lancement** : affiche automatiquement le code QR de l'adresse IP LAN dans le terminal et dans l'interface web (avec bouton **Imprimer**).
- **Téléversement en streaming réel** : écrit les fichiers par blocs de `64 KiB` sur disque via fichiers temporaires atomiques, avec glisser-déposer, barre de progression, vitesse, annulation et renommage automatique en cas de collision.
- **Organisation & téléchargement** : création de dossiers, déplacement individuel ou groupé (`Déplacer`), suppression avec confirmation (`Supprimer`) et téléchargement simple ou multiple.
- **Streaming & reprise** : prise en charge complète des requêtes HTTP `Range` (`206 Partial Content`).
- **Icônes SVG dédiées** : icônes vectorielles modernes par type de fichier (dossiers, PDF, bureautique, code, texte, configuration, installateurs, images disque, archives, vidéo, audio, images).
- **Sécurité** : option `--pin` (cookie signé `HttpOnly` + protection anti-bruteforce), `--read-only`, `--max-size`, protection contre la traversée de chemin et masquage des fichiers cachés/sensibles.

## Utilisation

Lancement direct avec Python 3.11+ :

```powershell
python shareTik.py
```

### Options principales

```powershell
python shareTik.py --port 8080 --dir D:\Partage
python shareTik.py --pin 4321 --read-only
python shareTik.py --max-size 500MB --host 127.0.0.1
```

| Option | Défaut | Description |
|---|---|---|
| `-p, --port` | `8000` | Port d'écoute (un port positionnel `python shareTik.py 8080` fonctionne aussi) |
| `-H, --host` | `0.0.0.0` | Interface d'écoute (`127.0.0.1` pour accès local uniquement) |
| `-d, --dir` | `.` | Dossier racine partagé |
| `--pin` | `None` | Code PIN requis pour accéder et téléverser |
| `--read-only` | `False` | Désactive l'envoi, la création de dossiers et le déplacement |
| `--max-size` | `2GB` | Taille maximale d'envoi (`0` = illimitée) |
| `--overwrite` | `False` | Écrase les fichiers existants au lieu de les renommer |
| `--show-hidden` | `False` | Affiche les fichiers et dossiers commençant par `.` |
| `--no-qr` | `False` | N'affiche pas le code QR dans le terminal |
| `-v, --verbose` | `False` | Active les logs de débogage |

## Tests automatisés

```powershell
python -m unittest discover -s tests -v
```
