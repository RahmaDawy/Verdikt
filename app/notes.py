"""Loads the Markdown notes and finds the closest ones by cosine similarity."""
import os
import threading
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from langchain_core.embeddings import Embeddings

NOTES_DIR = Path(__file__).parent / "notes"
MODELS_DIR = Path(__file__).resolve().parent.parent / ".models"
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"


@dataclass(frozen=True)
class Note:
    id: str
    title: dict[str, str]
    body: dict[str, str]

    def public(self, lang: str) -> dict[str, str]:
        return {"id": self.id, "title": self.title[lang], "text": self.body[lang]}


def load_notes(folder: Path = NOTES_DIR) -> list[Note]:
    notes = []
    for path in sorted(folder.glob("*.md")):
        _, head, rest = path.read_text(encoding="utf-8").split("---\n", 2)
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        english, arabic = rest.split("---ar---\n")
        notes.append(Note(
            meta["id"],
            {"en": meta["title_en"], "ar": meta["title_ar"]},
            {"en": english.strip(), "ar": arabic.strip()},
        ))
    if len({n.id for n in notes}) != len(notes):
        raise ValueError("Two notes share the same id")
    return notes


def _unit(rows) -> np.ndarray:
    matrix = np.asarray(rows, dtype=float)
    lengths = np.linalg.norm(matrix, axis=-1, keepdims=True)
    return matrix / np.where(lengths == 0, 1, lengths)


class LocalEmbeddings(Embeddings):
    """A small multilingual model that runs on this computer. It needs no key."""

    def __init__(self):
        self._model = None
        self._lock = threading.Lock()

    def load(self):
        with self._lock:
            if self._model is None:
                os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
                from fastembed import TextEmbedding
                from fastembed.common.model_description import ModelSource, PoolingType
                known = {m["model"] for m in TextEmbedding.list_supported_models()}
                if EMBEDDING_MODEL not in known:
                    TextEmbedding.add_custom_model(
                        model=EMBEDDING_MODEL, pooling=PoolingType.MEAN, normalization=True,
                        sources=ModelSource(hf=EMBEDDING_MODEL), dim=384, model_file="onnx/model.onnx")
                # Use the saved copy when there is one, so later starts work offline.
                saved = any(MODELS_DIR.rglob("*.onnx"))
                self._model = TextEmbedding(EMBEDDING_MODEL, cache_dir=str(MODELS_DIR), local_files_only=saved)
        return self._model

    # The E5 models expect these prefixes.
    def embed_documents(self, texts):
        return [v.tolist() for v in self.load().embed([f"passage: {t}" for t in texts])]

    def embed_query(self, text):
        return next(iter(self.load().embed([f"query: {text}"]))).tolist()


class NoteIndex:
    """Embeds the notes once per language, on first use, and keeps the vectors in memory."""

    def __init__(self, notes: list[Note], embeddings: Embeddings):
        self.notes = notes
        self._embeddings = embeddings
        self._vectors: dict[str, np.ndarray] = {}
        self._lock = threading.Lock()

    def _matrix(self, lang: str) -> np.ndarray:
        with self._lock:
            if lang not in self._vectors:
                rows = self._embeddings.embed_documents(
                    [f"{n.title[lang]}\n{n.body[lang]}" for n in self.notes])
                if len(rows) != len(self.notes):
                    raise RuntimeError("The embedding model did not return one vector per note")
                self._vectors[lang] = _unit(rows)
            return self._vectors[lang]

    def search(self, query: str, lang: str, k: int = 5) -> list[Note]:
        scores = self._matrix(lang) @ _unit(self._embeddings.embed_query(query))
        return [self.notes[i] for i in np.argsort(-scores, kind="stable")[:k]]
