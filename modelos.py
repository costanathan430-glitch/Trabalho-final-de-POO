from datetime import date, timedelta
from typing import Optional


class Livro:
    def __init__(self, titulo: str, autor: str, isbn: str, ano: int, quantidade: int):
        if quantidade < 0:
            raise ValueError("A quantidade não pode ser negativa")
        self.titulo = titulo
        self.autor = autor
        self.isbn = isbn
        self.ano = ano
        self.quantidade_total = quantidade
        self.quantidade_disponivel = quantidade

    def __str__(self) -> str:
        return (
            f"'{self.titulo}' por {self.autor} ({self.ano}) - "
            f"ISBN {self.isbn} [disponíveis:{self.quantidade_disponivel}/{self.quantidade_total}]"
        )

    def __eq__(self, other) -> bool:
        if not isinstance(other, Livro):
            return False
        return self.isbn == other.isbn

    def __hash__(self) -> int:
        return hash(self.isbn)

    def pode_emprestar(self) -> bool:
        return self.quantidade_disponivel > 0

    def registrar_devolucao(self) -> None:
        if self.quantidade_disponivel >= self.quantidade_total:
            raise ValueError(f"Todos os exemplares de '{self.titulo}' já estão disponíveis.")
        self.quantidade_disponivel += 1


class Emprestimo:
    PRAZO_PADRAO_DIAS = 7

    def __init__(
        self,
        usuario: str,
        livro: Livro,
        data_emprestimo: date,
        prazo_dias: Optional[int] = None,
        descontar_estoque: bool = True,
    ):
        if prazo_dias is None:
            prazo_dias = self.PRAZO_PADRAO_DIAS
        if prazo_dias <= 0:
            raise ValueError("O prazo de empréstimo deve ser positivo.")
        if descontar_estoque and not livro.pode_emprestar():
            raise ValueError(f"O livro '{livro.titulo}' não está disponível para empréstimo.")

        self.usuario = usuario
        self.livro = livro
        self.data_emprestimo = data_emprestimo
        self.prazo_devolucao = data_emprestimo + timedelta(days=prazo_dias)
        self.data_devolucao: Optional[date] = None
        self.ativo = True

        if descontar_estoque:
            self.livro.quantidade_disponivel -= 1

    def esta_em_atraso(self, data_atual: date) -> bool:
        return self.ativo and data_atual > self.prazo_devolucao

    def dias_de_atraso(self, data_atual: date) -> int:
        if not self.esta_em_atraso(data_atual):
            return 0
        return (data_atual - self.prazo_devolucao).days

    def devolver(self, data_atual: date) -> None:
        if not self.ativo:
            raise ValueError("Este empréstimo já foi devolvido.")
        self.data_devolucao = data_atual
        self.ativo = False
        self.livro.registrar_devolucao()

    def __str__(self) -> str:
        status = "EMPRESTADO" if self.ativo else "DEVOLVIDO"
        texto = (
            f"{self.usuario}: '{self.livro.titulo}' - "
            f"emprestado em {self.data_emprestimo.strftime('%d/%m/%Y')}, "
            f"prazo até {self.prazo_devolucao.strftime('%d/%m/%Y')} "
            f"[{status}]"
        )
        if not self.ativo and self.data_devolucao is not None:
            texto += f" | devolvido em {self.data_devolucao.strftime('%d/%m/%Y')}"
        return texto