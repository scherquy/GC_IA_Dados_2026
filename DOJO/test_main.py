import pytest
from fastapi.testclient import TestClient

from main import app, equipes, lutadores

client = TestClient(app)

HAB = {"FORCA": 100, "VELOCIDADE": 85, "STAMINA": 70, "INTELIGENCIA": 60, "DOMINIO_TECNICA": 50}


@pytest.fixture(autouse=True)
def limpar():
    equipes.clear()
    lutadores.clear()


def lutador(nome="A", elemento="FOGO", habilidades=None, ordem=None):
    return {
        "nome": nome,
        "elemento": elemento,
        "habilidades": habilidades or dict(HAB),
        "ordemCombate": ordem or ["FORCA", "VELOCIDADE", "STAMINA"],
    }


def equipe(key="tigres-de-fogo", lutadores_=None):
    return {
        "nome": "Tigres",
        "teamKey": key,
        "lutadores": lutadores_ or [lutador("A", "FOGO"), lutador("B", "AGUA"), lutador("C", "TERRA")],
    }


def post(corpo, key=None):
    return client.post("/api/equipes", json=corpo, headers={"X-Team-Key": key or corpo["teamKey"]})


def test_cadastro_ok():
    r = post(equipe())
    assert r.status_code == 201
    assert len(r.json()["lutadores"]) == 3
    assert "ordemCombate" not in r.json()["lutadores"][0]


def test_equipe_com_2_lutadores():
    assert post(equipe(lutadores_=[lutador("A"), lutador("B")])).status_code == 400


def test_equipe_com_4_lutadores():
    corpo = equipe(lutadores_=[lutador("A"), lutador("B"), lutador("C"), lutador("D")])
    assert post(corpo).status_code == 400


def test_elemento_com_acento():
    corpo = equipe(lutadores_=[lutador("A", "ÁGUA"), lutador("B"), lutador("C")])
    assert post(corpo).status_code == 400


def test_elemento_inexistente():
    corpo = equipe(lutadores_=[lutador("A", "Metal"), lutador("B"), lutador("C")])
    assert post(corpo).status_code == 400


def test_valores_repetidos():
    ruim = {"FORCA": 100, "VELOCIDADE": 100, "STAMINA": 70, "INTELIGENCIA": 50, "DOMINIO_TECNICA": 45}
    corpo = equipe(lutadores_=[lutador("A", habilidades=ruim), lutador("B"), lutador("C")])
    r = post(corpo)
    assert r.status_code == 400
    assert r.json()["detalhes"]


def test_ordem_repetida():
    corpo = equipe(lutadores_=[lutador("A", ordem=["FORCA", "FORCA", "STAMINA"]), lutador("B"), lutador("C")])
    assert post(corpo).status_code == 400


def test_header_diferente_do_corpo():
    assert post(equipe(key="abc2"), key="abc1").status_code == 403


def test_header_ausente():
    assert client.post("/api/equipes", json=equipe()).status_code == 400


def test_teamkey_duplicada():
    assert post(equipe()).status_code == 201
    assert post(equipe()).status_code == 409


def test_get_nao_mostra_ordem():
    lid = post(equipe()).json()["lutadores"][0]["id"]
    r = client.get(f"/api/lutadores/{lid}")
    assert r.status_code == 200
    assert "ordemCombate" not in r.json()


def test_lutador_inexistente():
    assert client.get("/api/lutadores/999").status_code == 404


def test_trocar_ordem_ok():
    lid = post(equipe()).json()["lutadores"][0]["id"]
    r = client.put(f"/api/lutadores/{lid}/ordem-combate",
                   json=["INTELIGENCIA", "FORCA", "STAMINA"],
                   headers={"X-Team-Key": "tigres-de-fogo"})
    assert r.status_code == 200


def test_trocar_ordem_repetida_da_422():
    lid = post(equipe()).json()["lutadores"][0]["id"]
    r = client.put(f"/api/lutadores/{lid}/ordem-combate",
                   json=["FORCA", "FORCA", "STAMINA"],
                   headers={"X-Team-Key": "tigres-de-fogo"})
    assert r.status_code == 422


def test_chave_de_outra_equipe_da_403():
    lid = post(equipe(key="equipe-um")).json()["lutadores"][0]["id"]
    post(equipe(key="equipe-dois"))
    r = client.put(f"/api/lutadores/{lid}/ordem-combate",
                   json=["INTELIGENCIA", "FORCA", "STAMINA"],
                   headers={"X-Team-Key": "equipe-dois"})
    assert r.status_code == 403


def test_quarto_lutador_da_422():
    eid = post(equipe()).json()["id"]
    r = client.post(f"/api/equipes/{eid}/lutadores", json=lutador("D"),
                    headers={"X-Team-Key": "tigres-de-fogo"})
    assert r.status_code == 422