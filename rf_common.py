"""RoForge shared I/O and conservative source inspection; Python 3.11+, stdlib only.

No inspected Luau is executed. File traversal does not follow symlinks. Digests are
change-detection fingerprints, not signatures or authenticity guarantees.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any, Iterator

SCHEMA_VERSION = 1
EXCLUDED_DIRS = {
    ".git", ".hg", ".svn", ".claude", ".roforge", ".cache", ".venv",
    "venv", "node_modules", "__pycache__", "Packages", "ServerPackages",
    "_Index", "build", "dist", "coverage", "Unselected files",
}
SOURCE_SUFFIXES = {".lua", ".luau"}
ASSET_SUFFIXES = {
    ".rbxmx", ".rbxm", ".rbxlx", ".rbxl", ".fbx", ".gltf", ".glb",
    ".obj", ".blend", ".png", ".jpg", ".jpeg", ".webp", ".wav",
    ".ogg", ".mp3", ".flac",
}
SECRET_FILE = re.compile(r"^(?:\.env(?:\..*)?|\.netrc|\.git-credentials|.*\.(?:pem|key|p12))$", re.I)


def project_root(value: str | Path) -> Path:
    path = Path(value).expanduser()
    if path.is_symlink():
        raise ValueError(f"refusing symlink root: {path}")
    path = path.resolve()
    if not path.is_dir():
        raise ValueError(f"project directory not found: {path}")
    return path


def relative_path(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def contained_path(root: Path, value: str) -> Path:
    """Resolve only local, non-symlink paths inside root; reject escapes."""
    raw = Path(value.replace("\\", "/"))
    if raw.is_absolute() or re.match(r"^[A-Za-z]:", str(raw)):
        raise ValueError(f"absolute path is not allowed: {value}")
    target = root / raw
    try:
        target.resolve().relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError(f"path leaves project root: {value}") from exc
    current = root
    for component in raw.parts:
        current = current / component
        if current.is_symlink():
            raise ValueError(f"symlink is not inspected: {value}")
    return target.resolve()


def scan_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("root", nargs="?", default=".", help="Project directory (default: current directory)")
    parser.add_argument("--include", action="append", default=[], metavar="GLOB", help="Project-relative glob; repeat to narrow inspection (e.g. 'src/client/**')")
    parser.add_argument("--max-files", type=int, default=1000, help="Maximum matching files (1..100000; default 1000)")
    parser.add_argument("--max-entries", type=int, default=50000, help="Maximum visited files/directories (default 50000)")
    parser.add_argument("--max-bytes", type=int, default=1048576, help="Maximum bytes read per source file (default 1 MiB)")
    output_arguments(parser)


def output_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("-o", "--output", help="Explicit output file; otherwise JSON/Markdown goes to stdout")
    parser.add_argument("--overwrite", action="store_true", help="Allow replacing the explicit output file; never changes inspected input")


def validate_limits(args: argparse.Namespace) -> None:
    if not 1 <= args.max_files <= 100000 or not 1 <= args.max_entries <= 1000000:
        raise ValueError("max-files must be 1..100000; max-entries must be 1..1000000")
    if not 1 <= args.max_bytes <= 32 * 1024 * 1024:
        raise ValueError("max-bytes must be 1..33554432")
    for pattern in args.include:
        if Path(pattern).is_absolute() or ".." in pattern.replace("\\", "/").split("/") or re.match(r"^[A-Za-z]:", pattern):
            raise ValueError(f"include must be project-relative without '..': {pattern}")


def walk_files(root: Path, includes: list[str], max_files: int, max_entries: int,
               warnings: list[str]) -> Iterator[Path]:
    """Deterministic bounded walk; all limits are reported, never silently hidden."""
    count = visited = 0
    for base, dirs, files in os.walk(root, followlinks=False):
        base_path = Path(base)
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS and not d.startswith(".") and not (base_path / d).is_symlink())
        visited += len(dirs)
        for name in sorted(files):
            visited += 1
            if visited > max_entries:
                warnings.append(f"entry limit reached ({max_entries}); inspection is incomplete")
                return
            path = base_path / name
            if path.is_symlink() or SECRET_FILE.match(name) or name.startswith("."):
                continue
            rel = relative_path(root, path)
            if includes and not any(fnmatch.fnmatchcase(rel, pat.replace("\\", "/")) for pat in includes):
                continue
            if count >= max_files:
                warnings.append(f"file limit reached ({max_files}); inspection is incomplete")
                return
            count += 1
            yield path


def read_text(path: Path, max_bytes: int = 1048576) -> str:
    with path.open("rb") as handle:
        data = handle.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"file exceeds {max_bytes} byte read limit: {path.name}")
    if b"\x00" in data:
        raise ValueError(f"binary file cannot be read as text: {path.name}")
    return data.decode("utf-8-sig")


def load_json(path: Path, max_bytes: int = 8 * 1024 * 1024) -> Any:
    def reject_constant(value: str) -> None:
        raise ValueError(f"non-finite JSON number: {value}")
    return json.loads(read_text(path, max_bytes), parse_constant=reject_constant)


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def emit(data: Any, output: str | None = None, overwrite: bool = False, *, text: bool = False) -> None:
    payload = data if text else json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
    payload = str(payload).rstrip() + "\n"
    if output is None:
        sys.stdout.write(payload)
        return
    path = Path(output).expanduser()
    if path.is_symlink():
        raise ValueError(f"refusing symlink output: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Stage on the same filesystem. Hard-link publication is atomic and refuses
    # existing files; replacement requires the explicit --overwrite flag.
    fd, temporary = tempfile.mkstemp(prefix=".roforge-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
        if overwrite:
            os.replace(temporary, path)
        else:
            try:
                os.link(temporary, path)
            except FileExistsError as exc:
                raise ValueError(f"output already exists; use --overwrite: {path}") from exc
    finally:
        Path(temporary).unlink(missing_ok=True)


def cli_error(exc: Exception) -> int:
    print(f"roforge: {exc}", file=sys.stderr)
    return 2


def tokens(text: str) -> list[tuple[str, str, int]]:
    """Small lexer, not a Luau parser: skip comments; keep strings opaque."""
    result: list[tuple[str, str, int]] = []
    pos, line = 0, 1
    while pos < len(text):
        start, start_line = pos, line
        if text.startswith("--", pos):
            match = re.match(r"--\[(=*)\[", text[pos:])
            if match:
                close = "]" + match[1] + "]"
                end = text.find(close, pos + len(match[0]))
                pos = len(text) if end < 0 else end + len(close)
            else:
                end = text.find("\n", pos)
                pos = len(text) if end < 0 else end
            line += text[start:pos].count("\n")
            continue
        char = text[pos]
        if char.isspace():
            pos += 1
            line += char == "\n"
            continue
        if char in "\"'`":
            quote = char
            pos += 1
            while pos < len(text):
                if text[pos] == "\\":
                    pos += 2
                elif text[pos] == quote:
                    pos += 1
                    break
                else:
                    pos += 1
            segment = text[start:pos]
            line += segment.count("\n")
            result.append(("string" if quote != "`" else "interpolation", segment, start_line))
            continue
        long = re.match(r"\[(=*)\[", text[pos:])
        if long:
            close = "]" + long[1] + "]"
            end = text.find(close, pos + len(long[0]))
            pos = len(text) if end < 0 else end + len(close)
            segment = text[start:pos]
            line += segment.count("\n")
            result.append(("long-string", segment, start_line))
            continue
        match = re.match(r"[A-Za-z_][A-Za-z_0-9]*|[0-9]+(?:\.[0-9]+)?", text[pos:])
        if match:
            pos += len(match[0])
            result.append(("word", match[0], line))
        else:
            result.append(("symbol", char, line))
            pos += 1
    return result


def requires(text: str) -> list[dict[str, Any]]:
    result = []
    stream = tokens(text)
    for i, (kind, value, line) in enumerate(stream):
        if kind != "word" or value != "require" or i + 1 >= len(stream):
            continue
        if i > 0 and stream[i - 1][1] in {".", ":"}:
            continue
        if stream[i + 1][1] != "(":
            result.append({"line": line, "expression": "<unparenthesized require>", "kind": "dynamic"})
            continue
        depth, parts = 1, []
        for token_kind, token_value, _ in stream[i + 2:]:
            if token_kind == "symbol" and token_value == "(":
                depth += 1
            if token_kind == "symbol" and token_value == ")":
                depth -= 1
                if depth == 0:
                    break
            parts.append((token_kind, token_value))
        expr = "".join(part for _, part in parts)
        category = "dynamic"
        if len(parts) == 1 and parts[0][0] == "string":
            category = "string"
        elif expr.isdigit():
            category = "external-asset"
        elif expr.startswith(("script.", "game.")) or expr.startswith("game:GetService("):
            category = "instance"
        result.append({"line": line, "expression": expr[:500], "kind": category})
    return result


def script_name(path: Path) -> str:
    name = path.stem
    for suffix in (".server", ".client"):
        if name.endswith(suffix):
            name = name[:-len(suffix)]
    return name


def script_type(path: Path) -> str:
    if path.name.endswith((".server.lua", ".server.luau")):
        return "Script"
    if path.name.endswith((".client.lua", ".client.luau")):
        return "LocalScript"
    return "ModuleScript"


def rojo_mounts(root: Path, projects: list[Path], warnings: list[str]) -> list[dict[str, str]]:
    mounts: list[dict[str, str]] = []
    for project in projects:
        try:
            data = load_json(project)
            def visit(node: Any, instance: str) -> None:
                if not isinstance(node, dict):
                    return
                raw = node.get("$path")
                if isinstance(raw, str):
                    rel = ((project.parent / raw).absolute()).relative_to(root).as_posix()
                    target = contained_path(root, rel)
                    if target.exists():
                        mounts.append({"source": relative_path(root, target), "instance": instance, "project": relative_path(root, project)})
                    else:
                        warnings.append(f"missing Rojo $path in {relative_path(root, project)}: {raw}")
                elif raw is not None:
                    warnings.append(f"unsupported Rojo $path in {relative_path(root, project)}")
                for key, value in node.items():
                    if not key.startswith("$"):
                        visit(value, instance + "." + key)
            visit(data.get("tree", {}), "game")
        except (OSError, ValueError, TypeError) as exc:
            warnings.append(f"Rojo project not fully resolved: {relative_path(root, project)} ({exc})")
    return mounts


def instance_paths(root: Path, path: Path, mounts: list[dict[str, str]]) -> list[str]:
    results: set[str] = set()
    for mount in mounts:
        source = root / mount["source"]
        if source.is_file():
            if source == path:
                results.add(mount["instance"])
            continue
        try:
            relative = path.relative_to(source)
        except ValueError:
            continue
        pieces = list(relative.parts[:-1])
        name = script_name(relative)
        if name != "init":
            pieces.append(name)
        results.add(".".join([mount["instance"], *pieces]))
    return sorted(results)
