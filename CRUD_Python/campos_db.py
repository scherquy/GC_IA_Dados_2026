from typing import Optional
from sqlmodel import Field, SQLModel

class Personagem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str
    casa: str
    titulo: Optional[str] = None
    idade: Optional[int] = Field(default=None, ge=0) # ge=0 GARANTE QUE DEVE SER MAIOR QUE 0
    vivo: bool = Field(default=True)