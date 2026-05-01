#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orca_gcode_2_Makerbot_Z18.py — v7 (strict templates, robust parsing)
- Accepts any file path passed by Orca (use "[output_filepath]" in post-processing).
- Reads "printing object" from header lines (with/without colon) and strips extensions.
- Searches template files for MakerBot in multiple locations:
    1) directory of this script
    2) DEFAULT_DIR (~/Makerbot_files/Orca_Slicer/)
    3) directory of the input file
  Accepted template names (case-insensitive):
    meta: "(Makerbot)meta.json", "makerbot_meta.json", "meta.json.template"
    toolpath: "(Makerbot)print.jsontoolpath", "makerbot_print.jsontoolpath", "print.jsontoolpath.template"
- **Strict mode**: If a required template is missing, exit with error (do NOT write empty files).
- Patches meta.json with object name & material (filament_type).
- Copies thumbnails if present.
- Logs to z18_pp.log for troubleshooting.

Tested with Python 3.8+ on Linux & Windows.
"""

import os, sys, time, re, json, zipfile, pathlib, datetime

USER_HOME = pathlib.Path.home()
DEFAULT_DIR = USER_HOME / "Makerbot_files" / "Orca_Slicer"
SCRIPT_DIR  = pathlib.Path(__file__).resolve().parent

LOG_PATH    = DEFAULT_DIR / "z18_pp.log"
STRICT_TEMPLATES = True   # fail if we cannot find a real MakerBot template

THUMB_FILES = [
    "isometric_thumbnail_120x120.png",
    "isometric_thumbnail_320x320.png",
    "isometric_thumbnail_640x640.png",
    "thumbnail_55x40.png",
    "thumbnail_110x80.png",
    "thumbnail_320x200.png",
]

META_CANDIDATES = [
    "(Makerbot)meta.json",
    "makerbot_meta.json",
    "meta.json.template"
]
TOOLPATH_CANDIDATES = [
    "(Makerbot)print.jsontoolpath",
    "makerbot_print.jsontoolpath",
    "print.jsontoolpath.template"
]

def log(msg: str):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {msg}\n")
    except Exception:
        pass
    print(f"[Z18] {msg}")

def newest_in(dirpath: pathlib.Path, pattern: str):
    cands = list(dirpath.glob(pattern))
    if not cands:
        return None
    cands.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return cands[0]

def wait_stable(path: pathlib.Path, timeout=20.0, interval=0.3):
    start = time.time(); last = -1
    while time.time() - start < timeout:
        try:
            sz = path.stat().st_size
        except FileNotFoundError:
            time.sleep(interval); continue
        if sz == last and sz > 0:
            return True
        last = sz
        time.sleep(interval)
    return False

def sanitize_name(name: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9 _\-]+", "", name).strip()
    safe = re.sub(r"\s+", " ", safe)
    return safe[:120] or "print"

OBJECT_PATTERNS = [
    re.compile(r"^\s*;+\s*printing\s*object\s+(.+?)\s*(?:id:|\(|copy\s+\d+|$)", re.I),
    re.compile(r"^\s*;+\s*printing\s*object\s*[:=]\s*(.+?)\s*$", re.I),
    re.compile(r"^\s*;+\s*object\s*[:=]\s*(.+?)\s*$", re.I),
    re.compile(r"^\s*;+\s*model\s*[:=]\s*(.+?)\s*$", re.I),
    re.compile(r"^\s*;+\s*filename\s*[:=]\s*(.+?)(?:\.\w+)?\s*$", re.I),
    re.compile(r"^\s*EXCLUDE_OBJECT_DEFINE\s+NAME=([^\s]+)", re.I),
]

def strip_ext_and_path(s: str) -> str:
    s = s.strip()
    s = s.replace("\\", "/").split("/")[-1]
    s = re.sub(r"\.(stl|stp|step|3mf|obj|amf|gcode|pp|factory)$", "", s, flags=re.I)
    return s

def extract_object_name(gcode_path: pathlib.Path) -> str:
    try:
        with open(gcode_path, "r", encoding="utf-8", errors="ignore") as f:
            for _ in range(4000):
                line = f.readline()
                if not line:
                    break
                for rx in OBJECT_PATTERNS:
                    m = rx.search(line)
                    if m:
                        raw = m.group(1)
                        raw = re.sub(r"\s*id:.*$", "", raw, flags=re.I)
                        name = strip_ext_and_path(raw)
                        name = sanitize_name(name)
                        if name:
                            log(f"Object name from header: '{name}'")
                            return name
    except Exception as e:
        log(f"extract_object_name error: {e}")
    # Fallback: stem of provided path (also for temp names like .19938.0.gcode.pp)
    raw_stem = gcode_path.stem.lstrip(".")
    if re.fullmatch(r"\d+(?:\.\d+)?\.gcode", raw_stem, flags=re.I):
        cand = newest_in(DEFAULT_DIR, "*.gcode")
        if cand:
            stem2 = sanitize_name(strip_ext_and_path(cand.stem))
            if stem2:
                log(f"Fallback to newest .gcode in DEFAULT_DIR: '{stem2}'")
                return stem2
    stem = sanitize_name(strip_ext_and_path(raw_stem))
    log(f"Fallback to stem: '{stem}'")
    return stem or "print"

def extract_filament_type(gcode_path: pathlib.Path) -> str:
    try:
        with open(gcode_path, "r", encoding="utf-8", errors="ignore") as f:
            for _ in range(4000):
                line = f.readline()
                if not line:
                    break
                if "filament_type" in line.lower():
                    m = re.search(r"filament_type[^A-Za-z0-9]+([A-Za-z0-9_\-]+)", line, re.I)
                    if m:
                        mat = m.group(1).upper()
                        log(f"Filament type: {mat}")
                        return mat
    except Exception:
        pass
    return "PLA"

def find_template(candidates, extra_dir: pathlib.Path):
    # search order: script dir, default dir, gcode dir
    search_roots = [SCRIPT_DIR, DEFAULT_DIR, extra_dir]
    low = [c.lower() for c in candidates]
    for root in search_roots:
        if not root: 
            continue
        try:
            for p in root.iterdir():
                if p.is_file() and p.name.lower() in low:
                    return p
        except Exception:
            continue
    return None

def patch_meta_fields(meta_obj, out_name, material):
    def walk(o):
        if isinstance(o, dict):
            for k,v in list(o.items()):
                if isinstance(v, (dict, list)):
                    walk(v)
                else:
                    # replace placeholder tokens
                    if isinstance(v, str) and ("{OBJECT_NAME}" in v or "{MATERIAL}" in v):
                        o[k] = v.replace("{OBJECT_NAME}", out_name).replace("{MATERIAL}", material)
            # set common fields when present
            for k in ("name","displayName","fileName","objectName","title"):
                if k in o:
                    o[k] = out_name
            for k in ("material","materials","filament","filament_type"):
                if k in o:
                    o[k] = [material] if isinstance(o[k], list) else material
        elif isinstance(o, list):
            for i in range(len(o)):
                if isinstance(o[i], (dict, list)):
                    walk(o[i])
                elif isinstance(o[i], str):
                    o[i] = o[i].replace("{OBJECT_NAME}", out_name).replace("{MATERIAL}", material)
    walk(meta_obj)
    return meta_obj

def make_makerbot_zip(out_zip: pathlib.Path, template_root: pathlib.Path, obj_name: str, src_gcode: pathlib.Path):
    # locate templates
    meta_tmpl = find_template(META_CANDIDATES, src_gcode.parent)
    tool_tmpl = find_template(TOOLPATH_CANDIDATES, src_gcode.parent)

    if STRICT_TEMPLATES and (meta_tmpl is None or tool_tmpl is None):
        missing = []
        if meta_tmpl is None: missing.append("meta.json template")
        if tool_tmpl is None: missing.append("print.jsontoolpath template")
        msg = f"Missing required template(s): {', '.join(missing)}"
        log(msg)
        raise FileNotFoundError(msg)

    material = extract_filament_type(src_gcode)

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as z:
        # thumbnails
        for th in THUMB_FILES:
            for root in [template_root, SCRIPT_DIR, src_gcode.parent]:
                p = root / th
                if p.exists():
                    z.write(str(p), th)
                    break

        # meta.json
        if meta_tmpl and meta_tmpl.suffix.lower()==".json":
            try:
                meta_obj = json.loads(meta_tmpl.read_text(encoding="utf-8"))
            except Exception as e:
                log(f"Failed to read meta template: {e}")
                meta_obj = {"name": obj_name, "material": material}
            meta_obj = patch_meta_fields(meta_obj, obj_name, material)
            z.writestr("meta.json", json.dumps(meta_obj, ensure_ascii=False, indent=2).encode("utf-8"))
        else:
            # fallback, only when not strict
            z.writestr("meta.json", json.dumps({"name": obj_name, "material": material}).encode("utf-8"))

        # print.jsontoolpath
        if tool_tmpl and tool_tmpl.exists():
            z.writestr("print.jsontoolpath", tool_tmpl.read_bytes())
        else:
            # fallback only when not strict
            z.writestr("print.jsontoolpath", b"{}")

def main() -> int:
    DEFAULT_DIR.mkdir(parents=True, exist_ok=True)

    # pick last existing CLI arg as source path
    src = None
    for a in reversed(sys.argv[1:]):
        p = pathlib.Path(a.strip('\"'))
        if p.exists():
            src = p
            break

    if src is None:
        time.sleep(1.5)
        cand = newest_in(DEFAULT_DIR, "*.gcode")
        if not cand:
            time.sleep(3.0)
            cand = newest_in(DEFAULT_DIR, "*.gcode")
            if not cand:
                print("No gcode file found")
                log("No gcode file found → exit 2")
                return 2
        src = cand

    wait_stable(src, timeout=20.0, interval=0.3)

    obj_name = extract_object_name(src)
    out_zip  = DEFAULT_DIR / f"{obj_name}.makerbot"

    try:
        make_makerbot_zip(out_zip, DEFAULT_DIR, obj_name, src)
    except FileNotFoundError as e:
        print(str(e))
        log(f"Abort: {e}")
        return 3

    log(f"Created: {out_zip.name} from {src}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
