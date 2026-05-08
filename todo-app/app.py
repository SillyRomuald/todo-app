"""
Todo App - Flask Backend
========================
Paleidimui:
  pip install flask flask-cors pyjwt
  python app.py
"""

from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import jwt
import datetime

app = Flask(__name__)
CORS(app)  # Leidžia FE kalbėtis su BE (Cross-Origin)

# --- Konfigūracija ---
SECRET_KEY = "labai_slaptas_raktas_123"  # JWT pasirašymui
FAKE_USER = {"username": "admin", "password": "admin123"}  # Vienas testuojamas vartotojas

# --- Duomenys RAM atmintyje (vietoj duomenų bazės) ---
todos = [
    {"id": 1, "title": "Išmokti Flask", "done": False},
    {"id": 2, "title": "Parašyti projektą", "done": False},
]
next_id = 3  # Sekantis todo ID


# ============================================================
# PAGALBINĖS FUNKCIJOS
# ============================================================

def generate_token(username):
    """Sukuria JWT token'ą vartotojui. Galioja 1 valandą."""
    payload = {
        "username": username,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def check_token(request):
    """
    Patikrina ar užklausa turi galiojantį JWT token'ą.
    Token'as siunčiamas 'Authorization' header'yje: 'Bearer <token>'
    Grąžina (True, username) arba (False, klaidos pranešimas)
    """
    auth_header = request.headers.get("Authorization")  # Skaitome header'į

    if not auth_header or not auth_header.startswith("Bearer "):
        return False, "Nėra token'o"

    token = auth_header.split(" ")[1]  # Paimame token'ą po "Bearer "

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return True, payload["username"]
    except jwt.ExpiredSignatureError:
        return False, "Token'as nebegalioja"
    except jwt.InvalidTokenError:
        return False, "Neteisingas token'as"


# ============================================================
# ENDPOINT'AI
# ============================================================

# --- 0. Pagrindinis puslapis (FE) ---
@app.route("/")
def index():
    """Grąžina HTML puslapį naršyklei."""
    return render_template("index.html")


# --- 1. Prisijungimas (gauti token'ą) ---
@app.route("/api/login", methods=["POST"])
def login():
    """
    POST /api/login
    Body: { "username": "...", "password": "..." }
    Grąžina JWT token'ą jei duomenys teisingi.
    """
    data = request.get_json()

    # Validavimas: ar yra reikiami laukai?
    if not data or "username" not in data or "password" not in data:
        return jsonify({"klaida": "Reikia username ir password"}), 400

    # Tikriname vartotoją
    if data["username"] == FAKE_USER["username"] and data["password"] == FAKE_USER["password"]:
        token = generate_token(data["username"])
        return jsonify({"token": token}), 200
    else:
        return jsonify({"klaida": "Neteisingi duomenys"}), 401


# --- 2. Gauti visus todos ---
@app.route("/api/todos", methods=["GET"])
def get_todos():
    """
    GET /api/todos
    GET /api/todos?done=true   ← query parametras filtravimui
    Header: Authorization: Bearer <token>
    Grąžina todo sąrašą.
    """
    ok, msg = check_token(request)
    if not ok:
        return jsonify({"klaida": msg}), 401

    # Query parametras: ?done=true arba ?done=false
    done_filter = request.args.get("done")  # None jei nėra parametro

    result = todos  # Pradedame nuo visų

    if done_filter is not None:
        # Konvertuojame "true"/"false" į Python bool
        is_done = done_filter.lower() == "true"
        result = [t for t in todos if t["done"] == is_done]

    return jsonify(result), 200


# --- 3. Gauti vieną todo pagal ID ---
@app.route("/api/todos/<int:todo_id>", methods=["GET"])
def get_todo(todo_id):
    """
    GET /api/todos/<id>
    Path parametras: todo_id
    Header: Authorization: Bearer <token>
    """
    ok, msg = check_token(request)
    if not ok:
        return jsonify({"klaida": msg}), 401

    # Ieškome todo su nurodytu ID
    todo = next((t for t in todos if t["id"] == todo_id), None)

    if todo is None:
        return jsonify({"klaida": "Todo nerastas"}), 404

    return jsonify(todo), 200


# --- 4. Sukurti naują todo ---
@app.route("/api/todos", methods=["POST"])
def create_todo():
    """
    POST /api/todos
    Body: { "title": "Naujas darbas" }
    Header: Authorization: Bearer <token>
    Sukuria naują todo ir grąžina jį.
    """
    global next_id  # Naudojame globalų kintamąjį ID generavimui

    ok, msg = check_token(request)
    if not ok:
        return jsonify({"klaida": msg}), 401

    data = request.get_json()

    # Validavimas: ar yra "title" laukas?
    if not data or "title" not in data or not data["title"].strip():
        return jsonify({"klaida": "Reikia 'title' lauko"}), 400

    new_todo = {
        "id": next_id,
        "title": data["title"].strip(),
        "done": False
    }
    todos.append(new_todo)
    next_id += 1

    return jsonify(new_todo), 201  # 201 = Created


# --- 5. Pakeisti todo (visą) ---
@app.route("/api/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    """
    PUT /api/todos/<id>
    Body: { "title": "Pakeistas pavadinimas", "done": true }
    Header: Authorization: Bearer <token>
    Pakeičia VISUS todo laukus.
    """
    ok, msg = check_token(request)
    if not ok:
        return jsonify({"klaida": msg}), 401

    data = request.get_json()

    # Validavimas: reikia abiejų laukų
    if not data or "title" not in data or "done" not in data:
        return jsonify({"klaida": "Reikia 'title' ir 'done' laukų"}), 400

    if not isinstance(data["done"], bool):
        return jsonify({"klaida": "'done' turi būti true arba false"}), 400

    todo = next((t for t in todos if t["id"] == todo_id), None)
    if todo is None:
        return jsonify({"klaida": "Todo nerastas"}), 404

    todo["title"] = data["title"].strip()
    todo["done"] = data["done"]

    return jsonify(todo), 200


# --- 6. Ištrinti todo ---
@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    """
    DELETE /api/todos/<id>
    Path parametras: todo_id
    Header: Authorization: Bearer <token>
    Ištrina todo.
    """
    ok, msg = check_token(request)
    if not ok:
        return jsonify({"klaida": msg}), 401

    todo = next((t for t in todos if t["id"] == todo_id), None)
    if todo is None:
        return jsonify({"klaida": "Todo nerastas"}), 404

    todos.remove(todo)
    return jsonify({"pranešimas": "Todo ištrintas"}), 200


# ============================================================
# PALEIDIMAS
# ============================================================
if __name__ == "__main__":
    # debug=True - automatiškai perkrauna kai keičiame kodą
    app.run(debug=True, port=5000)
