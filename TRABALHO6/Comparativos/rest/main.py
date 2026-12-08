
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from shared.database.init_db import initialize_database
from shared.services import streaming_service as service


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Streaming API REST",
    description="Serviço de streaming de músicas",
    version="1.0.0",
    lifespan=lifespan
)


class Usuario(BaseModel):
    nome: str
    idade: int


class Musica(BaseModel):
    nome: str
    artista: str


class Playlist(BaseModel):
    nome: str
    usuario_id: int


class PlaylistUpdate(BaseModel):
    nome: str


# USUÁRIOS

@app.post("/usuarios")
def criar_usuario(dados: Usuario):
    resultado = service.criar_usuario(dados.nome, dados.idade)
    return {"resultado": resultado}


@app.get("/usuarios")
def listar_usuarios():
    return service.listar_usuarios()


@app.get("/usuarios/{usuario_id}")
def buscar_usuario(usuario_id: int):
    resultado = service.buscar_usuario(usuario_id)
    if not resultado:
        raise HTTPException(404, "Usuário não encontrado")
    return resultado


@app.put("/usuarios/{usuario_id}")
def atualizar_usuario(usuario_id: int, dados: Usuario):
    resultado = service.atualizar_usuario(
        usuario_id, dados.nome, dados.idade
    )
    if not resultado:
        raise HTTPException(404, "Usuário não encontrado")
    return {"resultado": resultado}


@app.delete("/usuarios/{usuario_id}")
def remover_usuario(usuario_id: int):
    resultado = service.remover_usuario(usuario_id)
    if not resultado:
        raise HTTPException(404, "Usuário não encontrado")
    return {"resultado": resultado}


# MÚSICAS

@app.post("/musicas")
def criar_musica(dados: Musica):
    resultado = service.criar_musica(dados.nome, dados.artista)
    return {"resultado": resultado}


@app.get("/musicas")
def listar_musicas():
    return service.listar_musicas()


@app.get("/musicas/{musica_id}")
def buscar_musica(musica_id: int):
    resultado = service.buscar_musica(musica_id)
    if not resultado:
        raise HTTPException(404, "Música não encontrada")
    return resultado


@app.put("/musicas/{musica_id}")
def atualizar_musica(musica_id: int, dados: Musica):
    resultado = service.atualizar_musica(
        musica_id, dados.nome, dados.artista
    )
    if not resultado:
        raise HTTPException(404, "Música não encontrada")
    return {"resultado": resultado}


@app.delete("/musicas/{musica_id}")
def remover_musica(musica_id: int):
    resultado = service.remover_musica(musica_id)
    if not resultado:
        raise HTTPException(404, "Música não encontrada")
    return {"resultado": resultado}


# PLAYLISTS

@app.post("/playlists")
def criar_playlist(dados: Playlist):
    resultado = service.criar_playlist(
        dados.nome, dados.usuario_id
    )
    if not resultado:
        raise HTTPException(400, "Não foi possível criar a playlist")
    return {"resultado": resultado}


@app.get("/playlists")
def listar_playlists():
    return service.listar_playlists()


@app.get("/playlists/{playlist_id}")
def buscar_playlist(playlist_id: int):
    resultado = service.buscar_playlist(playlist_id)
    if not resultado:
        raise HTTPException(404, "Playlist não encontrada")
    return resultado


@app.put("/playlists/{playlist_id}")
def atualizar_playlist(playlist_id: int, dados: PlaylistUpdate):
    resultado = service.atualizar_playlist(playlist_id, dados.nome)
    if not resultado:
        raise HTTPException(404, "Playlist não encontrada")
    return {"resultado": resultado}


@app.delete("/playlists/{playlist_id}")
def remover_playlist(playlist_id: int):
    resultado = service.remover_playlist(playlist_id)
    if not resultado:
        raise HTTPException(404, "Playlist não encontrada")
    return {"resultado": resultado}


# RELACIONAMENTOS E CONSULTAS

@app.get("/usuarios/{usuario_id}/playlists")
def playlists_do_usuario(usuario_id: int):
    return service.listar_playlists_usuario(usuario_id)


@app.get("/playlists/{playlist_id}/musicas")
def musicas_da_playlist(playlist_id: int):
    return service.listar_musicas_playlist(playlist_id)


@app.get("/musicas/{musica_id}/playlists")
def playlists_com_musica(musica_id: int):
    return service.listar_playlists_musica(musica_id)


@app.post("/playlists/{playlist_id}/musicas/{musica_id}")
def adicionar_musica(playlist_id: int, musica_id: int):
    resultado = service.adicionar_musica_playlist(
        playlist_id, musica_id
    )
    if not resultado:
        raise HTTPException(400, "Não foi possível adicionar a música")
    return {"resultado": resultado}


@app.delete("/playlists/{playlist_id}/musicas/{musica_id}")
def remover_musica(playlist_id: int, musica_id: int):
    resultado = service.remover_musica_playlist(
        playlist_id, musica_id
    )
    if not resultado:
        raise HTTPException(400, "Não foi possível remover a música")
    return {"resultado": resultado}
