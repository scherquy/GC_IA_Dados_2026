import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI(title="API Casa de Sucos")

URL_BASE = "https://www.fruityvice.com/api/fruit"

sucos = {}

class Suco(BaseModel):
    nome: str
    frutas: list[str]
    tem_gosto_de: str


def consultar_fruta(nome: str):
    nome = nome.strip().lower()

    if not nome or not nome.isalpha():
        raise HTTPException(
            status_code=422,
            detail="Informe o nome da fruta em inglês",
        )

    try:
        resposta = requests.get(f"{URL_BASE}/{nome}", timeout=10)
    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Não foi possível conectar a Fruityvice",
        )

    if resposta.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail=f"A fruta '{nome}' não foi encontrada. Use o nome em inglês",
        )

    if resposta.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Tente novamente mais tarde",
        )

    try:
        dados = resposta.json()
        nutrientes = dados["nutritions"]
        return {
            "nome": dados["name"],
            "calorias": float(nutrientes["calories"]),
            "acucar": float(nutrientes["sugar"]),
        }
    except (ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=502,
            detail="Dados em um formato diferente",
        )


def calcular_suco(suco: Suco):
    if not suco.nome.strip() or not suco.tem_gosto_de.strip():
        raise HTTPException(status_code=422, detail="Preencha o nome e a descrição do gosto")

    total_calorias = 0
    total_acucar = 0
    frutas = []

    for nome_fruta in suco.frutas:
        fruta = consultar_fruta(nome_fruta)
        total_calorias = total_calorias + fruta["calorias"]
        total_acucar = total_acucar + fruta["acucar"]
        frutas.append(nome_fruta.strip().lower())

    return {
        "nome": suco.nome.strip(),
        "frutas": frutas,
        "tem_gosto_de": suco.tem_gosto_de.strip(),
        "total_calorias": round(total_calorias, 2),
        "total_acucar": round(total_acucar, 2),
    }


@app.get("/")
def inicio():
    return {"mensagem": "Bem-vindo a Casa de Sucos"}


@app.get("/frutas/{nome}")
def buscar_fruta(nome: str):
    return consultar_fruta(nome)


@app.post("/sucos", status_code=201)
def cadastrar_suco(suco: Suco):
    # só salva depois de consultar todas as frutas
    dados_suco = calcular_suco(suco)
    novo_id = max(sucos.keys(), default=0) + 1
    dados_suco["id"] = novo_id
    sucos[novo_id] = dados_suco
    return dados_suco


@app.get("/sucos")
def listar_sucos():
    return list(sucos.values())