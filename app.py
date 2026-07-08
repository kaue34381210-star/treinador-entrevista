"""
Painel de Preparação para Entrevista — interface gráfica (Tkinter).

Uma janela desktop para TREINAR *antes* da entrevista, organizada em 3 abas:

1. Estudo          — cole/escolha uma pergunta e gere uma resposta-modelo (STAR)
                     com pontos-chave para estudar e adaptar com os SEUS exemplos.
2. Simulado por voz — a treinadora te faz perguntas (falando em voz alta), você
                     responde (digitando ou por voz) e recebe feedback na hora.
3. Flashcards      — gera um banco de perguntas prováveis da vaga para você
                     revisar até dominar (revele a resposta-modelo de cada uma).

Tudo é preparação: o objetivo é você chegar afiado(a) e responder de forma
natural e *sua* na entrevista real — nunca ler resposta ao vivo.

Tkinter já vem com o Python, então não precisa instalar nada além do
requirements.txt (a voz de entrada é opcional — veja src/stt.py).

Rode com:  python app.py   (ou o arquivo rodar_interface.cmd)
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from dotenv import load_dotenv

from src.gemini_client import GeminiCoach
from src.stt import Ouvido
from src.tts import Voz


class App:
    def __init__(self, root: tk.Tk, coach: GeminiCoach, voz: Voz, ouvido: Ouvido):
        self.root = root
        self.coach = coach
        self.voz = voz
        self.ouvido = ouvido
        self.vaga = ""

        # Estado do simulado e dos flashcards.
        self._sim_iniciado = False
        self._flashcards: list[str] = []
        self._flash_idx = 0

        root.title("Painel de Preparação para Entrevista")
        root.geometry("1040x720")
        root.minsize(860, 600)

        self._montar_layout()

    # ================================================================= layout
    def _montar_layout(self) -> None:
        # ---- Barra superior compartilhada: descrição da vaga ----
        topo = ttk.LabelFrame(self.root, text="Descrição da vaga (compartilhada entre as abas)")
        topo.pack(fill="x", padx=10, pady=(10, 6))

        self.txt_vaga = scrolledtext.ScrolledText(topo, height=4, wrap="word")
        self.txt_vaga.pack(fill="x", padx=8, pady=8)
        self.txt_vaga.insert("1.0", "Cole aqui a descrição da vaga...")

        # ---- Notebook com as 3 abas ----
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=10, pady=6)

        self._aba_estudo(nb)
        self._aba_simulado(nb)
        self._aba_flashcards(nb)

        # ---- Rodapé: status ----
        self.status = ttk.Label(self.root, text="Pronto.", anchor="w")
        self.status.pack(fill="x", padx=12, pady=(0, 8))

    # ---------------------------------------------------------------- aba 1
    def _aba_estudo(self, nb: ttk.Notebook) -> None:
        aba = ttk.Frame(nb)
        nb.add(aba, text="  Estudo  ")

        cx_perg = ttk.LabelFrame(aba, text="Pergunta para estudar")
        cx_perg.pack(fill="x", padx=8, pady=(8, 4))
        self.est_pergunta = tk.Text(cx_perg, height=2, wrap="word")
        self.est_pergunta.pack(fill="x", padx=8, pady=8)

        barra = ttk.Frame(aba)
        barra.pack(fill="x", padx=8)
        self.est_btn = ttk.Button(
            barra, text="Gerar resposta-modelo (STAR)", command=self.on_estudo_gerar
        )
        self.est_btn.pack(side="left")
        ttk.Button(barra, text="🔊 Ouvir", command=self.on_estudo_ouvir).pack(
            side="left", padx=6
        )

        cx_modelo = ttk.LabelFrame(aba, text="Resposta-modelo (para estudar e adaptar)")
        cx_modelo.pack(fill="both", expand=True, padx=8, pady=(6, 4))
        self.est_modelo = scrolledtext.ScrolledText(cx_modelo, wrap="word", height=10)
        self.est_modelo.pack(fill="both", expand=True, padx=8, pady=8)

        cx_minha = ttk.LabelFrame(aba, text="Sua versão (escreva com os SEUS exemplos reais)")
        cx_minha.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.est_minha = scrolledtext.ScrolledText(cx_minha, wrap="word", height=6)
        self.est_minha.pack(fill="both", expand=True, padx=8, pady=8)

    # ---------------------------------------------------------------- aba 2
    def _aba_simulado(self, nb: ttk.Notebook) -> None:
        aba = ttk.Frame(nb)
        nb.add(aba, text="  Simulado por voz  ")

        topo = ttk.Frame(aba)
        topo.pack(fill="x", padx=8, pady=(8, 4))
        self.sim_btn_perg = ttk.Button(
            topo, text="Nova pergunta", command=self.on_sim_nova_pergunta
        )
        self.sim_btn_perg.pack(side="left")
        ttk.Button(topo, text="Reiniciar simulado", command=self.on_sim_reiniciar).pack(
            side="left", padx=6
        )
        self.sim_falar = tk.BooleanVar(value=self.voz.disponivel)
        ttk.Checkbutton(topo, text="Falar as perguntas", variable=self.sim_falar).pack(
            side="left", padx=6
        )

        cx_perg = ttk.LabelFrame(aba, text="Pergunta da treinadora")
        cx_perg.pack(fill="x", padx=8, pady=4)
        self.sim_pergunta = scrolledtext.ScrolledText(cx_perg, wrap="word", height=3)
        self.sim_pergunta.pack(fill="x", padx=8, pady=8)
        self.sim_pergunta.configure(state="disabled")

        cx_resp = ttk.LabelFrame(aba, text="Sua resposta")
        cx_resp.pack(fill="both", expand=True, padx=8, pady=4)
        self.sim_resposta = scrolledtext.ScrolledText(cx_resp, wrap="word", height=5)
        self.sim_resposta.pack(fill="both", expand=True, padx=8, pady=8)

        barra = ttk.Frame(aba)
        barra.pack(fill="x", padx=8)
        self.sim_btn_env = ttk.Button(
            barra, text="Enviar resposta", command=self.on_sim_enviar
        )
        self.sim_btn_env.pack(side="left")
        self.sim_btn_voz = ttk.Button(
            barra, text="🎤 Responder por voz", command=self.on_sim_responder_voz
        )
        self.sim_btn_voz.pack(side="left", padx=6)
        if not self.ouvido.disponivel:
            self.sim_btn_voz.config(state="disabled")
            dica = self.ouvido.motivo_indisponivel or "indisponível"
            ttk.Label(barra, text=f"(voz de entrada {dica})", foreground="#888").pack(
                side="left", padx=6
            )

        cx_fb = ttk.LabelFrame(aba, text="Feedback da treinadora")
        cx_fb.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        self.sim_feedback = scrolledtext.ScrolledText(cx_fb, wrap="word", height=8)
        self.sim_feedback.pack(fill="both", expand=True, padx=8, pady=8)

    # ---------------------------------------------------------------- aba 3
    def _aba_flashcards(self, nb: ttk.Notebook) -> None:
        aba = ttk.Frame(nb)
        nb.add(aba, text="  Flashcards  ")

        topo = ttk.Frame(aba)
        topo.pack(fill="x", padx=8, pady=(8, 4))
        self.fc_btn = ttk.Button(
            topo, text="Gerar flashcards da vaga", command=self.on_fc_gerar
        )
        self.fc_btn.pack(side="left")
        self.fc_contador = ttk.Label(topo, text="0 / 0")
        self.fc_contador.pack(side="right")

        cx_perg = ttk.LabelFrame(aba, text="Pergunta")
        cx_perg.pack(fill="both", expand=True, padx=8, pady=4)
        self.fc_pergunta = scrolledtext.ScrolledText(cx_perg, wrap="word", height=4)
        self.fc_pergunta.pack(fill="both", expand=True, padx=8, pady=8)
        self.fc_pergunta.configure(state="disabled")

        barra = ttk.Frame(aba)
        barra.pack(fill="x", padx=8)
        ttk.Button(barra, text="◀ Anterior", command=lambda: self.on_fc_navegar(-1)).pack(
            side="left"
        )
        self.fc_btn_revelar = ttk.Button(
            barra, text="Revelar resposta-modelo", command=self.on_fc_revelar
        )
        self.fc_btn_revelar.pack(side="left", padx=6)
        ttk.Button(barra, text="Próximo ▶", command=lambda: self.on_fc_navegar(1)).pack(
            side="left"
        )

        cx_resp = ttk.LabelFrame(aba, text="Resposta-modelo")
        cx_resp.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        self.fc_resposta = scrolledtext.ScrolledText(cx_resp, wrap="word", height=8)
        self.fc_resposta.pack(fill="both", expand=True, padx=8, pady=8)
        self.fc_resposta.configure(state="disabled")

    # ================================================================ helpers
    def _set_status(self, texto: str) -> None:
        self.status.config(text=texto)
        self.status.update_idletasks()

    def _ler_vaga(self) -> str:
        texto = self.txt_vaga.get("1.0", "end").strip()
        if texto and not texto.startswith("Cole aqui"):
            self.vaga = texto
        return self.vaga

    def _rodar_async(self, funcao, callback, *travar) -> None:
        """Executa uma chamada à API numa thread e devolve o resultado à UI."""
        for w in travar:
            w.config(state="disabled")

        def worker():
            try:
                resultado, erro = funcao(), None
            except Exception as e:  # noqa: BLE001
                resultado, erro = None, str(e)

            def concluir():
                for w in travar:
                    w.config(state="normal")
                callback(resultado, erro)

            self.root.after(0, concluir)

        threading.Thread(target=worker, daemon=True).start()

    def _falar(self, texto: str) -> None:
        """Fala em voz alta numa thread separada (não trava a UI)."""
        if not texto or not self.voz.disponivel:
            return
        threading.Thread(target=lambda: self.voz.falar(texto), daemon=True).start()

    @staticmethod
    def _set_text(widget, texto: str) -> None:
        estava = widget.cget("state")
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", texto or "")
        widget.configure(state=estava)

    # ============================================================== ações: aba 1
    def on_estudo_gerar(self) -> None:
        pergunta = self.est_pergunta.get("1.0", "end").strip()
        if not pergunta:
            messagebox.showinfo("Pergunta", "Digite ou cole uma pergunta.")
            return
        vaga = self._ler_vaga()
        self._set_status("Gerando resposta-modelo...")

        prompt = (
            (f"Contexto da vaga:\n{vaga}\n\n" if vaga else "")
            + f"Pergunta da entrevista:\n{pergunta}\n\n"
            "Escreva uma resposta-modelo usando o método STAR quando fizer sentido. "
            "Marque entre [colchetes] os pontos onde eu devo inserir meus exemplos e "
            "números reais. No fim, adicione 'Pontos-chave:' com 3 bullets curtos e "
            "2 dicas de como falar isso de forma natural, sem parecer decorado."
        )

        def feito(resultado, erro):
            if erro:
                self._set_status("Erro.")
                messagebox.showerror("Erro", erro)
                return
            self._set_text(self.est_modelo, resultado)
            self._set_status("Resposta-modelo pronta. Agora escreva a SUA versão.")

        self._rodar_async(lambda: self.coach.ask(prompt), feito, self.est_btn)

    def on_estudo_ouvir(self) -> None:
        texto = self.est_modelo.get("1.0", "end").strip()
        if not texto:
            return
        if not self.voz.disponivel:
            messagebox.showinfo("Voz", "A voz de saída não está disponível nesta máquina.")
            return
        self._falar(texto)

    # ============================================================== ações: aba 2
    def on_sim_nova_pergunta(self) -> None:
        vaga = self._ler_vaga()
        self._set_status("Preparando pergunta...")

        if not self._sim_iniciado:
            prompt = (
                "Vamos começar um simulado de entrevista. "
                + (f"A vaga é:\n{vaga}\n\n" if vaga else "")
                + "Me faça UMA pergunta de entrevista para eu praticar. "
                "Responda apenas com a pergunta, sem preâmbulo."
            )
        else:
            prompt = (
                "Me faça a PRÓXIMA pergunta de entrevista (uma só, sem repetir as "
                "anteriores). Responda apenas com a pergunta, sem preâmbulo."
            )

        def feito(resultado, erro):
            if erro:
                self._set_status("Erro.")
                messagebox.showerror("Erro", erro)
                return
            self._sim_iniciado = True
            self._set_text(self.sim_pergunta, resultado)
            self._set_status("Pergunta pronta. Responda por texto ou por voz.")
            if self.sim_falar.get():
                self._falar(resultado)

        self._rodar_async(lambda: self.coach.send(prompt), feito, self.sim_btn_perg)

    def on_sim_enviar(self) -> None:
        resposta = self.sim_resposta.get("1.0", "end").strip()
        if not resposta:
            messagebox.showinfo("Resposta", "Escreva (ou fale) sua resposta primeiro.")
            return
        self._set_status("Avaliando sua resposta...")

        prompt = (
            "Esta é a minha resposta à sua última pergunta. Avalie seguindo seu "
            "método (pontos fortes, o que faltou, estrutura STAR e uma resposta-"
            f"modelo curta para eu estudar):\n\n{resposta}"
        )

        def feito(resultado, erro):
            if erro:
                self._set_status("Erro.")
                messagebox.showerror("Erro", erro)
                return
            self._set_text(self.sim_feedback, resultado)
            self._set_status("Feedback pronto. Peça a próxima pergunta quando quiser.")
            if self.sim_falar.get():
                self._falar(resultado)

        self._rodar_async(lambda: self.coach.send(prompt), feito, self.sim_btn_env)

    def on_sim_responder_voz(self) -> None:
        if not self.ouvido.disponivel:
            return
        self._set_status("🎤 Ouvindo... fale sua resposta (pausa longa encerra).")
        self.sim_btn_voz.config(state="disabled", text="🎤 Ouvindo...")

        def feito(resultado, erro):
            self.sim_btn_voz.config(state="normal", text="🎤 Responder por voz")
            if erro:
                self._set_status("Erro na captura de voz.")
                messagebox.showerror("Voz", erro)
                return
            if resultado:
                self.sim_resposta.insert("end", (" " if self.sim_resposta.get("1.0", "end").strip() else "") + resultado)
                self._set_status("Transcrição adicionada. Revise e clique em Enviar resposta.")
            else:
                self._set_status("Não entendi o áudio. Tente de novo ou digite.")

        self._rodar_async(lambda: self.ouvido.ouvir(segundos=40), feito)

    def on_sim_reiniciar(self) -> None:
        self.coach.reset_chat()
        self._sim_iniciado = False
        self._set_text(self.sim_pergunta, "")
        self._set_text(self.sim_feedback, "")
        self.sim_resposta.delete("1.0", "end")
        self._set_status("Simulado reiniciado.")

    # ============================================================== ações: aba 3
    def on_fc_gerar(self) -> None:
        vaga = self._ler_vaga()
        if not vaga:
            messagebox.showinfo("Vaga", "Cole a descrição da vaga primeiro.")
            return
        self._set_status("Gerando flashcards...")

        prompt = (
            f"Vaga:\n{vaga}\n\n"
            "Liste 10 perguntas prováveis dessa entrevista (misturando técnicas e "
            "comportamentais). Responda APENAS com as perguntas, uma por linha, sem "
            "numeração e sem comentários."
        )

        def feito(resultado, erro):
            if erro:
                self._set_status("Erro.")
                messagebox.showerror("Erro", erro)
                return
            cards = [
                ln.strip(" -•\t")
                for ln in (resultado or "").splitlines()
                if ln.strip(" -•\t")
            ]
            if not cards:
                self._set_status("Nenhuma pergunta gerada.")
                return
            self._flashcards = cards
            self._flash_idx = 0
            self._mostrar_flashcard()
            self._set_status(f"{len(cards)} flashcards gerados.")

        self._rodar_async(lambda: self.coach.ask(prompt), feito, self.fc_btn)

    def _mostrar_flashcard(self) -> None:
        if not self._flashcards:
            self._set_text(self.fc_pergunta, "")
            self._set_text(self.fc_resposta, "")
            self.fc_contador.config(text="0 / 0")
            return
        self._set_text(self.fc_pergunta, self._flashcards[self._flash_idx])
        self._set_text(self.fc_resposta, "")
        self.fc_contador.config(text=f"{self._flash_idx + 1} / {len(self._flashcards)}")

    def on_fc_navegar(self, passo: int) -> None:
        if not self._flashcards:
            return
        self._flash_idx = (self._flash_idx + passo) % len(self._flashcards)
        self._mostrar_flashcard()

    def on_fc_revelar(self) -> None:
        if not self._flashcards:
            messagebox.showinfo("Flashcards", "Gere os flashcards da vaga primeiro.")
            return
        pergunta = self._flashcards[self._flash_idx]
        vaga = self._ler_vaga()
        self._set_status("Gerando resposta-modelo do flashcard...")

        prompt = (
            (f"Contexto da vaga:\n{vaga}\n\n" if vaga else "")
            + f"Pergunta:\n{pergunta}\n\n"
            "Dê uma resposta-modelo curta e objetiva (método STAR quando fizer "
            "sentido), em até 6 linhas, para eu estudar e adaptar com meus exemplos "
            "reais."
        )

        def feito(resultado, erro):
            if erro:
                self._set_status("Erro.")
                messagebox.showerror("Erro", erro)
                return
            self._set_text(self.fc_resposta, resultado)
            self._set_status("Resposta revelada. Estude e passe para a próxima.")

        self._rodar_async(lambda: self.coach.ask(prompt), feito, self.fc_btn_revelar)


def main() -> None:
    load_dotenv()
    try:
        coach = GeminiCoach()
    except RuntimeError as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Configuração", str(e))
        return

    voz = Voz(ativa=True)
    ouvido = Ouvido()

    root = tk.Tk()
    App(root, coach, voz, ouvido)
    root.mainloop()


if __name__ == "__main__":
    main()
