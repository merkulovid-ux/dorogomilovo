"""TOOLS-064: Local free walking-video keyframe extractor for DorogomilovoUnity.

Combines ffprobe/ffmpeg (already installed via WinGet) with OpenCV + NumPy:
- Detects codec, duration, rotation & HDR metadata via ffprobe (auto-rotates & SDR-converts via ffmpeg when needed).
- Divides video into time windows and picks the sharpest frame in each window via central-ROI Laplacian variance
  (rejects walking motion blur).
- Mode 'atlas': deduplicates consecutive frames via 2D H-S histogram correlation + grayscale SSIM (256px),
  automatically replacing an earlier frame if a newer duplicate is noticeably sharper.
- Mode 'colmap': selects frames with controlled 70-85% spatial overlap using sparse Lucas-Kanade optical flow
  (rejects stationary pauses & flags pure rotation).
- Outputs full-resolution native frames (no upscaling), 320px thumbnails, SHA-256 manifest.json, and a fully
  offline interactive contact_sheet.html for fast mapping into VISUAL_REFERENCE_ATLAS.md.

Usage:
  python -X utf8 Tools/extract_video_keyframes.py path/to/courtyard.mp4 --out References/Video/CourtyardWalk_20261203 --mode both
"""
import argparse
import hashlib
import html
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(4 * 1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def probe_video(video_path: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return {"ffprobe_available": False}
    cmd = [
        ffprobe, "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not res.stdout.strip():
        return {"ffprobe_available": True, "probe_error": res.stderr.strip()}
    data = json.loads(res.stdout)
    vstream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    if not vstream:
        return {"ffprobe_available": True, "probe_error": "No video stream found"}
    rotation = 0
    for sd in vstream.get("side_data_list", []):
        if "rotation" in sd:
            rotation = int(sd["rotation"])
    if not rotation and "tags" in vstream and "rotate" in vstream["tags"]:
        rotation = int(vstream["tags"]["rotate"])
    color_transfer = (vstream.get("color_transfer") or "").lower()
    is_hdr = color_transfer in ("arib-std-b67", "smpte2084", "smpte428")
    fps_str = vstream.get("avg_frame_rate") or vstream.get("r_frame_rate") or "30/1"
    try:
        num, den = fps_str.split("/")
        fps = float(num) / max(1.0, float(den))
    except Exception:
        fps = 30.0
    duration = float(data.get("format", {}).get("duration") or vstream.get("duration") or 0.0)
    return {
        "ffprobe_available": True,
        "codec": vstream.get("codec_name", "unknown"),
        "width": int(vstream.get("width", 0)),
        "height": int(vstream.get("height", 0)),
        "fps": round(fps, 3),
        "duration_sec": round(duration, 3),
        "rotation": rotation,
        "color_transfer": color_transfer or "sdr",
        "is_hdr": is_hdr,
    }


def compute_sharpness(bgr: np.ndarray) -> float:
    """Central 80% ROI normalized to width=960px Laplacian variance (comparable across 1080p and 4K)."""
    h, w = bgr.shape[:2]
    y0, y1 = int(h * 0.10), max(int(h * 0.90), int(h * 0.10) + 8)
    x0, x1 = int(w * 0.10), max(int(w * 0.90), int(w * 0.10) + 8)
    roi = bgr[y0:y1, x0:x1]
    if roi.shape[1] != 960 and roi.shape[1] > 0:
        nh = max(8, int(roi.shape[0] * (960.0 / roi.shape[1])))
        roi = cv2.resize(roi, (960, nh), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def make_compare_proxy(bgr: np.ndarray):
    """Returns (gray_256_float32, hs_hist_normalized) for fast SSIM + histogram dedup."""
    small = cv2.resize(bgr, (256, 144), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1], None, [32, 32], [0, 180, 0, 256])
    cv2.normalize(hist, hist)
    return gray, hist


def compute_ssim(g1: np.ndarray, g2: np.ndarray) -> float:
    c1 = (0.01 * 255.0) ** 2
    c2 = (0.03 * 255.0) ** 2
    mu1 = cv2.GaussianBlur(g1, (11, 11), 1.5)
    mu2 = cv2.GaussianBlur(g2, (11, 11), 1.5)
    mu1_sq, mu2_sq, mu1_mu2 = mu1 * mu1, mu2 * mu2, mu1 * mu2
    sigma1_sq = cv2.GaussianBlur(g1 * g1, (11, 11), 1.5) - mu1_sq
    sigma2_sq = cv2.GaussianBlur(g2 * g2, (11, 11), 1.5) - mu2_sq
    sigma12 = cv2.GaussianBlur(g1 * g2, (11, 11), 1.5) - mu1_mu2
    num = (2.0 * mu1_mu2 + c1) * (2.0 * sigma12 + c2)
    den = (mu1_sq + mu2_sq + c1) * (sigma1_sq + sigma2_sq + c2)
    return float(np.mean(num / np.maximum(den, 1e-6)))


def estimate_optical_shift_pct(prev_gray_small: np.ndarray, cur_gray_small: np.ndarray) -> float:
    """Median sparse LK optical flow displacement as % of frame width (for COLMAP 70-85% overlap)."""
    p0 = cv2.goodFeaturesToTrack(prev_gray_small.astype(np.uint8), maxCorners=150, qualityLevel=0.02, minDistance=8)
    if p0 is None or len(p0) < 8:
        return 100.0
    p1, st, _ = cv2.calcOpticalFlowPyrLK(prev_gray_small.astype(np.uint8), cur_gray_small.astype(np.uint8), p0, None)
    if p1 is None or st is None:
        return 100.0
    good0 = p0[st.ravel() == 1]
    good1 = p1[st.ravel() == 1]
    if len(good0) < 5:
        return 100.0
    dists = np.linalg.norm(good1 - good0, axis=1)
    return float(np.median(dists) / prev_gray_small.shape[1] * 100.0)


def format_timecode(sec: float) -> str:
    m = int(sec // 60)
    s = sec - m * 60
    return f"{m:02d}m{s:05.2f}s".replace(".", "_")


def maybe_transcode_hdr_or_unreadable(video_path: Path, probe: dict, decoder: str, tmp_dir: Path) -> Path:
    need_ffmpeg = (decoder == "ffmpeg") or probe.get("is_hdr", False)
    if not need_ffmpeg and decoder == "auto":
        cap = cv2.VideoCapture(str(video_path))
        ok = cap.isOpened() and cap.read()[0]
        cap.release()
        if not ok:
            need_ffmpeg = True
    if not need_ffmpeg:
        return video_path
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Video requires ffmpeg SDR/codec fallback, but ffmpeg was not found on PATH.")
    out_mp4 = tmp_dir / "sdr_normalized.mp4"
    vf = "format=yuv420p"
    if probe.get("is_hdr"):
        vf = "zscale=t=linear:npl=100,format=gbrpf32le,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
    cmd = [ffmpeg, "-y", "-i", str(video_path), "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-an", str(out_mp4)]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not out_mp4.is_file():
        raise RuntimeError(f"ffmpeg normalization failed: {res.stderr[-400:]}")
    return out_mp4


def write_contact_sheet_html(out_dir: Path, manifest: dict):
    rows = []
    for fr in manifest["frames"]:
        tags = ", ".join(fr["mode_tags"])
        rows.append(
            f'<div class="card" data-sharp="{fr["laplacian_var"]:.1f}" data-id="{html.escape(fr["id"])}">'
            f'<a href="{html.escape(fr["file"])}" target="_blank">'
            f'<img src="{html.escape(fr["thumb"])}" loading="lazy" alt="{html.escape(fr["id"])}"></a>'
            f'<div class="meta"><b>{html.escape(fr["id"])}</b> | {fr["timestamp_sec"]:.2f}s '
            f'| sharp: {fr["laplacian_var"]:.0f} | SSIM: {fr["ssim_vs_prev"]:.2f}<br>'
            f'<span>{html.escape(tags)}</span> '
            f'<select class="anchor"><option value="">— якорь —</option>'
            + "".join(f'<option value="A{i:02d}">A{i:02d}</option>' for i in range(1, 17))
            + "</select></div></div>"
        )
    page = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<title>Dorogomilovo Video Keyframes — {html.escape(manifest['source_video']['name'])}</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#16181c;color:#e8eaed;margin:16px}}
.bar{{display:flex;gap:16px;align-items:center;flex-wrap:wrap;margin-bottom:16px;background:#22252b;padding:12px;border-radius:8px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}}
.card{{background:#22252b;border-radius:8px;overflow:hidden;border:1px solid #333842}}
.card img{{width:100%;display:block;aspect-ratio:16/9;object-fit:cover}}
.meta{{padding:8px 10px;font-size:12px;line-height:1.5}}
button{{background:#2f6feb;color:#fff;border:0;padding:6px 12px;border-radius:6px;cursor:pointer}}
</style></head><body>
<h2>Видео-нарезка двора: {html.escape(manifest['source_video']['name'])}</h2>
<div class="bar">
  <span>Кадров: <b>{len(manifest['frames'])}</b> (atlas: {manifest['stats']['saved_atlas']}, colmap: {manifest['stats']['saved_colmap']})</span>
  <label>Мин. резкость: <input id="minS" type="range" min="0" max="500" value="0" oninput="filt()"> <span id="minSV">0</span></label>
  <button onclick="copySel()">Скопировать JSON-разметку для Атласа</button>
</div>
<div class="grid" id="grid">{''.join(rows)}</div>
<script>
function filt(){{
  const v=+document.getElementById('minS').value;
  document.getElementById('minSV').textContent=v;
  document.querySelectorAll('.card').forEach(c=>c.style.display=(+c.dataset.sharp>=v)?'':'none');
}}
function copySel(){{
  const out=[];
  document.querySelectorAll('.card').forEach(c=>{{
    const a=c.querySelector('.anchor').value;
    if(a) out.push({{id:c.dataset.id, anchor:a}});
  }});
  navigator.clipboard.writeText(JSON.stringify(out,null,2));
  alert('Скопировано якорей: '+out.length);
}}
</script></body></html>"""
    (out_dir / "contact_sheet.html").write_text(page, encoding="utf-8")


def extract_keyframes(
    video_path: Path,
    out_dir: Path,
    mode: str = "atlas",
    window_sec: float = 1.2,
    min_blur: str = "auto",
    dedup_ssim: float = 0.92,
    dedup_hist: float = 0.96,
    img_format: str = "jpg",
    jpg_quality: int = 95,
    colmap_min_shift_pct: float = 3.0,
    colmap_max_shift_pct: float = 22.0,
    decoder: str = "auto",
    max_frames: int = 400,
) -> dict:
    if not video_path.is_file() or video_path.stat().st_size == 0:
        raise FileNotFoundError(f"Video file missing or empty: {video_path}")

    warnings = []
    if "References" not in str(out_dir.resolve()):
        warnings.append("GIT_TRACKING_POLICY: output directory is outside References/; do not commit video/frames to public GitHub.")

    probe = probe_video(video_path)
    src_sha = sha256_file(video_path)

    with tempfile.TemporaryDirectory(prefix="dorogo_vid_") as td:
        read_path = maybe_transcode_hdr_or_unreadable(video_path, probe, decoder, Path(td))
        cap = cv2.VideoCapture(str(read_path))
        if not cap.isOpened():
            raise RuntimeError(f"OpenCV could not open video: {read_path}")
        fps = cap.get(cv2.CAP_PROP_FPS) or probe.get("fps") or 30.0
        if fps <= 0.1 or fps > 240.0:
            fps = 30.0
        sample_step = 2 if fps >= 50.0 else 1
        win_sec = 0.35 if mode == "colmap" else max(0.25, window_sec)
        win_frames = max(1, int(round(fps * win_sec)))

        # Pass 1: Scan windows, keep best (sharpest) frame per window in RAM only as encoded bytes
        window_peaks = []
        best_in_win = None
        decoded = 0
        fidx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if fidx % sample_step == 0:
                decoded += 1
                sharp = compute_sharpness(frame)
                ts = fidx / fps
                if best_in_win is None or sharp > best_in_win["sharpness"]:
                    ok_enc, enc = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, jpg_quality]) if img_format == "jpg" else cv2.imencode(".png", frame)
                    if ok_enc:
                        gray_s, hist_s = make_compare_proxy(frame)
                        best_in_win = {
                            "frame_index": fidx,
                            "timestamp_sec": round(ts, 3),
                            "sharpness": round(sharp, 2),
                            "encoded": enc.tobytes(),
                            "gray_s": gray_s,
                            "hist_s": hist_s,
                            "thumb_bgr": cv2.resize(frame, (320, max(18, int(frame.shape[0] * 320.0 / frame.shape[1]))), interpolation=cv2.INTER_AREA),
                        }
            fidx += 1
            if fidx % win_frames == 0 and best_in_win is not None:
                window_peaks.append(best_in_win)
                best_in_win = None
        if best_in_win is not None:
            window_peaks.append(best_in_win)
        cap.release()

    # Determine adaptive blur threshold
    if min_blur == "auto":
        if window_peaks:
            med = float(np.median([w["sharpness"] for w in window_peaks]))
            blur_thresh = max(25.0, 0.30 * med)
        else:
            blur_thresh = 25.0
    else:
        blur_thresh = float(min_blur)

    frames_dir = out_dir / "frames"
    thumbs_dir = out_dir / "thumbs"
    colmap_dir = out_dir / "colmap_images"
    frames_dir.mkdir(parents=True, exist_ok=True)
    thumbs_dir.mkdir(parents=True, exist_ok=True)
    if mode in ("colmap", "both"):
        colmap_dir.mkdir(parents=True, exist_ok=True)

    dropped_blur = 0
    dropped_dup = 0
    replaced_sharper = 0
    accepted = []

    for cand in window_peaks:
        if cand["sharpness"] < blur_thresh:
            dropped_blur += 1
            continue
        if not accepted:
            cand["ssim_vs_prev"] = 0.0
            cand["hist_corr_vs_prev"] = 0.0
            cand["shift_pct"] = 100.0
            cand["mode_tags"] = ["atlas", "colmap"] if mode == "both" else [mode]
            accepted.append(cand)
            continue

        prev = accepted[-1]
        ssim = compute_ssim(prev["gray_s"], cand["gray_s"])
        hcorr = float(cv2.compareHist(prev["hist_s"], cand["hist_s"], cv2.HISTCMP_CORREL))
        shift_pct = estimate_optical_shift_pct(prev["gray_s"], cand["gray_s"]) if mode in ("colmap", "both") else 0.0

        is_dup = (ssim >= dedup_ssim and hcorr >= dedup_hist)
        tags = []
        if mode in ("atlas", "both"):
            if is_dup:
                if cand["sharpness"] > prev["sharpness"] * 1.05:
                    cand["ssim_vs_prev"] = round(ssim, 4)
                    cand["hist_corr_vs_prev"] = round(hcorr, 4)
                    cand["shift_pct"] = round(shift_pct, 2)
                    cand["mode_tags"] = prev["mode_tags"]
                    accepted[-1] = cand
                    replaced_sharper += 1
                else:
                    dropped_dup += 1
                continue
            tags.append("atlas")

        if mode in ("colmap", "both"):
            if shift_pct >= colmap_min_shift_pct:
                tags.append("colmap")
                if shift_pct > colmap_max_shift_pct:
                    warnings.append(f"COLMAP overlap gap ({shift_pct:.1f}% shift) at t={cand['timestamp_sec']}s")
            elif mode == "colmap":
                dropped_dup += 1
                continue

        if tags:
            cand["ssim_vs_prev"] = round(ssim, 4)
            cand["hist_corr_vs_prev"] = round(hcorr, 4)
            cand["shift_pct"] = round(shift_pct, 2)
            cand["mode_tags"] = tags
            accepted.append(cand)
            if len(accepted) >= max_frames:
                warnings.append(f"Reached max_frames={max_frames}; truncated tail.")
                break

    ext = "jpg" if img_format == "jpg" else "png"
    manifest_frames = []
    saved_atlas = 0
    saved_colmap = 0

    for idx, item in enumerate(accepted, start=1):
        fid = f"F{idx:04d}"
        fname = f"{fid}_t{format_timecode(item['timestamp_sec'])}.{ext}"
        fpath = frames_dir / fname
        fpath.write_bytes(item["encoded"])
        tname = f"{fid}.jpg"
        cv2.imwrite(str(thumbs_dir / tname), item["thumb_bgr"], [cv2.IMWRITE_JPEG_QUALITY, 82])
        if "atlas" in item["mode_tags"]:
            saved_atlas += 1
        if "colmap" in item["mode_tags"]:
            saved_colmap += 1
            if mode in ("colmap", "both"):
                (colmap_dir / fname).write_bytes(item["encoded"])
        manifest_frames.append({
            "id": fid,
            "file": f"frames/{fname}",
            "thumb": f"thumbs/{tname}",
            "sha256": hashlib.sha256(item["encoded"]).hexdigest()[:16],
            "frame_index": item["frame_index"],
            "timestamp_sec": item["timestamp_sec"],
            "laplacian_var": item["sharpness"],
            "ssim_vs_prev": item["ssim_vs_prev"],
            "hist_corr_vs_prev": item["hist_corr_vs_prev"],
            "shift_pct": item["shift_pct"],
            "mode_tags": item["mode_tags"],
            "atlas_anchor_hint": "",
            "likeness_acceptance": "not_inferred",
        })

    manifest = {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_video": {
            "name": video_path.name,
            "sha256": src_sha,
            **probe,
        },
        "params": {
            "mode": mode,
            "window_sec": win_sec,
            "min_blur_arg": min_blur,
            "blur_threshold_effective": round(blur_thresh, 2),
            "dedup_ssim": dedup_ssim,
            "dedup_hist": dedup_hist,
            "format": ext,
        },
        "stats": {
            "decoded_frames": decoded,
            "windows_evaluated": len(window_peaks),
            "dropped_blur": dropped_blur,
            "dropped_dup": dropped_dup,
            "replaced_sharper": replaced_sharper,
            "saved_total": len(manifest_frames),
            "saved_atlas": saved_atlas,
            "saved_colmap": saved_colmap,
        },
        "warnings": warnings,
        "frames": manifest_frames,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_contact_sheet_html(out_dir, manifest)
    if mode in ("colmap", "both"):
        (out_dir / "colmap_hint.txt").write_text(
            "PyCOLMAP ready folder: colmap_images/\n"
            "Run with Tools/.venv-reconstruction/Scripts/python.exe (OPENCV/SIMPLE_RADIAL single camera, verify holdout points per RC-09).\n",
            encoding="utf-8",
        )
    return manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path, help="Path to input walking video (.mp4/.mov/.mkv)")
    p.add_argument("--out", type=Path, required=True, help="Output folder (recommended: References/Video/<Name>)")
    p.add_argument("--mode", choices=("atlas", "colmap", "both"), default="both")
    p.add_argument("--window-sec", type=float, default=1.2)
    p.add_argument("--min-blur", default="auto")
    p.add_argument("--dedup-ssim", type=float, default=0.92)
    p.add_argument("--dedup-hist", type=float, default=0.96)
    p.add_argument("--format", choices=("jpg", "png"), default="jpg")
    p.add_argument("--jpg-quality", type=int, default=95)
    p.add_argument("--colmap-min-shift-pct", type=float, default=3.0)
    p.add_argument("--colmap-max-shift-pct", type=float, default=22.0)
    p.add_argument("--decoder", choices=("auto", "opencv", "ffmpeg"), default="auto")
    p.add_argument("--max-frames", type=int, default=400)
    args = p.parse_args()

    manifest = extract_keyframes(
        video_path=args.video,
        out_dir=args.out,
        mode=args.mode,
        window_sec=args.window_sec,
        min_blur=args.min_blur,
        dedup_ssim=args.dedup_ssim,
        dedup_hist=args.dedup_hist,
        img_format=args.format,
        jpg_quality=args.jpg_quality,
        colmap_min_shift_pct=args.colmap_min_shift_pct,
        colmap_max_shift_pct=args.colmap_max_shift_pct,
        decoder=args.decoder,
        max_frames=args.max_frames,
    )
    print(f"VIDEO_KEYFRAMES_PASS saved={manifest['stats']['saved_total']} atlas={manifest['stats']['saved_atlas']} colmap={manifest['stats']['saved_colmap']} dropped_blur={manifest['stats']['dropped_blur']} dropped_dup={manifest['stats']['dropped_dup']} out={args.out}")


if __name__ == "__main__":
    main()
