"""Run provenance + machine-readable registry. Nothing here touches model weights."""
from __future__ import annotations
import hashlib, json, os, platform, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KINDS = ("pilot", "exploratory", "confirmatory")


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_info() -> dict:
    def run(*a):
        try:
            return subprocess.check_output(["git", *a], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        except Exception:
            return None
    status = run("status", "--porcelain")
    return {"commit": run("rev-parse", "HEAD"), "branch": run("rev-parse", "--abbrev-ref", "HEAD"),
            "dirty": bool(status), "dirty_files": (status or "").splitlines()[:20]}


def hardware_info(device: str) -> dict:
    import torch
    info = {"platform": platform.platform(), "python": platform.python_version(), "cpu_count": os.cpu_count(),
            "device": device, "torch": torch.__version__}
    if device == "cuda" and torch.cuda.is_available():
        info["gpu"] = torch.cuda.get_device_name(0)
    if device == "xpu" and hasattr(torch, "xpu") and torch.xpu.is_available():
        info["gpu"] = torch.xpu.get_device_name(0)
    return info


def dependency_versions() -> dict:
    out = {}
    for m in ("torch", "transformers", "sentence_transformers", "numpy", "scipy"):
        try:
            out[m] = __import__(m).__version__
        except Exception:
            out[m] = None
    return out


def model_revision(model) -> str | None:
    return getattr(getattr(model, "config", None), "_commit_hash", None)


def collect(config: dict, device: str, data_path, model=None) -> dict:
    return {"time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "git": git_info(), "hardware": hardware_info(device), "versions": dependency_versions(),
            "dataset": {"path": str(data_path), "sha256": sha256_file(data_path)},
            "model_revision": model_revision(model) if model is not None else None,
            "config": config}


def register(run_dir: Path, name: str, kind: str, status: str, note: str = "", registry=None):
    assert kind in KINDS, f"kind must be one of {KINDS}"
    registry = Path(registry or ROOT / "runs" / "registry.jsonl")
    registry.parent.mkdir(parents=True, exist_ok=True)
    rec = {"name": name, "kind": kind, "status": status, "run_dir": str(run_dir),
           "time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "commit": git_info()["commit"], "note": note}
    with open(registry, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec
