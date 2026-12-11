#!/usr/bin/env python3
"""
Parallel batch renderer for all 30 Statistics Atlas explainer videos.

Usage:
  /usr/bin/python3 scripts/generate_videos.py              # Render all 30 videos
  /usr/bin/python3 scripts/generate_videos.py 04 15 22     # Render only videos starting with 04, 15, 22
"""

import concurrent.futures
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
sys.path.insert(0, SCRIPT_DIR)

from video_gen.engine import render_video, TOTAL_DUR
from video_gen.scenes_part1 import SCENES_PART1
from video_gen.scenes_part2 import SCENES_PART2
from video_gen.scenes_part3 import SCENES_PART3

ALL_SCENES = SCENES_PART1 + SCENES_PART2 + SCENES_PART3
VIDEOS_DIR = os.path.join(REPO_ROOT, "videos")
POSTERS_DIR = os.path.join(VIDEOS_DIR, "posters")


def _render_one(idx):
    slug, title, ch_label, section_id, poster_t, draw_fn = ALL_SCENES[idx]
    out_mp4 = os.path.join(VIDEOS_DIR, f"{slug}.mp4")
    out_poster = os.path.join(POSTERS_DIR, f"{slug}.jpg")
    t0 = time.time()
    render_video(out_mp4, out_poster, draw_fn, poster_t=poster_t)
    elapsed = time.time() - t0
    size_kb = os.path.getsize(out_mp4) / 1024.0
    p_kb = os.path.getsize(out_poster) / 1024.0
    return slug, title, elapsed, size_kb, p_kb


def main():
    filters = sys.argv[1:]
    indices = []
    for i, item in enumerate(ALL_SCENES):
        slug = item[0]
        if not filters or any(slug.startswith(f) or f in slug for f in filters):
            indices.append(i)

    if not indices:
        print("No matching scenes found.")
        sys.exit(1)

    workers = min(os.cpu_count() or 2, len(indices))
    print(f"Rendering {len(indices)} video(s) ({TOTAL_DUR:.1f}s each, 1280x720@30fps) using {workers} worker(s)...")
    t_start = time.time()
    total_kb = 0.0
    total_pkb = 0.0

    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(_render_one, i): i for i in indices}
        for fut in concurrent.futures.as_completed(futures):
            slug, title, elapsed, size_kb, p_kb = fut.result()
            total_kb += size_kb
            total_pkb += p_kb
            print(f"  [OK] {slug}.mp4  ({size_kb:6.1f} KB, poster {p_kb:4.1f} KB, {elapsed:4.1f}s) — {title}", flush=True)

    wall = time.time() - t_start
    print(f"\nDone! Rendered {len(indices)} videos in {wall:.1f}s | Videos: {total_kb/1024:.2f} MB | Posters: {total_pkb/1024:.2f} MB")


if __name__ == "__main__":
    main()
