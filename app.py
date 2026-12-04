
from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://localhost:5173",
            "http://127.0.0.1:5173"
        ]
    }
})


def conectar():
    return psycopg2.connect(
        host="localhost",
        database="aula_react",
        user="postgres",
        password="root",
        port=5432
    )

def criar_tabela():
    conn = conectar()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alunos (
                    id SERIAL PRIMARY KEY,
                    nome VARCHAR(100) NOT NULL,
                    email VARCHAR(120) NOT NULL,
                    curso VARCHAR(100) NOT NULL
                )
            """)

        conn.commit()

    finally:
        conn.close()


@app.route("/api/alunos", methods=["GET"])
def listar_alunos():
    conn = conectar()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT id, nome, email, curso
                FROM alunos
                ORDER BY id
            """)

            alunos = cursor.fetchall()

        return jsonify([dict(aluno) for aluno in alunos])

    finally:
        conn.close()


@app.route("/api/alunos/<int:id>", methods=["GET"])
def buscar_aluno(id):
    conn = conectar()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT id, nome, email, curso
                FROM alunos
                WHERE id = %s
            """, (id,))

            aluno = cursor.fetchone()

        if aluno is None:
            return jsonify({
                "erro": "Aluno nao encontrado"
            }), 404

        return jsonify(dict(aluno))

    finally:
        conn.close()

@app.route("/api/alunos", methods=["POST"])
def cadastrar_aluno():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({
            "erro": "Envie um objeto JSON"
        }), 400

    nome = dados.get("nome")
    email = dados.get("email")
    curso = dados.get("curso")

    if not all(
        isinstance(valor, str) and valor.strip()
        for valor in (nome, email, curso)
    ):
        return jsonify({
            "erro": "Nome, email e curso sao obrigatorios"
        }), 400

    conn = conectar()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                INSERT INTO alunos (nome, email, curso)
                VALUES (%s, %s, %s)
                RETURNING id, nome, email, curso
            """, (
                nome.strip(),
                email.strip(),
                curso.strip()
            ))

            aluno = cursor.fetchone()

        conn.commit()

        return jsonify(dict(aluno)), 201

    finally:
        conn.close()


@app.route("/api/alunos/<int:id>", methods=["PUT"])
def atualizar_aluno(id):
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({
            "erro": "Envie um objeto JSON"
        }), 400

    nome = dados.get("nome")
    email = dados.get("email")
    curso = dados.get("curso")

    campos = {
        "nome": nome,
        "email": email,
        "curso": curso
    }

    for campo, valor in campos.items():
        if not isinstance(valor, str) or not valor.strip():
            return jsonify({
                "erro": f"O campo {campo} e obrigatorio"
            }), 400

    conn = conectar()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                UPDATE alunos
                SET nome = %s,
                    email = %s,
                    curso = %s
                WHERE id = %s
                RETURNING id, nome, email, curso
            """, (
                nome.strip(),
                email.strip(),
                curso.strip(),
                id
            ))

            aluno = cursor.fetchone()

        if aluno is None:
            conn.rollback()

            return jsonify({
                "erro": "Aluno nao encontrado"
            }), 404

        conn.commit()

        return jsonify(dict(aluno))

    finally:
        conn.close()

@app.route("/api/alunos/<int:id>", methods=["DELETE"])
def excluir_aluno(id):
    conn = conectar()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                DELETE FROM alunos
                WHERE id = %s
            """, (id,))

            removido = cursor.rowcount > 0

        if not removido:
            conn.rollback()

            return jsonify({
                "erro": "Aluno nao encontrado"
            }), 404

        conn.commit()

        return "", 204

    finally:
        conn.close()

@app.route("/api/alunos/<int:id>", methods=["PATCH"])
def atualizar_email(id):
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({
            "erro": "Envie um objeto JSON"
        }), 400

    email = dados.get("email")

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "erro": "O email e obrigatorio"
        }), 400

    conn = conectar()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                UPDATE alunos
                SET email = %s
                WHERE id = %s
                RETURNING id, nome, email, curso
            """, (email.strip(), id))

            aluno = cursor.fetchone()

        if aluno is None:
            conn.rollback()

            return jsonify({
                "erro": "Aluno nao encontrado"
            }), 404

        conn.commit()

        return jsonify(dict(aluno)), 200

    finally:
        conn.close()

if __name__ == "__main__":
    criar_tabela()
    app.run(debug=True, port=5000)
