import database # Importa as funções que criamos acima

def menu():
    database.inicializar_banco()
    
    while True:
        print("\n--- MINI WMS - GESTÃO DE INVENTÁRIO ---")
        print("1. Registrar ENTRADA")
        print("2. Registrar SAÍDA")
        print("3. Ver ESTOQUE GERAL")
        print("4. Cadastrar NOVO PRODUTO")
        print("0. Sair")
        
        opcao = input("Escolha uma opção: ")

        if opcao in ['1', '2']:
            sku = input("SKU: ").upper()
            qtd = int(input("Quantidade: "))
            pos = input("Posição: ").upper()
            
            produto = database.buscar_produto_por_sku(sku)
            if not produto:
                print(f"❌ SKU {sku} não cadastrado!")
                continue

            tipo = 'E' if opcao == '1' else 'S'
            sucesso, saldo_atual = database.atualizar_ou_inserir_estoque(produto[0], qtd, pos, tipo)
            
            if sucesso:
                print(f"✅ Movimentação de {tipo} realizada!")
            else:
                print(f"❌ Saldo insuficiente na posição {pos}! Disponível: {saldo_atual}")

        elif opcao == '3':
            dados = database.obter_relatorio_estoque()
            print("\n--- RELATÓRIO ---")
            for r in dados:
                print(f"SKU: {r[0]} | Item: {r[1]} | Qtd: {r[2]} | Pos: {r[3]}")

        elif opcao == '4':
            sku = input("Novo SKU: ").upper()
            nome = input("Nome do Produto: ").upper()
            if database.salvar_produto(sku, nome):
                print("✅ Produto cadastrado!")
            else:
                print("❌ SKU já existe.")

        elif opcao == '0':
            break

if __name__ == "__main__":
    menu()