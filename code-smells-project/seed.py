from database import get_db
from werkzeug.security import generate_password_hash
from errors import ApiError

PRODUCTS = [('Notebook Gamer', 'Notebook potente para jogos', 5999.99, 10, 'informatica'), ('Mouse Wireless', 'Mouse sem fio ergonômico', 89.9, 50, 'informatica'), ('Teclado Mecânico', 'Teclado mecânico RGB', 299.9, 30, 'informatica'), ("Monitor 27''", 'Monitor 27 polegadas 144hz', 1899.9, 15, 'informatica'), ('Headset Gamer', 'Headset com microfone', 199.9, 25, 'informatica'), ('Cadeira Gamer', 'Cadeira ergonômica', 1299.9, 8, 'moveis'), ('Webcam HD', 'Webcam 1080p', 249.9, 20, 'informatica'), ('Hub USB', 'Hub USB 3.0 7 portas', 79.9, 40, 'informatica'), ('SSD 1TB', 'SSD NVMe 1TB', 449.9, 35, 'informatica'), ('Camiseta Dev', 'Camiseta estampa código', 59.9, 100, 'vestuario')]


def seed_demo(password):
    if not isinstance(password, str) or not password:
        raise ApiError("Senha de demonstração obrigatória")
    with get_db() as connection:
        if connection.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] or connection.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]:
            raise ApiError("Seed requer banco vazio", 409)
        connection.executemany("INSERT INTO produtos(nome,descricao,preco,estoque,categoria) VALUES (?,?,?,?,?)", PRODUCTS)
        for name, email, kind in (("Admin", "admin@loja.com", "admin"), ("João Silva", "joao@email.com", "cliente"), ("Maria Santos", "maria@email.com", "cliente")):
            connection.execute("INSERT INTO usuarios(nome,email,senha,tipo) VALUES (?,?,?,?)", (name,email,generate_password_hash(password,method="scrypt"),kind))
