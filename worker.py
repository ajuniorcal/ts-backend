import os
import time
from dotenv import load_dotenv
from app import app
from models import db, Product
from queue_utils import (
    blocking_pop_operation,
    requeue_operation,
    send_to_dead_letter,
)

load_dotenv()

MAX_RETRIES = int(os.getenv("WORKER_MAX_RETRIES", "5"))


def process_message(message: dict) -> None:
    operation = message.get("operation")
    data = message.get("data") or {}
    product_id = data.get("id")

    print(f"[WORKER] Processando operação={operation} id={product_id}")

    if operation == "create":
        product = Product(
            nome=data["nome"],
            marca=data["marca"],
            valor=data["valor"],
        )
        db.session.add(product)
        db.session.commit()
        print(f"[WORKER] Produto criado id={product.id}")

    elif operation == "update":
        if product_id is None:
            print("[WORKER] Update sem id, ignorando")
            return

        product = Product.query.get(product_id)
        if product is None:
            print(f"[WORKER] Produto id={product_id} não encontrado para update")
            return

        if "nome" in data:
            product.nome = data["nome"]
        if "marca" in data:
            product.marca = data["marca"]
        if "valor" in data:
            product.valor = data["valor"]

        db.session.commit()
        print(f"[WORKER] Produto id={product_id} atualizado")

    elif operation == "delete":
        if product_id is None:
            print("[WORKER] Delete sem id, ignorando")
            return

        product = Product.query.get(product_id)
        if product is None:
            print(f"[WORKER] Produto id={product_id} não encontrado para delete")
            return

        db.session.delete(product)
        db.session.commit()
        print(f"[WORKER] Produto id={product_id} removido")

    else:
        print(f"[WORKER] Operação desconhecida: {operation}")


def run_worker() -> None:
    with app.app_context():
        while True:
            message = blocking_pop_operation(timeout=5)
            if message is None:
                continue

            try:
                process_message(message)
            except Exception as e:
                db.session.rollback()
                attempts = int(message.get("attempts", 0)) + 1
                message["attempts"] = attempts
                print(f"[WORKER][ERRO] {e} | tentativas={attempts}")

                if attempts >= MAX_RETRIES:
                    print("[WORKER] Enviando mensagem para dead-letter queue")
                    send_to_dead_letter(message)
                else:
                    print("[WORKER] Reenfileirando mensagem para nova tentativa")
                    requeue_operation(message)

                time.sleep(1)


if __name__ == "__main__":
    run_worker()
