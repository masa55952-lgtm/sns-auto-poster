"""pdfs/ フォルダのPDFを読み込んで知識ベース(JSON)を構築する"""
import json
import hashlib
from pathlib import Path

PDFS_DIR = Path(__file__).parent / "pdfs"
DATA_DIR = Path(__file__).parent / "data"
KB_PATH = DATA_DIR / "knowledge_base.json"


def _pdf_hash(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def extract_text_from_pdf(pdf_path: Path) -> str:
    try:
        import pypdf
        reader = pypdf.PdfReader(str(pdf_path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    except ImportError:
        raise ImportError("pypdf が必要です: pip install pypdf")


def build_knowledge_base(force: bool = False) -> dict:
    DATA_DIR.mkdir(exist_ok=True)

    existing: dict = {}
    if KB_PATH.exists():
        with open(KB_PATH, encoding="utf-8") as f:
            existing = json.load(f)

    pdf_files = list(PDFS_DIR.glob("*.pdf"))
    if not pdf_files:
        print("pdfs/ フォルダにPDFがありません。スキップします。")
        return existing

    updated = False
    for pdf_path in pdf_files:
        file_hash = _pdf_hash(pdf_path)
        if not force and pdf_path.name in existing and existing[pdf_path.name]["hash"] == file_hash:
            print(f"  スキップ（変更なし）: {pdf_path.name}")
            continue

        print(f"  読み込み中: {pdf_path.name}")
        text = extract_text_from_pdf(pdf_path)
        existing[pdf_path.name] = {
            "hash": file_hash,
            "title": pdf_path.stem,
            "text": text,
            "chunks": _split_chunks(text),
        }
        updated = True

    if updated:
        with open(KB_PATH, "w", encoding="utf-8") as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)
        print(f"知識ベースを更新しました: {KB_PATH}")

    return existing


def load_knowledge_base() -> dict:
    if not KB_PATH.exists():
        return {}
    with open(KB_PATH, encoding="utf-8") as f:
        return json.load(f)


def get_random_chunks(n: int = 5) -> list[dict]:
    import random
    kb = load_knowledge_base()
    all_chunks = []
    for book_name, book_data in kb.items():
        for chunk in book_data.get("chunks", []):
            all_chunks.append({"book": book_data["title"], "text": chunk})
    if not all_chunks:
        return []
    return random.sample(all_chunks, min(n, len(all_chunks)))


def _split_chunks(text: str, chunk_size: int = 400) -> list[str]:
    text = " ".join(text.split())
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size) if text[i:i + chunk_size].strip()]
