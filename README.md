# ⛩️ A Forja das Espadas Nichirin - Simulador de Concorrência

## 📜 Visão Geral do Projeto

    Este projeto, desenvolvido para a disciplina de Sistemas Operacionais II, é uma simulação de um sistema concorrente que utiliza múltiplos processos, memória compartilhada e mecanismos de sincronização (semáforos e locks).
    O cenário é inspirado no universo de Demon Slayer, onde Caçadores de Onis (processos produtores) deixam pedidos de forja em um vilarejo, e Ferreiros (processos consumidores) atendem a esses pedidos utilizando um número limitado de forjas. 
    A aplicação possui uma interface gráfica interativa desenvolvida em Python com a biblioteca Tkinter.

## ✨ Funcionalidades Principais

    Simulação em Tempo Real: Acompanhe o estado de cada forja (Livre, Pedido Pendente, Forjando) através de uma interface gráfica dinâmica.
    Concorrência Real: Cada caçador e ferreiro é um processo do sistema operacional (multiprocessing.Process), garantindo paralelismo verdadeiro.
    Sincronização Segura: Utiliza um padrão clássico Produtor-Consumidor com Locks e Semáforos para evitar condições de corrida e deadlocks.
    Lógica de Negócio Inteligente: Caçadores são entidades únicas e não podem fazer um novo pedido enquanto o anterior não for concluído. 
    O sistema gerencia a disponibilidade automaticamente.
    Interface Temática: A interface é personalizada com pixel arts dos personagens de Demon Slayer, criando uma experiência mais imersiva.
    
## 📸ScreenshotsForja VaziaForja em Operação

    [C:\Users\User\PycharmProjects\PythonProject2\DemonSlayer01.png]
    [C:\Users\User\PycharmProjects\PythonProject2\DemonSlayer02.png]
    Estado inicial do sistema.Caçadores deixaram pedidos e ferreiros estão trabalhando.
    🛠️ Tecnologias Utilizadas
    Linguagem: Python 3
    Concorrência: Biblioteca multiprocessing (Process, Array, Lock, Semaphore)
    Interface Gráfica: Biblioteca Tkinter (nativa do Python)Manipulação de Imagens: Biblioteca Pillow

# 🚀 Como Executar o Projeto1. 
    Pré-requisitos: Ter o Python 3 instalado.
    Ter a biblioteca Pillow instalada. Caso não tenha, instale com o comando:pip install Pillow
    2. Estrutura de Arquivos: Certifique-se de que a pasta assets está no mesmo diretório que o script forja_gui.py. 
    A pasta assets deve conter as imagens dos personagens em formato .png (ex: tanjiro.png) e o ícone da janela em formato .ico (icon.ico).
    3. Execução:Para iniciar a simulação, execute o script principal via terminal:python forja_gui.py
    A interface gráfica será iniciada e você poderá interagir com os botões para simular o funcionamento da forja.
    Observação: O relatório acadêmico completo deste projeto, com diagramas de arquitetura e análises detalhadas, está disponível no arquivo relatorio_final.pdf.


