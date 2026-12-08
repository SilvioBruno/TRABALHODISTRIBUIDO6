
from shared.database.init_db import initialize_database
from shared.database.connection import get_connection


def seed_database():
    initialize_database()

    connection = get_connection()
    cursor = connection.cursor()

    # Limpar os dados anteriores
    cursor.execute("DELETE FROM playlist_musicas")
    cursor.execute("DELETE FROM playlists")
    cursor.execute("DELETE FROM musicas")
    cursor.execute("DELETE FROM usuarios")

    # Inserir usuário
    cursor.execute("""
        INSERT INTO usuarios (nome, idade)
        VALUES (?, ?)
    """, ("Silvio", 22))

    usuario_id = cursor.lastrowid

    # Inserir música
    cursor.execute("""
        INSERT INTO musicas (nome, artista)
        VALUES (?, ?)
    """, ("Imagine", "John Lennon"))

    musica_id = cursor.lastrowid

    # Inserir playlist
    cursor.execute("""
        INSERT INTO playlists (nome, usuario_id)
        VALUES (?, ?)
    """, ("Favoritas", usuario_id))

    playlist_id = cursor.lastrowid

    # Relacionar música e playlist
    cursor.execute("""
        INSERT INTO playlist_musicas (playlist_id, musica_id)
        VALUES (?, ?)
    """, (playlist_id, musica_id))

    connection.commit()
    connection.close()

    print("Dados padronizados com sucesso!")


if __name__ == "__main__":
    seed_database()
