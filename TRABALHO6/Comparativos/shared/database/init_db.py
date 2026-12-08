
from shared.database.models import create_tables


def initialize_database():
    create_tables()
    print("Banco de dados inicializado com sucesso!")
