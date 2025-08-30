        from sqlmodel import create_engine, Session, SQLModel
        import os

        # --- CONFIGURAÇÃO DA BASE DE DADOS ---
        DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database.db")

        # O `connect_args` é específico para o SQLite e permite múltiplas threads.
        # Para o PostgreSQL, pode ser removido.
        engine = create_engine(DATABASE_URL, echo=True, connect_args={"check_same_thread": False})

        # Flag para garantir que as tabelas são criadas apenas uma vez.
        _tables_created = False

        def create_db_and_tables():
            """
            Cria todas as tabelas na base de dados se ainda não tiverem sido criadas.
            Esta função será chamada de forma "preguiçosa" pela primeira vez que uma sessão for pedida.
            """
            global _tables_created
            if not _tables_created:
                print("🚀 Creating database tables for the first time...")
                # Importe todos os seus modelos aqui para que o SQLModel os conheça.
                from . import models
                SQLModel.metadata.create_all(engine)
                _tables_created = True
                print("✅ Database tables created successfully.")

        def get_session():
            """
            Fornece uma sessão de base de dados.
            Chama a função de criação de tabelas na primeira vez que é executada.
            """
            create_db_and_tables() # A magia acontece aqui!
            with Session(engine) as session:
                yield session
