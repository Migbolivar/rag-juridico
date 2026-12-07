import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_metadata_covers_17_docs():
    meta = json.loads((ROOT / "web/corpus/metadata.json").read_text(encoding="utf-8"))
    assert len(meta) == 17
    # constitution curated facts
    c = meta["constitucion_republica_bolivariana_venezuela"]
    assert c["articulos"] == 350
    assert c["titulos"] == 9
    assert c["capitulos"] == 33


def test_web_rag_has_honest_out_of_corpus_behavior():
    html = (ROOT / "web/index.html").read_text(encoding="utf-8")
    # must not fall back to showing arbitrary corpus docs
    assert "return CORPUS.slice(0, 2)" not in html
    # must have honest out-of-corpus path and external sources
    assert "renderNotInCorpus" in html
    assert "Fuera del corpus" in html
    assert "Fuentes externas sugeridas" in html
    # must have relevance threshold / evidence gate
    assert "bestScore < 6" in html or "score >= 6" in html

def test_web_article_lookup_is_specific():
    html = (ROOT / "web/index.html").read_text(encoding="utf-8")
    assert "extractArticleNumber" in html
    assert "extractArticleText" in html
    assert "article_lookup" in html
    # must return the requested article, not random chunks
    assert "Artículo solicitado" in html
    assert "No pude localizar el" in html
