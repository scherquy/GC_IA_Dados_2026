from fastapi import FastAPI, HTTPException
from sqlmodel import SQLModel, Session, select
from database import engine
from campos_db import Personagem
from typing import Optional


# CRIA A TABELA DO PERSONAGEM NO BANCO DE DADOS
SQLModel.metadata.create_all(engine)

app = FastAPI(title="API Westeros")


# CADASTRAR PERSONAGEM
@app.post("/personagens", status_code=201)
def criar_personagem(personagem: Personagem):

    if personagem.idade is not None and personagem.idade < 0:
        raise HTTPException(status_code=422, detail="A idade não pode ser negativa")

    with Session(engine) as session:
        session.add(personagem)     # PREPARA PARA SALVAR
        session.commit()            # SSALVA NO BANCO
        session.refresh(personagem) # PEGA O ID GERADO NO BANCO
        return personagem


#LISTA TODOS OS PERSONAGENS
@app.get("/personagens")
def listar_personagens(casa: Optional[str] = None):
    with Session(engine) as session:
        comando = select(Personagem)
        
        if casa:
            comando = comando.where(Personagem.casa == casa)
            
        lista = session.exec(comando).all() # PEGA TODOS OS PERSONAGENS
        return lista


# BUSCA PERSONAGEM PELO ID
@app.get("/personagens/{personagem_id}")
def buscar_personagem(personagem_id: int):
    with Session(engine) as session:

        # TENTA ACHAR O PERSONAGEM PELO ID
        personagem = session.get(Personagem, personagem_id)
        
        if not personagem:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
            
        return personagem


# ATUALIZA PERSONAGEM
@app.put("/personagens/{personagem_id}")
def atualizar_personagem(personagem_id: int, dados_novos: Personagem):
    with Session(engine) as session:
        personagem = session.get(Personagem, personagem_id)
        
        if not personagem:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
        
        personagem.nome = dados_novos.nome
        personagem.casa = dados_novos.casa
        personagem.titulo = dados_novos.titulo
        personagem.idade = dados_novos.idade
        personagem.vivo = dados_novos.vivo
        
        session.add(personagem)
        session.commit()
        session.refresh(personagem)
        return personagem

# REMOVE PERSONAGEM
@app.delete("/personagens/{personagem_id}", status_code=204)
def deletar_personagem(personagem_id: int):
    with Session(engine) as session:
        personagem = session.get(Personagem, personagem_id)
        
        if not personagem:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
        
        session.delete(personagem)
        session.commit()
        return None # QUANDO ESTÁ VAZIO NÃO RETORNA NADA