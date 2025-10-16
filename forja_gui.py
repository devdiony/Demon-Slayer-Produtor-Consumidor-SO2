"""
Disciplina: Sistemas Operacionais II.
Professor: Fernando Gonçalves Abadia.
Linguagem: Python.
Tema do Trabalho: Forja de espadas Nichirim - Demon Slayer.
Aluno: Diony Tarso Ferreira Filho.
"""

import multiprocessing
import time
import random
import ctypes
import tkinter as tk
from tkinter import font
from PIL import Image, ImageTk
import os

# --- Configuracoes Globais ---
NUM_FORJAS = 5
NOME_MAX_LEN = 30

# --- Nomes para mapear para os arquivos de imagem (AGORA SAO ENTIDADES UNICAS) ---
NOMES_CACADORES = ["Tanjiro", "Zenitsu", "Inosuke", "Kyojuro", "Gyomei"]
NOMES_FERREIROS = ["Haganezuka", "Kanamori", "Tecchin"]
NUM_CACADORES_UNICOS = len(NOMES_CACADORES)


# =============================================================================
# Funcoes auxiliares para manipular os buffers planos de nomes
# =============================================================================
def _slot_base(idx: int) -> int:
    return idx * NOME_MAX_LEN


def write_nome(buffer, idx: int, nome: str):
    b = nome.encode('utf-8')[:NOME_MAX_LEN]
    b = b.ljust(NOME_MAX_LEN, b'\x00')
    base = _slot_base(idx)
    buffer[base:base + NOME_MAX_LEN] = b


def read_nome(buffer, idx: int) -> str:
    base = _slot_base(idx)
    raw = bytes(buffer[base:base + NOME_MAX_LEN])
    raw = raw.split(b'\x00', 1)[0]
    return raw.decode('utf-8', errors='ignore')


def clear_nome(buffer, idx: int):
    base = _slot_base(idx)
    buffer[base:base + NOME_MAX_LEN] = b'\x00' * NOME_MAX_LEN


# =============================================================================
# LÓGICA DO PRODUTOR (CAÇADOR DE ONIS)
# =============================================================================
def cacador_chega(cacadores_status, forjas_estado, forjas_pedidos, lock, forjas_livres, pedidos_pendentes, nome_cacador,
                  cacador_idx, log_queue):
    log_queue.put(f"[CACADOR] {nome_cacador} chegou a vila.")
    forjas_livres.acquire()
    with lock:
        for i in range(NUM_FORJAS):
            if forjas_estado[i] == 0:  # ESTADO_LIVRE
                forjas_estado[i] = 1  # ESTADO_PEDIDO_PENDENTE
                write_nome(forjas_pedidos, i, nome_cacador)
                # O status do cacador ja foi marcado como ocupado pela GUI
                log_queue.put(f"[VILA] {nome_cacador} deixou um pedido na forja {i + 1}.")
                break
    pedidos_pendentes.release()


# =============================================================================
# LÓGICA DO CONSUMIDOR (FERREIRO)
# =============================================================================
def ferreiro_trabalha(cacadores_status, forjas_estado, forjas_pedidos, forjas_ferreiros, lock, forjas_livres,
                      pedidos_pendentes, ferreiro_id, log_queue):
    nome_ferreiro = f"{random.choice(NOMES_FERREIROS)} #{ferreiro_id}"
    log_queue.put(f"[FERREIRO] {nome_ferreiro} esta pronto para trabalhar.")

    while True:
        pedidos_pendentes.acquire()
        indice_forja = -1
        nome_cacador = ""
        with lock:
            for i in range(NUM_FORJAS):
                if forjas_estado[i] == 1:  # ESTADO_PEDIDO_PENDENTE
                    forjas_estado[i] = 2  # ESTADO_FORJANDO
                    nome_cacador = read_nome(forjas_pedidos, i)
                    write_nome(forjas_ferreiros, i, nome_ferreiro)
                    indice_forja = i
                    log_queue.put(f"[FORJA] {nome_ferreiro} pegou o pedido de {nome_cacador} na forja {i + 1}.")
                    break

        if indice_forja != -1:
            tempo_forja = random.uniform(4, 7)
            time.sleep(tempo_forja)
            with lock:
                # Libera o cacador para uma nova missao
                nome_cacador_base = nome_cacador.split(" #")[0]
                if nome_cacador_base in NOMES_CACADORES:
                    cacador_idx_finalizado = NOMES_CACADORES.index(nome_cacador_base)
                    cacadores_status[cacador_idx_finalizado] = 0  # Cacador disponivel

                # Libera a forja
                forjas_estado[indice_forja] = 0
                clear_nome(forjas_pedidos, indice_forja)
                clear_nome(forjas_ferreiros, indice_forja)
                log_queue.put(
                    f"[VILA] {nome_ferreiro} terminou a espada de {nome_cacador}. Forja {indice_forja + 1} livre.")
            forjas_livres.release()


# =============================================================================
# CLASSE DA INTERFACE GRÁFICA (GUI)
# =============================================================================
class ForjaApp:
    def __init__(self, root, cacadores_status, forjas_estado, forjas_pedidos, forjas_ferreiros, log_queue, lock,
                 forjas_livres, pedidos_pendentes):
        self.root = root
        self.cacadores_status = cacadores_status
        self.forjas_estado = forjas_estado
        self.forjas_pedidos = forjas_pedidos
        self.forjas_ferreiros = forjas_ferreiros
        self.log_queue = log_queue
        self.lock = lock
        self.forjas_livres = forjas_livres
        self.pedidos_pendentes = pedidos_pendentes
        self.processos = []
        self.ferreiro_counter = 0

        self.character_images = {}
        self.load_images()

        self.setup_ui()
        self.update_gui()

    def load_images(self):
        all_characters = NOMES_CACADORES + NOMES_FERREIROS
        assets_path = "assets"
        for name in all_characters:
            try:
                image_path = os.path.join(assets_path, f"{name.lower()}.png")
                original_image_cacador = Image.open(image_path)
                resized_image_cacador = original_image_cacador.resize((150, 150), Image.Resampling.LANCZOS)
                self.character_images[f"{name}_cacador"] = ImageTk.PhotoImage(resized_image_cacador)
                resized_image_ferreiro = original_image_cacador.resize((50, 50), Image.Resampling.LANCZOS)
                self.character_images[f"{name}_ferreiro"] = ImageTk.PhotoImage(resized_image_ferreiro)
            except Exception as e:
                print(f"Aviso: Nao foi possivel carregar a imagem para {name}: {e}")

    def setup_ui(self):
        self.root.title("Demon Slayer - Forja das Espadas Nichirin")
        try:
            icon_path = os.path.join("assets", "icon.ico")
            self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Aviso: Nao foi possivel carregar o icone da janela: {e}")

        self.root.geometry("900x750")
        self.root.configure(bg="#2E2E2E")
        default_font = font.nametofont("TkDefaultFont")
        default_font.configure(family="Segoe UI", size=10)

        control_frame = tk.Frame(self.root, bg="#3C3C3C", padx=10, pady=10)
        control_frame.pack(pady=10, padx=10, fill="x")
        self.btn_cacador = tk.Button(control_frame, text="Enviar Caçador Disponível", command=self.add_cacador,
                                     bg="#4CAF50", fg="white", font=("Segoe UI", 12, "bold"))
        self.btn_cacador.pack(side="left", padx=5)
        self.btn_ferreiro = tk.Button(control_frame, text="Contratar Ferreiro", command=self.add_ferreiro, bg="#2196F3",
                                      fg="white", font=("Segoe UI", 12, "bold"))
        self.btn_ferreiro.pack(side="left", padx=5)

        self.forjas_frame = tk.Frame(self.root, bg="#2E2E2E", padx=10, pady=10)
        self.forjas_frame.pack(pady=10, padx=10, fill="both", expand=True)

        self.forja_widgets = []
        for i in range(NUM_FORJAS):
            main_frame = tk.Frame(self.forjas_frame, bg="#555555", width=170, height=300, relief="sunken",
                                  borderwidth=2)
            main_frame.grid(row=0, column=i, padx=10, pady=10)
            main_frame.pack_propagate(False)

            label_titulo = tk.Label(main_frame, text=f"Forja {i + 1}", bg="#555555", fg="white",
                                    font=("Segoe UI", 12, "bold"))
            label_titulo.pack(pady=(5, 0))
            label_imagem_cacador = tk.Label(main_frame, bg="#555555")
            label_imagem_cacador.pack(pady=5, padx=5)
            label_imagem_ferreiro = tk.Label(main_frame, bg="#555555")
            label_imagem_ferreiro.pack(pady=2)
            label_status = tk.Label(main_frame, text="Livre", bg="#555555", fg="white", font=("Segoe UI", 8, "bold"),
                                    wraplength=160, justify="center")
            label_status.pack(pady=5, padx=5, expand=True, fill="both")

            self.forja_widgets.append({'frame': main_frame, 'titulo': label_titulo, 'img_cacador': label_imagem_cacador,
                                       'img_ferreiro': label_imagem_ferreiro, 'status': label_status})

        log_frame = tk.Frame(self.root, bg="#3C3C3C", padx=10, pady=10)
        log_frame.pack(pady=10, padx=10, fill="x")
        self.log_text = tk.Text(log_frame, height=10, bg="#1E1E1E", fg="#D4D4D4", state="disabled",
                                font=("Consolas", 9))
        self.log_text.pack(fill="both", expand=True)

    def add_cacador(self):
        cacador_encontrado = False
        with self.lock:  # Protege a leitura/escrita do status dos cacadores
            for i in range(NUM_CACADORES_UNICOS):
                if self.cacadores_status[i] == 0:  # 0 = disponivel
                    self.cacadores_status[i] = 1  # 1 = ocupado
                    nome_cacador = NOMES_CACADORES[i]
                    p = multiprocessing.Process(target=cacador_chega,
                                                args=(self.cacadores_status, self.forjas_estado, self.forjas_pedidos,
                                                      self.lock, self.forjas_livres, self.pedidos_pendentes,
                                                      nome_cacador, i, self.log_queue))
                    p.start()
                    self.processos.append(p)
                    cacador_encontrado = True
                    break
        if not cacador_encontrado:
            self.log_queue.put("[AVISO] Nenhum cacador disponivel no momento!")

    def add_ferreiro(self):
        self.ferreiro_counter += 1
        p = multiprocessing.Process(target=ferreiro_trabalha,
                                    args=(self.cacadores_status, self.forjas_estado, self.forjas_pedidos,
                                          self.forjas_ferreiros, self.lock, self.forjas_livres, self.pedidos_pendentes,
                                          self.ferreiro_counter, self.log_queue))
        p.start()
        self.processos.append(p)
        if self.ferreiro_counter >= 3:
            self.btn_ferreiro["state"] = "disabled"

    def update_gui(self):
        while not self.log_queue.empty():
            msg = self.log_queue.get_nowait()
            self.log_text.config(state="normal")
            self.log_text.insert(tk.END, msg + "\n")
            self.log_text.config(state="disabled")
            self.log_text.see(tk.END)

        # Verifica se ha cacadores disponiveis e atualiza o botao
        cacador_disponivel = False
        for i in range(NUM_CACADORES_UNICOS):
            if self.cacadores_status[i] == 0:
                cacador_disponivel = True
                break

        if cacador_disponivel:
            self.btn_cacador["state"] = "normal"
        else:
            self.btn_cacador["state"] = "disabled"

        for i in range(NUM_FORJAS):
            estado = self.forjas_estado[i]
            widgets = self.forja_widgets[i]

            for child in widgets['frame'].winfo_children():
                child.config(bg=widgets['frame'].cget("background"))

            if estado == 0:
                widgets['frame'].config(bg="#555555")
                widgets['status'].config(text="Livre")
                widgets['img_cacador'].config(image='')
                widgets['img_ferreiro'].config(image='')
            elif estado == 1:
                nome_completo = read_nome(self.forjas_pedidos, i)
                nome_base = nome_completo
                if " #" in nome_completo: nome_base = nome_completo.split(" #")[0]
                widgets['status'].config(text=f"Pedido Pendente\n({nome_completo})")
                if f"{nome_base}_cacador" in self.character_images:
                    widgets['img_cacador'].config(image=self.character_images[f"{nome_base}_cacador"])
                else:
                    widgets['img_cacador'].config(image='')
                widgets['img_ferreiro'].config(image='')
            elif estado == 2:
                nome_cacador_completo = read_nome(self.forjas_pedidos, i)
                nome_cacador_base = nome_cacador_completo.split(" #")[0]
                nome_ferreiro_completo = read_nome(self.forjas_ferreiros, i)
                nome_ferreiro_base = nome_ferreiro_completo.split(" #")[0]
                widgets['status'].config(text=f"Forjando Espada\n({nome_cacador_completo})")
                if f"{nome_cacador_base}_cacador" in self.character_images:
                    widgets['img_cacador'].config(image=self.character_images[f"{nome_cacador_base}_cacador"])
                else:
                    widgets['img_cacador'].config(image='')
                if f"{nome_ferreiro_base}_ferreiro" in self.character_images:
                    widgets['img_ferreiro'].config(image=self.character_images[f"{nome_ferreiro_base}_ferreiro"])
                else:
                    widgets['img_ferreiro'].config(image='')
        self.root.after(200, self.update_gui)

    def on_closing(self):
        print("Fechando a aplicacao...")
        for p in self.processos:
            if p.is_alive():
                p.terminate()
        self.root.destroy()


# =============================================================================
# PONTO DE ENTRADA PRINCIPAL
# =============================================================================
if __name__ == '__main__':
    multiprocessing.set_start_method('spawn')

    # A NOVA MEMORIA COMPARTILHADA PARA RASTREAR CACADORES UNICOS
    cacadores_status = multiprocessing.Array('i', [0] * NUM_CACADORES_UNICOS)

    forjas_estado = multiprocessing.Array('i', [0] * NUM_FORJAS)
    forjas_pedidos = multiprocessing.Array(ctypes.c_char, NUM_FORJAS * NOME_MAX_LEN, lock=True)
    forjas_ferreiros = multiprocessing.Array(ctypes.c_char, NUM_FORJAS * NOME_MAX_LEN, lock=True)

    lock = multiprocessing.Lock()
    forjas_livres = multiprocessing.Semaphore(NUM_FORJAS)
    pedidos_pendentes = multiprocessing.Semaphore(0)
    log_queue = multiprocessing.Queue()

    root = tk.Tk()
    app = ForjaApp(root, cacadores_status, forjas_estado, forjas_pedidos, forjas_ferreiros, log_queue, lock,
                   forjas_livres, pedidos_pendentes)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()