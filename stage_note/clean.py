#!/usr/bin/env python3
"""
clean.py — PDF staging pipeline: messy → clean → static.

Usage:
  ./clean.py list                       list configured semesters
  ./clean.py init 3sem                  create messy/<code>/ + clean/<code>/ skeleton
  ./clean.py status 3sem                show counts per stage
  ./clean.py clean 3sem [--apply]       rename+move messy/<code>/*.pdf → clean/<code>/
  ./clean.py publish 3sem [--apply] [--move] [--overwrite]
                                        copy clean/<code>/*.pdf → static/notes/<sem>/<code>/
  ./clean.py publish 3sem --apply --move   …and delete from clean/ afterwards
  ./clean.py publish 3sem --apply --overwrite   …and replace existing files in static/
  ./clean.py all 3sem [--apply]         clean + publish in one go

Dry-run is the default; pass --apply to actually do it.

publish is additive by default: existing files in static/ are skipped, never
replaced. Pass --overwrite to replace them. Nothing else in static/ is touched.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("error: PyYAML required.  sudo apt install python3-yaml\n")
    sys.exit(1)

STAGE_ROOT = Path(__file__).resolve().parent
CONFIG_PATH = STAGE_ROOT / "standard.yaml"


# ── config ───────────────────────────────────────────────────────────────────
def load_config():
    with CONFIG_PATH.open() as f:
        return yaml.safe_load(f) or {}


def paths_for(cfg, sem):
    sems = cfg.get("semesters", {}) or {}
    if sem not in sems:
        sys.stderr.write(f"error: semester '{sem}' not in {CONFIG_PATH.name}\n")
        sys.stderr.write(f"  defined: {', '.join(sems) or '(none)'}\n")
        sys.exit(1)

    defaults = cfg.get("defaults", {}) or {}
    sec = sems[sem] or {}
    merged = {**defaults, **{k: v for k, v in sec.items() if not isinstance(v, dict)}}

    subjects = sec.get("subjects", {}) or {}
    if not subjects:
        sys.stderr.write(f"error: semester '{sem}' has no subjects\n")
        sys.exit(1)

    base = STAGE_ROOT / "semesters" / sem
    pub_root = cfg.get("publish", {}).get("root", "../static/notes")

    return {
        "messy":   base / merged.get("messy", "messy"),
        "clean":   base / merged.get("clean", "clean"),
        "publish": (STAGE_ROOT / pub_root).resolve() / sem,
        "pattern": merged.get("filename", "{subject}-module{module}.pdf"),
        "subjects": subjects,
    }


# ── name handling ────────────────────────────────────────────────────────────
_MODULE_PATTERNS = [
    re.compile(r"module[\s_.-]*(\d{1,2})", re.I),
    re.compile(r"\bmod[\s_.-]*(\d{1,2})",  re.I),
    re.compile(r"\bm[\s_.-]*(\d{1,2})\b", re.I),
]


def detect_module(name):
    """Return module number (int) detected from a filename, or None."""
    stem = Path(name).stem
    for pat in _MODULE_PATTERNS:
        m = pat.search(stem)
        if m:
            return int(m.group(1))
    # fallback: last standalone 1–2 digit number in the name
    nums = re.findall(r"\b(\d{1,2})\b", stem)
    return int(nums[-1]) if nums else None


def render_name(pattern, subject, module):
    return (pattern
            .replace("{subject}", subject)
            .replace("{module:02}", f"{module:02d}")
            .replace("{module}", str(module)))


# ── commands ─────────────────────────────────────────────────────────────────
def cmd_list(cfg):
    for sem, sec in (cfg.get("semesters") or {}).items():
        sec = sec or {}
        print(f"{sem:8s} {sec.get('name', ''):25s} "
              f"subjects: {', '.join(sec.get('subjects', {}))}")


def cmd_init(cfg, sem):
    p = paths_for(cfg, sem)
    p["messy"].mkdir(parents=True, exist_ok=True)
    p["clean"].mkdir(parents=True, exist_ok=True)
    for code in p["subjects"]:
        (p["messy"] / code).mkdir(exist_ok=True)
        (p["clean"] / code).mkdir(exist_ok=True)
    rel = p["messy"].relative_to(STAGE_ROOT)
    print(f"Initialised {rel}/")
    for code, title in p["subjects"].items():
        print(f"  {rel}/{code}/    ({title})")


def _count(d: Path):
    return sum(1 for _ in d.glob("*/*.pdf")) if d.exists() else 0


def cmd_status(cfg, sem):
    p = paths_for(cfg, sem)
    print(f"semester: {sem}")
    print(f"  messy:   {p['messy']}  ({_count(p['messy'])} pdfs)")
    print(f"  clean:   {p['clean']}  ({_count(p['clean'])} pdfs)")
    print(f"  publish: {p['publish']}  ({_count(p['publish'])} pdfs)")
    print()
    print(f"  {'code':6s} {'messy':>6s} {'clean':>6s} {'pub':>6s}")
    for code in p["subjects"]:
        m = len(list((p["messy"]   / code).glob("*.pdf"))) if (p["messy"]   / code).exists() else 0
        c = len(list((p["clean"]   / code).glob("*.pdf"))) if (p["clean"]   / code).exists() else 0
        s = len(list((p["publish"] / code).glob("*.pdf"))) if (p["publish"] / code).exists() else 0
        print(f"  {code:6s} {m:6d} {c:6d} {s:6d}")


def cmd_clean(cfg, sem, apply):
    p = paths_for(cfg, sem)
    if not p["messy"].exists():
        print(f"no messy dir: {p['messy']}")
        return

    placed = skipped = failed = 0
    for code in p["subjects"]:
        src_dir = p["messy"] / code
        if not src_dir.exists():
            continue
        dst_dir = p["clean"] / code
        for pdf in sorted(src_dir.glob("*.pdf")):
            mod = detect_module(pdf.name)
            if mod is None:
                print(f"  ?? can't detect module in {code}/{pdf.name}")
                failed += 1
                continue
            dest = dst_dir / render_name(p["pattern"], code, mod)
            if dest.exists():
                print(f"  == exists, skipping: {dest.relative_to(STAGE_ROOT)}")
                skipped += 1
                continue
            action = "MOVE" if apply else "WOULD"
            print(f"  {action:5s} {pdf.relative_to(STAGE_ROOT)}  ->  {dest.relative_to(STAGE_ROOT)}")
            if apply:
                dst_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(pdf), str(dest))
            placed += 1

    verb = "moved" if apply else "would move"
    print(f"\n{placed} {verb}, {skipped} skipped, {failed} failed")
    if not apply and placed:
        print("(dry-run — re-run with --apply)")


def cmd_publish(cfg, sem, apply, move, overwrite=False):
    p = paths_for(cfg, sem)
    if not p["clean"].exists():
        print(f"no clean dir: {p['clean']}")
        return

    placed = replaced = skipped = 0
    verb_base = "MOVE" if move else "COPY"
    for code in p["subjects"]:
        src_dir = p["clean"] / code
        if not src_dir.exists():
            continue
        dst_dir = p["publish"] / code
        for pdf in sorted(src_dir.glob("*.pdf")):
            dest = dst_dir / pdf.name
            exists = dest.exists()
            if exists and not overwrite:
                print(f"  == exists, skipping: {dest}")
                skipped += 1
                continue
            tag = "REPLACE" if exists else verb_base
            action = tag if apply else f"WOULD {tag}"
            print(f"  {action:14s} {pdf.relative_to(STAGE_ROOT)}  ->  {dest}")
            if apply:
                dst_dir.mkdir(parents=True, exist_ok=True)
                if move:
                    shutil.move(str(pdf), str(dest))
                else:
                    shutil.copy2(str(pdf), str(dest))
            if exists:
                replaced += 1
            else:
                placed += 1

    verb = "published" if apply else "would publish"
    print(f"\n{placed} {verb}, {replaced} replaced, {skipped} skipped")
    if not apply and (placed or replaced):
        print("(dry-run — re-run with --apply)")


def cmd_all(cfg, sem, apply):
    cmd_clean(cfg, sem, apply)
    print()
    cmd_publish(cfg, sem, apply, move=False)


# ── CLI ──────────────────────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser(
        description="PDF staging pipeline: messy → clean → static",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="list configured semesters")

    for name in ("init", "status", "clean", "publish", "all"):
        sp = sub.add_parser(name)
        sp.add_argument("semester")
        if name in ("clean", "publish", "all"):
            sp.add_argument("--apply", action="store_true",
                            help="actually perform the operation (default: dry-run)")
        if name == "publish":
            sp.add_argument("--move", action="store_true",
                            help="remove from clean/ after publishing")
            sp.add_argument("--overwrite", action="store_true",
                            help="replace existing files in static/ (default: skip them)")

    args = ap.parse_args()
    cfg = load_config()

    if   args.cmd == "list":    cmd_list(cfg)
    elif args.cmd == "init":    cmd_init(cfg, args.semester)
    elif args.cmd == "status":  cmd_status(cfg, args.semester)
    elif args.cmd == "clean":   cmd_clean(cfg, args.semester, args.apply)
    elif args.cmd == "publish": cmd_publish(cfg, args.semester, args.apply,
                                            args.move, args.overwrite)
    elif args.cmd == "all":     cmd_all(cfg, args.semester, args.apply)


if __name__ == "__main__":
    main()
