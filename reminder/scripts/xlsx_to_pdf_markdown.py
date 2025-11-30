import argparse
import csv
import hashlib
import sys
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from openpyxl import load_workbook
from markdownify import markdownify as md
from readability import Document

def read_urls(path: Path, sheet: str | None, column_name: str | None) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(str(path))
    ext = path.suffix.lower()
    if ext in {".xlsx", ".xlsm"}:
        wb = load_workbook(filename=str(path), read_only=True)
        ws = wb[sheet] if sheet else wb.active
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            return []
        header = [str(x).strip() if x is not None else "" for x in rows[0]]
        candidates = [c.lower() for c in ["url", "链接", "link", "地址"]]
        target_idx = None
        if column_name:
            for i, h in enumerate(header):
                if h.lower() == column_name.lower():
                    target_idx = i
                    break
        if target_idx is None:
            for i, h in enumerate(header):
                if h.lower() in candidates:
                    target_idx = i
                    break
        if target_idx is None:
            target_idx = 0
        data = []
        for r in rows[1:]:
            if target_idx < len(r):
                v = r[target_idx]
                if v:
                    s = str(v).strip()
                    if s:
                        data.append(s)
        return data
    if ext == ".csv":
        with path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = [fn.strip() for fn in reader.fieldnames or []]
            idx_name = None
            if column_name and column_name in fieldnames:
                idx_name = column_name
            else:
                for n in fieldnames:
                    if n.lower() in {"url", "链接", "link", "地址"}:
                        idx_name = n
                        break
            if idx_name is None:
                idx_name = fieldnames[0] if fieldnames else None
            urls = []
            for row in reader:
                v = row.get(idx_name, "").strip()
                if v:
                    urls.append(v)
            return urls
    raise ValueError(ext)

def slugify(url: str) -> str:
    p = urlparse(url)
    if p.scheme in {"http", "https"}:
        base = f"{p.netloc}{p.path}" or "page"
    else:
        try:
            base = Path(url).name or "file"
        except Exception:
            base = p.path or "file"
    base = base.replace("/", "-").replace("\\", "-")
    base = "".join(ch if ch.isalnum() else "-" for ch in base)
    base = "-".join(filter(None, base.split("-")))
    h = hashlib.sha1(url.encode("utf-8")).hexdigest()[:8]
    return f"{base}-{h}"[:200]

def to_markdown(html: str) -> str:
    try:
        d = Document(html)
        art = d.summary(html_partial=True)
        return md(art, heading_style="ATX")
    except Exception:
        return md(html, heading_style="ATX")

def process_urls(urls: list[str], out_dir: Path, timeout_ms: int) -> list[dict]:
    out_pdfs = out_dir / "pdfs"
    out_mds = out_dir / "markdown"
    out_pdfs.mkdir(parents=True, exist_ok=True)
    out_mds.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        for url in urls:
            entry = {"url": url, "pdf": "", "md": "", "status": "ok", "error": ""}
            try:
                p = urlparse(url)
                is_local = False
                local_html = None
                if p.scheme == "file":
                    lp = Path(p.path.lstrip("/"))
                    if lp.exists():
                        local_html = lp.read_text(encoding="utf-8", errors="ignore")
                        is_local = True
                elif "://" not in url and Path(url).exists():
                    local_html = Path(url).read_text(encoding="utf-8", errors="ignore")
                    is_local = True
                if is_local:
                    page.set_content(local_html)
                else:
                    page.goto(url, wait_until="networkidle", timeout=timeout_ms)
                s = slugify(url)
                pdf_path = out_pdfs / f"{s}.pdf"
                try:
                    page.pdf(path=str(pdf_path), format="A4", print_background=True, margin={"top": "20mm", "bottom": "20mm", "left": "10mm", "right": "10mm"})
                    entry["pdf"] = str(pdf_path)
                except Exception as e:
                    entry["status"] = "pdf_failed"
                    entry["error"] = str(e)
                html = page.content()
                md_text = to_markdown(html)
                md_path = out_mds / f"{s}.md"
                md_path.write_text(md_text, encoding="utf-8")
                entry["md"] = str(md_path)
            except Exception as e:
                entry["status"] = "load_failed"
                entry["error"] = str(e)
            results.append(entry)
        context.close()
        browser.close()
    return results

def write_log(rows: list[dict], out_dir: Path):
    log_path = out_dir / "log.csv"
    with log_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["url", "pdf", "md", "status", "error"])
        w.writeheader()
        for r in rows:
            w.writerow(r)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--excel", type=str, default="links.xlsx")
    parser.add_argument("--sheet", type=str, default=None)
    parser.add_argument("--column", type=str, default=None)
    parser.add_argument("--output", type=str, default="output")
    parser.add_argument("--timeout", type=int, default=45)
    args = parser.parse_args()
    src = Path(args.excel)
    urls = read_urls(src, args.sheet, args.column)
    if not urls:
        print("no urls")
        sys.exit(1)
    out_dir = Path(args.output)
    rows = process_urls(urls, out_dir, args.timeout * 1000)
    write_log(rows, out_dir)
    ok = sum(1 for r in rows if r["status"] == "ok")
    print(f"done: {len(rows)} total, {ok} ok")

if __name__ == "__main__":
    main()
