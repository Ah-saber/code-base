"""Inspect downloaded TIR datasets for modality, dtype, bit-depth, tags, and thermal values."""
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np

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


def check_jpeg_radiometric_markers(path: Path):
    data = path.read_bytes()
    markers = []
    if b"FLIR\x00" in data:
        markers.append("FLIR_FFF_APP1")
    if b"PlanckR1" in data or b"Emissivity" in data:
        markers.append("PLANCK_STRINGS")
    if b"DJI" in data[:4096] or b"drone-dji" in data[:65536]:
        markers.append("DJI_XMP")
    if b"ThermalData" in data or b"Dirp" in data:
        markers.append("DJI_THERMAL_BLOB")
    return markers


def inspect_tiff(path: Path):
    info = {"file": str(path), "size_bytes": path.stat().st_size}
    if tifffile is not None:
        with tifffile.TiffFile(str(path)) as tf:
            info["n_pages"] = len(tf.pages)
            p0 = tf.pages[0]
            arr = p0.asarray()
            info["shape"] = list(arr.shape)
            info["dtype"] = str(arr.dtype)
            info["bitspersample"] = str(getattr(p0, "bitspersample", None))
            info["compression"] = str(getattr(p0, "compression", None))
            flat = arr.astype(np.float64)
            finite = flat[np.isfinite(flat)]
            if finite.size > 0:
                info["min"] = round(float(finite.min()), 4)
                info["p1"] = round(float(np.percentile(finite, 1)), 4)
                info["p50"] = round(float(np.percentile(finite, 50)), 4)
                info["p99"] = round(float(np.percentile(finite, 99)), 4)
                info["max"] = round(float(finite.max()), 4)
                info["n_unique"] = int(len(np.unique(finite)))
            tags = {}
            for t in p0.tags.values():
                if t.name in (
                    "Make", "Model", "Software", "DateTime", "ImageDescription",
                    "SampleFormat", "BitsPerSample", "PhotometricInterpretation",
                    "MinSampleValue", "MaxSampleValue", "SMinSampleValue", "SMaxSampleValue",
                    "XMP", "GDAL_METADATA", "ModelPixelScaleTag", "ModelTiepointTag",
                ) or t.code >= 33000:
                    val = t.value
                    if isinstance(val, (bytes, bytearray)):
                        val_s = val[:160].decode("utf-8", errors="replace")
                    else:
                        val_s = str(val)[:200]
                    tags[f"{t.code}:{t.name}"] = val_s
            info["tags"] = tags
    return info


def inspect_image_pil(path: Path):
    info = {"file": str(path), "size_bytes": path.stat().st_size}
    if Image is not None:
        with Image.open(path) as im:
            info["mode"] = im.mode
            info["size_wh"] = list(im.size)
            arr = np.array(im)
            info["shape"] = list(arr.shape)
            info["dtype"] = str(arr.dtype)
            flat = arr.astype(np.float64)
            info["min"] = round(float(flat.min()), 4)
            info["p50"] = round(float(np.percentile(flat, 50)), 4)
            info["max"] = round(float(flat.max()), 4)
            info["n_unique"] = int(len(np.unique(arr)))
            if path.suffix.lower() in (".jpg", ".jpeg"):
                info["radiometric_markers"] = check_jpeg_radiometric_markers(path)
                exif = im.getexif()
                if exif:
                    info["exif_keys"] = {
                        ExifTags.TAGS.get(k, str(k)): str(v)[:100]
                        for k, v in list(exif.items())[:15]
                    }
    return info


def inspect_numpy(path: Path):
    info = {"file": str(path), "size_bytes": path.stat().st_size}
    if path.suffix == ".npy":
        arr = np.load(path, allow_pickle=False)
        info["shape"] = list(arr.shape)
        info["dtype"] = str(arr.dtype)
        if np.issubdtype(arr.dtype, np.number):
            flat = arr.astype(np.float64)
            finite = flat[np.isfinite(flat)]
            if finite.size > 0:
                info["min"] = round(float(finite.min()), 4)
                info["p50"] = round(float(np.percentile(finite, 50)), 4)
                info["max"] = round(float(finite.max()), 4)
    elif path.suffix == ".npz":
        z = np.load(path, allow_pickle=False)
        info["keys"] = {}
        for k in z.files[:10]:
            arr = z[k]
            info["keys"][k] = {
                "shape": list(arr.shape),
                "dtype": str(arr.dtype),
                "min": round(float(np.nanmin(arr)), 4) if np.issubdtype(arr.dtype, np.number) and arr.size > 0 else None,
                "max": round(float(np.nanmax(arr)), 4) if np.issubdtype(arr.dtype, np.number) and arr.size > 0 else None,
            }
    return info


def inspect_dataset_dir(root: Path):
    ext_counts = Counter()
    total_bytes = 0
    samples_by_ext = {}
    for dirpath, _, filenames in os.walk(root):
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            if p.name == ".gitkeep":
                continue
            ext = p.suffix.lower()
            ext_counts[ext] += 1
            try:
                total_bytes += p.stat().st_size
            except OSError:
                pass
            samples_by_ext.setdefault(ext, [])
            if len(samples_by_ext[ext]) < 4:
                samples_by_ext[ext].append(p)

    report = {
        "dataset": root.name,
        "total_MB": round(total_bytes / (1024**2), 2),
        "ext_counts": dict(ext_counts.most_common(15)),
        "samples": [],
    }
    for ext in [".tif", ".tiff", ".png", ".jpg", ".jpeg", ".npy", ".npz", ".mat", ".csv", ".txt", ".json", ".mp4", ".avi"]:
        for p in samples_by_ext.get(ext, [])[:3]:
            try:
                if ext in (".tif", ".tiff"):
                    report["samples"].append(inspect_tiff(p))
                elif ext in (".png", ".jpg", ".jpeg"):
                    report["samples"].append(inspect_image_pil(p))
                elif ext in (".npy", ".npz"):
                    report["samples"].append(inspect_numpy(p))
                elif ext in (".csv", ".txt", ".json"):
                    head = p.read_text(encoding="utf-8", errors="replace")[:400]
                    report["samples"].append({"file": str(p), "size_bytes": p.stat().st_size, "head": head})
                elif ext == ".mat" and loadmat is not None:
                    m = loadmat(str(p))
                    keys = {k: (list(v.shape), str(v.dtype)) for k, v in m.items() if not k.startswith("__") and hasattr(v, "shape")}
                    report["samples"].append({"file": str(p), "size_bytes": p.stat().st_size, "mat_keys": keys})
                else:
                    report["samples"].append({"file": str(p), "size_bytes": p.stat().st_size})
            except Exception as e:
                report["samples"].append({"file": str(p), "error": str(e)})
    return report


def main():
    base = Path("/data/cwg/code-base/data")
    results = []
    for sub in sorted(base.iterdir()):
        if sub.is_dir():
            results.append(inspect_dataset_dir(sub))
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
