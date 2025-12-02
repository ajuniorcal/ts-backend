import os
from flask import Flask, request, jsonify
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
)
from flask_cors import CORS
from dotenv import load_dotenv
from models import db, User, Product
from queue_utils import enqueue_operation

load_dotenv()

app = Flask(__name__)

# ------------------------
# CONFIGURAÇÕES DO BACKEND
# ------------------------
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "change-me")

# ---------------------------------
# Habilitar CORS para o Angular
# ---------------------------------
CORS(app, resources={r"/*": {"origins": "http://localhost:4200"}})

db.init_app(app)
jwt = JWTManager(app)


# ------------------------
# Setup inicial (admin)
# ------------------------
def setup():
    db.create_all()
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")
    if admin_email and admin_password:
        existing = User.query.filter_by(email=admin_email).first()
        if existing is None:
            user = User(email=admin_email)
            user.set_password(admin_password)
            db.session.add(user)
            db.session.commit()


# ------------------------
# Healthcheck
# ------------------------
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


# ------------------------
# LOGIN
# ------------------------
@app.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "email e password são obrigatórios"}), 400

    user = User.query.filter_by(email=email).first()
    if user is None or not user.check_password(password):
        return jsonify({"message": "Credenciais inválidas"}), 401

    access_token = create_access_token(identity=str(user.id))
    return jsonify({"access_token": access_token}), 200


# ------------------------
# LISTAR PRODUTOS
# ------------------------
@app.route("/products", methods=["GET"])
@jwt_required()
def list_products():
    products = Product.query.order_by(Product.id).all()
    return jsonify([p.to_dict() for p in products]), 200


# ------------------------
# CRIAR PRODUTO
# ------------------------
@app.route("/products", methods=["POST"])
@jwt_required()
def create_product():
    data = request.get_json() or {}
    nome = data.get("nome")
    marca = data.get("marca")
    valor = data.get("valor")

    if not nome or not marca or valor is None:
        return jsonify({"message": "nome, marca e valor são obrigatórios"}), 400

    try:
        valor = float(valor)
    except (TypeError, ValueError):
        return jsonify({"message": "valor deve ser numérico"}), 400

    payload = {
        "nome": nome,
        "marca": marca,
        "valor": valor,
    }

    enqueue_operation("create", payload)
    return jsonify({"message": "Operação de criação enfileirada"}), 202


# ------------------------
# ATUALIZAR PRODUTO
# ------------------------
@app.route("/products/<int:product_id>", methods=["PUT"])
@jwt_required()
def update_product(product_id: int):
    data = request.get_json() or {}
    payload = {"id": product_id}

    if "nome" in data:
        payload["nome"] = data["nome"]
    if "marca" in data:
        payload["marca"] = data["marca"]
    if "valor" in data:
        try:
            payload["valor"] = float(data["valor"])
        except (TypeError, ValueError):
            return jsonify({"message": "valor deve ser numérico"}), 400

    if len(payload.keys()) == 1:
        return jsonify({"message": "Nenhum campo para atualizar"}), 400

    enqueue_operation("update", payload)
    return jsonify({"message": "Operação de atualização enfileirada"}), 202


# ------------------------
# DELETAR PRODUTO
# ------------------------
@app.route("/products/<int:product_id>", methods=["DELETE"])
@jwt_required()
def delete_product(product_id: int):
    payload = {"id": product_id}
    enqueue_operation("delete", payload)
    return jsonify({"message": "Operação de remoção enfileirada"}), 202


# ------------------------
# RUN
# ------------------------
if __name__ == "__main__":
    with app.app_context():
        setup()
    app.run(host="0.0.0.0", port=5000)
