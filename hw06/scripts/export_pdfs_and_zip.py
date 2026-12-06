"""Export Markdown reports to crisp PDFs (via headless Chrome/Edge) and build the final HW06 .zip package.

Usage:
  python hw06/scripts/export_pdfs_and_zip.py --grade 095
"""

import argparse
import html
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]       # .../eshop-sut/hw06
REPO_ROOT = ROOT.parent                          # .../eshop-sut
WORKSPACE_ROOT = REPO_ROOT.parent                # .../HW06_API_Testing
STUDENT_ID = "23120279"

BROWSER_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]


def enhance_image_for_pdf(src_rel: str, base_dir: Path, img_cache_dir: Path) -> str:
    """Upscale & lightly sharpen sub-1800px screenshots losslessly for crisp PDF rendering."""
    src_path = (base_dir / src_rel).resolve()
    if not src_path.exists():
        return src_rel
    with Image.open(src_path) as im:
        w, h = im.size
        if w >= 1800 or h >= 1800:
            return src_path.as_uri()
        rgb = im.convert("RGB")
        upscaled = rgb.resize((w * 2, h * 2), Image.Resampling.LANCZOS)
        sharpened = upscaled.filter(ImageFilter.UnsharpMask(radius=1.0, percent=115, threshold=2))
        out_name = re.sub(r"[^a-zA-Z0-9._-]", "_", src_rel) + "_hi.png"
        out_path = img_cache_dir / out_name
        sharpened.save(out_path, format="PNG", optimize=True)
        return out_path.as_uri()


def md_inline(text: str, base_dir: Path, img_cache_dir: Path) -> str:
    text = html.escape(text, quote=False)

    def repl_img(m):
        alt, src = m.group(1), m.group(2)
        resolved = enhance_image_for_pdf(src, base_dir, img_cache_dir)
        return f'<figure><img src="{resolved}" alt="{alt}" /><figcaption>{alt}</figcaption></figure>'

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    return text


def md_to_html(md_text: str, base_dir: Path, img_cache_dir: Path, title: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    in_ul = False
    in_ol = False
    in_code = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        line = lines[i]
        if line.strip() == "<!-- PAGE_BREAK -->":
            close_lists()
            out.append('<div class="page-break"></div>')
            i += 1
            continue
        if line.strip().startswith("```"):
            close_lists()
            if not in_code:
                out.append("<pre><code>")
                in_code = True
            else:
                out.append("</code></pre>")
                in_code = False
            i += 1
            continue
        if in_code:
            out.append(html.escape(line))
            i += 1
            continue

        s = line.strip()
        if not s:
            close_lists()
            i += 1
            continue
        if s == "---":
            close_lists()
            i += 1
            continue

        # Table
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip()):
            close_lists()
            raw_headers = [c.strip() for c in s.strip("|").split("|")]
            headers = [md_inline(h, base_dir, img_cache_dir) for h in raw_headers]
            tbl_cls = ""
            if raw_headers and raw_headers[0] == "API":
                tbl_cls = ' class="api-summary"'
            elif raw_headers and raw_headers[0] == "Pool":
                tbl_cls = ' class="pool-table"'
            elif raw_headers and raw_headers[0] == "Bug ID":
                tbl_cls = ' class="compact-id"'
            out.append(f"<table{tbl_cls}><thead><tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [md_inline(c.strip(), base_dir, img_cache_dir) for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", s)
        if hm:
            close_lists()
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{md_inline(hm.group(2), base_dir, img_cache_dir)}</h{lvl}>")
            i += 1
            continue

        # Blockquote
        if s.startswith(">"):
            close_lists()
            out.append(f"<blockquote>{md_inline(s.lstrip('>').strip(), base_dir, img_cache_dir)}</blockquote>")
            i += 1
            continue

        # Bullet list
        if re.match(r"^[-*]\s+", s):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{md_inline(re.sub(r'^[-*]\s+', '', s), base_dir, img_cache_dir)}</li>")
            i += 1
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", s):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{md_inline(re.sub(r'^\d+\.\s+', '', s), base_dir, img_cache_dir)}</li>")
            i += 1
            continue

        close_lists()
        rendered = md_inline(s, base_dir, img_cache_dir)
        out.append(rendered if rendered.startswith("<figure>") and rendered.endswith("</figure>") else f"<p>{rendered}</p>")
        i += 1

    close_lists()
    base_href = base_dir.resolve().as_uri() + "/"
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<base href="{base_href}" />
<title>{html.escape(title)}</title>
<style>
  @page {{ size: A4; margin: 14mm 13mm; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 10pt; line-height: 1.5; color: #1f2328; }}
  h1 {{ font-size: 18pt; color: #1f4e78; margin: 0 0 10px; padding: 0; border: none; }}
  h2 {{ font-size: 13.5pt; color: #1f4e78; margin: 20px 0 8px; padding: 0; border: none; page-break-after: avoid; }}
  h3 {{ font-size: 11.2pt; color: #24292f; margin: 14px 0 6px; page-break-after: avoid; }}
  h4 {{ font-size: 10.5pt; color: #1f4e78; margin: 12px 0 4px; page-break-after: avoid; }}
  .page-break {{ page-break-before: always; }}
  table {{ border-collapse: collapse; width: 100%; margin: 10px 0 14px; font-size: 8.8pt; page-break-inside: auto; }}
  th, td {{ border: 1px solid #d0d7de; padding: 5px 6px; text-align: left; vertical-align: top; word-break: normal; overflow-wrap: break-word; }}
  th {{ background: #1f4e78; color: #ffffff; font-weight: 600; }}
  th code {{ background: rgba(255,255,255,0.2); color: #ffffff; }}
  tr:nth-child(even) td {{ background: #f6f8fa; }}
  /* Wide API column for Table 2.1 */
  table.api-summary th:first-child, table.api-summary td:first-child {{ width: 34%; min-width: 205px; }}
  table.api-summary th:not(:first-child), table.api-summary td:not(:first-child) {{ text-align: center; white-space: nowrap; }}
  table.api-summary td:last-child {{ white-space: normal; min-width: 82px; }}
  /* Pool selection table (Section 1) */
  table.pool-table th:first-child, table.pool-table td:first-child {{ white-space: nowrap; width: 58px; }}
  table.pool-table td:nth-child(2) {{ width: 25%; }}
  table.pool-table td:nth-child(3) {{ width: 22%; }}
  /* Compact ID column for Bug tables */
  table.compact-id th:first-child, table.compact-id td:first-child {{ white-space: nowrap; width: 64px; }}
  table.compact-id td:nth-child(2) {{ min-width: 140px; }}
  table.compact-id td:nth-child(3), table.compact-id td:nth-child(4), table.compact-id td:nth-child(5) {{ white-space: nowrap; text-align: center; }}
  code {{ background: #eff1f3; padding: 1px 4px; border-radius: 3px; font-family: Consolas, monospace; font-size: 8.6pt; }}
  pre {{ background: #f6f8fa; padding: 10px; border-radius: 5px; overflow-x: auto; font-size: 8.5pt; }}
  blockquote {{ border-left: 4px solid #1f4e78; margin: 8px 0; padding: 5px 12px; background: #f6f8fa; color: #333; }}
  p:has(+ figure) {{ page-break-after: avoid; margin-bottom: 4px; }}
  figure {{ margin: 10px 0 14px; text-align: center; page-break-inside: avoid; }}
  figure img {{ width: auto; max-width: 100%; max-height: 238mm; height: auto; display: block; margin: 0 auto; border: 1px solid #d0d7de; border-radius: 4px; image-rendering: -webkit-optimize-contrast; }}
  figcaption {{ font-size: 8.5pt; color: #57606a; margin-top: 4px; font-style: italic; }}
  a {{ color: #0969da; text-decoration: none; }}
</style>
</head>
<body>
{"".join(out)}
</body>
</html>"""


def render_pdf(md_paths: list[Path], out_pdf: Path, title: str):
    browser = next((b for b in BROWSER_CANDIDATES if b.exists()), None)
    if not browser:
        raise RuntimeError("No headless Chrome or Edge found for PDF export.")

    combined_md = "\n\n<!-- PAGE_BREAK -->\n\n".join(p.read_text(encoding="utf-8") for p in md_paths)
    tmp_dir = Path(tempfile.mkdtemp(prefix="hw06_pdf_"))
    try:
        html_doc = md_to_html(combined_md, ROOT, tmp_dir, title)
        tmp_html = tmp_dir / "doc.html"
        tmp_html.write_text(html_doc, encoding="utf-8")

        tmp_pdf = tmp_dir / "out.pdf"
        res = subprocess.run(
            [
                str(browser),
                "--headless",
                "--disable-gpu",
                "--force-device-scale-factor=2",
                "--no-pdf-header-footer",
                f"--print-to-pdf={tmp_pdf.resolve()}",
                tmp_html.resolve().as_uri(),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        assert tmp_pdf.exists() and tmp_pdf.stat().st_size > 1024, f"PDF render failed: {res.stderr}"
        try:
            shutil.copyfile(tmp_pdf, out_pdf)
        except PermissionError as exc:
            raise PermissionError(
                f"Cannot overwrite {out_pdf.name} — please close it in your PDF viewer/browser and re-run!"
            ) from exc
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    assert out_pdf.exists() and out_pdf.stat().st_size > 1024, f"PDF export failed: {out_pdf}"


def export_git_log():
    log_path = ROOT / "git_commit_log.txt"
    res = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "log", "--stat", "--decorate", "--date=iso"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    log_path.write_text(res.stdout, encoding="utf-8")
    return log_path


def verify_and_zip(grade: str):
    assert re.match(r"^\d{3}$", grade) and 0 <= int(grade) <= 100, "Grade must be 3 digits in [000, 100]"

    log_path = export_git_log()
    print(f"OK: Exported {log_path.name}")

    main_pdf = ROOT / f"HW06_Main_Report_{STUDENT_ID}.pdf"
    render_pdf([ROOT / f"HW06_Main_Report_{STUDENT_ID}.md"], main_pdf, "HW06 Main Report - Nguyen Le Quang Kan (23120279)")
    print(f"OK: Exported {main_pdf.name} ({main_pdf.stat().st_size // 1024} KB)")

    audit_pdf = ROOT / f"AI_Audit_and_Critique_{STUDENT_ID}.pdf"
    render_pdf([ROOT / "AI_Critique.md", ROOT / "AI_Audit_Report.md"], audit_pdf, "HW06 AI Critique & Audit Report - Nguyen Le Quang Kan (23120279)")
    print(f"OK: Exported {audit_pdf.name} ({audit_pdf.stat().st_size // 1024} KB)")

    critique_paras = [
        l.strip()
        for l in (ROOT / "AI_Critique.md").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.startswith("#")
    ]
    wc = len(" ".join(critique_paras).split())
    assert 200 <= wc <= 300, f"AI Critique word count {wc} outside mandatory [200, 300]!"
    print(f"OK: AI Critique word count = {wc} words (within 200-300)")

    required_files = [
        ROOT / "README.md",
        ROOT / f"HW06_Main_Report_{STUDENT_ID}.md",
        main_pdf,
        ROOT / "AI_Audit_Report.md",
        ROOT / "AI_Critique.md",
        audit_pdf,
        ROOT / "CICD_Report.md",
        ROOT / "Bug_Report.md",
        ROOT / f"HW06_TestCases_{STUDENT_ID}.xlsx",
        log_path,
        ROOT / "postman" / f"EShop_HW06_{STUDENT_ID}.postman_collection.json",
        ROOT / "reports" / "newman_report.html",
        ROOT / "agent_skill" / "pseudocode.md",
        ROOT / "agent_skill" / "test_generator_pseudocode.py",
        ROOT / "screenshots" / "postman_console_student_id.jpg",
        ROOT / "screenshots" / "ci_pass.png",
        ROOT / "screenshots" / "ci_fail.png",
    ]
    missing = [str(p.relative_to(ROOT)) for p in required_files if not p.exists()]
    assert not missing, f"Missing mandatory files: {missing}"

    warnings = []
    diag_candidates = list((ROOT / "agent_skill").glob("*diagram*.png")) + list((ROOT / "agent_skill").glob("*diagram*.jpg")) + list((ROOT / "agent_skill").glob("*diagram*.svg"))
    if not diag_candidates:
        warnings.append("MISSING self-drawn diagram in hw06/agent_skill/ (e.g., test_generator_diagram.png) — REQUIRED by Section 7 & 11!")
    issue_shots = list((ROOT / "screenshots").glob("*issue*")) + list((ROOT / "screenshots" / "issues").glob("*")) if (ROOT / "screenshots").exists() else []
    if not issue_shots:
        warnings.append("MISSING GitHub Issues screenshots in hw06/screenshots/issues/ — REQUIRED by Section 6.5 & 14!")

    zip_path = WORKSPACE_ROOT / f"{STUDENT_ID}_HW06_AI_API_{grade}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ROOT.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                zf.write(p, arcname=p.relative_to(ROOT))
        wf = REPO_ROOT / ".github" / "workflows" / "api-tests.yml"
        if wf.exists():
            zf.write(wf, arcname=".github/workflows/api-tests.yml")

    print(f"OK: Built {zip_path} ({zip_path.stat().st_size // 1024} KB)")
    if warnings:
        print("\nWARNINGS BEFORE SUBMITTING TO MOODLE:")
        for w in warnings:
            print("  -", w)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--grade", default="095", help="3-digit self-assessed grade in [000, 100], e.g. 095")
    args = parser.parse_args()
    verify_and_zip(args.grade)


if __name__ == "__main__":
    main()
