# CRUD Python - A Cidadela de Westeros

API desenvolvida em **FastAPI** e **SQLModel** para gerenciar o registro de personagens.

---

## Pré-requisitos

Você precisa ter o **Python** instalado.

---

## Como instalar e rodar o projeto

### 1. Clone o repositório

```bash
git clone <https://github.com/scherquy/GC_IA_Dados_2026.git>
cd CRUD_Python
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv venv
```

**Linux:**

```bash
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Rode o servidor

```bash
uvicorn main:app --reload
```

### 5. Acesse o Swagger

Abra o navegador e vá para: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## Endpoints da API

A API possui as seguintes rotas implementadas:

|  Método  |         Rota        |              Descrição             |                Status               |
|----------|---------------------|------------------------------------|-------------------------------------|
| `POST`   | `/personagens`      | Cadastra um novo personagem        | `201 Created`                       |
| `GET`    | `/personagens`      | Lista todos os personagens         | `200 OK`                            |
| `GET`    | `/personagens/{id}` | Busca um personagem pelo ID        | `200 OK` ou `404 Not Found`         |
| `PUT`    | `/personagens/{id}` | Atualiza os dados de um personagem | `200 OK` ou `404 Not Found`         |
| `DELETE` | `/personagens/{id}` | Remove um personagem               | `204 No Content` ou `404 Not Found` |

---

Desenvolvido como parte do desafio prático da **Cidadela de Westeros**.