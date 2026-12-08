
from concurrent import futures
import json
import grpc

from shared.database.init_db import initialize_database
from shared.services import streaming_service as service

from grpc_service import streaming_pb2, streaming_pb2_grpc


class StreamingServicer(streaming_pb2_grpc.StreamingServiceServicer):

    def response(self, data):
        return json.dumps(data, ensure_ascii=False, default=str)

    def CriarUsuario(self, request, context):
        resultado = service.criar_usuario(request.nome, request.idade)
        return streaming_pb2.Resultado(dados=self.response(resultado))

    def ListarUsuarios(self, request, context):
        dados = [dict(u) for u in service.listar_usuarios()]
        return streaming_pb2.ListaResultado(dados=self.response(dados))

    def CriarMusica(self, request, context):
        resultado = service.criar_musica(request.nome, request.artista)
        return streaming_pb2.Resultado(dados=self.response(resultado))

    def ListarMusicas(self, request, context):
        dados = [dict(m) for m in service.listar_musicas()]
        return streaming_pb2.ListaResultado(dados=self.response(dados))

    def CriarPlaylist(self, request, context):
        resultado = service.criar_playlist(
            request.nome, request.usuario_id
        )
        return streaming_pb2.Resultado(dados=self.response(resultado))

    def ListarPlaylists(self, request, context):
        dados = [dict(p) for p in service.listar_playlists()]
        return streaming_pb2.ListaResultado(dados=self.response(dados))

    def ListarPlaylistsUsuario(self, request, context):
        dados = [
            dict(p)
            for p in service.listar_playlists_usuario(request.id)
        ]
        return streaming_pb2.ListaResultado(dados=self.response(dados))

    def ListarMusicasPlaylist(self, request, context):
        dados = [
            dict(m)
            for m in service.listar_musicas_playlist(request.id)
        ]
        return streaming_pb2.ListaResultado(dados=self.response(dados))

    def ListarPlaylistsMusica(self, request, context):
        dados = [
            dict(p)
            for p in service.listar_playlists_musica(request.id)
        ]
        return streaming_pb2.ListaResultado(dados=self.response(dados))

    def AdicionarMusicaPlaylist(self, request, context):
        resultado = service.adicionar_musica_playlist(
            request.playlist_id, request.musica_id
        )
        return streaming_pb2.Resultado(dados=self.response(resultado))


def serve():
    initialize_database()

    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    streaming_pb2_grpc.add_StreamingServiceServicer_to_server(
        StreamingServicer(), server
    )

    server.add_insecure_port("[::]:50051")
    server.start()

    print("Servidor gRPC iniciado na porta 50051")

    server.wait_for_termination()


if __name__ == "__main__":
    serve()
