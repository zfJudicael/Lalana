"""Split a legal text (Markdown) into one chunk per article.

Usage:
  python app/scripts/chunk_law.py app/data/processed/loi_2017_002.md \
      --law "Loi n° 2017-002" --start "## TITRE PREMIER"
"""
import argparse
import json
import re
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

MAX_ARTICLE_LENGTH = 1500  # above this, an article is split further

splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=100)


def clean(markdown: str, start_marker: str | None) -> str:
    """Drop the preamble and the signature, remove bold markers."""
    # if start_marker:
    #     markdown = markdown[markdown.index(start_marker):]
    # markdown = markdown.rsplit("\n---", 1)[0]  # trailing signature block
    # return markdown.replace("**", "")
    return markdown


def parse_articles(markdown: str) -> list[dict]:
    """Walk the document and track Title > Chapter > Article."""
    title = chapter = ""
    articles: list[dict] = []
    current = None

    for line in markdown.splitlines():
        if line.startswith("#### "):
            current = {"article": line[5:].strip(), "title": title,
                       "chapter": chapter, "lines": []}
            articles.append(current)
        elif line.startswith("### "):
            chapter = line[4:].strip()
            current = None
        elif line.startswith("## "):
            title = line[3:].strip()
            chapter = ""
            current = None
        elif current is not None:
            current["lines"].append(line)

    return articles


def make_chunk(law: str, article: dict, body: str, extra: dict | None = None) -> dict:
    """Build one chunk: text prefixed with its context + metadata for citations."""
    context = f"{law} > {article['title']} > {article['chapter']} > {article['article']}"
    match = re.search(r"L\d+\.\d+[-.]\d+", article["article"])
    metadata = {
        "law": law,
        "title": article["title"],
        "chapter": article["chapter"],
        "article": article["article"],
        "article_id": match.group(0) if match else None,
    }
    if extra:
        metadata.update(extra)
    return {"text": f"{context}\n\n{body.strip()}", "metadata": metadata}


def build_chunks(law: str, articles: list[dict]) -> list[dict]:
    chunks: list[dict] = []

    for article in articles:
        body = "\n".join(article["lines"]).strip()
        if not body:
            continue

        # Short article: one chunk
        if len(body) <= MAX_ARTICLE_LENGTH:
            chunks.append(make_chunk(law, article, body))
            continue

        # Long article with a numbered list (e.g. definitions): one item per chunk
        parts = re.split(r"(?m)^(?=\d{1,2}\. )", body)
        if len(parts) > 2:
            intro = parts[0].strip()
    
            DEFINITION_ITEM = re.compile(r"^\d+\.\s*«\s*([^»]+?)\s*»")

            for part in parts[1:]:
                number = int(re.match(r"(\d+)\.", part).group(1))
                term = DEFINITION_ITEM.match(part)

                if term:   # "8. « cyclomoteur » : ..." -> it is a definition
                    chunk_text = f"Définition de : {term.group(1)}\n{part}"
                else:      # ordinary list: keep the intro sentence for context
                    chunk_text = f"{intro}\n{part}"

                chunks.append(make_chunk(law, article, chunk_text, {"item": number}))
        else:
            # Long article without a list: generic splitting with overlap
            for i, part in enumerate(splitter.split_text(body), 1):
                chunks.append(make_chunk(law, article, part, {"part": i}))

    return chunks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--law", required=True, help="Name stored in the metadata")
    parser.add_argument("--start", help="Heading where the real text begins")
    args = parser.parse_args()

    source = Path(args.input)
    markdown = clean(source.read_text(encoding="utf-8"), args.start)
    articles = parse_articles(markdown)
    chunks = build_chunks(args.law, articles)

    output = Path("data/chunks") / f"{source.stem}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(articles)} articles -> {len(chunks)} chunks ({output})")


if __name__ == "__main__":
    main()