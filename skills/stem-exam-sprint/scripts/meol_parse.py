#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""University MEOL saved-HTML online test parser & cross-platform contact-sheet builder.

Features:
- Pure Python 3 stdlib for parsing (zero third-party deps).
- Strict UTF-8 with GB18030 fallback (zero mojibake on mixed-encoding MEOL iframes).
- Strips student personal answers/scores by default (pure stems, figures, options, official answers).
- Rescues data:image/*;base64 inline figures, fixes .jsp-suffixed images via magic bytes,
  and filters browser-extension SVG widgets & viewer rotate icons.
- Contact-sheet stitching uses zero-dependency Windows .NET System.Drawing on Windows,
  with automatic Pillow (PIL) fallback on macOS / Linux.
"""

import argparse
import base64
import glob
import hashlib
import html as html_lib
import json
import os
import platform
import re
import struct
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import unquote


def extract_div_inner_by_class(html_text, target_class):
    """Extract inner HTML of the first <div> whose class contains target_class via tag-depth matching."""
    m = re.search(
        rf'<div\b[^>]*\bclass="[^"]*\b{re.escape(target_class)}\b[^"]*"[^>]*>',
        html_text,
        re.I,
    )
    if not m:
        return None
    start = m.end()
    depth = 1
    pos = start
    tag_re = re.compile(r"<(/?)div\b[^>]*>", re.I)
    while depth > 0:
        tm = tag_re.search(html_text, pos)
        if not tm:
            return html_text[start:]
        if tm.group(1) == "/":
            depth -= 1
            if depth == 0:
                return html_text[start : tm.start()]
        else:
            depth += 1
        pos = tm.end()
    return None


def read_html_smart(path):
    raw = open(path, "rb").read()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("gb18030", errors="replace")


def detect_img_ext(data, fallback=".png"):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return ".gif"
    if data.startswith(b"BM"):
        return ".bmp"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return ".webp"
    return fallback


def get_image_size(path):
    """Read (width, height) from PNG/JPEG/GIF/BMP headers using stdlib only."""
    try:
        with open(path, "rb") as f:
            head = f.read(32)
            if head.startswith(b"\x89PNG\r\n\x1a\n") and len(head) >= 24:
                w, h = struct.unpack(">II", head[16:24])
                return int(w), int(h)
            if head.startswith((b"GIF87a", b"GIF89a")) and len(head) >= 10:
                w, h = struct.unpack("<HH", head[6:10])
                return int(w), int(h)
            if head.startswith(b"BM") and len(head) >= 26:
                w, h = struct.unpack("<ii", head[18:26])
                return abs(int(w)), abs(int(h))
            if head.startswith(b"\xff\xd8"):
                f.seek(2)
                while True:
                    byte = f.read(1)
                    if not byte:
                        break
                    while byte == b"\xff":
                        byte = f.read(1)
                    if not byte:
                        break
                    marker = byte[0]
                    if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        seg = f.read(7)
                        if len(seg) >= 7:
                            h, w = struct.unpack(">HH", seg[3:7])
                            return int(w), int(h)
                        break
                    elif marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                        continue
                    else:
                        sz_bytes = f.read(2)
                        if len(sz_bytes) < 2:
                            break
                        sz = struct.unpack(">H", sz_bytes)[0]
                        if sz < 2:
                            break
                        f.seek(sz - 2, 1)
    except OSError:
        pass
    return 0, 0


class RichTextExtractor(HTMLParser):
    """Extracts clean text (preserving sub/sup) and ordered img src list from HTML fragment."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.chunks = []
        self.imgs = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t in ("script", "style"):
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        ad = dict(attrs)
        if t == "img":
            src = (ad.get("src") or ad.get("data-original") or "").strip()
            cls_val = (ad.get("class") or "").lower()
            img_id = (ad.get("id") or "").lower()
            src_low = src.replace("\\", "/").lower()
            if (
                not src
                or src_low.startswith("data:image/svg+xml")
                or "themes/default/images/" in src_low
                or "rotater" in src_low
                or "rotatel" in src_low
                or "close-icon" in cls_val
                or img_id == "verwerimg"
            ):
                return
            idx = len(self.imgs) + 1
            self.imgs.append(src)
            self.chunks.append(f" [IMG:{idx}] ")
        elif t == "br":
            self.chunks.append("\n")
        elif t == "sub":
            self.chunks.append("_{")
        elif t == "sup":
            self.chunks.append("^{")

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in ("script", "style") and self.skip_depth > 0:
            self.skip_depth -= 1
            return
        if self.skip_depth:
            return
        if t in ("p", "div", "li", "tr"):
            self.chunks.append("\n")
        elif t in ("sub", "sup"):
            self.chunks.append("}")

    def handle_data(self, data):
        if self.skip_depth:
            return
        self.chunks.append(data)

    def get_text(self):
        txt = "".join(self.chunks)
        txt = txt.replace("\xa0", " ").replace("\u3000", " ")
        txt = re.sub(r"[_^]\{\s*\}", "", txt)
        txt = re.sub(r"[ \t]+", " ", txt)
        txt = re.sub(r"\n[ \t]*\n+", "\n", txt)
        return txt.strip()


def extract_fragment_text_and_imgs(frag_html):
    p = RichTextExtractor()
    p.feed(frag_html or "")
    p.close()
    return p.get_text(), p.imgs


def resolve_rtf_block(block_html, base_dir):
    """Extract rich text + image sources from a MEOL title/rightAnswer block."""
    iframe_m = re.search(r'<iframe[^>]+src="([^"]+)"', block_html, re.I)
    if iframe_m:
        rel_src = html_lib.unescape(iframe_m.group(1)).strip()
        if_path = os.path.normpath(os.path.join(base_dir, unquote(rel_src)))
        if os.path.isfile(if_path):
            if_html = read_html_smart(if_path)
            body_m = re.search(r"<body[^>]*>(.*?)</body>", if_html, re.I | re.S)
            inner = body_m.group(1) if body_m else if_html
            txt, imgs = extract_fragment_text_and_imgs(inner)
            if txt or imgs:
                return txt, imgs, os.path.dirname(if_path)

    inp_m = re.search(r'<input[^>]+type="hidden"[^>]+value="([^"]*)"', block_html, re.I | re.S)
    if inp_m:
        val_html = html_lib.unescape(inp_m.group(1))
        txt, imgs = extract_fragment_text_and_imgs(val_html)
        return txt, imgs, base_dir

    txt, imgs = extract_fragment_text_and_imgs(block_html)
    return txt, imgs, base_dir


def save_image_asset(src, ref_dir, raw_dir, fig_dir, prefix, seen_hashes=None):
    """Save/copy image (base64 or local file) into fig_dir with ASCII name and real extension."""
    os.makedirs(fig_dir, exist_ok=True)
    if src.startswith("data:image/"):
        if src.startswith("data:image/svg+xml"):
            return None
        m = re.match(r"data:image/([a-zA-Z0-9+.-]+);base64,(.*)", src, re.S)
        if not m:
            return None
        b64_data = re.sub(r"\s+", "", m.group(2))
        try:
            data = base64.b64decode(b64_data)
        except Exception:
            return None
        h_digest = hashlib.sha1(data).hexdigest()
        if seen_hashes is not None:
            if h_digest in seen_hashes:
                return None
            seen_hashes.add(h_digest)
        ext = detect_img_ext(data, fallback=f".{m.group(1).lower()}")
        fname = f"{prefix}{ext}"
        out_path = os.path.join(fig_dir, fname)
        with open(out_path, "wb") as f:
            f.write(data)
        w, h = get_image_size(out_path)
        return {"file": fname, "w": w, "h": h, "source": "base64"}

    clean_src = unquote(html_lib.unescape(src)).split("?")[0].strip()
    candidates = [
        os.path.normpath(os.path.join(ref_dir, clean_src)),
        os.path.normpath(os.path.join(raw_dir, clean_src)),
    ]
    bname = os.path.basename(clean_src)
    if bname:
        candidates.append(os.path.join(ref_dir, bname))
        if not bname.endswith(".下载"):
            candidates.append(os.path.join(ref_dir, bname + ".下载"))

    found = None
    for c in candidates:
        if os.path.isfile(c):
            found = c
            break
    if not found:
        return None

    data = open(found, "rb").read()
    h_digest = hashlib.sha1(data).hexdigest()
    if seen_hashes is not None:
        if h_digest in seen_hashes:
            return None
        seen_hashes.add(h_digest)
    orig_ext = os.path.splitext(found)[1].lower()
    if orig_ext in (".jsp", ".do", ".php", ".下载", ""):
        orig_ext = ".png"
    ext = detect_img_ext(data, fallback=orig_ext)
    fname = f"{prefix}{ext}"
    out_path = os.path.join(fig_dir, fname)
    with open(out_path, "wb") as f:
        f.write(data)
    w, h = get_image_size(out_path)
    return {"file": fname, "w": w, "h": h, "source": "local"}


def parse_item_wrapper(wrapper_html, ref_dir, raw_dir, fig_dir, q_prefix):
    """Parse choice options from <div class="itemWrapper">, stripping student wrong-answer marks."""
    options = []
    opt_divs = re.findall(r'<div(?:\s+class="([^"]*)")?[^>]*>(.*?)</div>', wrapper_html, re.I | re.S)
    opt_idx = 0
    for cls, inner in opt_divs:
        cls_str = cls or ""
        txt, imgs = extract_fragment_text_and_imgs(inner)
        if not txt and not imgs:
            continue
        is_right = ("rightAnswer" in cls_str) or ("（答案）" in txt) or ("(答案)" in txt)
        clean_txt = re.sub(r"[（(]\s*答案\s*[）)]", "", txt).strip()
        clean_txt = re.sub(r"[（(]\s*学生答案\s*[）)]", "", clean_txt).strip()
        opt_idx += 1
        saved_imgs = []
        for i_idx, im_src in enumerate(imgs, start=1):
            rec = save_image_asset(im_src, ref_dir, raw_dir, fig_dir, f"{q_prefix}_opt{opt_idx}_{i_idx}")
            if rec:
                saved_imgs.append(rec)
        options.append({
            "index": opt_idx,
            "text": clean_txt,
            "is_answer": is_right,
            "images": saved_imgs,
        })
    return options


def parse_single_meol_file(html_path, test_index, raw_dir, fig_dir):
    raw_html = read_html_smart(html_path)
    clean_html = re.sub(r"<script.*?</script>", "", raw_html, flags=re.I | re.S)
    fname = os.path.basename(html_path)
    default_title = os.path.splitext(fname)[0]

    title = default_title
    head_zone = clean_html[: clean_html.find("答题情况")] if "答题情况" in clean_html else clean_html[:4000]
    head_txt, _, _ = resolve_rtf_block(head_zone, raw_dir)
    if head_txt and len(head_txt) <= 80:
        title = head_txt.splitlines()[0].strip()

    questions = []
    global_no = 0

    type_blocks = re.split(r'<div\s+class="test_checkq_question_item\s+[^"]+">', clean_html)[1:]
    for tb in type_blocks:
        mt = re.search(r'class="test_checkq_question_qType"[^>]*>(.*?)</div>', tb, re.I | re.S)
        qtype = re.sub(r"<[^>]+>", "", mt.group(1)).strip() if mt else "Unknown"

        q_bodies = tb.split('<div class="test_checkq_question_qBody">')[1:]
        for qb in q_bodies:
            global_no += 1
            q_prefix = f"t{test_index:02d}_q{global_no:02d}"

            stem_m = re.search(
                r'<div\s+class="title"[^>]*>(.*?)</div>\s*(?=<div\s+class="(?:item|test_checkq_question_essayBox))',
                qb,
                re.I | re.S,
            )
            stem_block = stem_m.group(1) if stem_m else qb[:1500]
            stem_txt, stem_imgs_raw, ref_dir = resolve_rtf_block(stem_block, raw_dir)

            stem_imgs = []
            seen_hashes = set()
            for im_src in stem_imgs_raw:
                rec = save_image_asset(
                    im_src,
                    ref_dir,
                    raw_dir,
                    fig_dir,
                    f"{q_prefix}_stem_{len(stem_imgs) + 1}",
                    seen_hashes=seen_hashes,
                )
                if rec:
                    stem_imgs.append(rec)

            options = []
            answers = []
            answer_imgs = []

            wrap_inner = extract_div_inner_by_class(qb, "itemWrapper")
            if wrap_inner is not None:
                options = parse_item_wrapper(wrap_inner, raw_dir, raw_dir, fig_dir, q_prefix)
                answers = [o["text"] for o in options if o["is_answer"]]
            else:
                ra_inner = extract_div_inner_by_class(qb, "rightAnswer")
                if ra_inner is not None:
                    ans_txt, ans_imgs_raw, ans_ref = resolve_rtf_block(ra_inner, raw_dir)
                    ans_txt = re.sub(r"^\s*标准答案[：:]\s*", "", ans_txt).strip()
                    if ans_txt:
                        answers = [ans_txt]
                    for im_src in ans_imgs_raw:
                        rec = save_image_asset(
                            im_src,
                            ans_ref,
                            raw_dir,
                            fig_dir,
                            f"{q_prefix}_ans_{len(answer_imgs) + 1}",
                            seen_hashes=seen_hashes,
                        )
                        if rec:
                            answer_imgs.append(rec)

            questions.append({
                "qid": f"T{test_index:02d}-Q{global_no:02d}",
                "global_no": global_no,
                "type": qtype,
                "stem": stem_txt,
                "stem_images": stem_imgs,
                "options": options,
                "answers": answers,
                "answer_images": answer_imgs,
            })

    return {
        "index": test_index,
        "source_file": fname,
        "title": title,
        "question_count": len(questions),
        "questions": questions,
    }


def cmd_parse(args):
    raw_dir = os.path.abspath(args.raw_dir)
    fig_dir = os.path.abspath(args.fig_dir)
    if not os.path.isdir(raw_dir):
        print(f"Error: raw-dir not found: {raw_dir}", file=sys.stderr)
        sys.exit(1)

    html_files = sorted(f for f in os.listdir(raw_dir) if f.lower().endswith((".html", ".htm")))
    if not html_files:
        print(f"Error: No .html/.htm files found in {raw_dir}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(fig_dir, exist_ok=True)
    tests = []
    missing_answers = []
    total_q = 0
    total_imgs = 0

    for idx, fn in enumerate(html_files, start=1):
        t = parse_single_meol_file(os.path.join(raw_dir, fn), idx, raw_dir, fig_dir)
        tests.append(t)
        total_q += t["question_count"]
        for q in t["questions"]:
            total_imgs += len(q["stem_images"]) + len(q["answer_images"])
            for o in q["options"]:
                total_imgs += len(o["images"])
            if not q["answers"] and not q["answer_images"]:
                missing_answers.append(q["qid"])

    payload = {
        "summary": {
            "test_count": len(tests),
            "question_count": total_q,
            "image_count": total_imgs,
            "missing_answers": missing_answers,
            "student_answers_stripped": True,
        },
        "tests": tests,
    }
    json_str = json.dumps(payload, ensure_ascii=False, indent=2)
    bad_chars = json_str.count("\ufffd")
    payload["summary"]["bad_replacement_chars"] = bad_chars

    out_path = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    if args.summary_txt:
        txt_path = os.path.abspath(args.summary_txt)
        os.makedirs(os.path.dirname(txt_path), exist_ok=True)
        with open(txt_path, "w", encoding="utf-8") as tf:
            for t in tests:
                tf.write(f"=== T{t['index']:02d} {t['title']} ({t['question_count']} Qs) ===\n")
                for q in t["questions"]:
                    tf.write(f"[{q['qid']}] ({q['type']}) {q['stem']}\n")
                    for o in q["options"]:
                        mark = " [ANS]" if o["is_answer"] else ""
                        tf.write(f"   - {o['text']}{mark}\n")
                    if not q["options"]:
                        tf.write(f"   => ANS: {' | '.join(q['answers'])}\n")
                tf.write("\n")

    print(
        f"Parse OK | Tests={len(tests)} | Questions={total_q} | Images={total_imgs} | "
        f"BadChars={bad_chars} | MissingAns={len(missing_answers)} | Output: {out_path}"
    )


def make_sheets_windows(imgs, out_dir, per_sheet, cols):
    groups = [imgs[i : i + per_sheet] for i in range(0, len(imgs), per_sheet)]
    spec_groups = []
    sheet_paths = []
    for idx, grp in enumerate(groups, start=1):
        sp = os.path.join(out_dir, f"sheet_{idx:02d}.png")
        sheet_paths.append(sp)
        spec_groups.append({"files": grp, "out_path": sp})

    ps_script = r"""
param([string]$SpecJson)
Add-Type -AssemblyName System.Drawing
$spec = Get-Content -Raw -Encoding UTF8 $SpecJson | ConvertFrom-Json
$cols = [int]$spec.cols
$cellW = 680
$cellH = 380
$pad = 16
$labelH = 30

foreach ($g in $spec.groups) {
    $files = @($g.files)
    $rows = [Math]::Ceiling($files.Count / [double]$cols)
    if ($rows -lt 1) { $rows = 1 }
    $W = $cols * $cellW + ($cols + 1) * $pad
    $H = $rows * ($cellH + $labelH) + ($rows + 1) * $pad

    $bmp = New-Object System.Drawing.Bitmap($W, $H)
    $gfx = [System.Drawing.Graphics]::FromImage($bmp)
    $gfx.Clear([System.Drawing.Color]::White)
    $gfx.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $font = New-Object System.Drawing.Font("Consolas", 13, [System.Drawing.FontStyle]::Bold)
    $brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(192, 57, 43))
    $pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(203, 213, 225), 1)

    for ($i = 0; $i -lt $files.Count; $i++) {
        $r = [Math]::Floor($i / $cols)
        $c = $i % $cols
        $x = $pad + $c * ($cellW + $pad)
        $y = $pad + $r * ($cellH + $labelH + $pad)
        $f = $files[$i]
        $name = [System.IO.Path]::GetFileName($f)
        $gfx.DrawString($name, $font, $brush, $x + 2, $y + 3)
        $imgY = $y + $labelH
        $gfx.DrawRectangle($pen, $x, $imgY, $cellW, $cellH)
        $img = [System.Drawing.Image]::FromFile($f)
        try {
            $scale = [Math]::Min(($cellW - 8) / [double]$img.Width, ($cellH - 8) / [double]$img.Height)
            if ($scale -gt 2.0) { $scale = 2.0 }
            $dw = [int]([Math]::Round($img.Width * $scale))
            $dh = [int]([Math]::Round($img.Height * $scale))
            $dx = $x + [int](($cellW - $dw) / 2)
            $dy = $imgY + [int](($cellH - $dh) / 2)
            $gfx.DrawImage($img, $dx, $dy, $dw, $dh)
        } finally {
            $img.Dispose()
        }
    }
    $bmp.Save($g.out_path, [System.Drawing.Imaging.ImageFormat]::Png)
    $pen.Dispose(); $brush.Dispose(); $font.Dispose(); $gfx.Dispose(); $bmp.Dispose()
}
"""
    with tempfile.TemporaryDirectory() as td:
        ps_file = os.path.join(td, "make_sheets.ps1")
        spec_file = os.path.join(td, "spec.json")
        with open(ps_file, "w", encoding="utf-8-sig") as f:
            f.write(ps_script)
        with open(spec_file, "w", encoding="utf-8") as f:
            json.dump({"cols": cols, "groups": spec_groups}, f, ensure_ascii=False)

        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_file, "-SpecJson", spec_file],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=180,
        )
        if proc.returncode != 0:
            err = proc.stderr.decode("utf-8", errors="replace") or proc.stdout.decode("utf-8", errors="replace")
            raise RuntimeError(f"PowerShell sheet stitching failed: {err}")

    return sheet_paths


def make_sheets_pillow(imgs, out_dir, per_sheet, cols):
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise RuntimeError(
            "Pillow is required for figure sheet stitching on macOS/Linux. "
            "Install via `pip install pillow` or run with `uv run --with pillow`."
        ) from exc

    groups = [imgs[i : i + per_sheet] for i in range(0, len(imgs), per_sheet)]
    cell_w, cell_h, pad, label_h = 680, 380, 16, 26
    sheet_paths = []

    for g_idx, grp in enumerate(groups, start=1):
        rows = max(1, (len(grp) + cols - 1) // cols)
        w = cols * cell_w + (cols + 1) * pad
        h = rows * (cell_h + label_h) + (rows + 1) * pad
        canvas = Image.new("RGB", (w, h), (255, 255, 255))
        draw = ImageDraw.Draw(canvas)

        for i, fp in enumerate(grp):
            r, c = divmod(i, cols)
            x = pad + c * (cell_w + pad)
            y = pad + r * (cell_h + label_h + pad)
            draw.text((x + 2, y + 4), os.path.basename(fp), fill=(192, 57, 43))
            img_y = y + label_h
            draw.rectangle([x, img_y, x + cell_w, img_y + cell_h], outline=(203, 213, 225), width=1)
            with Image.open(fp) as im:
                im = im.convert("RGB")
                scale = min((cell_w - 8) / im.width, (cell_h - 8) / im.height, 2.0)
                dw = max(1, int(round(im.width * scale)))
                dh = max(1, int(round(im.height * scale)))
                resized = im.resize((dw, dh), Image.Resampling.LANCZOS)
                dx = x + (cell_w - dw) // 2
                dy = img_y + (cell_h - dh) // 2
                canvas.paste(resized, (dx, dy))

        sp = os.path.join(out_dir, f"sheet_{g_idx:02d}.png")
        canvas.save(sp, "PNG")
        sheet_paths.append(sp)

    return sheet_paths


def cmd_sheet(args):
    fig_dir = os.path.abspath(args.fig_dir)
    out_dir = os.path.abspath(args.output_dir)
    if not os.path.isdir(fig_dir):
        print(f"Error: fig-dir not found: {fig_dir}", file=sys.stderr)
        sys.exit(1)

    exts = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")
    imgs = sorted(
        os.path.join(fig_dir, f)
        for f in os.listdir(fig_dir)
        if os.path.splitext(f)[1].lower() in exts
    )
    if not imgs:
        print(f"Error: No images found in {fig_dir}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(out_dir, exist_ok=True)
    for old in glob.glob(os.path.join(out_dir, "sheet_*.png")):
        os.remove(old)

    if platform.system() == "Windows":
        sheet_paths = make_sheets_windows(imgs, out_dir, args.per_sheet, args.cols)
    else:
        sheet_paths = make_sheets_pillow(imgs, out_dir, args.per_sheet, args.cols)

    report_path = args.output or os.path.join(out_dir, "sheets_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(
            {"image_count": len(imgs), "sheet_count": len(sheet_paths), "sheets": sheet_paths},
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"Sheet OK | Images={len(imgs)} | Sheets={len(sheet_paths)} | Dir: {out_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="University MEOL saved-HTML online test parser & cross-platform figure sheet stitcher."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_parse = sub.add_parser("parse", help="Parse saved MEOL complete HTML pages into clean JSON & ASCII figures.")
    p_parse.add_argument("--raw-dir", required=True, help="Directory containing saved MEOL .html files and *_files folders.")
    p_parse.add_argument("--fig-dir", required=True, help="Directory to output cleaned ASCII figure images.")
    p_parse.add_argument("--output", required=True, help="Output JSON file path.")
    p_parse.add_argument("--summary-txt", default=None, help="Optional plain-text readable summary output path.")

    p_sheet = sub.add_parser("sheet", help="Stitch extracted figures into labeled contact sheets for visual review.")
    p_sheet.add_argument("--fig-dir", required=True, help="Directory of extracted figures.")
    p_sheet.add_argument("--output-dir", required=True, help="Directory for sheet_XX.png outputs.")
    p_sheet.add_argument("--per-sheet", type=int, required=True, help="Max figures per contact sheet (e.g. 8).")
    p_sheet.add_argument("--cols", type=int, default=2, help="Number of columns per sheet (default: 2).")
    p_sheet.add_argument("--output", default=None, help="Optional JSON report path.")

    args = parser.parse_args()
    if args.command == "parse":
        cmd_parse(args)
    elif args.command == "sheet":
        cmd_sheet(args)


if __name__ == "__main__":
    main()
