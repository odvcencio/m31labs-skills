#!/usr/bin/env python3
"""Check the skills repository for structural problems.

Run from the repository root:

    python3 scripts/check_skills.py
    python3 scripts/check_skills.py --self-test

The normal run prints ``ok: N skills, M files checked`` and exits 0
when it finds no problems. N is the number of skill folders under
``skills/``. M counts the Markdown files read plus the plugin and
marketplace JSON files read when they are present. Each problem is one
line as ``path:line: message`` and the exit status is 1.

The checker is :func:`check_repo`, which takes a repository root and
returns ``(problems, skill_count, files_checked)``. ``--self-test``
builds small temporary trees with tempfile, runs the same function on
each, and exits 1 unless the good tree passes and every bad tree
reports its rule.
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

# Modules that moved to an m31labs.dev path, from the first line of each
# product's go.mod (checked 2026-12-13). gotreesitter, graft and mane still
# declare github.com/odvcencio/<name>, so their paths are correct and are not
# listed. Add a row when another product moves.
MOVED_MODULES = {
    "github.com/odvcencio/arbiter": "m31labs.dev/arbiter",
    "github.com/odvcencio/buckley": "m31labs.dev/buckley",
    "github.com/odvcencio/canopy": "m31labs.dev/canopy",
    "github.com/odvcencio/corkscrewdb": "m31labs.dev/corkscrewdb",
    "github.com/odvcencio/ferrous-wheel": "m31labs.dev/ferrous-wheel",
    "github.com/odvcencio/fluffyui": "m31labs.dev/fluffyui",
    "github.com/odvcencio/gosx": "m31labs.dev/gosx",
    "github.com/odvcencio/gosx-admin": "m31labs.dev/gosx-admin",
    "github.com/M31-Labs/gosx-studio": "m31labs.dev/gosx-studio",
    "github.com/odvcencio/manta": "m31labs.dev/eos",
    "github.com/odvcencio/mdpp": "m31labs.dev/mdpp",
    "github.com/odvcencio/mirage": "m31labs.dev/mirage",
    "github.com/odvcencio/mll": "m31labs.dev/mll",
    "github.com/odvcencio/turboquant": "m31labs.dev/turboquant",
}
MAX_DESCRIPTION_LENGTH = 1024
MAX_SKILL_LINES = 500
NAME_RE = re.compile(r"^[a-z0-9-]+$")
KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):[ \t]*(.*)$")
LINK_RE = re.compile(r"\[[^\]]*\]\(\s*(<[^>]+>|[^\s)]+)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")
GO_STRING_RE = re.compile(r'"([^"]+)"|`([^`]+)`')
GO_COMMAND_RE = re.compile(r"\bgo\s+(?:get|install|run)\s+(?:-\S+\s+)*([^\s@]+)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
PLUGIN_JSON = ".claude-plugin/plugin.json"
MARKETPLACE_JSON = ".claude-plugin/marketplace.json"


def _find_closing_quote(text, quote):
    index = 1
    while index < len(text):
        char = text[index]
        if quote == '"' and char == "\\":
            index += 2
            continue
        if char == quote:
            if quote == "'" and index + 1 < len(text) and text[index + 1] == "'":
                index += 2
                continue
            return index
        index += 1
    return -1


def _unquote(value):
    text = value.strip()
    if text[:1] in ("'", '"'):
        quote = text[0]
        close = _find_closing_quote(text, quote)
        if close > 0:
            inner = text[1:close]
            if quote == '"':
                try:
                    return json.loads('"' + inner + '"')
                except ValueError:
                    return (
                        inner.replace("\\n", "\n")
                        .replace("\\t", "\t")
                        .replace('\\"', '"')
                        .replace("\\\\", "\\")
                    )
            return inner.replace("''", "'")
        return text[1:].strip()
    marker = text.find(" #")
    if marker != -1:
        text = text[:marker].rstrip()
    return text


def _is_block_header(value):
    text = value.strip()
    if not text or text[0] not in (">", "|"):
        return False
    rest = text[1:].split("#", 1)[0].strip()
    return all(char in "+-0123456789" for char in rest)


def _fold_lines(lines):
    result = ""
    for raw in lines:
        part = raw.strip()
        if not part:
            if result:
                result += "\n"
        else:
            if result and not result.endswith("\n"):
                result += " "
            result += part
    return result.strip()


def _parse_front_matter(lines):
    """Parse front matter by hand.

    Returns ``(values, error)`` where values maps a key to
    ``(value, line_number)`` and error is ``None``, ``"missing"`` when
    the first line is not ``---``, or ``"unterminated"`` when no second
    ``---`` line closes it.
    """
    if not lines or lines[0].strip() != "---":
        return {}, "missing"
    close_index = -1
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            close_index = index
            break
    if close_index == -1:
        return {}, "unterminated"

    front_lines = lines[1:close_index]
    values = {}
    index = 0
    while index < len(front_lines):
        raw_line = front_lines[index]
        line_number = index + 2
        if (
            not raw_line.strip()
            or raw_line.lstrip().startswith("#")
            or raw_line[:1] in (" ", "\t")
        ):
            index += 1
            continue
        match = KEY_RE.match(raw_line)
        if not match:
            index += 1
            continue
        key = match.group(1)
        raw_value = match.group(2) or ""
        stripped = raw_value.strip()

        if _is_block_header(stripped):
            style = stripped[0]
            collected = []
            next_index = index + 1
            while next_index < len(front_lines):
                following = front_lines[next_index]
                if not following.strip():
                    collected.append("")
                    next_index += 1
                    continue
                if following[:1] in (" ", "\t"):
                    collected.append(following)
                    next_index += 1
                    continue
                break
            indents = [
                len(item) - len(item.lstrip(" \t"))
                for item in collected
                if item.strip()
            ]
            cut = min(indents) if indents else 0
            dedented = []
            for item in collected:
                skip = 0
                while skip < len(item) and skip < cut and item[skip] in (" ", "\t"):
                    skip += 1
                dedented.append(item[skip:].rstrip())
            if style == "|":
                value = "\n".join(dedented).strip()
            else:
                value = _fold_lines(dedented)
            values[key] = (value, line_number)
            index = next_index
            continue

        if stripped == "":
            collected = []
            next_index = index + 1
            while next_index < len(front_lines):
                following = front_lines[next_index]
                if not following.strip():
                    collected.append("")
                    next_index += 1
                    continue
                if following[:1] in (" ", "\t"):
                    collected.append(following)
                    next_index += 1
                    continue
                break
            if any(item.strip() for item in collected):
                value = _fold_lines(collected)
            else:
                value = ""
            values[key] = (value, line_number)
            index = next_index
            continue

        value_text = stripped
        next_index = index + 1
        if value_text[:1] in ("'", '"') and _find_closing_quote(
            value_text, value_text[0]
        ) == -1:
            pieces = [value_text]
            while next_index < len(front_lines) and _find_closing_quote(
                " ".join(pieces), value_text[0]
            ) == -1:
                pieces.append(front_lines[next_index].strip())
                next_index += 1
            value_text = " ".join(pieces)
        elif value_text[:1] not in ("'", '"'):
            pieces = [value_text]
            while (
                next_index < len(front_lines)
                and front_lines[next_index].strip()
                and front_lines[next_index][:1] in (" ", "\t")
            ):
                pieces.append(front_lines[next_index].strip())
                next_index += 1
            value_text = " ".join(pieces)
        values[key] = (_unquote(value_text), line_number)
        index = next_index

    return values, None


def _relative(root, path):
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.name


def _read_lines(path):
    return path.read_text(encoding="utf-8-sig", errors="replace").splitlines()


def _markdown_files(root):
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(name for name in dirnames if name != ".git")
        for filename in sorted(filenames):
            if filename.lower().endswith(".md"):
                files.append(Path(dirpath) / filename)
    return sorted(files, key=lambda path: _relative(root, path))


def _check_links(root, path, relative, lines, problems):
    in_fence = False
    for line_number, line in enumerate(lines, 1):
        if line.lstrip(" \t").startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in LINK_RE.finditer(INLINE_CODE_RE.sub("", line)):
            target = match.group(1).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            if not target or target.startswith("#"):
                continue
            if target.startswith("//") or target.startswith("/"):
                continue
            if SCHEME_RE.match(target):
                continue
            path_part = target.split("#", 1)[0].split("?", 1)[0]
            if not path_part:
                continue
            candidate = Path(os.path.normpath(path.parent / unquote(path_part)))
            if not candidate.exists():
                problems.append(
                    f"{relative}:{line_number}: broken relative link "
                    f"'{target}' does not exist"
                )


def _moved_module(candidate):
    for old, new in MOVED_MODULES.items():
        if candidate == old or candidate.startswith(old + "/"):
            return old, new
    return None


def _check_go_blocks(relative, lines, problems):
    in_fence = False
    fence_len = 0
    in_go = False
    for line_number, line in enumerate(lines, 1):
        stripped = line.lstrip(" \t")
        if stripped.startswith("```"):
            run = len(stripped) - len(stripped.lstrip("`"))
            info = stripped[run:].strip()
            if not in_fence:
                in_fence = True
                fence_len = run
                words = info.split()
                in_go = bool(words) and words[0].lower() == "go"
                continue
            if run >= fence_len and not info:
                in_fence = False
                in_go = False
                fence_len = 0
                continue
        if not in_fence:
            continue
        candidates = [match.group(1) for match in GO_COMMAND_RE.finditer(line)]
        if in_go:
            candidates.extend(
                (match.group(1) or match.group(2) or "").strip()
                for match in GO_STRING_RE.finditer(line)
            )
        reported = set()
        for candidate in candidates:
            moved = _moved_module(candidate)
            if moved is None or candidate in reported:
                continue
            reported.add(candidate)
            old, new = moved
            problems.append(
                f"{relative}:{line_number}: '{candidate}' uses the old module "
                f"path {old}; the module is now {new} (first line of its go.mod)"
            )


def _derived_skill_name(raw):
    parts = [
        part
        for part in raw.strip().replace("\\", "/").split("/")
        if part not in ("", ".")
    ]
    if not parts:
        return ""
    if "skills" in parts:
        position = parts.index("skills")
        return parts[position + 1] if position + 1 < len(parts) else ""
    return parts[-1]


def _marketplace_entries(data):
    entries = []
    seen = set()

    def add(raw):
        if not isinstance(raw, str) or "://" in raw:
            return False
        name = _derived_skill_name(raw)
        if not name:
            return False
        if name in seen:
            return True
        seen.add(name)
        entries.append((raw, name))
        return True

    def add_value(value):
        if isinstance(value, list):
            for item in value:
                if isinstance(item, str):
                    add(item)
                elif isinstance(item, dict):
                    for key in ("source", "path", "name", "id", "skill"):
                        candidate = item.get(key)
                        if isinstance(candidate, str) and add(candidate):
                            break
        elif isinstance(value, dict):
            for key in value:
                add(key)
        elif isinstance(value, str):
            add(value)

    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "skills":
                    add_value(value)
                else:
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return entries


def _find_line(lines, needles):
    for needle in needles:
        if not needle:
            continue
        for line_number, line in enumerate(lines, 1):
            if needle in line:
                return line_number
    return 1


def check_repo(root):
    """Check the repository at root.

    Returns ``(problems, skill_count, files_checked)`` where each
    problem is one ``path:line: message`` string.
    """
    root = Path(root)
    if not root.is_absolute():
        root = Path.cwd() / root

    problems = []
    files_checked = 0

    skills_dir = root / "skills"
    skill_folders = []
    if skills_dir.is_dir():
        skill_folders = sorted(
            (path for path in skills_dir.iterdir() if path.is_dir()),
            key=lambda path: path.name,
        )

    for folder in skill_folders:
        skill_md = folder / "SKILL.md"
        relative = _relative(root, skill_md)
        if not skill_md.is_file():
            problems.append(
                f"{relative}:1: missing SKILL.md in skill folder '{folder.name}'"
            )
            continue
        lines = _read_lines(skill_md)
        if len(lines) > MAX_SKILL_LINES:
            problems.append(
                f"{relative}:{MAX_SKILL_LINES + 1}: SKILL.md has {len(lines)} "
                f"lines, more than {MAX_SKILL_LINES} lines"
            )
        values, error = _parse_front_matter(lines)
        if error == "missing":
            problems.append(
                f"{relative}:1: missing front matter "
                f"(SKILL.md must start with a '---' line)"
            )
            continue
        if error == "unterminated":
            problems.append(
                f"{relative}:1: unterminated front matter "
                f"(no closing '---' line)"
            )
            continue

        if "name" not in values or not values["name"][0].strip():
            problems.append(f"{relative}:1: front matter 'name' is missing")
        else:
            name_value = values["name"][0].strip()
            name_line = values["name"][1]
            if name_value != folder.name:
                problems.append(
                    f"{relative}:{name_line}: front matter 'name' "
                    f"('{name_value}') does not match folder name "
                    f"'{folder.name}'"
                )
            if not NAME_RE.match(name_value):
                problems.append(
                    f"{relative}:{name_line}: invalid characters in skill "
                    f"name '{name_value}': use only lower-case letters, "
                    f"digits and hyphens"
                )

        if "description" not in values:
            problems.append(
                f"{relative}:1: front matter 'description' is missing"
            )
        elif not values["description"][0].strip():
            problems.append(
                f"{relative}:{values['description'][1]}: front matter "
                f"'description' is empty"
            )
        elif len(values["description"][0].strip()) > MAX_DESCRIPTION_LENGTH:
            problems.append(
                f"{relative}:{values['description'][1]}: front matter "
                f"'description' exceeds {MAX_DESCRIPTION_LENGTH} characters "
                f"(got {len(values['description'][0].strip())})"
            )

    for path in _markdown_files(root):
        files_checked += 1
        relative = _relative(root, path)
        lines = _read_lines(path)
        _check_links(root, path, relative, lines, problems)
        _check_go_blocks(relative, lines, problems)

    readme = root / "README.md"
    if readme.is_file() and skill_folders:
        readme_text = readme.read_text(encoding="utf-8-sig", errors="replace")
        for folder in skill_folders:
            if f"skills/{folder.name}/SKILL.md" not in readme_text:
                problems.append(
                    f"README.md:1: skill folder 'skills/{folder.name}' has no "
                    f"row in the README inventory (link "
                    f"skills/{folder.name}/SKILL.md)"
                )

    marketplace_data = None
    marketplace_lines = []
    for relative_json in (PLUGIN_JSON, MARKETPLACE_JSON):
        json_path = root / relative_json
        if not json_path.is_file():
            continue
        files_checked += 1
        text = json_path.read_text(encoding="utf-8-sig", errors="replace")
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            problems.append(
                f"{relative_json}:{error.lineno or 1}: invalid JSON: {error.msg}"
            )
            continue
        if relative_json == MARKETPLACE_JSON:
            marketplace_data = data
            marketplace_lines = text.splitlines()

    if marketplace_data is not None:
        entries = _marketplace_entries(marketplace_data)
        if entries:
            folder_names = {folder.name for folder in skill_folders}
            mentioned = {name for _raw, name in entries}
            for folder in skill_folders:
                if folder.name not in mentioned:
                    problems.append(
                        f"{MARKETPLACE_JSON}:1: skill folder "
                        f"'skills/{folder.name}' is not mentioned in "
                        f"marketplace.json"
                    )
            for raw, name in entries:
                if name not in folder_names:
                    line_number = _find_line(marketplace_lines, (raw, name))
                    problems.append(
                        f"{MARKETPLACE_JSON}:{line_number}: marketplace.json "
                        f"lists skill folder 'skills/{name}' but that folder "
                        f"does not exist"
                    )

    return problems, len(skill_folders), files_checked


check_repository = check_repo


def _write_file(root, relative, text):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _marketplace_text(names=None):
    entry = {"name": "m31labs-skills", "source": "./"}
    if names is not None:
        entry["skills"] = ["./skills/" + name for name in names]
    data = {"name": "m31labs-skills", "plugins": [entry]}
    return json.dumps(data, indent=2) + "\n"


def _readme_text(names):
    rows = "".join(
        f"| [`{name}`](skills/{name}/SKILL.md) | Example |\n" for name in names
    )
    return "# Skills\n\n| Skill | Area |\n|---|---|\n" + rows


def _simple_skill(
    name="using-example",
    description="Explains an example skill. Load when the user needs an example.",
    include_name=True,
    include_description=True,
    extra="",
):
    lines = ["---"]
    if include_name:
        lines.append("name: " + name)
    if include_description:
        lines.append("description: " + description)
    lines.append("---")
    lines.append("")
    lines.append("# Example")
    lines.append("")
    if extra:
        lines.append(extra)
    return "\n".join(lines) + "\n"


def _build_good_tree(root):
    _write_file(
        root,
        PLUGIN_JSON,
        json.dumps({"name": "m31labs-skills", "version": "0.1.0"}, indent=2) + "\n",
    )
    _write_file(root, MARKETPLACE_JSON, _marketplace_text())
    _write_file(
        root, "README.md", _readme_text(["using-example", "using-quoted"])
    )
    skill_text = (
        "---\n"
        "name: using-example\n"
        "description: |\n"
        "  Explains an example skill. Load when the user needs an example\n"
        "  task or is working with an example file.\n"
        "---\n"
        "\n"
        "# Example\n"
        "\n"
        "Read [the example](references/examples.md), jump to [the top](#example),\n"
        "visit [the site](https://example.com/docs#intro), or write to\n"
        "[the team](mailto:team@example.com). The [references folder](references/)\n"
        "holds the long example.\n"
        "\n"
        "```go\n"
        "package main\n"
        "\n"
        "import (\n"
        "\t\"m31labs.dev/example\"\n"
        "\t\"github.com/odvcencio/gotreesitter\"\n"
        ")\n"
        "\n"
        "func main() { handlers[i](w, r) }\n"
        "```\n"
        "\n"
        "```bash\n"
        "go install github.com/odvcencio/graft/cmd/graft@latest\n"
        "go install m31labs.dev/example/cmd/example@latest\n"
        "```\n"
        "\n"
        "Inline code such as `m[k](v)` is not a link.\n"
    )
    _write_file(root, "skills/using-example/SKILL.md", skill_text)
    _write_file(
        root,
        "skills/using-quoted/SKILL.md",
        "---\n"
        "name: \"using-quoted\"\n"
        "description: >\n"
        "  Explains a quoted example skill. Load when the user needs a\n"
        "  quoted example.\n"
        "---\n"
        "\n"
        "# Quoted example\n",
    )
    _write_file(
        root,
        "skills/using-example/references/examples.md",
        "# Example\n"
        "\n"
        "```go\n"
        "package main\n"
        "\n"
        "import \"m31labs.dev/example\"\n"
        "```\n"
        "\n"
        "Back to [the skill](../SKILL.md).\n",
    )


def _break_missing_skill(root):
    (root / "skills/using-example/SKILL.md").unlink()
    (root / "skills/using-example/references/examples.md").unlink()


def _break_no_front_matter(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        "# Example\n\nThis file has no front matter.\n",
    )


def _break_unterminated_front_matter(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        "---\n"
        "name: using-example\n"
        "description: Explains an example skill.\n"
        "\n"
        "# Example\n",
    )


def _break_missing_name(root):
    _write_file(
        root, "skills/using-example/SKILL.md", _simple_skill(include_name=False)
    )


def _break_name_differs(root):
    _write_file(
        root, "skills/using-example/SKILL.md", _simple_skill(name="using-other")
    )


def _break_missing_description(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        _simple_skill(include_description=False),
    )


def _break_empty_description(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        _simple_skill(description='""'),
    )


def _break_long_description(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        _simple_skill(description="x" * (MAX_DESCRIPTION_LENGTH + 1)),
    )


def _break_invalid_name(root):
    _write_file(root, "skills/Bad_Name/SKILL.md", _simple_skill(name="Bad_Name"))
    _write_file(
        root,
        "README.md",
        _readme_text(["using-example", "using-quoted", "Bad_Name"]),
    )


def _break_too_many_lines(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        "---\n"
        "name: using-example\n"
        "description: Explains an example skill.\n"
        "---\n"
        "\n"
        "# Example\n"
        "\n" + ("filler line\n" * 510),
    )


def _break_broken_link(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        _simple_skill(extra="See [the missing example](references/missing.md)."),
    )


def _break_dead_import(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        _simple_skill(
            extra='```go\npackage main\n\nimport "github.com/odvcencio/gosx/server"\n```'
        ),
    )


def _break_dead_install(root):
    _write_file(
        root,
        "skills/using-example/SKILL.md",
        _simple_skill(
            extra="```bash\ngo install github.com/odvcencio/canopy/cmd/canopy@latest\n```"
        ),
    )


def _break_missing_readme_row(root):
    _write_file(root, "README.md", _readme_text(["using-example"]))


def _break_invalid_json(root):
    _write_file(root, PLUGIN_JSON, "{ not json\n")


def _break_invalid_marketplace_json(root):
    _write_file(root, MARKETPLACE_JSON, "{ not json\n")


def _break_unlisted_folder(root):
    _write_file(
        root, "skills/using-extra/SKILL.md", _simple_skill(name="using-extra")
    )
    _write_file(
        root,
        "README.md",
        _readme_text(["using-example", "using-quoted", "using-extra"]),
    )
    _write_file(
        root, MARKETPLACE_JSON, _marketplace_text(["using-example", "using-quoted"])
    )


def _break_ghost_marketplace_entry(root):
    _write_file(
        root,
        MARKETPLACE_JSON,
        _marketplace_text(["using-example", "using-quoted", "using-ghost"]),
    )


def run_self_test():
    cases = [
        ("good tree", None, None),
        ("missing SKILL.md", _break_missing_skill, "missing SKILL.md"),
        ("no front matter", _break_no_front_matter, "missing front matter"),
        (
            "unterminated front matter",
            _break_unterminated_front_matter,
            "unterminated front matter",
        ),
        ("missing name", _break_missing_name, "front matter 'name' is missing"),
        (
            "name differs from folder",
            _break_name_differs,
            "does not match folder name",
        ),
        (
            "missing description",
            _break_missing_description,
            "front matter 'description' is missing",
        ),
        (
            "empty description",
            _break_empty_description,
            "front matter 'description' is empty",
        ),
        (
            "description too long",
            _break_long_description,
            "exceeds 1024 characters",
        ),
        (
            "invalid name characters",
            _break_invalid_name,
            "invalid characters in skill name",
        ),
        ("too many lines", _break_too_many_lines, "more than 500 lines"),
        ("broken relative link", _break_broken_link, "broken relative link"),
        (
            "moved module in a Go import",
            _break_dead_import,
            "old module path github.com/odvcencio/gosx;",
        ),
        (
            "moved module in an install command",
            _break_dead_install,
            "old module path github.com/odvcencio/canopy;",
        ),
        (
            "skill missing from README inventory",
            _break_missing_readme_row,
            "has no row in the README inventory",
        ),
        ("invalid JSON", _break_invalid_json, "plugin.json:1: invalid JSON"),
        (
            "invalid marketplace JSON",
            _break_invalid_marketplace_json,
            "marketplace.json:1: invalid JSON",
        ),
        (
            "folder not in marketplace",
            _break_unlisted_folder,
            "is not mentioned in marketplace.json",
        ),
        (
            "marketplace ghost folder",
            _break_ghost_marketplace_entry,
            "lists skill folder 'skills/using-ghost'",
        ),
    ]
    failures = []
    for label, breaker, needle in cases:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _build_good_tree(root)
            if breaker is not None:
                breaker(root)
            problems, _skill_count, _files_checked = check_repo(root)
            if needle is None:
                if problems:
                    failures.append(
                        label + ": expected no problems, got " + repr(problems)
                    )
            elif not any(needle in problem for problem in problems):
                failures.append(
                    label
                    + ": expected a problem containing "
                    + repr(needle)
                    + ", got "
                    + repr(problems)
                )
    if failures:
        for failure in failures:
            print("self-test failed: " + failure, file=sys.stderr)
        return 1
    print(
        "self-test ok: good tree passed and "
        + str(len(cases) - 1)
        + " bad trees reported their rule"
    )
    return 0


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["--self-test"]:
        return run_self_test()
    if args in (["-h"], ["--help"]):
        print("usage: python3 scripts/check_skills.py [--self-test] [ROOT]")
        return 0
    if len(args) > 1 or (args and args[0].startswith("-")):
        print("usage: python3 scripts/check_skills.py [--self-test] [ROOT]", file=sys.stderr)
        return 2
    root = Path(args[0]) if args else Path(".")
    problems, skill_count, files_checked = check_repo(root)
    if problems:
        for problem in problems:
            print(problem)
        return 1
    print(f"ok: {skill_count} skills, {files_checked} files checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
