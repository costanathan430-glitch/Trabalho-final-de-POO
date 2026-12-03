# Trabalho-final-de-POO-GERENCIAMENTO-DE-BIBLIOTECA

Sistema de Gerenciamento de Biblioteca
Projeto desenvolvido em Python para gerenciar uma biblioteca com acervo de livros fixo, com cadastro de usuario e controle de emprestimo e calculo de devolução incluindo atrasos, com persistencia de dados em arquivo JSON.

Funcionalidades:

-Registro Manual da Data: para melhor aproveitamento de todas funcionalidades, o registro antes de entrar no sistema é pedido que registre a data de acesso, para que possa ser calculado o necessario.

-Consulta de acervo: exibe todos os livros, com titulo, nome do autor, data de publicação e ISBN que é o numero de registro do livro, neste caso foi usado numeros ficticios.

-Cadastro do Usuário: registra o nome de novos leitores no sistema com normalização de nomes e prevenção de duplicação.

-Emprestimo de Livros: Registra a devolução, atualiza o estoque e impede emprestimos simultaneos do mesmo livro para o mesmo usuario.

-Devolução de livros: Resgistra a devolução, atualiza o estoque disponivel e informa automaticamente caso haja atraso.

-Controle de Atrasos e Emprestimos: permite consultar os livros ativos e em atraso de um usuário especifico com base na data simulada do sistema.

-Busca de Livros: Pesquisar titulos por parte do nome do livro ou autor

-Persistencia de Estado: Salvamento das alterações (usuario, estoque e historico de emprestimos) dados_biblioteca.json, mas tambem é utilizado o metodo de salvamento em arquivo txt para a data na abertura da biblioteca.




Requisitos e Execução

-Python 3.9 ou superior(utiliza apenas bibliotecas nativas: os, json, random, datetime e typing).

Como executar:
-baixe os arquivos do projeto presentes no repositorio github mantenha todos dentro da mesma pasta 
-abra o terminal na pasta do projeto
-Execute o arquivo principal main.py:
python main.py

Ao inicar, informe a data desejada, de preferencia a atual dd//mm/aaaa (a data informada não pode ser anterior a da ultima sessão)





Estrutura do Projeto:
├── main.py                  # Ponto de entrada do programa, interface CLI (menu) e controle de data
├── modelos.py               # Definição das classes de domínio: Livro e Emprestimo
├── biblioteca.py            # Definição da classe Biblioteca (regras de negócio e persistência JSON)
├── acervo.py                # Módulo responsável por gerar a lista inicial de livros (20 obras)
├── dados_biblioteca.json    # Arquivo gerado automaticamente para persistência do estado do sistema
└── data_biblioteca.txt      # Arquivo gerado automaticamente para armazenar a última data utilizada





Regras de Negocios Implementadas:

-Prazo de Emprestimo de 7 dias corridos.

-Bloqueio de duplicidade: Um usuario não poder pegar dois exemplares do mesmo livro simultaneamente enquanto o primeiro emprestimo estive ativo;

-Validação do Estoque: Emprestimos só são permitidos se a quantidade_disponivel > 0;

-Consistencia Temporal: O sistema impede retroceder a data registrada em relação ao ultimo acesso que esta salvo em data_biblioteca.txt.





Utilização de IA generativa(LLM):
-Estudo do conteudo;
-Tirar duvidas;
-Indicação de bugs e como resolver;
-Para produção conjunta do Diagrama de Classes;







Integrantes da Equipe:
-Luiza Cozza
-Nathan Costa







