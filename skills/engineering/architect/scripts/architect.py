#!/usr/bin/env python3
"""Check an architecture model against its repo, and serve it as one HTML page."""
import argparse
import fnmatch
import http.server
import json
import os
import subprocess
import sys
from pathlib import Path

KINDS = {"client", "service", "module", "datastore", "queue", "job", "external"}
TYPES = {"happy", "error", "edge", "fallback", "retry", "ratelimit", "timeout", "cache", "async"}
SKIP_DIRS = {".git", ".architect", ".claude", "node_modules", ".venv", "venv", "dist", "build",
             "__pycache__", ".next", "target", "vendor"}
VIEWER = Path(__file__).resolve().parent.parent / "assets" / "viewer.html"


def repo_root(model_path):
    # The model lives in <repo>/.architect/model.json.
    parent = model_path.resolve().parent
    return parent.parent if parent.name == ".architect" else Path.cwd()


def repo_files(root):
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
    )
    if result.returncode == 0:
        names = result.stdout.decode(errors="replace").split("\0")
        return sorted(n for n in names if n and (root / n).is_file()
                      and not SKIP_DIRS.intersection(Path(n).parts[:-1]))
    found = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        found += [(Path(folder, f).relative_to(root)).as_posix() for f in files]
    return sorted(found)


def owns(pattern, name):
    if pattern.endswith("/"):
        return name.startswith(pattern)
    return name == pattern or fnmatch.fnmatchcase(name, pattern)


def check_ref(root, ref, where, errors):
    path, _, line = ref.partition(":")
    target = (root / path).resolve()
    if root.resolve() not in target.parents or not target.is_file():
        errors.append(f"{where}: no such file in the repo: {path}")
    elif line:
        count = len(target.read_bytes().splitlines())
        if not line.isdigit() or not 1 <= int(line) <= count:
            errors.append(f"{where}: {path} has {count} lines, ref says {line}")


def check(model, root):
    """Return (errors, files not owned by any node, total file count)."""
    errors = []
    layers = model.get("layers") or []
    if not model.get("title") or not layers:
        errors.append("`title` and `layers` are required")
    if model.get("level") not in (0, 1, 2, 3):
        errors.append("top-level `level` must be 0, 1, 2 or 3")

    nodes = {}
    for node in model.get("nodes", []):
        nid = node.get("id")
        if not nid or nid in nodes:
            errors.append(f"node ids must be present and unique: {nid!r}")
        nodes[nid] = node
    for nid, node in nodes.items():
        where = f"node {nid}"
        if node.get("kind") not in KINDS:
            errors.append(f"{where}: `kind` must be one of {sorted(KINDS)}")
        if node.get("level") not in (0, 1, 2, 3):
            errors.append(f"{where}: `level` must be 0-3")
        parent = node.get("parent")
        if not parent and node.get("layer") not in layers:
            errors.append(f"{where}: `layer` must be one of {layers}")
        seen = {nid}
        while parent:
            if parent not in nodes or parent in seen:
                errors.append(f"{where}: bad or circular `parent` {parent!r}")
                break
            seen.add(parent)
            parent = nodes[parent].get("parent")
        for ref in node.get("refs", []):
            check_ref(root, ref, where, errors)

    for edge in model.get("edges", []):
        for end in ("from", "to"):
            if edge.get(end) not in nodes:
                errors.append(f"edge: unknown node {edge.get(end)!r}")
    if not model.get("journeys"):
        errors.append("at least one journey is required")
    for journey in model.get("journeys", []):
        for number, step in enumerate(journey.get("steps", []), 1):
            where = f"journey {journey.get('id')} step {number}"
            for end in ("from", "to"):
                if step.get(end) not in nodes:
                    errors.append(f"{where}: unknown node {step.get(end)!r}")
            kind = step.get("type", "happy")
            if kind not in TYPES:
                errors.append(f"{where}: `type` must be one of {sorted(TYPES)}")
            elif kind not in ("happy", "async") and not step.get("when"):
                errors.append(f"{where}: `{kind}` steps need `when`")
            if step.get("level") not in (0, 1, 2, 3):
                errors.append(f"{where}: `level` must be 0-3")
            if step.get("ref"):
                check_ref(root, step["ref"], where, errors)

    patterns = [p for n in nodes.values() for p in n.get("paths", [])]
    patterns += [i.get("path", "") for i in model.get("ignored", [])]
    files = repo_files(root)
    missing = [f for f in files if not any(owns(p, f) for p in patterns)]
    return errors, missing, len(files)


def load(path):
    try:
        model = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        sys.exit(f"cannot read {path}: {error}")
    root = repo_root(path)
    errors, missing, total = check(model, root)
    if missing:
        shown = "\n  ".join(missing[:40])
        more = f"\n  ... and {len(missing) - 40} more" if len(missing) > 40 else ""
        errors.append(f"{len(missing)} of {total} files are not accounted for:\n  {shown}{more}")
    if errors:
        sys.exit("\n".join(errors))
    model["coverage"] = {"files": total}
    return model, root


def render(model):
    # Escaping "<" keeps repo-derived text from closing the script tag.
    data = json.dumps(model).replace("<", "\\u003c")
    return VIEWER.read_text(encoding="utf-8").replace("/*MODEL*/null", data)


def exclude_from_git(root):
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-path", "info/exclude"],
                            capture_output=True, text=True)
    if result.returncode:
        return
    exclude = root / result.stdout.strip()
    text = exclude.read_text() if exclude.exists() else ""
    if ".architect/" not in text.splitlines():
        exclude.parent.mkdir(parents=True, exist_ok=True)
        exclude.write_text(text.rstrip("\n") + "\n.architect/\n")


def serve(page, port):
    body = page.encode()

    class Handler(http.server.BaseHTTPRequestHandler):
        # Serves this one page only, never files from disk.
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    print(f"Architecture map: http://127.0.0.1:{server.server_address[1]}/  (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "build", "serve"])
    parser.add_argument("model", type=Path)
    parser.add_argument("--port", type=int, default=4317)
    args = parser.parse_args()

    model, root = load(args.model)
    exclude_from_git(root)
    if args.command == "check":
        print(f"OK: {len(model['nodes'])} nodes, {len(model['journeys'])} journeys, "
              f"{model['coverage']['files']} files accounted for")
        return
    page = render(model)
    output = args.model.with_name("architecture.html")
    output.write_text(page, encoding="utf-8")
    print(f"Wrote {output}")
    if args.command == "serve":
        serve(page, args.port)


if __name__ == "__main__":
    main()
