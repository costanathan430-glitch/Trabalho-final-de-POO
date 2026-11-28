import json
import os
from datetime import date
from typing import List, Optional
from modelos import Livro, Emprestimo


class Biblioteca:

    def __init__(self, acervo: List[Livro], data_atual: date):
        self.acervo = acervo
        self.data_atual = data_atual
        self.usuarios = set()
        self.emprestimos: List[Emprestimo] = []

    def salvar_estado(self, arquivo: str = "dados_biblioteca.json"):
        dados = {
            "usuarios": sorted(self.usuarios),
            "acervo": [
                {
                    "titulo": livro.titulo,
                    "autor": livro.autor,
                    "isbn": livro.isbn,
                    "ano": livro.ano,
                    "quantidade_total": livro.quantidade_total,
                    "quantidade_disponivel": livro.quantidade_disponivel,
                }
                for livro in self.acervo
            ],
            "emprestimos": [
                {
                    "usuario": emp.usuario,
                    "isbn": emp.livro.isbn,
                    "data_emprestimo": emp.data_emprestimo.isoformat(),
                    "prazo_devolucao": emp.prazo_devolucao.isoformat(),
                    "data_devolucao": emp.data_devolucao.isoformat() if emp.data_devolucao else None,
                    "ativo": emp.ativo,
                }
                for emp in self.emprestimos
            ],
        }
        with open(arquivo, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)

    @classmethod
    def carregar_ou_criar(
        cls,
        acervo_inicial: List[Livro],
        data_atual: date,
        arquivo: str = "dados_biblioteca.json",
    ) -> "Biblioteca":
        if not os.path.exists(arquivo):
            bib = cls(acervo_inicial, data_atual)
            bib.salvar_estado(arquivo)
            return bib

        with open(arquivo, "r", encoding="utf-8") as f:
            dados = json.load(f)

        acervo_carregado: List[Livro] = []
        livros_por_isbn = {}
        for item in dados.get("acervo", []):
            livro = Livro(
                titulo=item["titulo"],
                autor=item["autor"],
                isbn=item["isbn"],
                ano=item["ano"],
                quantidade=item["quantidade_total"],
            )
            livro.quantidade_disponivel = item["quantidade_disponivel"]
            acervo_carregado.append(livro)
            livros_por_isbn[livro.isbn] = livro

        bib = cls(acervo_carregado, data_atual)
        bib.usuarios = set(dados.get("usuarios", []))

        for emp_data in dados.get("emprestimos", []):
            livro = livros_por_isbn.get(emp_data["isbn"])
            if livro is None:
                continue

            data_emp = date.fromisoformat(emp_data["data_emprestimo"])
            prazo_dev = date.fromisoformat(emp_data["prazo_devolucao"])
            prazo_dias = max(1, (prazo_dev - data_emp).days)

            emp = Emprestimo(
                usuario=emp_data["usuario"],
                livro=livro,
                data_emprestimo=data_emp,
                prazo_dias=prazo_dias,
                descontar_estoque=False,
            )
            emp.prazo_devolucao = prazo_dev
            emp.ativo = emp_data["ativo"]
            emp.data_devolucao = (
                date.fromisoformat(emp_data["data_devolucao"])
                if emp_data.get("data_devolucao")
                else None
            )
            bib.emprestimos.append(emp)

        return bib

    def exibir_acervo(self):
        print("\n" + "=" * 50)
        print("                 ACERVO DA BIBLIOTECA")
        print("=" * 50)
        if not self.acervo:
            print("O acervo está vazio no momento.")
            print("=" * 50)
            return
        for i, livro in enumerate(self.acervo, 1):
            print(f"{i:2d}. {livro}")
        print("=" * 50)

    def cadastrar_usuario(self, nome: str):
        nome_normalizado = nome.strip().title()
        if not nome_normalizado:
            print("Erro: O nome do usuário não pode ser vazio.")
            return
        if nome_normalizado in self.usuarios:
            print(f"Aviso: O usuário '{nome_normalizado}' já está cadastrado no sistema.")
            return
        self.usuarios.add(nome_normalizado)
        print(f"Sucesso: Usuário '{nome_normalizado}' cadastrado com sucesso!")

    def _buscar_livro_por_termo(self, termo: str) -> Optional[Livro]:
        termo_lower = termo.lower().strip()

        for livro in self.acervo:
            if termo_lower == livro.titulo.lower():
                return livro

        for livro in self.acervo:
            if termo_lower == livro.isbn.lower():
                return livro

        for livro in self.acervo:
            if termo_lower in livro.titulo.lower() or termo_lower in livro.autor.lower():
                return livro

        return None

    def emprestar_livro(self, nome: str, titulo_livro: str):
        nome_normalizado = nome.strip().title()
        if nome_normalizado not in self.usuarios:
            print(f"Erro: O usuário '{nome_normalizado}' não está cadastrado. Cadastre-o primeiro (Opção 2).")
            return

        livro = self._buscar_livro_por_termo(titulo_livro)
        if not livro:
            print(f"Erro: Livro '{titulo_livro}' não foi encontrado no acervo.")
            return

        if not livro.pode_emprestar():
            print(f"Erro: O livro '{livro.titulo}' está esgotado no momento (0 exemplares disponíveis).")
            return

        for emp in self.emprestimos:
            if (
                emp.ativo
                and emp.usuario.lower() == nome_normalizado.lower()
                and emp.livro == livro
            ):
                print(f"Erro: O usuário '{nome_normalizado}' já possui um exemplar ativo deste livro emprestado.")
                return

        try:
            novo_emprestimo = Emprestimo(nome_normalizado, livro, self.data_atual)
            self.emprestimos.append(novo_emprestimo)
            print("\n[EMPRÉSTIMO REALIZADO COM SUCESSO]")
            print(f"• Usuário: {nome_normalizado}")
            print(f"• Livro: '{livro.titulo}'")
            print(f"• Data do Empréstimo: {novo_emprestimo.data_emprestimo.strftime('%d/%m/%Y')}")
            print(f"• Prazo de Devolução: {novo_emprestimo.prazo_devolucao.strftime('%d/%m/%Y')}")
        except Exception as e:
            print(f"Erro ao processar o empréstimo: {e}")

    def devolver_livro(self, nome: str, titulo_livro: str):
        nome_normalizado = nome.strip().title()
        termo_lower = titulo_livro.lower().strip()
        emprestimo_alvo = None

        for emp in self.emprestimos:
            if emp.ativo and emp.usuario.lower() == nome_normalizado.lower():
                # Busca exata por ISBN ou título completo
                if termo_lower == emp.livro.isbn.lower() or termo_lower == emp.livro.titulo.lower():
                    emprestimo_alvo = emp
                    break

        if not emprestimo_alvo:
            print(f"Erro: Nenhum empréstimo ativo encontrado para '{titulo_livro}' em nome de '{nome_normalizado}'.")
            return

        try:
            atrasado = emprestimo_alvo.esta_em_atraso(self.data_atual)
            dias_atraso = emprestimo_alvo.dias_de_atraso(self.data_atual)
            emprestimo_alvo.devolver(self.data_atual)
            print("\n[DEVOLUÇÃO REGISTRADA COM SUCESSO]")
            print(f"• Livro: '{emprestimo_alvo.livro.titulo}'")
            print(f"• Usuário: {nome_normalizado}")
            if atrasado:
                print(f"• Status: Devolvido com ATRASO de {dias_atraso} dia(s).")
            else:
                print("• Status: Devolvido no prazo correto.")
        except Exception as e:
            print(f"Erro ao processar devolução: {e}")

    def exibir_atrasos(self, nome: str):
        nome_normalizado = nome.strip().title()
        atrasos = [
            emp
            for emp in self.emprestimos
            if emp.ativo
            and emp.usuario.lower() == nome_normalizado.lower()
            and emp.esta_em_atraso(self.data_atual)
        ]
        print(f"\n--- LIVROS EM ATRASO PARA: {nome_normalizado} ---")
        if not atrasos:
            print("Parabéns! Não há livros em atraso para este usuário.")
            print("-" * 45)
            return
        for emp in atrasos:
            dias = emp.dias_de_atraso(self.data_atual)
            print(f"• '{emp.livro.titulo}' | Vencimento: {emp.prazo_devolucao.strftime('%d/%m/%Y')} | Atraso: {dias} dia(s)")
        print("-" * 45)

    def exibir_emprestimos(self, nome: str):
        nome_normalizado = nome.strip().title()
        ativos = [
            emp
            for emp in self.emprestimos
            if emp.ativo and emp.usuario.lower() == nome_normalizado.lower()
        ]
        print(f"\n--- EMPRÉSTIMOS ATIVOS DE: {nome_normalizado} ---")
        if not ativos:
            print("Nenhum empréstimo ativo encontrado para este usuário.")
            print("-" * 45)
            return
        for emp in ativos:
            status_atraso = " (EM ATRASO!)" if emp.esta_em_atraso(self.data_atual) else ""
            print(
                f"• '{emp.livro.titulo}' (ISBN: {emp.livro.isbn}) | Retirada: {emp.data_emprestimo.strftime('%d/%m/%Y')} "
                f"| Prazo: {emp.prazo_devolucao.strftime('%d/%m/%Y')}{status_atraso}"
            )
        print("-" * 45)

    def buscar_livro(self, termo: str):
        termo_lower = termo.lower().strip()
        resultados = []
        for livro in self.acervo:
            if (
                termo_lower in livro.titulo.lower()
                or termo_lower in livro.autor.lower()
                or termo_lower == livro.isbn.lower()
            ):
                resultados.append(livro)
        print(f"\n--- RESULTADOS DA BUSCA PARA: '{termo}' ---")
        if not resultados:
            print("Nenhum livro encontrado com o termo informado.")
            print("-" * 45)
            return
        for i, livro in enumerate(resultados, 1):
            print(f"{i}. {livro}")
        print("-" * 45)