"""Empirical inspection of downloaded TIR datasets under /data/cwg/code-base/data."""
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np

try:
    import imagecodecs  # noqa: F401
except Exception:
    pass

try:
    import tifffile
except Exception:
    tifffile = None

try:
    from PIL import Image, ExifTags
except Exception:
    Image = None

try:
    from scipy.io import loadmat
except Exception:
    loadmat = None


SKIP_DIRS = {".cache", "__MACOSX", ".git"}


def check_jpeg_markers(raw: bytes):
    markers = []
    if b"FLIR\x00" in raw:
        markers.append("FLIR_FFF_APP1")
    if b"PlanckR1" in raw or b"Emissivity" in raw:
        markers.append("PLANCK_STRINGS")
    if b"DJI" in raw[:4096] or b"drone-dji" in raw[:65536]:
        markers.append("DJI_XMP")
    if b"ThermalData" in raw or b"Dirp" in raw:
        markers.append("DJI_THERMAL_BLOB")
    return markers


def summarize_array(arr: np.ndarray):
    flat = arr.astype(np.float64)
    finite = flat[np.isfinite(flat)]
    out = {
        "shape": list(arr.shape),
        "dtype": str(arr.dtype),
    }
    if finite.size > 0:
        out["min"] = round(float(finite.min()), 4)
        out["p1"] = round(float(np.percentile(finite, 1)), 4)
        out["p50"] = round(float(np.percentile(finite, 50)), 4)
        out["p99"] = round(float(np.percentile(finite, 99)), 4)
        out["max"] = round(float(finite.max()), 4)
        out["n_unique"] = int(len(np.unique(finite)))
    return out


def inspect_file(path: Path):
    ext = path.suffix.lower()
    info = {"file": str(path), "size_bytes": path.stat().st_size}
    try:
        if ext in (".tif", ".tiff") and tifffile is not None:
            with tifffile.TiffFile(str(path)) as tf:
                info["n_pages"] = len(tf.pages)
                p0 = tf.pages[0]
                arr = p0.asarray()
                info.update(summarize_array(arr))
                info["bitspersample"] = str(getattr(p0, "bitspersample", None))
                info["compression"] = str(getattr(p0, "compression", None))
                tags = {}
                for t in p0.tags.values():
                    if t.name in (
                        "Make", "Model", "Software", "DateTime", "ImageDescription",
                        "SampleFormat", "BitsPerSample", "PhotometricInterpretation",
                        "GeoAsciiParamsTag",
                    ) or t.code >= 33000:
                        val = t.value
                        val_s = val[:120].decode("utf-8", errors="replace") if isinstance(val, (bytes, bytearray)) else str(val)[:160]
                        tags[f"{t.code}:{t.name}"] = val_s
                info["tags"] = tags
        elif ext in (".png", ".jpg", ".jpeg", ".bmp") and Image is not None:
            with Image.open(path) as im:
                info["mode"] = im.mode
                info["size_wh"] = list(im.size)
                arr = np.array(im)
                info.update(summarize_array(arr))
            if ext in (".jpg", ".jpeg"):
                info["radiometric_markers"] = check_jpeg_markers(path.read_bytes())
        elif ext == ".npy":
            arr = np.load(path, allow_pickle=False)
            info.update(summarize_array(arr))
        elif ext == ".npz":
            z = np.load(path, allow_pickle=False)
            info["keys"] = {k: summarize_array(z[k]) for k in z.files[:6] if np.issubdtype(z[k].dtype, np.number)}
        elif ext == ".mat" and loadmat is not None:
            m = loadmat(str(path))
            info["mat_keys"] = {k: summarize_array(v) for k, v in m.items() if not k.startswith("__") and isinstance(v, np.ndarray) and np.issubdtype(v.dtype, np.number)}
        elif ext in (".json", ".txt", ".csv", ".md"):
            info["head"] = path.read_text(encoding="utf-8", errors="replace")[:500]
    except Exception as e:
        info["error"] = str(e)
    return info


def inspect_dataset(root: Path):
    ext_counts = Counter()
    total_bytes = 0
    # Group sample files by (parent_rel_bucket, ext) so IR_LOW, IR_HIGH, thermal, rgb etc. all get sampled
    buckets = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        rel_dir = Path(dirpath).relative_to(root)
        bucket_key = "/".join(rel_dir.parts[:3])
        for fn in sorted(filenames):
            if fn.startswith("._") or fn in (".gitkeep", ".DS_Store", ".gitattributes"):
                continue
            p = Path(dirpath) / fn
            ext = p.suffix.lower()
            if ext in (".lock", ".metadata", ".incomplete"):
                continue
            ext_counts[ext] += 1
            try:
                total_bytes += p.stat().st_size
            except OSError:
                pass
            key = (bucket_key, ext)
            if key not in buckets:
                buckets[key] = p

    # Pick diverse representative samples (up to 10 per dataset, prioritizing thermal/tif/png/npy/mat/bounds)
    priority_exts = [".tif", ".tiff", ".npy", ".npz", ".mat", ".png", ".jpg", ".jpeg", ".json", ".txt", ".csv"]
    chosen = []
    seen_files = set()
    # First pick any temperature_bounds.json or README.txt
    for (bk, ext), p in sorted(buckets.items()):
        if any(k in p.name.lower() for k in ("temperature_bound", "readme", "manifest")):
            chosen.append(p)
            seen_files.add(p)
    # Then pick one per distinct (bucket, ext) in priority order
    for pext in priority_exts:
        for (bk, ext), p in sorted(buckets.items()):
            if ext == pext and p not in seen_files:
                if len(chosen) >= 12:
                    break
                chosen.append(p)
                seen_files.add(p)

    return {
        "dataset": root.name,
        "total_MB": round(total_bytes / (1024**2), 2),
        "ext_counts": dict(ext_counts.most_common(12)),
        "bucket_count": len({bk for bk, _ in buckets}),
        "samples": [inspect_file(p) for p in chosen],
    }


def main():
    base = Path("/data/cwg/code-base/data")
    out = [inspect_dataset(sub) for sub in sorted(base.iterdir()) if sub.is_dir()]
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
