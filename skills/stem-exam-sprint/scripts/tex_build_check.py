#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""XeLaTeX dual-pass build auditor, cross-platform visual grid previewer, and delivery tool.

Cross-platform design:
- Uses Python 3 stdlib + xelatex + pdftoppm.
- Grid stitching uses zero-dependency Windows .NET System.Drawing on Windows,
  and automatically falls back to Pillow (PIL) on macOS / Linux.
- All verbose reports are written to JSON files; stdout stays concise.
"""

import argparse
import glob
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile


def run_cmd_bytes(cmd, cwd=None, timeout=180):
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
    )
    out = proc.stdout.decode("utf-8", errors="replace")
    err = proc.stderr.decode("utf-8", errors="replace")
    return proc.returncode, out, err


def write_json(data, path):
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def audit_latex_log(log_path):
    if not os.path.isfile(log_path):
        return {
            "log_found": False,
            "pages": 0,
            "overfull_count": -1,
            "missing_char_count": -1,
            "undefined_count": -1,
            "error_count": 1,
            "overfull_hbox": [],
            "missing_chars": [],
            "undefined_refs": [],
            "errors": ["Log file not found"],
        }
    raw = open(log_path, "rb").read()
    text = raw.decode("utf-8", errors="replace")
    lines = text.splitlines()

    overfull = []
    missing_chars = []
    undefined_refs = []
    errors = []
    pages = 0

    for idx, line in enumerate(lines, start=1):
        if "Overfull \\hbox" in line:
            overfull.append({"line": idx, "msg": line.strip()})
        if "Missing character:" in line:
            missing_chars.append({"line": idx, "msg": line.strip()})
        if (
            "Undefined control sequence" in line
            or "LaTeX Warning: Reference" in line
            or "LaTeX Warning: Citation" in line
            or "There were undefined references" in line
        ):
            undefined_refs.append({"line": idx, "msg": line.strip()})
        if line.startswith("! "):
            errors.append({"line": idx, "msg": line.strip()})
        m_page = re.search(r"Output written on .*?\((\d+)\s+pages?", line)
        if m_page:
            pages = int(m_page.group(1))

    return {
        "log_found": True,
        "pages": pages,
        "overfull_count": len(overfull),
        "missing_char_count": len(missing_chars),
        "undefined_count": len(undefined_refs),
        "error_count": len(errors),
        "overfull_hbox": overfull[:50],
        "missing_chars": missing_chars[:50],
        "undefined_refs": undefined_refs[:50],
        "errors": errors[:30],
    }


def cmd_build(args):
    tex_path = os.path.abspath(args.tex)
    if not os.path.isfile(tex_path):
        print(f"Error: TeX file not found: {tex_path}", file=sys.stderr)
        sys.exit(1)

    work_dir = os.path.dirname(tex_path)
    tex_name = os.path.basename(tex_path)
    stem = os.path.splitext(tex_name)[0]
    pdf_path = os.path.join(work_dir, f"{stem}.pdf")
    log_path = os.path.join(work_dir, f"{stem}.log")

    xelatex = shutil.which("xelatex")
    if not xelatex:
        print("Error: xelatex not found on PATH.", file=sys.stderr)
        sys.exit(1)

    run_results = []
    for run_idx in range(1, args.runs + 1):
        rc, out, err = run_cmd_bytes(
            [xelatex, "-interaction=nonstopmode", "-halt-on-error", tex_name],
            cwd=work_dir,
            timeout=args.timeout,
        )
        run_results.append({
            "run": run_idx,
            "exit_code": rc,
            "stdout_tail": out.splitlines()[-15:],
            "stderr_tail": err.splitlines()[-10:],
        })
        if rc != 0:
            break

    audit = audit_latex_log(log_path)
    pdf_size = os.path.getsize(pdf_path) if os.path.isfile(pdf_path) else 0
    all_ok = all(r["exit_code"] == 0 for r in run_results) and pdf_size > 0
    quality_green = (
        all_ok
        and audit.get("overfull_count", 1) == 0
        and audit.get("missing_char_count", 1) == 0
        and audit.get("undefined_count", 1) == 0
        and audit.get("error_count", 1) == 0
    )

    report = {
        "tex": tex_path,
        "pdf": pdf_path,
        "pdf_bytes": pdf_size,
        "compile_ok": all_ok,
        "quality_green": quality_green,
        "runs": run_results,
        "audit": audit,
    }
    write_json(report, args.output)

    print(
        f"Build {'OK' if all_ok else 'FAILED'} | "
        f"Pages={audit.get('pages', 0)} | Bytes={pdf_size} | "
        f"Overfull={audit.get('overfull_count', -1)} | "
        f"MissingChar={audit.get('missing_char_count', -1)} | "
        f"Undef={audit.get('undefined_count', -1)} | "
        f"Report: {args.output}"
    )
    if not all_ok:
        sys.exit(1)


def make_grids_windows(page_files, out_dir, cols, rows):
    per_grid = cols * rows
    groups = [page_files[i : i + per_grid] for i in range(0, len(page_files), per_grid)]
    grid_paths = []

    ps_script = r"""
param([string]$SpecJson)
Add-Type -AssemblyName System.Drawing
$spec = Get-Content -Raw -Encoding UTF8 $SpecJson | ConvertFrom-Json
$cols = [int]$spec.cols
$cellW = 460
$cellH = 650
$pad = 14
$labelH = 26

foreach ($g in $spec.groups) {
    $files = @($g.files)
    $actualRows = [Math]::Ceiling($files.Count / [double]$cols)
    if ($actualRows -lt 1) { $actualRows = 1 }
    $W = $cols * $cellW + ($cols + 1) * $pad
    $H = $actualRows * ($cellH + $labelH) + ($actualRows + 1) * $pad

    $bmp = New-Object System.Drawing.Bitmap($W, $H)
    $gfx = [System.Drawing.Graphics]::FromImage($bmp)
    $gfx.Clear([System.Drawing.Color]::FromArgb(242, 245, 249))
    $gfx.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $font = New-Object System.Drawing.Font("Segoe UI", 11, [System.Drawing.FontStyle]::Bold)
    $brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(31, 78, 121))
    $pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(190, 202, 216), 1)

    for ($i = 0; $i -lt $files.Count; $i++) {
        $r = [Math]::Floor($i / $cols)
        $c = $i % $cols
        $x = $pad + $c * ($cellW + $pad)
        $y = $pad + $r * ($cellH + $labelH + $pad)
        $f = $files[$i]
        $name = [System.IO.Path]::GetFileNameWithoutExtension($f)
        $gfx.DrawString($name, $font, $brush, $x + 2, $y + 2)
        $imgY = $y + $labelH
        $img = [System.Drawing.Image]::FromFile($f)
        try {
            $scale = [Math]::Min($cellW / [double]$img.Width, $cellH / [double]$img.Height)
            $dw = [int]([Math]::Round($img.Width * $scale))
            $dh = [int]([Math]::Round($img.Height * $scale))
            $dx = $x + [int](($cellW - $dw) / 2)
            $dy = $imgY + [int](($cellH - $dh) / 2)
            $gfx.FillRectangle([System.Drawing.Brushes]::White, $dx, $dy, $dw, $dh)
            $gfx.DrawImage($img, $dx, $dy, $dw, $dh)
            $gfx.DrawRectangle($pen, $dx, $dy, $dw, $dh)
        } finally {
            $img.Dispose()
        }
    }
    $bmp.Save($g.out_path, [System.Drawing.Imaging.ImageFormat]::Png)
    $pen.Dispose(); $brush.Dispose(); $font.Dispose(); $gfx.Dispose(); $bmp.Dispose()
}
"""
    spec_groups = []
    for idx, grp in enumerate(groups, start=1):
        gp = os.path.join(out_dir, f"grid_{idx:02d}.png")
        grid_paths.append(gp)
        spec_groups.append({"files": grp, "out_path": gp})

    with tempfile.TemporaryDirectory() as td:
        ps_file = os.path.join(td, "make_grids.ps1")
        spec_file = os.path.join(td, "spec.json")
        with open(ps_file, "w", encoding="utf-8-sig") as f:
            f.write(ps_script)
        with open(spec_file, "w", encoding="utf-8") as f:
            json.dump({"cols": cols, "rows": rows, "groups": spec_groups}, f, ensure_ascii=False)

        rc, out, err = run_cmd_bytes(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_file, "-SpecJson", spec_file],
            timeout=180,
        )
        if rc != 0:
            raise RuntimeError(f"PowerShell grid stitching failed (rc={rc}): {err or out}")

    return grid_paths


def make_grids_pillow(page_files, out_dir, cols, rows):
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise RuntimeError(
            "Pillow is required for contact-sheet stitching on macOS/Linux. "
            "Install via `pip install pillow` or run with `uv run --with pillow`."
        ) from exc

    per_grid = cols * rows
    groups = [page_files[i : i + per_grid] for i in range(0, len(page_files), per_grid)]
    cell_w, cell_h, pad, label_h = 460, 650, 14, 24
    grid_paths = []

    for g_idx, grp in enumerate(groups, start=1):
        actual_rows = max(1, (len(grp) + cols - 1) // cols)
        w = cols * cell_w + (cols + 1) * pad
        h = actual_rows * (cell_h + label_h) + (actual_rows + 1) * pad
        canvas = Image.new("RGB", (w, h), (242, 245, 249))
        draw = ImageDraw.Draw(canvas)

        for i, fp in enumerate(grp):
            r, c = divmod(i, cols)
            x = pad + c * (cell_w + pad)
            y = pad + r * (cell_h + label_h + pad)
            name = os.path.splitext(os.path.basename(fp))[0]
            draw.text((x + 2, y + 4), name, fill=(31, 78, 121))
            img_y = y + label_h
            with Image.open(fp) as im:
                im = im.convert("RGB")
                scale = min(cell_w / im.width, cell_h / im.height)
                dw = max(1, int(round(im.width * scale)))
                dh = max(1, int(round(im.height * scale)))
                resized = im.resize((dw, dh), Image.Resampling.LANCZOS)
                dx = x + (cell_w - dw) // 2
                dy = img_y + (cell_h - dh) // 2
                canvas.paste(resized, (dx, dy))
                draw.rectangle([dx, dy, dx + dw, dy + dh], outline=(190, 202, 216), width=1)

        out_path = os.path.join(out_dir, f"grid_{g_idx:02d}.png")
        canvas.save(out_path, "PNG")
        grid_paths.append(out_path)

    return grid_paths


def make_grids(page_files, out_dir, cols, rows):
    if platform.system() == "Windows":
        return make_grids_windows(page_files, out_dir, cols, rows)
    return make_grids_pillow(page_files, out_dir, cols, rows)


def cmd_preview(args):
    pdf_path = os.path.abspath(args.pdf)
    if not os.path.isfile(pdf_path):
        print(f"Error: PDF file not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        print("Error: pdftoppm not found on PATH (install poppler / TeX Live).", file=sys.stderr)
        sys.exit(1)

    out_dir = os.path.abspath(args.output_dir)
    pages_dir = os.path.join(out_dir, "pages")
    os.makedirs(pages_dir, exist_ok=True)

    for old in glob.glob(os.path.join(pages_dir, "page-*.png")):
        os.remove(old)
    for old in glob.glob(os.path.join(out_dir, "grid_*.png")):
        os.remove(old)

    prefix = os.path.join(pages_dir, "page")
    rc, out, err = run_cmd_bytes(
        [pdftoppm, "-png", "-r", str(args.dpi), pdf_path, prefix],
        timeout=180,
    )
    if rc != 0:
        print(f"Error: pdftoppm failed (rc={rc}): {err or out}", file=sys.stderr)
        sys.exit(1)

    page_files = sorted(glob.glob(os.path.join(pages_dir, "page-*.png")))
    if not page_files:
        print("Error: No page images rendered by pdftoppm.", file=sys.stderr)
        sys.exit(1)

    grids = make_grids(page_files, out_dir, args.cols, args.rows)
    report_path = args.output or os.path.join(out_dir, "preview_report.json")
    report = {
        "pdf": pdf_path,
        "dpi": args.dpi,
        "page_count": len(page_files),
        "cols": args.cols,
        "rows": args.rows,
        "grid_count": len(grids),
        "grids": grids,
    }
    write_json(report, report_path)
    print(f"Preview OK | Pages={len(page_files)} | Grids={len(grids)} | Dir: {out_dir}")


def cmd_deliver(args):
    tex_src = os.path.abspath(args.tex)
    pdf_src = os.path.abspath(args.pdf)
    dest_dir = os.path.abspath(args.dest_dir)

    for p, lbl in ((tex_src, "TeX"), (pdf_src, "PDF")):
        if not os.path.isfile(p):
            print(f"Error: {lbl} file not found: {p}", file=sys.stderr)
            sys.exit(1)

    os.makedirs(dest_dir, exist_ok=True)
    pdf_dst = os.path.join(dest_dir, f"{args.basename}.pdf")
    tex_dst = os.path.join(dest_dir, f"{args.basename}.tex")

    shutil.copy2(pdf_src, pdf_dst)
    shutil.copy2(tex_src, tex_dst)

    pdf_ok = os.path.getsize(pdf_src) == os.path.getsize(pdf_dst) and os.path.getsize(pdf_dst) > 0
    tex_ok = os.path.getsize(tex_src) == os.path.getsize(tex_dst) and os.path.getsize(tex_dst) > 0

    report = {
        "pdf_src": pdf_src,
        "pdf_dst": pdf_dst,
        "pdf_bytes": os.path.getsize(pdf_dst),
        "tex_src": tex_src,
        "tex_dst": tex_dst,
        "tex_bytes": os.path.getsize(tex_dst),
        "verified": pdf_ok and tex_ok,
    }
    write_json(report, args.output)
    print(
        f"Deliver {'OK' if report['verified'] else 'FAILED'} | "
        f"PDF={report['pdf_bytes']}B | TeX={report['tex_bytes']}B | Dest: {dest_dir}"
    )
    if not report["verified"]:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="XeLaTeX dual-pass build auditor, cross-platform visual grid previewer, and file delivery tool."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="Run XeLaTeX twice and audit logs for Overfull/MissingChar/Undefined.")
    p_build.add_argument("--tex", required=True, help="Path to main .tex file.")
    p_build.add_argument("--output", required=True, help="Output JSON report path.")
    p_build.add_argument("--runs", type=int, default=2, help="Number of XeLaTeX passes (default: 2).")
    p_build.add_argument("--timeout", type=int, default=180, help="Timeout per pass in seconds.")

    p_prev = sub.add_parser("preview", help="Render PDF pages and stitch contact-sheet grids.")
    p_prev.add_argument("--pdf", required=True, help="Path to compiled .pdf file.")
    p_prev.add_argument("--output-dir", required=True, help="Directory for page PNGs and grid_XX.png.")
    p_prev.add_argument("--cols", type=int, required=True, help="Number of columns per grid image.")
    p_prev.add_argument("--rows", type=int, required=True, help="Number of rows per grid image.")
    p_prev.add_argument("--dpi", type=int, default=130, help="Render DPI for pdftoppm (default: 130).")
    p_prev.add_argument("--output", default=None, help="Optional JSON report path.")

    p_deliv = sub.add_parser("deliver", help="Copy verified .pdf and .tex to target course folder.")
    p_deliv.add_argument("--tex", required=True, help="Source .tex path.")
    p_deliv.add_argument("--pdf", required=True, help="Source .pdf path.")
    p_deliv.add_argument("--dest-dir", required=True, help="Target course directory.")
    p_deliv.add_argument("--basename", required=True, help="Target filename without extension.")
    p_deliv.add_argument("--output", required=True, help="Output JSON report path.")

    args = parser.parse_args()
    if args.command == "build":
        cmd_build(args)
    elif args.command == "preview":
        cmd_preview(args)
    elif args.command == "deliver":
        cmd_deliver(args)


if __name__ == "__main__":
    main()
