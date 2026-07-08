"""
Painel de Preparação para Entrevista — interface gráfica (Tkinter).

Uma janela desktop para você TREINAR antes da entrevista:
- cola a descrição da vaga e gera as perguntas prováveis;
- escolhe (ou digita) uma pergunta e gera uma resposta-modelo (método STAR);
- escreve a SUA versão da resposta, com seus exemplos reais, para fixar.

Tkinter já vem com o Python no Windows, então não precisa instalar nada além
das dependências do requirements.txt.

Rode com:  python app.py   (ou o arquivo rodar_interface.cmd)
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from dotenv import load_dotenv

from src.gemini_client import GeminiCoach


class App:
    def __init__(self, root: tk.Tk, coach: GeminiCoach):
        self.root = root
        self.coach = coach
        self.vaga = ""

        root.title("Painel de Preparação para Entrevista")
        root.geometry("1000x680")
        root.minsize(820, 560)

        self._montar_layout()

    # ------------------------------------------------------------------ UI
    def _montar_layout(self) -> None:
        # ---- Barra superior: descrição da vaga ----
        topo = ttk.LabelFrame(self.root, text="Descrição da vaga")
        topo.pack(fill="x", padx=10, pady=(10, 6))

        self.txt_vaga = scrolledtext.ScrolledText(topo, height=4, wrap="word")
        self.txt_vaga.pack(fill="x", padx=8, pady=8)
        self.txt_vaga.insert("1.0", "Cole aqui a descrição da vaga...")

        self.btn_perguntas = ttk.Button(
            topo, text="Gerar perguntas prováveis", command=self.on_gerar_perguntas
        )
        self.btn_perguntas.pack(anchor="e", padx=8, pady=(0, 8))

        # ---- Corpo: coluna esquerda (perguntas) + direita (respostas) ----
        corpo = ttk.Frame(self.root)
        corpo.pack(fill="both", expand=True, padx=10, pady=6)

        # Esquerda: lista de perguntas
        esq = ttk.LabelFrame(corpo, text="Perguntas prováveis (clique para usar)")
        esq.pack(side="left", fill="both", expand=False, padx=(0, 6))
        esq.configure(width=320)

        self.lista = tk.Listbox(esq, width=42, activestyle="dotbox")
        self.lista.pack(fill="both", expand=True, padx=8, pady=8)
        self.lista.bind("<<ListboxSelect>>", self.on_selecionar_pergunta)

        # Direita: pergunta atual + resposta-modelo + sua resposta
        dir_ = ttk.Frame(corpo)
        dir_.pack(side="left", fill="both", expand=True)

        cx_perg = ttk.LabelFrame(dir_, text="Pergunta")
        cx_perg.pack(fill="x")
        self.entry_pergunta = tk.Text(cx_perg, height=2, wrap="word")
        self.entry_pergunta.pack(fill="x", padx=8, pady=8)

        self.btn_responder = ttk.Button(
            dir_, text="Gerar resposta-modelo (STAR)", command=self.on_gerar_resposta
        )
        self.btn_responder.pack(anchor="e", pady=(4, 6))

        cx_modelo = ttk.LabelFrame(dir_, text="Resposta-modelo (para estudar)")
        cx_modelo.pack(fill="both", expand=True)
        self.txt_modelo = scrolledtext.ScrolledText(cx_modelo, wrap="word", height=10)
        self.txt_modelo.pack(fill="both", expand=True, padx=8, pady=8)

        cx_minha = ttk.LabelFrame(
            dir_, text="Sua versão (escreva com os SEUS exemplos reais)"
        )
        cx_minha.pack(fill="both", expand=True)
        self.txt_minha = scrolledtext.ScrolledText(cx_minha, wrap="word", height=6)
        self.txt_minha.pack(fill="both", expand=True, padx=8, pady=8)

        # ---- Rodapé: status ----
        self.status = ttk.Label(self.root, text="Pronto.", anchor="w")
        self.status.pack(fill="x", padx=12, pady=(0, 8))

    # -------------------------------------------------------------- helpers
    def _set_status(self, texto: str) -> None:
        self.status.config(text=texto)

    def _travar(self, travar: bool) -> None:
        estado = "disabled" if travar else "normal"
        self.btn_perguntas.config(state=estado)
        self.btn_responder.config(state=estado)

    def _rodar_async(self, funcao, callback) -> None:
        """Executa uma chamada à API numa thread e devolve o resultado à UI."""

        def worker():
            try:
                resultado = funcao()
                erro = None
            except Exception as e:  # noqa: BLE001
                resultado, erro = None, str(e)
            self.root.after(0, lambda: callback(resultado, erro))

        threading.Thread(target=worker, daemon=True).start()

    def _ler_vaga(self) -> str:
        texto = self.txt_vaga.get("1.0", "end").strip()
        if texto and not texto.startswith("Cole aqui"):
            self.vaga = texto
        return self.vaga

    # -------------------------------------------------------------- ações
    def on_gerar_perguntas(self) -> None:
        vaga = self._ler_vaga()
        if not vaga:
            messagebox.showinfo("Vaga", "Cole a descrição da vaga primeiro.")
            return

        self._travar(True)
        self._set_status("Gerando perguntas...")

        prompt = (
            f"Vaga:\n{vaga}\n\n"
            "Liste 10 perguntas prováveis dessa entrevista (técnicas e "
            "comportamentais). Responda APENAS com as perguntas, uma por linha, "
            "sem numeração e sem comentários."
        )

        def feito(resultado, erro):
            self._travar(False)
            if erro:
                self._set_status("Erro.")
                messagebox.showerror("Erro", erro)
                return
            self.lista.delete(0, "end")
            for linha in (resultado or "").splitlines():
                linha = linha.strip(" -•\t")
                if linha:
                    self.lista.insert("end", linha)
            self._set_status(f"{self.lista.size()} perguntas geradas.")

        self._rodar_async(lambda: self.coach.send(prompt), feito)

    def on_selecionar_pergunta(self, _event=None) -> None:
        sel = self.lista.curselection()
        if not sel:
            return
        pergunta = self.lista.get(sel[0])
        self.entry_pergunta.delete("1.0", "end")
        self.entry_pergunta.insert("1.0", pergunta)

    def on_gerar_resposta(self) -> None:
        pergunta = self.entry_pergunta.get("1.0", "end").strip()
        if not pergunta:
            messagebox.showinfo("Pergunta", "Digite ou escolha uma pergunta.")
            return

        vaga = self._ler_vaga()
        self._travar(True)
        self._set_status("Gerando resposta-modelo...")

        prompt = (
            (f"Contexto da vaga:\n{vaga}\n\n" if vaga else "")
            + f"Pergunta da entrevista:\n{pergunta}\n\n"
            "Escreva uma resposta-modelo usando o método STAR quando fizer "
            "sentido. Marque entre [colchetes] os pontos onde eu devo inserir "
            "meus exemplos e números reais. No fim, dê 2 dicas rápidas de como "
            "eu devo falar isso de forma natural, sem parecer decorado."
        )

        def feito(resultado, erro):
            self._travar(False)
            if erro:
                self._set_status("Erro.")
                messagebox.showerror("Erro", erro)
                return
            self.txt_modelo.delete("1.0", "end")
            self.txt_modelo.insert("1.0", resultado or "")
            self._set_status("Resposta-modelo pronta. Agora escreva a sua versão.")

        self._rodar_async(lambda: self.coach.send(prompt), feito)


def main() -> None:
    load_dotenv()
    try:
        coach = GeminiCoach()
    except RuntimeError as e:
        # Sem janela ainda: usa um messagebox mínimo.
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Configuração", str(e))
        return

    root = tk.Tk()
    App(root, coach)
    root.mainloop()


if __name__ == "__main__":
    main()
