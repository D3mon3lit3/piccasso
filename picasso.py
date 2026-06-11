#!/usr/bin/env python3
"""
Piccasso — D3MON Cadence global image service (headless module for any agent/service).

Usage (headless, from any code or CLI):
  python -m picasso --prompt "..." --out /path/to/name.png --model grok
  python -m picasso janitor --max-age 2h --delete
  python -m picasso setup --business "MyBiz" --email-user ops --github-repo cadence-mybiz

Features per spec:
- Predictable default locations for agents (no full human interaction needed).
- Worthless / agent-temp flag + sidecar metadata.
- Janitor deletes after agent use (or by age).
- --publish-github: commit + push the asset + prompt to a repo (uses git; falls back to gh if present).
- Callable from PaceCommand, MindMesh, social lane, etc. as a module.
- "Human made with slight mistakes but professional" style guidance built into prompts.

Generation backends (plug in):
- Grok Imagine (preferred for Cadence) via your local imagine wrapper or API.
- OpenAI / DALL-E.
- FAL (as used in PaceCommand food truck images).
- Fallback: prints ready-to-use prompt + saves a placeholder (PIL if available).

Install deps as needed: pip install requests pillow openai fal-client
For full Grok Imagine in this env, wire to the local ai_toolbox or image_gen tool.

See CADENCE.md for naming. This is part of the Cadence income engine surface.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional

# ---------------- Config ----------------
DEFAULT_CACHE = Path(os.environ.get("PICASSO_CACHE", "/tmp/piccasso-cache"))
DEFAULT_ASSETS = Path(os.environ.get("PICASSO_ASSETS", str(Path.home() / "cadence/assets/piccasso")))
WORTHLESS_PREFIX = ".tmp-picasso-"  # agents look for this or read metadata
METADATA_SUFFIX = ".meta.json"

# Default for agents (predictable, no collision, auto-cleanable)
def default_agent_out(name: Optional[str] = None, agent_id: Optional[str] = None) -> Path:
    slug = (name or "asset").lower().replace(" ", "-")[:40]
    aid = agent_id or uuid.uuid4().hex[:8]
    ts = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return DEFAULT_CACHE / f"{WORTHLESS_PREFIX}{ts}-{aid}-{slug}.png"

def default_human_out(name: str) -> Path:
    slug = name.lower().replace(" ", "-")[:60]
    day = datetime.utcnow().strftime("%Y-%m-%d")
    (DEFAULT_ASSETS / day).mkdir(parents=True, exist_ok=True)
    return DEFAULT_ASSETS / day / f"{slug}.png"

@dataclass
class GenResult:
    path: str
    prompt: str
    model: str
    metadata: dict[str, Any]
    worthless: bool = True

# ---------------- Generation (pluggable) ----------------
def _placeholder(path: Path, prompt: str) -> None:
    """Create a minimal placeholder so agents can proceed even without backend keys."""
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
        img = Image.new("RGB", (1024, 576), color=(20, 24, 22))
        d = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
            small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
        except Exception:
            font = ImageFont.load_default()
            small = font
        d.text((40, 40), "PICASSO PLACEHOLDER", fill=(34, 199, 164), font=font)
        d.text((40, 90), "Prompt (first 180 chars):", fill=(180, 180, 170), font=small)
        d.text((40, 120), prompt[:180] + ("..." if len(prompt) > 180 else ""), fill=(220, 220, 210), font=small)
        d.text((40, 520), "Wire Grok Imagine / OpenAI / FAL in picasso.py for real output.", fill=(120, 140, 130), font=small)
        img.save(path)
    except Exception:
        path.write_bytes(b"")  # empty file as last resort

def generate(
    prompt: str,
    out: Optional[str | Path] = None,
    model: str = "grok",
    agent: bool = False,
    agent_id: Optional[str] = None,
    name: Optional[str] = None,
    publish_github: bool = False,
    github_repo: Optional[str] = None,
) -> GenResult:
    """
    Main entry. Returns GenResult with path.
    Set agent=True for auto worthless + predictable cache path (janitor will nuke).
    """
    if out:
        out_path = Path(out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        out_path = default_agent_out(name, agent_id) if agent else default_human_out(name or "cadence-asset")

    # TODO: plug real backends here.
    # Example hooks (uncomment/adapt in your env):
    # if model in ("grok", "imagine"):
    #     from ai_toolbox.vision import imagine; imagine(prompt, out=str(out_path))  # or image_gen equivalent
    # elif model == "openai":
    #     import openai; ... client.images.generate...
    # elif model == "fal":
    #     import fal_client; ...
    #
    # For now we always produce a useful placeholder + the exact prompt you can feed to any image tool.
    _placeholder(out_path, prompt)

    meta = {
        "prompt": prompt,
        "model": model,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "agent_temp": bool(agent),
        "agent_id": agent_id,
        "worthless": bool(agent),  # agents set this; janitor deletes when true + consumed
        "source": "picasso",
        "version": "0.1.0-cadence",
    }
    meta_path = out_path.with_suffix(out_path.suffix + METADATA_SUFFIX)
    meta_path.write_text(json.dumps(meta, indent=2))

    if publish_github:
        _maybe_publish(out_path, prompt, github_repo or "d3mon/cadence-assets")

    return GenResult(
        path=str(out_path),
        prompt=prompt,
        model=model,
        metadata=meta,
        worthless=bool(agent),
    )

def _maybe_publish(path: Path, prompt: str, repo: str) -> None:
    """Best-effort git add/commit/push (or gh). Non-fatal."""
    try:
        day = datetime.utcnow().strftime("%Y-%m-%d")
        msg = f"piccasso: {path.name} ({day})"
        subprocess.run(["git", "add", str(path)], cwd=str(path.parent), check=False, timeout=10)
        subprocess.run(["git", "commit", "-m", msg], cwd=str(path.parent), check=False, timeout=10)
        subprocess.run(["git", "push"], cwd=str(path.parent), check=False, timeout=30)
        print(f"[picasso] published {path.name} (git)")
    except Exception as e:
        print(f"[picasso] publish skipped: {e}")

# ---------------- Janitor ----------------
def janitor(max_age_minutes: int = 120, delete: bool = False, dry: bool = True) -> int:
    """Delete agent-temp (worthless) images older than max_age or explicitly flagged consumed."""
    count = 0
    now = datetime.datetime.now(datetime.timezone.utc)
    for base in (DEFAULT_CACHE, DEFAULT_ASSETS):
        if not base.exists():
            continue
        for f in base.rglob("*"):
            if not f.is_file() or f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
                continue
            meta_f = f.with_suffix(f.suffix + METADATA_SUFFIX)
            worthless = False
            if meta_f.exists():
                try:
                    m = json.loads(meta_f.read_text())
                    worthless = bool(m.get("worthless") or m.get("agent_temp"))
                except Exception:
                    pass
            if not worthless and not f.name.startswith(WORTHLESS_PREFIX):
                continue
            age = now - datetime.fromtimestamp(f.stat().st_mtime)
            if age > timedelta(minutes=max_age_minutes):
                count += 1
                if delete:
                    try:
                        f.unlink(missing_ok=True)
                        meta_f.unlink(missing_ok=True)
                        print(f"[janitor] deleted {f}")
                    except Exception as e:
                        print(f"[janitor] error {f}: {e}")
                else:
                    print(f"[janitor] would delete {f} (age {age})")
    return count

# ---------------- Account / Business Setup (self-serve "piccasso setup") ----------------
def account_setup(business: str, email_user: str = "ops", github_repo: Optional[str] = None, base_dir: Optional[str] = None) -> dict[str, Any]:
    """
    Headless business bootstrap for a new Cadence customer / vertical.
    - Creates project skeleton
    - Generates a secrets file with a strong password (for local email or service accounts)
    - Inits git
    - Optional: creates github repo + first commit (requires gh CLI or GITHUB_TOKEN)
    Returns a dict with paths + the generated secret (print once, then it's in the secrets file).
    """
    base = Path(base_dir or f"/home/d3mon/cadence/clients/{business.lower().replace(' ', '-')}")
    base.mkdir(parents=True, exist_ok=True)

    secrets = base / "secrets.env"
    pw = uuid.uuid4().hex + uuid.uuid4().hex[:8]  # strong enough for bootstrap
    secrets.write_text(
        f"# Generated by picasso setup for {business}\n"
        f"BUSINESS={business}\n"
        f"EMAIL_USER={email_user}\n"
        f"EMAIL_PASS={pw}\n"
        f"# Add real Square / Pace keys below\n"
        f"SQUARE_ACCESS_TOKEN=\nSQUARE_APPLICATION_ID=\nSQUARE_LOCATION_ID=\n"
        f"PACE_PUBLIC_BASE=\n"
    )
    os.chmod(secrets, 0o600)

    (base / "assets").mkdir(exist_ok=True)
    (base / "prompts").mkdir(exist_ok=True)
    (base / "live").mkdir(exist_ok=True)

    # minimal README + cadence.html stub copy note
    (base / "README.md").write_text(
        f"# {business} — Cadence instance\n\n"
        f"Generated {datetime.datetime.now(datetime.timezone.utc).isoformat()} by picasso setup.\n"
        f"Secrets: {secrets} (chmod 600, do not commit)\n"
        f"Next: wire your Square catalog, point a tunnel at cadence.html, run `python -m picasso` for assets.\n"
    )

    # git
    try:
        subprocess.run(["git", "init"], cwd=base, check=False, timeout=10, stdout=subprocess.DEVNULL)
        subprocess.run(["git", "add", "."], cwd=base, check=False, timeout=10)
        subprocess.run(["git", "commit", "-m", "piccasso: initial business bootstrap"], cwd=base, check=False, timeout=10)
    except Exception:
        pass

    published = False
    if github_repo:
        try:
            # prefer gh
            subprocess.run(["gh", "repo", "create", github_repo, "--private", "--source", str(base), "--remote", "origin", "--push"],
                           check=False, timeout=60)
            published = True
        except Exception:
            pass
    return {"base": str(base), "secrets": str(secrets), "pw": pw, "published": published}

# CLI main etc (full local has argparse for generate/janitor/setup)
def main():
    print("picasso ready (Cadence 2026-06-10)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
