import os
import json
import time
import argparse
from pathlib import Path
from typing import Optional

def janitor(
    scan_dir: str = "/tmp/piccasso",
    max_age_seconds: int = 3600,
    delete_worthless: bool = True,
    force: bool = False,
    dry_run: bool = False
) -> None:
    """
    Janitor to clean up worthless images (for agents).
    Scans for .json sidecars with 'worthless': true and 'used': true (or age > max_age).
    Deletes image and meta if conditions met.
    """
    scan_path = Path(scan_dir)
    if not scan_path.exists():
        print(f"Scan dir {scan_dir} does not exist.")
        return

    deleted = 0
    for root, dirs, files in os.walk(scan_path):
        for f in files:
            if f.endswith(".json"):
                meta_path = Path(root) / f
                try:
                    with open(meta_path, "r") as jf:
                        meta = json.load(jf)
                    if not meta.get("worthless", False):
                        continue
                    img_path = Path(meta.get("filepath", ""))
                    if not img_path.exists():
                        img_path = meta_path.with_suffix("")  # assume same name
                    used = meta.get("used", False)
                    created = meta.get("created", time.time())
                    age = time.time() - created
                    should_delete = (used or age > max_age_seconds) or force
                    if should_delete:
                        if not dry_run:
                            if img_path.exists():
                                img_path.unlink()
                            meta_path.unlink()
                        print(f"Deleted worthless image: {img_path} (used={used}, age={age:.0f}s)")
                        deleted += 1
                except Exception as e:
                    print(f"Error processing {meta_path}: {e}")
    print(f"Janitor complete. Deleted {deleted} images{' (dry run)' if dry_run else ''}.")

def main():
    parser = argparse.ArgumentParser(description="Piccasso Janitor - clean worthless agent images")
    parser.add_argument("--scan-dir", default="/tmp/piccasso", help="Directory to scan recursively")
    parser.add_argument("--max-age", type=int, default=3600, help="Max age in seconds before deleting worthless unused")
    parser.add_argument("--force", action="store_true", help="Force delete all worthless regardless of used/age")
    parser.add_argument("--dry-run", action="store_true", help="Don't actually delete, just report")
    args = parser.parse_args()
    janitor(args.scan_dir, args.max_age, True, args.force, args.dry_run)

if __name__ == "__main__":
    main()
