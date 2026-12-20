"""API local do ProjectTrack."""
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from flask import Flask, g, request
from flask_cors import CORS
from flask_restx import Api, Resource, fields

STATUS = ["Planejado", "Em andamento", "Concluído"]
PRIORITIES = ["Alta", "Média", "Baixa"]
COLUMNS = ("title", "deadline", "priority", "status")


def create_app(database=Path(__file__).with_name("projects.db")):
    app = Flask(__name__)
    app.config["SWAGGER_UI_DOC_EXPANSION"] = "list"
    CORS(app, resources={r"/projects.*": {"origins": ["null", "http://localhost:5000", "http://127.0.0.1:5000"]}})
    api = Api(app, title="ProjectTrack", version="1.0", doc="/docs/",
              description="Gerencie projetos locais. Use o ID retornado pelo POST nas operações individuais.")
    ns = api.namespace("projects", description="Projetos e prioridades")
    data = ns.model("Dados", {
        "title": fields.String(required=True, min_length=1, max_length=100,
                               description="Nome com conteúdo visível", example="Entrega do MVP"),
        "deadline": fields.String(required=True, pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$",
                                  description="Data válida AAAA-MM-DD", example="2027-05-10"),
        "priority": fields.String(required=True, enum=PRIORITIES, example="Alta"),
        "status": fields.String(required=True, enum=STATUS, example="Planejado"),
    })
    project = ns.inherit("Projeto", data, {"id": fields.Integer(readonly=True, example=1)})
    error = ns.model("Erro", {"message": fields.String, "errors": fields.Raw})

    with closing(sqlite3.connect(database)) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
            deadline TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL)""")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(database)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def disconnect(_exc):
        conn = g.pop("db", None)
        if conn:
            conn.close()

    def values():
        body = request.get_json()
        if not isinstance(body, dict) or not body["title"].strip():
            ns.abort(400, "Informe um título.")
        try:
            date.fromisoformat(body["deadline"])
        except ValueError:
            ns.abort(400, "Data inválida.")
        return (body["title"].strip(), *(body[key] for key in COLUMNS[1:]))

    def find(id):
        row = db().execute("SELECT * FROM projects WHERE id=?", (id,)).fetchone()
        if row is None:
            ns.abort(404, "Projeto inexistente.")
        return dict(row)

    @ns.route("/")
    class Projects(Resource):
        @ns.marshal_list_with(project)
        def get(self):
            """Liste os projetos por prazo."""
            return [dict(row) for row in db().execute("SELECT * FROM projects ORDER BY deadline,id")]

        @ns.expect(data, validate=True)
        @ns.response(400, "Dados inválidos", error)
        @ns.marshal_with(project, code=201)
        def post(self):
            """Cadastre um projeto."""
            with db() as conn:
                id = conn.execute("INSERT INTO projects(title,deadline,priority,status) VALUES(?,?,?,?)",
                                  values()).lastrowid
                return find(id), 201

    @ns.route("/<int:id>")
    @ns.param("id", "Identificador do projeto")
    @ns.response(404, "Projeto inexistente", error)
    class Item(Resource):
        @ns.marshal_with(project)
        def get(self, id):
            """Consulte um projeto."""
            return find(id)

        @ns.expect(data, validate=True)
        @ns.response(400, "Dados inválidos", error)
        @ns.marshal_with(project)
        def put(self, id):
            """Substitua todos os dados editáveis."""
            with db() as conn:
                conn.execute("UPDATE projects SET title=?,deadline=?,priority=?,status=? WHERE id=?",
                             (*values(), id))
                return find(id)

        @ns.response(204, "Excluído sem corpo")
        def delete(self, id):
            """Exclua um projeto."""
            with db() as conn:
                if not conn.execute("DELETE FROM projects WHERE id=?", (id,)).rowcount:
                    ns.abort(404, "Projeto inexistente.")
            return "", 204

    @ns.route("/summary")
    class Summary(Resource):
        @ns.marshal_with(ns.model("Resumo", {"total": fields.Integer, "done": fields.Integer,
                                             "late": fields.Integer(description="Pendentes com prazo anterior a hoje")}))
        def get(self):
            """Conte projetos, conclusões e atrasos pela data local do servidor."""
            return dict(db().execute("""SELECT count(*) total,
                count(CASE WHEN status=? THEN 1 END) done,
                count(CASE WHEN status<>? AND deadline<? THEN 1 END) late FROM projects""",
                (STATUS[2], STATUS[2], date.today().isoformat())).fetchone())

    @ns.route("/focus")
    class Focus(Resource):
        @ns.marshal_list_with(project)
        def get(self):
            """Sugira até três pendências por prioridade, depois prazo e ID."""
            return [dict(r) for r in db().execute("""SELECT * FROM projects WHERE status<>?
                ORDER BY CASE priority WHEN ? THEN 0 WHEN ? THEN 1 ELSE 2 END,
                deadline,id LIMIT 3""", (STATUS[2], *PRIORITIES[:2]))]

    return app


if __name__ == "__main__":
    create_app().run()

