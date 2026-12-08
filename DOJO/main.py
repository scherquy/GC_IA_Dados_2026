from datetime import datetime
from enum import Enum
from itertools import count
from typing import List, Optional
from fastapi import Body, FastAPI, Header, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


app = FastAPI(title="Campeonato de Dobra")


class Elemento(str, Enum):
    FOGO = "FOGO"
    AR = "AR"
    TERRA = "TERRA"
    AGUA = "AGUA"


class Habilidade(str, Enum):
    FORCA = "FORCA"
    VELOCIDADE = "VELOCIDADE"
    STAMINA = "STAMINA"
    INTELIGENCIA = "INTELIGENCIA"
    DOMINIO_TECNICA = "DOMINIO_TECNICA"


class Habilidades(BaseModel):
    model_config = ConfigDict(extra="forbid")
    FORCA: int
    VELOCIDADE: int
    STAMINA: int
    INTELIGENCIA: int
    DOMINIO_TECNICA: int

    @model_validator(mode="after")
    def valores_certos(self):
        valores = sorted([self.FORCA, self.VELOCIDADE, self.STAMINA, self.INTELIGENCIA, self.DOMINIO_TECNICA])
        if valores != [50, 60, 70, 85, 100]:
            raise ValueError("Os valores devem ser exatamente 50, 60, 70, 85 e 100, sem repetição.")
        return self


class LutadorIn(BaseModel):
    nome: str = Field(min_length=1)
    elemento: Elemento
    habilidades: Habilidades
    ordemCombate: List[Habilidade]

    @field_validator("ordemCombate")
    @classmethod
    def ordem_valida(cls, v):
        if len(v) != 3 or len(set(v)) != 3:
            raise ValueError("A ordem de combate deve ter 3 habilidades diferentes.")
        return v


class EquipeIn(BaseModel):
    nome: str = Field(min_length=1)
    teamKey: str = Field(min_length=4, max_length=40)
    lutadores: List[LutadorIn]

    @field_validator("lutadores")
    @classmethod
    def tres_lutadores(cls, v):
        if len(v) != 3:
            raise ValueError("A equipe deve ter exatamente 3 lutadores.")
        return v


class ApiError(Exception):
    def __init__(self, status: int, erro: str, mensagem: str, detalhes: Optional[list] = None):
        self.status = status
        self.erro = erro
        self.mensagem = mensagem
        self.detalhes = detalhes or []


def resposta_erro(status, erro, mensagem, detalhes):
    return JSONResponse(status_code=status, content={
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "status": status,
        "erro": erro,
        "mensagem": mensagem,
        "detalhes": detalhes,
    })


@app.exception_handler(ApiError)
async def tratar_api_error(request, exc: ApiError):
    return resposta_erro(exc.status, exc.erro, exc.mensagem, exc.detalhes)


@app.exception_handler(RequestValidationError)
async def tratar_validacao(request, exc: RequestValidationError):
    detalhes = []
    for e in exc.errors():
        caminho = ".".join(str(p) for p in e["loc"] if p != "body")
        mensagem = e["msg"].replace("Value error, ", "")
        detalhes.append(f"{caminho}: {mensagem}")
    return resposta_erro(400, "Erro de validação", "Um ou mais campos estão inválidos.", detalhes)


# BANCO EM MEMORIA
equipes = {}
lutadores = {}
prox_equipe = count(1)
prox_lutador = count(1)


def criar_lutador(equipe_id: int, dados: LutadorIn) -> int:
    lid = next(prox_lutador)
    lutadores[lid] = {"id": lid, "equipeId": equipe_id, **dados.model_dump(mode="json")}
    return lid


def lutador_publico(lut: dict) -> dict:
    return {k: v for k, v in lut.items() if k != "ordemCombate"}


def equipe_publica(eq: dict) -> dict:
    return {
        "id": eq["id"],
        "nome": eq["nome"],
        "lutadores": [lutador_publico(lutadores[i]) for i in eq["lutadores_ids"]],
    }


def pegar_equipe(eid: int) -> dict:
    if eid not in equipes:
        raise ApiError(404, "Não encontrado", f"Equipe {eid} não existe.")
    return equipes[eid]


def pegar_lutador(lid: int) -> dict:
    if lid not in lutadores:
        raise ApiError(404, "Não encontrado", f"Lutador {lid} não existe.")
    return lutadores[lid]


def checar_chave(x_team_key: Optional[str], equipe: dict):
    if not x_team_key:
        raise ApiError(400, "Requisição inválida", "O header X-Team-Key é obrigatório.")
    if x_team_key != equipe["teamKey"]:
        raise ApiError(403, "Acesso negado", "X-Team-Key não confere com a equipe.")


# CONSULTAS (sem X-Team-Key)
@app.get("/api/equipes")
def listar_equipes():
    return [equipe_publica(e) for e in equipes.values()]


@app.get("/api/equipes/{eid}")
def ver_equipe(eid: int):
    return equipe_publica(pegar_equipe(eid))


@app.get("/api/equipes/{eid}/lutadores")
def listar_lutadores(eid: int):
    return equipe_publica(pegar_equipe(eid))["lutadores"]


@app.get("/api/lutadores/{lid}")
def ver_lutador(lid: int):
    return lutador_publico(pegar_lutador(lid))


# ESCRITA (exigem X-Team-Key)
@app.post("/api/equipes", status_code=201)
def cadastrar_equipe(dados: EquipeIn, x_team_key: Optional[str] = Header(None)):
    if not x_team_key:
        raise ApiError(400, "Requisição inválida", "O header X-Team-Key é obrigatório.")
    if x_team_key != dados.teamKey:
        raise ApiError(403, "Acesso negado", "X-Team-Key diferente do teamKey do corpo.")
    if any(e["teamKey"] == dados.teamKey for e in equipes.values()):
        raise ApiError(409, "Conflito", "Já existe uma equipe com essa teamKey.")

    eid = next(prox_equipe)
    equipes[eid] = {"id": eid, "nome": dados.nome, "teamKey": dados.teamKey, "lutadores_ids": []}
    for lut in dados.lutadores:
        equipes[eid]["lutadores_ids"].append(criar_lutador(eid, lut))
    return equipe_publica(equipes[eid])


@app.put("/api/lutadores/{lid}")
def trocar_ficha(lid: int, dados: LutadorIn, x_team_key: Optional[str] = Header(None)):
    lut = pegar_lutador(lid)
    checar_chave(x_team_key, equipes[lut["equipeId"]])
    lut.update(dados.model_dump(mode="json"))
    return lutador_publico(lut)


@app.put("/api/lutadores/{lid}/ordem-combate")
def trocar_ordem(lid: int, ordem: List[Habilidade] = Body(...),
                 x_team_key: Optional[str] = Header(None)):
    lut = pegar_lutador(lid)
    checar_chave(x_team_key, equipes[lut["equipeId"]])
    if len(ordem) != 3 or len(set(ordem)) != 3:
        raise ApiError(422, "Regra de negócio", "A ordem de combate deve ter 3 habilidades diferentes.")
    lut["ordemCombate"] = [h.value for h in ordem]
    return lutador_publico(lut)


@app.delete("/api/lutadores/{lid}", status_code=204)
def remover_lutador(lid: int, x_team_key: Optional[str] = Header(None)):
    lut = pegar_lutador(lid)
    eq = equipes[lut["equipeId"]]
    checar_chave(x_team_key, eq)
    eq["lutadores_ids"].remove(lid)
    del lutadores[lid]
    return Response(status_code=204)


@app.post("/api/equipes/{eid}/lutadores", status_code=201)
def repor_lutador(eid: int, dados: LutadorIn, x_team_key: Optional[str] = Header(None)):
    eq = pegar_equipe(eid)
    checar_chave(x_team_key, eq)
    if len(eq["lutadores_ids"]) >= 3:
        raise ApiError(422, "Regra de negócio", "A equipe já tem 3 lutadores.")
    lid = criar_lutador(eid, dados)
    eq["lutadores_ids"].append(lid)
    return lutador_publico(lutadores[lid])


@app.delete("/api/equipes/{eid}", status_code=204)
def apagar_equipe(eid: int, x_team_key: Optional[str] = Header(None)):
    eq = pegar_equipe(eid)
    checar_chave(x_team_key, eq)
    for lid in eq["lutadores_ids"]:
        del lutadores[lid]
    del equipes[eid]
    return Response(status_code=204)