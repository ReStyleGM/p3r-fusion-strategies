import json
import os
import urllib.error
import urllib.request

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

from database import get_connection, init_db

load_dotenv()

app = Flask(__name__, static_folder="static", static_url_path="")

init_db()


def serialize_persona(row):
    keys = row.keys()
    return {
        "id": row["id"],
        "slug": row["slug"],
        "name": row["name"],
        "arcana": row["arcana"],
        "level": row["level"],
        "lore": row["lore"],
        "weakness": row["weakness"],
        "resistance": row["resistance"],
        "skills": json.loads(row["skills_json"]),
        "stats": json.loads(row["stats_json"]),
        "image_url": row["image_url"] if "image_url" in keys else "",
    }


def get_persona_fusions(conn, persona_id):
    created_by = conn.execute(
        """
        SELECT f.notes,
               pa.name AS persona_a, pa.slug AS slug_a, pa.arcana AS arcana_a,
               pb.name AS persona_b, pb.slug AS slug_b, pb.arcana AS arcana_b
        FROM fusions f
        JOIN personas pa ON pa.id = f.persona_a_id
        JOIN personas pb ON pb.id = f.persona_b_id
        WHERE f.result_id = ?
        """,
        (persona_id,),
    ).fetchall()

    used_in = conn.execute(
        """
        SELECT f.notes,
               CASE WHEN f.persona_a_id = ? THEN pb.name ELSE pa.name END AS partner_name,
               CASE WHEN f.persona_a_id = ? THEN pb.slug ELSE pa.slug END AS partner_slug,
               pr.name AS result_name, pr.slug AS result_slug, pr.arcana AS result_arcana
        FROM fusions f
        JOIN personas pa ON pa.id = f.persona_a_id
        JOIN personas pb ON pb.id = f.persona_b_id
        JOIN personas pr ON pr.id = f.result_id
        WHERE f.persona_a_id = ? OR f.persona_b_id = ?
        """,
        (persona_id, persona_id, persona_id, persona_id),
    ).fetchall()

    return {
        "created_by": [dict(r) for r in created_by],
        "used_in": [dict(r) for r in used_in],
    }


def call_gemini_api(persona, fusions):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY não configurada. Crie um arquivo .env baseado no .env.example."
        )

    prompt = (
        "Você é o assistente estratégico da Velvet Room para Persona 3 Reload.\n"
        "Analise a Persona abaixo e responda EXCLUSIVAMENTE em JSON válido com as chaves:\n"
        "resumo_estrategico (string), pontos_fortes (lista de 2-3 strings), "
        "cuidados (lista de 2 strings), build_recomendada (string), dica_fusao (string).\n"
        "Escreva em português do Brasil, de forma objetiva.\n\n"
        f"Persona: {persona['name']} (Arcana: {persona['arcana']}, Nível: {persona['level']})\n"
        f"Descrição: {persona['lore']}\n"
        f"Fraquezas: {persona['weakness']}\n"
        f"Resistências: {persona['resistance']}\n"
        f"Skills: {', '.join(persona['skills'])}\n"
        f"Atributos: {json.dumps(persona['stats'], ensure_ascii=False)}\n"
        f"Fusões relacionadas: {json.dumps(fusions, ensure_ascii=False)}"
    )

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
        f":generateContent?key={api_key}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.4,
        },
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=25) as response:
        data = json.loads(response.read().decode("utf-8"))

    raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(raw_text), model


@app.route("/")
def serve_index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/persona")
def serve_persona_page():
    return send_from_directory(app.static_folder, "persona.html")


@app.route("/api/personas")
def list_personas():
    query = request.args.get("q", "").strip().lower()
    conn = get_connection()

    if query:
        like_value = f"%{query}%"
        rows = conn.execute(
            """
            SELECT * FROM personas
            WHERE LOWER(name) LIKE ?
               OR LOWER(arcana) LIKE ?
               OR LOWER(weakness) LIKE ?
               OR LOWER(resistance) LIKE ?
               OR LOWER(skills_json) LIKE ?
            ORDER BY level ASC, name ASC
            """,
            (like_value, like_value, like_value, like_value, like_value),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM personas ORDER BY level ASC, name ASC"
        ).fetchall()

    conn.close()
    return jsonify([serialize_persona(row) for row in rows])


@app.route("/api/personas/<slug>")
def get_persona_detail(slug):
    conn = get_connection()
    row = conn.execute("SELECT * FROM personas WHERE slug = ?", (slug,)).fetchone()

    if not row:
        conn.close()
        return jsonify({"error": "Persona não encontrada."}), 404

    persona = serialize_persona(row)
    fusions = get_persona_fusions(conn, row["id"])

    cached = conn.execute(
        "SELECT analysis_json, model_name, created_at FROM ai_analyses WHERE persona_id = ?",
        (row["id"],),
    ).fetchone()
    conn.close()

    persona["fusions"] = fusions
    persona["saved_analysis"] = (
        {
            "data": json.loads(cached["analysis_json"]),
            "model": cached["model_name"],
            "created_at": cached["created_at"],
        }
        if cached
        else None
    )
    return jsonify(persona)


@app.route("/api/ai/analyze/<slug>", methods=["POST"])
def analyze_persona(slug):
    force_refresh = request.args.get("refresh") == "1"
    conn = get_connection()
    row = conn.execute("SELECT * FROM personas WHERE slug = ?", (slug,)).fetchone()

    if not row:
        conn.close()
        return jsonify({"error": "Persona não encontrada."}), 404

    if not force_refresh:
        cached = conn.execute(
            "SELECT analysis_json, model_name, created_at FROM ai_analyses WHERE persona_id = ?",
            (row["id"],),
        ).fetchone()
        if cached:
            conn.close()
            return jsonify(
                {
                    "source": "cache_sqlite",
                    "model": cached["model_name"],
                    "data": json.loads(cached["analysis_json"]),
                }
            )

    persona = serialize_persona(row)
    fusions = get_persona_fusions(conn, row["id"])

    try:
        analysis, model_name = call_gemini_api(persona, fusions)
    except ValueError as exc:
        conn.close()
        return jsonify({"error": str(exc)}), 400
    except urllib.error.HTTPError as exc:
        conn.close()
        return jsonify({"error": f"Erro na API de IA (HTTP {exc.code})."}), 502
    except Exception:
        conn.close()
        return jsonify({"error": "Não foi possível gerar a análise no momento."}), 500

    conn.execute(
        """
        INSERT INTO ai_analyses (persona_id, analysis_json, model_name, created_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(persona_id) DO UPDATE SET
            analysis_json = excluded.analysis_json,
            model_name = excluded.model_name,
            created_at = CURRENT_TIMESTAMP
        """,
        (row["id"], json.dumps(analysis, ensure_ascii=False), model_name),
    )
    conn.commit()
    conn.close()

    return jsonify({"source": "gemini_api", "model": model_name, "data": analysis})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "1").strip() == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
