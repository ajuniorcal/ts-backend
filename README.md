# Desafio Tech Solutio — Backend (Flask + Redis + PostgreSQL)

Este repositório contém o backend do desafio técnico da Tech Solutio, desenvolvido conforme especificado no documento oficial do desafio.  
A solução implementa:

- API REST com Flask  
- Autenticação via JWT  
- CRUD de produtos  
- Operações assíncronas utilizando Redis como fila  
- Worker dedicado processando operações e persistindo no PostgreSQL  
- Boas práticas, logs básicos e estrutura simples

---

## 🚀 Tecnologias Utilizadas

- Python 3.10+
- Flask
- Flask-JWT-Extended
- Flask-SQLAlchemy
- PostgreSQL
- Redis
- python-dotenv

---

## 📁 Estrutura do Projeto

backend/
  app.py
  worker.py
  models.py
  queue_utils.py
  requirements.txt
  .env

---

## ⚙️ Configuração do Ambiente

### 1. Criar ambiente virtual
python -m venv venv

### 2. Ativar o ambiente virtual
PowerShell:
.\venv\Scripts\Activate.ps1

### 3. Instalar dependências
pip install -r requirements.txt

---

## 🗄️ Subir PostgreSQL via Docker

CMD:
docker run -d --name postgres-desafio -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=desafio -p 5432:5432 postgres:15

String de conexão usada no backend:
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/desafio

---

## 🔁 Subir Redis via Docker

docker run -d --name redis -p 6379:6379 redis

URL usada:
REDIS_URL=redis://localhost:6379/0

---

## 🔐 Arquivo .env

FLASK_ENV=development
FLASK_DEBUG=1

DATABASE_URL=postgresql://postgres:postgres@localhost:5432/desafio

REDIS_URL=redis://localhost:6379/0
REDIS_QUEUE_NAME=product_operations

JWT_SECRET_KEY=chave_secreta

WORKER_MAX_RETRIES=5

ADMIN_EMAIL=admin@dominio.com
ADMIN_PASSWORD=admin123

---

## ▶️ Rodando a API

python app.py

Disponível em:
http://localhost:5000

---

## ▶️ Rodando o Worker

python worker.py

O worker consome mensagens do Redis e sincroniza o banco.

---

# 📌 Endpoints

## Autenticação

POST /auth/login  
Body:
{
  "email": "admin@dominio.com",
  "password": "admin123"
}

Resposta:
{
  "access_token": "TOKEN"
}

Header obrigatório:
Authorization: Bearer TOKEN

---

## Produtos

### GET /products
Lista produtos (consulta direta ao banco)

### POST /products
{
  "nome": "Teclado",
  "marca": "Redragon",
  "valor": 199.90
}

### PUT /products/<id>
{
  "valor": 149.90
}

### DELETE /products/<id>

---

## 🔁 Funcionamento Assíncrono

- POST/PUT/DELETE → mensagens enviadas ao Redis  
- Worker usa BLPOP  
- Em caso de erro:
  - Mensagem é reenfileirada
  - Após WORKER_MAX_RETRIES → dead-letter queue

---

# 🧪 Checklist de Teste Completo

✔ PostgreSQL rodando  
✔ Redis rodando  
✔ venv ativo  
✔ app.py rodando  
✔ worker.py rodando  

### 1. Login
POST /auth/login → pegar TOKEN

### 2. GET /products
Retorna []

### 3. POST /products
Retorna 202  
Worker imprime: Produto criado id=X

### 4. GET /products
Agora lista o produto

### 5. PUT /products/1
Worker imprime: Produto id=1 atualizado

### 6. DELETE /products/1
Worker imprime: Produto id=1 removido

### 7. GET /products
Retorna []

### 8. GET /products sem token
Retorna 401

---

# ✔️ Conclusão

Este backend implementa 100% dos requisitos do desafio:

- CRUD assíncrono  
- Redis como fila  
- Worker dedicado  
- PostgreSQL  
- Autenticação JWT  
- Logs  
- Estrutura simples  
