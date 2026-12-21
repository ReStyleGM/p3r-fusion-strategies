import csv
import json
import re
import sys
from pathlib import Path

from database import get_connection, init_db


def slugify(text):
    slug = text.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def normalize_list(value):
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(v).strip() for v in parsed if str(v).strip()]
        except json.JSONDecodeError:
            pass
        return [item.strip() for item in text.split(",") if item.strip()]
    return []


def format_resistances(row):
    parts = []
    mapping = [
        ("resists", "Resiste"),
        ("nullifies", "Imune"),
        ("reflects", "Reflete"),
        ("absorbs", "Absorve"),
    ]
    for key, label in mapping:
        items = normalize_list(row.get(key, []))
        if items:
            parts.append(f"{label}: {', '.join(items)}")
    if parts:
        return " | ".join(parts)
    return row.get("resistance") or "Nenhuma"


def load_rows(file_path):
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")

    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return list(data.values())
        return data

    delimiter = "\t" if suffix == ".tsv" else ","
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def import_personas(file_path):
    init_db()
    rows = load_rows(file_path)
    conn = get_connection()
    cursor = conn.cursor()

    inserted = 0
    for row in rows:
        name = str(row.get("name", "")).strip()
        if not name:
            continue

        slug = slugify(row.get("query") or row.get("slug") or name)
        arcana = str(row.get("arcana", "Unknown")).strip()
        level = int(row.get("level") or 1)
        lore = str(row.get("description") or row.get("lore") or "").strip()

        weak_items = normalize_list(row.get("weak") or row.get("weakness") or [])
        weakness = ", ".join(weak_items) if weak_items else "Nenhuma"
        resistance = format_resistances(row)
        image_url = str(row.get("image") or row.get("image_url") or "").strip()

        skills = normalize_list(row.get("skills") or [])
        stats = {
            "STR": int(row.get("strength") or row.get("STR") or 0),
            "MAG": int(row.get("magic") or row.get("MAG") or 0),
            "END": int(row.get("endurance") or row.get("END") or 0),
            "AGI": int(row.get("agility") or row.get("AGI") or 0),
            "LUCK": int(row.get("luck") or row.get("LUCK") or 0),
        }

        cursor.execute(
            """
            INSERT INTO personas
                (slug, name, arcana, level, lore, weakness, resistance, skills_json, stats_json, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET
                name = excluded.name,
                arcana = excluded.arcana,
                level = excluded.level,
                lore = excluded.lore,
                weakness = excluded.weakness,
                resistance = excluded.resistance,
                skills_json = CASE
                    WHEN excluded.skills_json = '[]' THEN personas.skills_json
                    ELSE excluded.skills_json
                END,
                stats_json = excluded.stats_json,
                image_url = CASE
                    WHEN excluded.image_url = '' THEN personas.image_url
                    ELSE excluded.image_url
                END
            """,
            (
                slug,
                name,
                arcana,
                level,
                lore,
                weakness,
                resistance,
                json.dumps(skills, ensure_ascii=False),
                json.dumps(stats),
                image_url,
            ),
        )
        inserted += 1

    conn.commit()
    total = cursor.execute("SELECT COUNT(*) FROM personas").fetchone()[0]
    conn.close()
    print(f"Processados: {inserted} registros | Total no SQLite: {total} Personas")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python import_personas.py <caminho_do_arquivo.tsv|.csv|.json>")
        sys.exit(1)
    import_personas(sys.argv[1])
