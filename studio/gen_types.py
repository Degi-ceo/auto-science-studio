"""Generate remotion/src/stage/types.ts from schemas/timeline.v5.schema.json (PLAN_v5 6.2).

The schema is the one contract between the compiler and the renderer: Python output is validated
against it, and the TypeScript types are written from it, never by hand. Covers the part of JSON
Schema the timeline uses: objects, arrays, tuples, enums, consts, unions, nullable types, $ref to
`definitions` and string-keyed maps.

    python -m studio.gen_types            # write types.ts
    python -m studio.gen_types --check    # exit 1 if types.ts is out of date
"""
import argparse
import json
import sys

from studio import config

SCHEMA = config.ROOT_DIR / "schemas" / "timeline.v5.schema.json"
TYPES = config.REMOTION_DIR / "src" / "stage" / "types.ts"
HEADER = ("// Generated from schemas/timeline.v5.schema.json by `npm run gen:types` (studio/gen_types.py).\n"
          "// Do not edit: change the schema and regenerate. pytest fails when the two disagree.\n")
SCALAR = {"string": "string", "number": "number", "integer": "number", "boolean": "boolean", "null": "null"}


def _lit(v) -> str:
    return json.dumps(v).replace('"', "'") if isinstance(v, str) else json.dumps(v)


def _union(parts: list[str]) -> str:
    out = []
    for p in parts:
        if p not in out:
            out.append(p)
    return " | ".join(out)


def ts(s: dict, indent: str = "") -> str:
    """The TypeScript type for one schema node."""
    if "$ref" in s:
        return s["$ref"].rsplit("/", 1)[-1]
    if "const" in s:
        return _lit(s["const"])
    if "enum" in s:
        return _union([_lit(v) for v in s["enum"]])
    for key in ("anyOf", "oneOf"):
        if key in s:
            return _union([ts(x, indent) for x in s[key]])
    t = s.get("type")
    if isinstance(t, list):
        return _union([ts({**s, "type": x}, indent) for x in t])
    if t == "array":
        items = s.get("items", {})
        if isinstance(items, list):  # a tuple
            return "[" + ", ".join(ts(x, indent) for x in items) + "]"
        inner = ts(items, indent)
        return f"({inner})[]" if " | " in inner else f"{inner}[]"
    if t == "object":
        if "properties" in s:
            return "{\n" + _members(s, indent + "  ") + indent + "}"
        extra = s.get("additionalProperties")
        return f"Record<string, {ts(extra, indent)}>" if isinstance(extra, dict) else "Record<string, unknown>"
    if t in SCALAR:
        return SCALAR[t]
    raise ValueError(f"no TypeScript type for schema {s}")


def _comment(text: str, indent: str) -> str:
    return f"{indent}/** {text} */\n"


def _members(s: dict, indent: str) -> str:
    out = ""
    required = set(s.get("required", []))
    for name, prop in s["properties"].items():
        if prop.get("description"):
            out += _comment(prop["description"], indent)
        out += f"{indent}{name}{'' if name in required else '?'}: {ts(prop, indent)};\n"
    return out


def _declare(name: str, s: dict) -> str:
    doc = _comment(s["description"], "") if s.get("description") else ""
    if s.get("type") == "object" and "properties" in s:
        return f"{doc}export interface {name} {{\n{_members(s, '  ')}}}\n"
    return f"{doc}export type {name} = {ts(s)};\n"


def generate(schema: dict) -> str:
    parts = [_declare(name, s) for name, s in schema.get("definitions", {}).items()]
    root = {k: v for k, v in schema.items() if k not in ("definitions", "$schema", "title")}
    parts.append(_declare(schema["tsType"], root))
    return HEADER + "\n" + "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="only check that types.ts is up to date")
    args = ap.parse_args()
    text = generate(json.loads(SCHEMA.read_text(encoding="utf-8")))
    if args.check:
        if TYPES.read_text(encoding="utf-8") != text:
            sys.exit(f"{TYPES.relative_to(config.ROOT_DIR)} is out of date: run `npm run gen:types` in remotion/")
        print("types.ts is up to date")
        return
    TYPES.write_text(text, encoding="utf-8")
    print(f"wrote {TYPES.relative_to(config.ROOT_DIR)}")


if __name__ == "__main__":
    main()
