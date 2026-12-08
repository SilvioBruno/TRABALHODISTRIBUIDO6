
import json

from wsgiref.simple_server import make_server

from spyne import Application, ServiceBase, rpc, Unicode, Integer
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication

from shared.database.init_db import initialize_database
from shared.services import streaming_service as service


def to_json(data):
    if isinstance(data, list):
        data = [dict(item) for item in data]
    elif data is not None and not isinstance(data, (str, int, float, bool, dict)):
        data = dict(data)

    return json.dumps(data, ensure_ascii=False)


class StreamingSOAP(ServiceBase):

    # USUÁRIOS

    @rpc(Unicode, Integer, _returns=Unicode)
    def criar_usuario(ctx, nome, idade):
        return to_json(service.criar_usuario(nome, idade))

    @rpc(_returns=Unicode)
    def listar_usuarios(ctx):
        return to_json(service.listar_usuarios())

    @rpc(Integer, _returns=Unicode)
    def buscar_usuario(ctx, usuario_id):
        return to_json(service.buscar_usuario(usuario_id))

    @rpc(Integer, Unicode, Integer, _returns=Unicode)
    def atualizar_usuario(ctx, usuario_id, nome, idade):
        return to_json(
            service.atualizar_usuario(usuario_id, nome, idade)
        )

    @rpc(Integer, _returns=Unicode)
    def remover_usuario(ctx, usuario_id):
        return to_json(service.remover_usuario(usuario_id))

    # MÚSICAS

    @rpc(Unicode, Unicode, _returns=Unicode)
    def criar_musica(ctx, nome, artista):
        return to_json(service.criar_musica(nome, artista))

    @rpc(_returns=Unicode)
    def listar_musicas(ctx):
        return to_json(service.listar_musicas())

    @rpc(Integer, _returns=Unicode)
    def buscar_musica(ctx, musica_id):
        return to_json(service.buscar_musica(musica_id))

    @rpc(Integer, Unicode, Unicode, _returns=Unicode)
    def atualizar_musica(ctx, musica_id, nome, artista):
        return to_json(
            service.atualizar_musica(musica_id, nome, artista)
        )

    @rpc(Integer, _returns=Unicode)
    def remover_musica(ctx, musica_id):
        return to_json(service.remover_musica(musica_id))

    # PLAYLISTS

    @rpc(Unicode, Integer, _returns=Unicode)
    def criar_playlist(ctx, nome, usuario_id):
        return to_json(service.criar_playlist(nome, usuario_id))

    @rpc(_returns=Unicode)
    def listar_playlists(ctx):
        return to_json(service.listar_playlists())

    @rpc(Integer, _returns=Unicode)
    def buscar_playlist(ctx, playlist_id):
        return to_json(service.buscar_playlist(playlist_id))

    @rpc(Integer, _returns=Unicode)
    def playlists_usuario(ctx, usuario_id):
        return to_json(service.listar_playlists_usuario(usuario_id))

    @rpc(Integer, Unicode, _returns=Unicode)
    def atualizar_playlist(ctx, playlist_id, nome):
        return to_json(
            service.atualizar_playlist(playlist_id, nome)
        )

    @rpc(Integer, _returns=Unicode)
    def remover_playlist(ctx, playlist_id):
        return to_json(service.remover_playlist(playlist_id))

    # RELACIONAMENTOS

    @rpc(Integer, Integer, _returns=Unicode)
    def adicionar_musica_playlist(ctx, playlist_id, musica_id):
        return to_json(
            service.adicionar_musica_playlist(playlist_id, musica_id)
        )

    @rpc(Integer, Integer, _returns=Unicode)
    def remover_musica_playlist(ctx, playlist_id, musica_id):
        return to_json(
            service.remover_musica_playlist(playlist_id, musica_id)
        )

    @rpc(Integer, _returns=Unicode)
    def musicas_playlist(ctx, playlist_id):
        return to_json(service.listar_musicas_playlist(playlist_id))

    @rpc(Integer, _returns=Unicode)
    def playlists_musica(ctx, musica_id):
        return to_json(service.listar_playlists_musica(musica_id))


application = Application(
    [StreamingSOAP],
    tns="streaming.soap",
    in_protocol=Soap11(validator="lxml"),
    out_protocol=Soap11()
)

wsgi_application = WsgiApplication(application)


if __name__ == "__main__":
    initialize_database()
    print("Servidor SOAP iniciado na porta 8000")
    server = make_server("0.0.0.0", 8000, wsgi_application)
    server.serve_forever()
