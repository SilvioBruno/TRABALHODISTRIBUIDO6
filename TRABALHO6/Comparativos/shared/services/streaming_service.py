
from shared.database.connection import get_connection


# USUÁRIOS

def criar_usuario(nome, idade):
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO usuarios (nome, idade) VALUES (?, ?)",
        (nome, idade)
    )
    conn.commit()
    usuario_id = cursor.lastrowid
    conn.close()
    return usuario_id


def listar_usuarios():
    conn = get_connection()
    usuarios = conn.execute(
        "SELECT * FROM usuarios"
    ).fetchall()
    conn.close()
    return [dict(u) for u in usuarios]


def buscar_usuario(usuario_id):
    conn = get_connection()
    usuario = conn.execute(
        "SELECT * FROM usuarios WHERE id = ?",
        (usuario_id,)
    ).fetchone()
    conn.close()
    return dict(usuario) if usuario else None


def atualizar_usuario(usuario_id, nome, idade):
    conn = get_connection()
    cursor = conn.execute(
        "UPDATE usuarios SET nome = ?, idade = ? WHERE id = ?",
        (nome, idade, usuario_id)
    )
    conn.commit()
    conn.close()
    return cursor.rowcount > 0


def remover_usuario(usuario_id):
    conn = get_connection()
    cursor = conn.execute(
        "DELETE FROM usuarios WHERE id = ?",
        (usuario_id,)
    )
    conn.commit()
    conn.close()
    return cursor.rowcount > 0

# MÚSICAS

def criar_musica(nome, artista):
    conn = get_connection()

    cursor = conn.execute(
        "INSERT INTO musicas (nome, artista) VALUES (?, ?)",
        (nome, artista)
    )

    conn.commit()
    musica_id = cursor.lastrowid
    conn.close()

    return musica_id


def listar_musicas():
    conn = get_connection()

    musicas = conn.execute(
        "SELECT * FROM musicas"
    ).fetchall()

    conn.close()
    return [dict(m) for m in musicas]


def buscar_musica(musica_id):
    conn = get_connection()

    musica = conn.execute(
        "SELECT * FROM musicas WHERE id = ?",
        (musica_id,)
    ).fetchone()

    conn.close()
    return dict(musica) if musica else None


def atualizar_musica(musica_id, nome, artista):
    conn = get_connection()

    cursor = conn.execute(
        "UPDATE musicas SET nome = ?, artista = ? WHERE id = ?",
        (nome, artista, musica_id)
    )

    conn.commit()
    conn.close()

    return cursor.rowcount > 0


def remover_musica(musica_id):
    conn = get_connection()

    cursor = conn.execute(
        "DELETE FROM musicas WHERE id = ?",
        (musica_id,)
    )

    conn.commit()
    conn.close()

    return cursor.rowcount > 0


# PLAYLISTS

def criar_playlist(nome, usuario_id):
    conn = get_connection()

    cursor = conn.execute(
        "INSERT INTO playlists (nome, usuario_id) VALUES (?, ?)",
        (nome, usuario_id)
    )

    conn.commit()
    playlist_id = cursor.lastrowid
    conn.close()

    return playlist_id


def listar_playlists():
    conn = get_connection()

    playlists = conn.execute(
        "SELECT * FROM playlists"
    ).fetchall()

    conn.close()
    return [dict(p) for p in playlists]


def buscar_playlist(playlist_id):
    conn = get_connection()

    playlist = conn.execute(
        "SELECT * FROM playlists WHERE id = ?",
        (playlist_id,)
    ).fetchone()

    conn.close()
    return dict(playlist) if playlist else None


def listar_playlists_usuario(usuario_id):
    conn = get_connection()

    playlists = conn.execute(
        "SELECT * FROM playlists WHERE usuario_id = ?",
        (usuario_id,)
    ).fetchall()

    conn.close()
    return [dict(p) for p in playlists]


def atualizar_playlist(playlist_id, nome):
    conn = get_connection()

    cursor = conn.execute(
        "UPDATE playlists SET nome = ? WHERE id = ?",
        (nome, playlist_id)
    )

    conn.commit()
    conn.close()

    return cursor.rowcount > 0


def remover_playlist(playlist_id):
    conn = get_connection()

    cursor = conn.execute(
        "DELETE FROM playlists WHERE id = ?",
        (playlist_id,)
    )

    conn.commit()
    conn.close()

    return cursor.rowcount > 0

# RELACIONAMENTO PLAYLIST-MÚSICA

def adicionar_musica_playlist(playlist_id, musica_id):
    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO playlist_musicas (playlist_id, musica_id)
            VALUES (?, ?)
            """,
            (playlist_id, musica_id)
        )

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        return False

    finally:
        conn.close()


def remover_musica_playlist(playlist_id, musica_id):
    conn = get_connection()

    cursor = conn.execute(
        """
        DELETE FROM playlist_musicas
        WHERE playlist_id = ? AND musica_id = ?
        """,
        (playlist_id, musica_id)
    )

    conn.commit()
    removido = cursor.rowcount > 0
    conn.close()

    return removido

# CONSULTAS DE RELACIONAMENTO

def listar_musicas_playlist(playlist_id):
    conn = get_connection()

    musicas = conn.execute(
        """
        SELECT m.*
        FROM musicas m
        INNER JOIN playlist_musicas pm
            ON m.id = pm.musica_id
        WHERE pm.playlist_id = ?
        """,
        (playlist_id,)
    ).fetchall()

    conn.close()
    return [dict(m) for m in musicas]


def listar_playlists_musica(musica_id):
    conn = get_connection()

    playlists = conn.execute(
        """
        SELECT p.*
        FROM playlists p
        INNER JOIN playlist_musicas pm
            ON p.id = pm.playlist_id
        WHERE pm.musica_id = ?
        """,
        (musica_id,)
    ).fetchall()

    conn.close()
    return [dict(p) for p in playlists]
