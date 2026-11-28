import os
from datetime import datetime
from acervo import criar_acervo_inicial
from biblioteca import Biblioteca


def ler_inteiro(mensagem):
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("[ERRO] Digite um número inteiro válido.")


def pedir_data(arquivo_data):
    data_anterior = None
    try:
        with open(arquivo_data, "r", encoding="utf-8") as f:
            conteudo = f.read().strip()
            if conteudo:
                data_anterior = datetime.strptime(conteudo, "%d/%m/%Y").date()
                print(f"Último início registrado: {data_anterior.strftime('%d/%m/%Y')}")
    except FileNotFoundError:
        print("Primeiro dia de uso (nenhuma data registrada ainda).")

    while True:
        entrada = input("Digite a data de hoje (dd/mm/aaaa): ").strip()
        try:
            data_nova = datetime.strptime(entrada, "%d/%m/%Y").date()
        except ValueError:
            print("[ERRO] Data inválida. Use o formato dd/mm/aaaa.")
            continue
        if data_anterior is not None and data_nova < data_anterior:
            print(
                f"[ERRO] A data não pode ser anterior a "
                f"{data_anterior.strftime('%d/%m/%Y')}."
            )
            continue
        break

    with open(arquivo_data, "w", encoding="utf-8") as f:
        f.write(data_nova.strftime("%d/%m/%Y"))
    return data_nova


def menu():
    pasta_base = os.path.dirname(os.path.abspath(__file__))
    arquivo_data = os.path.join(pasta_base, "data_biblioteca.txt")
    arquivo_estado = os.path.join(pasta_base, "dados_biblioteca.json")

    acervo_inicial = criar_acervo_inicial()
    data_hoje = pedir_data(arquivo_data)

    if hasattr(Biblioteca, "carregar_ou_criar"):
        bib = Biblioteca.carregar_ou_criar(acervo_inicial, data_hoje, arquivo=arquivo_estado)
    else:
        bib = Biblioteca(acervo_inicial, data_hoje)

    while True:
        print("\n" + "=" * 45)
        print("BIBLIOTECA")
        print("1 - Ver acervo")
        print("2 - Cadastrar usuário")
        print("3 - Pegar emprestado")
        print("4 - Devolver livro")
        print("5 - Ver livros em atraso")
        print("6 - Ver livros emprestados")
        print("7 - Pesquisar livro")
        print("0 - Sair")
        opcao = input("Escolha uma opção: ").strip()

        try:
            if opcao == "1":
                bib.exibir_acervo()
            elif opcao == "2":
                nome = input("Nome do usuário: ").strip()
                bib.cadastrar_usuario(nome)
                if hasattr(bib, "salvar_estado"):
                    bib.salvar_estado(arquivo_estado)
            elif opcao == "3":
                nome = input("Usuário: ").strip()
                livro = input("Livro desejado (título ou ISBN): ").strip()
                bib.emprestar_livro(nome, livro)
                if hasattr(bib, "salvar_estado"):
                    bib.salvar_estado(arquivo_estado)
            elif opcao == "4":
                nome = input("Usuário: ").strip()
                bib.exibir_emprestimos(nome)
                livro = input("Livro para devolver (título ou ISBN): ").strip()
                bib.devolver_livro(nome, livro)
                if hasattr(bib, "salvar_estado"):
                    bib.salvar_estado(arquivo_estado)
            elif opcao == "5":
                nome = input("Usuário: ").strip()
                bib.exibir_atrasos(nome)
            elif opcao == "6":
                nome = input("Usuário: ").strip()
                bib.exibir_emprestimos(nome)
            elif opcao == "7":
                termo = input("Digite parte do título, autor ou ISBN: ").strip()
                bib.buscar_livro(termo)
            elif opcao == "0":
                if hasattr(bib, "salvar_estado"):
                    bib.salvar_estado(arquivo_estado)
                print("Até logo!")
                break
            else:
                print("[ERRO] Opção inválida.")
        except Exception as erro:
            print(f"[ERRO] {erro}")


if __name__ == "__main__":
    menu()