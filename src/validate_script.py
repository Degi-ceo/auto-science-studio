import json
import sys
from pathlib import Path
from jsonschema import validate, ValidationError
from src.config import INPUT_DIR, SCHEMAS_DIR

def validate_script_file(script_path: Path = INPUT_DIR / "script.json") -> list[dict]:
    schema_path = SCHEMAS_DIR / "script_schema.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Missing script file: {script_path}")

    script_data = json.loads(script_path.read_text(encoding="utf-8"))
    schema_data = json.loads(schema_path.read_text(encoding="utf-8"))

    try:
        validate(instance=script_data, schema=schema_data)
    except ValidationError as exc:
        print(f"[SCHEMA ERROR] Block validation failed: {exc.message}")
        sys.exit(1)

    print(f"[OK] Validated {len(script_data)} blocks in {script_path.name}")
    return script_data

if __name__ == "__main__":
    validate_script_file()
