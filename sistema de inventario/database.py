import sqlite3

DB_NAME = 'wms_logistica.db'

def conectar():
    return sqlite3.connect(DB_NAME)

def inicializar_banco():
    conn = conectar()
    cursor = conn.cursor()
    # Tabela de Produtos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_sku TEXT UNIQUE NOT NULL,
            nome TEXT NOT NULL
        )
    ''')
    # Tabela de Estoque
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS estoque (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL CHECK (quantidade >= 0),
            posicao_picking TEXT NOT NULL,
            FOREIGN KEY (produto_id) REFERENCES produtos (id)
        )
    ''')
    # Dados Iniciais
    produtos_teste = [('SKU001', 'CABO HDMI 2M'), ('SKU002', 'MOUSE SEM FIO'), ('1', 'TESTE')]
    cursor.executemany("INSERT OR IGNORE INTO produtos (codigo_sku, nome) VALUES (?, ?)", produtos_teste)
    conn.commit()
    conn.close()

def buscar_produto_por_sku(sku):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM produtos WHERE codigo_sku = ?", (sku,))
    res = cursor.fetchone()
    conn.close()
    return res

def salvar_produto(sku, nome):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO produtos (codigo_sku, nome) VALUES (?, ?)", (sku, nome))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def atualizar_ou_inserir_estoque(id_produto, qtd, posicao, operacao):
    """operacao: 'E' para somar, 'S' para subtrair"""
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, quantidade FROM estoque WHERE produto_id = ? AND posicao_picking = ?", (id_produto, posicao))
    item = cursor.fetchone()

    if operacao == 'E':
        if item:
            cursor.execute("UPDATE estoque SET quantidade = quantidade + ? WHERE id = ?", (qtd, item[0]))
        else:
            cursor.execute("INSERT INTO estoque (produto_id, quantidade, posicao_picking) VALUES (?, ?, ?)", (id_produto, qtd, posicao))
    elif operacao == 'S':
        if not item or item[1] < qtd:
            conn.close()
            return False, item[1] if item else 0
        cursor.execute("UPDATE estoque SET quantidade = quantidade - ? WHERE id = ?", (qtd, item[0]))
    
    conn.commit()
    conn.close()
    return True, 0

def obter_relatorio_estoque():
    conn = conectar()
    cursor = conn.cursor()
    query = '''
        SELECT p.codigo_sku, p.nome, e.quantidade, e.posicao_picking
        FROM estoque e
        JOIN produtos p ON e.produto_id = p.id
        WHERE e.quantidade > 0
    '''
    cursor.execute(query)
    resultados = cursor.fetchall()
    conn.close()
    return resultados