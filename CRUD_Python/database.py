from sqlmodel import SQLModel, create_engine

nome_db = "Personagem.db"
url_db = f"sqlite:///{nome_db}"

#LIGA O PYTHON NO BANCO DE DADOS
engine = create_engine(url_db, connect_args={"check_same_thread": False})