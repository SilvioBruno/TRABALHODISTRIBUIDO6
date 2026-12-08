
from contextlib import asynccontextmanager

import strawberry
from strawberry.fastapi import GraphQLRouter
from strawberry.scalars import JSON
from fastapi import FastAPI

from shared.database.init_db import initialize_database
from shared.services import streaming_service as service


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


# CONSULTAS
@strawberry.type
class Query:

    @strawberry.field
    def usuarios(self) -> list[JSON]:
        return [dict(u) for u in service.listar_usuarios()]

    @strawberry.field
    def usuario(self, usuario_id: int) -> JSON | None:
        resultado = service.buscar_usuario(usuario_id)
        return dict(resultado) if resultado else None

    @strawberry.field
    def musicas(self) -> list[JSON]:
        return [dict(m) for m in service.listar_musicas()]

    @strawberry.field
    def musica(self, musica_id: int) -> JSON | None:
        resultado = service.buscar_musica(musica_id)
        return dict(resultado) if resultado else None

    @strawberry.field
    def playlists(self) -> list[JSON]:
        return [dict(p) for p in service.listar_playlists()]

    @strawberry.field
    def playlist(self, playlist_id: int) -> JSON | None:
        resultado = service.buscar_playlist(playlist_id)
        return dict(resultado) if resultado else None

    @strawberry.field
    def playlists_usuario(self, usuario_id: int) -> list[JSON]:
        return [
            dict(p) for p in service.listar_playlists_usuario(usuario_id)
        ]

    @strawberry.field
    def musicas_playlist(self, playlist_id: int) -> list[JSON]:
        return [
            dict(m) for m in service.listar_musicas_playlist(playlist_id)
        ]

    @strawberry.field
    def playlists_musica(self, musica_id: int) -> list[JSON]:
        return [
            dict(p) for p in service.listar_playlists_musica(musica_id)
        ]


# OPERAÇÕES DE ALTERAÇÃO
@strawberry.type
class Mutation:

    @strawberry.mutation
    def criar_usuario(self, nome: str, idade: int) -> JSON:
        return {"id": service.criar_usuario(nome, idade)}

    @strawberry.mutation
    def atualizar_usuario(
        self, usuario_id: int, nome: str, idade: int
    ) -> bool:
        return bool(service.atualizar_usuario(usuario_id, nome, idade))

    @strawberry.mutation
    def remover_usuario(self, usuario_id: int) -> bool:
        return bool(service.remover_usuario(usuario_id))

    @strawberry.mutation
    def criar_musica(self, nome: str, artista: str) -> JSON:
        return {"id": service.criar_musica(nome, artista)}

    @strawberry.mutation
    def atualizar_musica(
        self, musica_id: int, nome: str, artista: str
    ) -> bool:
        return bool(service.atualizar_musica(musica_id, nome, artista))

    @strawberry.mutation
    def remover_musica(self, musica_id: int) -> bool:
        return bool(service.remover_musica(musica_id))

    @strawberry.mutation
    def criar_playlist(self, nome: str, usuario_id: int) -> JSON:
        return {"id": service.criar_playlist(nome, usuario_id)}

    @strawberry.mutation
    def atualizar_playlist(self, playlist_id: int, nome: str) -> bool:
        return bool(service.atualizar_playlist(playlist_id, nome))

    @strawberry.mutation
    def remover_playlist(self, playlist_id: int) -> bool:
        return bool(service.remover_playlist(playlist_id))

    @strawberry.mutation
    def adicionar_musica_playlist(
        self, playlist_id: int, musica_id: int
    ) -> bool:
        return bool(
            service.adicionar_musica_playlist(playlist_id, musica_id)
        )

    @strawberry.mutation
    def remover_musica_playlist(
        self, playlist_id: int, musica_id: int
    ) -> bool:
        return bool(
            service.remover_musica_playlist(playlist_id, musica_id)
        )


schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_app = GraphQLRouter(schema)


app = FastAPI(
    title="Streaming GraphQL",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(graphql_app, prefix="/graphql")
