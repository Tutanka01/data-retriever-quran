# Quran Recitation Retriever

Script pour lister et telecharger les recitations du Quran depuis QuranicAudio.

## Installation

Python 3.8+ requis. Aucun package externe.

## Usage

Dry run (verifie la disponibilite des 114 sourates):

```bash
python quran_retriever.py https://download.quranicaudio.com/quran/badr_al_turki/opus/012.opus
```

Telechargement complet:

```bash
python quran_retriever.py https://download.quranicaudio.com/quran/badr_al_turki/opus/012.opus --download
```

Ajouter un delai entre requetes (en secondes):

```bash
python quran_retriever.py https://download.quranicaudio.com/quran/badr_al_turki/opus/012.opus --sleep 0.5
```

Changer le dossier de sortie:

```bash
python quran_retriever.py https://download.quranicaudio.com/quran/badr_al_turki/opus/012.opus --output /chemin/vers/sortie
```

## Sortie

Les fichiers sont telecharges dans un sous-dossier au nom du recitateur:

```
data-retriever/
  badr_al_turki/
    001.opus
    002.opus
    ...
```

## Notes

- Le script utilise la meme extension que l'URL fournie (ex: .opus).
- En mode dry run, aucune ecriture disque n'est faite.
