import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "personas.db"
FULL_DATASET_PATH = Path(__file__).resolve().parent / "data" / "personas_p3r.json"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS personas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            arcana TEXT NOT NULL,
            level INTEGER NOT NULL,
            lore TEXT NOT NULL,
            weakness TEXT NOT NULL,
            resistance TEXT NOT NULL,
            skills_json TEXT NOT NULL,
            stats_json TEXT NOT NULL,
            image_url TEXT DEFAULT ''
        )
    """)

    columns = [
        row["name"]
        for row in cursor.execute("PRAGMA table_info(personas)").fetchall()
    ]
    if "image_url" not in columns:
        cursor.execute("ALTER TABLE personas ADD COLUMN image_url TEXT DEFAULT ''")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fusions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_a_id INTEGER NOT NULL,
            persona_b_id INTEGER NOT NULL,
            result_id INTEGER NOT NULL,
            notes TEXT DEFAULT '',
            UNIQUE(persona_a_id, persona_b_id, result_id),
            FOREIGN KEY (persona_a_id) REFERENCES personas(id),
            FOREIGN KEY (persona_b_id) REFERENCES personas(id),
            FOREIGN KEY (result_id) REFERENCES personas(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ai_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_id INTEGER UNIQUE NOT NULL,
            analysis_json TEXT NOT NULL,
            model_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (persona_id) REFERENCES personas(id)
        )
    """)

    personas_seed = [
        (
            "orpheus",
            "Orpheus",
            "Fool",
            1,
            "Persona inicial do protagonista em Persona 3 Reload, equilibrada para o começo do Tartarus.",
            "Eletricidade, Trevas",
            "Fogo",
            json.dumps(["Agi", "Bash", "Tarunda"], ensure_ascii=False),
            json.dumps({"STR": 3, "MAG": 1, "END": 2, "AGI": 3, "LUCK": 1}),
            "/images/personas/orpheus.webp",
        ),
        (
            "pixie",
            "Pixie",
            "Lovers",
            2,
            "Espírito ágil focado em cura rápida e suporte elétrico no início da jornada.",
            "Gelo",
            "Eletricidade",
            json.dumps(["Dia", "Zio", "Patra"], ensure_ascii=False),
            json.dumps({"STR": 1, "MAG": 3, "END": 2, "AGI": 3, "LUCK": 2}),
            "/images/personas/pixie.webp",
        ),
        (
            "apsaras",
            "Apsaras",
            "Priestess",
            3,
            "Dançarina espiritual especializada em magia de gelo e cura leve.",
            "Fogo, Eletricidade",
            "Gelo",
            json.dumps(["Bufu", "Dia", "Sukukaja"], ensure_ascii=False),
            json.dumps({"STR": 2, "MAG": 4, "END": 2, "AGI": 3, "LUCK": 2}),
            "/images/personas/apsaras.webp",
        ),
        (
            "angel",
            "Angel",
            "Justice",
            4,
            "Persona de suporte sagrado com boa resistência à Luz e ataques de vento.",
            "Trevas",
            "Luz",
            json.dumps(["Garu", "Patra", "Hama"], ensure_ascii=False),
            json.dumps({"STR": 2, "MAG": 4, "END": 3, "AGI": 3, "LUCK": 3}),
            "/images/personas/angel.webp",
        ),
        (
            "nekomata",
            "Nekomata",
            "Magician",
            4,
            "Ágil e ofensiva, combina ataques físicos leves com magia de fogo.",
            "Gelo",
            "Fogo",
            json.dumps(["Agi", "Cleave", "Rakunda"], ensure_ascii=False),
            json.dumps({"STR": 3, "MAG": 4, "END": 2, "AGI": 4, "LUCK": 3}),
            "/images/personas/nekomata.webp",
        ),
        (
            "forneus",
            "Forneus",
            "Hierophant",
            7,
            "Equilíbrio sólido entre magia de gelo, enfraquecimento de inimigos e resistência.",
            "Eletricidade",
            "Gelo",
            json.dumps(["Bufu", "Tarunda", "Cleave"], ensure_ascii=False),
            json.dumps({"STR": 5, "MAG": 7, "END": 6, "AGI": 4, "LUCK": 4}),
            "/images/personas/forneus.webp",
        ),
        (
            "jack-frost",
            "Jack Frost",
            "Magician",
            8,
            "Mascote icônico focado em magia de gelo em área e controle de inimigos.",
            "Fogo",
            "Gelo (Imune)",
            json.dumps(["Bufu", "Mabufu", "Pulinpa"], ensure_ascii=False),
            json.dumps({"STR": 5, "MAG": 8, "END": 6, "AGI": 7, "LUCK": 5}),
            "/images/personas/jack-frost.webp",
        ),
        (
            "lilim",
            "Lilim",
            "Devil",
            8,
            "Persona versátil da Arcana Devil com foco em magias elementais e status.",
            "Luz",
            "Trevas",
            json.dumps(["Mudo", "Agi", "Bufu"], ensure_ascii=False),
            json.dumps({"STR": 4, "MAG": 8, "END": 5, "AGI": 7, "LUCK": 6}),
            "/images/personas/lilim.webp",
        ),
        (
            "slime",
            "Slime",
            "Chariot",
            12,
            "Opção defensiva resistente a dano físico, ótima ponte para fusões intermediárias.",
            "Fogo, Vento",
            "Físico",
            json.dumps(["Bash", "Provoke", "Evil Touch"], ensure_ascii=False),
            json.dumps({"STR": 9, "MAG": 4, "END": 12, "AGI": 5, "LUCK": 6}),
            "/images/personas/slime.webp",
        ),
        (
            "pisaca",
            "Pisaca",
            "Death",
            15,
            "Persona da Arcana Death voltada a maldições, drenagem e resistência sombria.",
            "Fogo, Luz",
            "Trevas",
            json.dumps(["Mudo", "Poisma", "Life Drain"], ensure_ascii=False),
            json.dumps({"STR": 10, "MAG": 12, "END": 11, "AGI": 8, "LUCK": 9}),
            "/images/personas/pisaca.webp",
        ),
        (
            "king-frost",
            "King Frost",
            "Emperor",
            34,
            "Monarca do gelo com alto poder mágico e forte presença em batalhas longas.",
            "Fogo",
            "Gelo (Absorve)",
            json.dumps(["Bufula", "Mabufula", "Ice Boost"], ensure_ascii=False),
            json.dumps({"STR": 22, "MAG": 28, "END": 26, "AGI": 16, "LUCK": 18}),
            "/images/personas/king-frost.webp",
        ),
        (
            "siegfried",
            "Siegfried",
            "Strength",
            54,
            "Especialista em dano físico cortante com excelente resistência e força bruta.",
            "Trevas",
            "Físico (Resiste)",
            json.dumps(["Vorpal Blade", "Charge", "Auto-Mataru"], ensure_ascii=False),
            json.dumps({"STR": 45, "MAG": 20, "END": 38, "AGI": 34, "LUCK": 26}),
            "/images/personas/siegfried.webp",
        ),
        (
            "byakko",
            "Byakko",
            "Temperance",
            63,
            "Tigre celestial ágil e equilibrado entre dano físico e magia de gelo avançada.",
            "Fogo",
            "Gelo (Absorve)",
            json.dumps(["Bufudyne", "Mabufudyne", "Counterstrike"], ensure_ascii=False),
            json.dumps({"STR": 42, "MAG": 44, "END": 40, "AGI": 48, "LUCK": 30}),
            "/images/personas/byakko.webp",
        ),
        (
            "metatron",
            "Metatron",
            "Aeon",
            87,
            "O maior anjo da lenda judaico-cristã, temido por seu poder sagrado e onipotente.",
            "Eletricidade",
            "Luz (Imune)",
            json.dumps(["Megidolaon", "Hamaon", "Mahamaon"], ensure_ascii=False),
            json.dumps({"STR": 58, "MAG": 64, "END": 56, "AGI": 52, "LUCK": 50}),
            "/images/personas/metatron.webp",
        ),
        (
            "helel",
            "Helel",
            "Star",
            88,
            "Persona lendária da Arcana Star, célebre por dano todo-poderoso e resistência elevada.",
            "Nenhuma",
            "Luz (Resiste)",
            json.dumps(["Morning Star", "Megidolaon", "Mind Charge"], ensure_ascii=False),
            json.dumps({"STR": 56, "MAG": 68, "END": 55, "AGI": 58, "LUCK": 52}),
            "/images/personas/helel.webp",
        ),
        (
            "messiah",
            "Messiah",
            "Judgement",
            91,
            "Fusão especial icônica de Persona 3 Reload, símbolo de resistência e poder máximo.",
            "Trevas",
            "Luz (Imune)",
            json.dumps(["Megidolaon", "Salvation", "Enduring Soul"], ensure_ascii=False),
            json.dumps({"STR": 60, "MAG": 65, "END": 60, "AGI": 59, "LUCK": 56}),
            "/images/personas/messiah.webp",
        ),
    ]

    cursor.executemany(
        """
        INSERT OR IGNORE INTO personas
        (slug, name, arcana, level, lore, weakness, resistance, skills_json, stats_json, image_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        personas_seed,
    )

    for row in personas_seed:
        if row[9]:
            cursor.execute(
                """
                UPDATE personas
                SET image_url = ?
                WHERE slug = ? AND (image_url IS NULL OR image_url = '' OR image_url LIKE 'https://megatenwiki.com/%')
                """,
                (row[9], row[0]),
            )

    if FULL_DATASET_PATH.exists():
        dataset = json.loads(FULL_DATASET_PATH.read_text(encoding="utf-8"))
        full_personas = [
            (
                p["slug"],
                p["name"],
                p["arcana"],
                int(p["level"]),
                p["lore"],
                p["weakness"],
                p["resistance"],
                json.dumps(p.get("skills", []), ensure_ascii=False),
                json.dumps(p.get("stats", {})),
                p.get("image_url") or f"/images/personas/{p['slug']}.webp",
            )
            for p in dataset.get("personas", [])
        ]
        cursor.executemany(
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
                skills_json = excluded.skills_json,
                stats_json = excluded.stats_json,
                image_url = excluded.image_url
            """,
            full_personas,
        )

    slug_to_id = {
        row["slug"]: row["id"]
        for row in cursor.execute("SELECT id, slug FROM personas").fetchall()
    }

    if FULL_DATASET_PATH.exists():
        dataset = json.loads(FULL_DATASET_PATH.read_text(encoding="utf-8"))
        for f in dataset.get("fusions", []):
            a_slug, b_slug, res_slug = f["a"], f["b"], f["result"]
            if a_slug in slug_to_id and b_slug in slug_to_id and res_slug in slug_to_id:
                cursor.execute(
                    """
                    INSERT OR IGNORE INTO fusions (persona_a_id, persona_b_id, result_id, notes)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        slug_to_id[a_slug],
                        slug_to_id[b_slug],
                        slug_to_id[res_slug],
                        f.get("notes", ""),
                    ),
                )

    fusions_seed = [
        ("orpheus", "apsaras", "angel", "Fusão inicial voltada para suporte e vento."),
        ("orpheus", "pixie", "nekomata", "Mantém o foco em Fogo com maior agilidade."),
        ("pixie", "apsaras", "forneus", "Boa transição para aumentar resistência e Gelo."),
        ("angel", "nekomata", "jack-frost", "Fusão forte de início de jogo focada em Gelo em área."),
        ("apsaras", "nekomata", "slime", "Gera uma opção defensiva contra ataques físicos."),
        ("orpheus", "jack-frost", "lilim", "Combinação rápida para acesso a magias de Trevas."),
        ("orpheus", "slime", "pisaca", "Fusão intermediária voltada para status e drenagem."),
        ("forneus", "jack-frost", "king-frost", "Evolução natural para builds de Gelo."),
        ("slime", "king-frost", "siegfried", "Caminho sólido para uma build física de alto dano."),
        ("king-frost", "siegfried", "byakko", "Fusão avançada equilibrando ataque físico e Gelo."),
        ("byakko", "siegfried", "metatron", "Rota para dano sagrado e todo-poderoso."),
        ("metatron", "byakko", "helel", "Acesso à magia lendária da Arcana Star."),
        ("metatron", "helel", "messiah", "Fusão especial de fim de jogo com poder completo."),
    ]

    for a_slug, b_slug, res_slug, notes in fusions_seed:
        if a_slug in slug_to_id and b_slug in slug_to_id and res_slug in slug_to_id:
            cursor.execute(
                """
                INSERT OR IGNORE INTO fusions (persona_a_id, persona_b_id, result_id, notes)
                VALUES (?, ?, ?, ?)
                """,
                (slug_to_id[a_slug], slug_to_id[b_slug], slug_to_id[res_slug], notes),
            )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Banco inicializado com sucesso em: {DB_PATH}")
