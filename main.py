"""
Treinador de Entrevista com Gemini
==================================

Simulador de entrevista que roda no terminal. A IA faz o papel de recrutadora,
faz perguntas (por texto e por voz) e dá feedback nas suas respostas para você
chegar afiado(a) na entrevista real.

Como usar:
    1. pip install -r requirements.txt
    2. copie .env.example para .env e coloque sua GEMINI_API_KEY
    3. python main.py
"""

from __future__ import annotations

import sys

from dotenv import load_dotenv

from src.coach import Treinador
from src.gemini_client import GeminiCoach
from src.tts import Voz

MENU = """
Comandos:
  [enter]        responder a pergunta atual
  /pergunta      pedir uma nova pergunta
  /perguntas     gerar um banco de perguntas a partir da vaga
  /vaga          colar/atualizar a descrição da vaga
  /voz           ligar/desligar a voz
  /ajuda         mostrar este menu
  /sair          encerrar
"""


def ler_bloco(prompt: str) -> str:
    """Lê várias linhas até uma linha vazia (bom para colar textos grandes)."""
    print(prompt + " (termine com uma linha vazia)")
    linhas: list[str] = []
    while True:
        try:
            linha = input()
        except EOFError:
            break
        if linha.strip() == "":
            break
        linhas.append(linha)
    return "\n".join(linhas).strip()


def main() -> None:
    load_dotenv()

    try:
        coach = GeminiCoach()
    except RuntimeError as e:
        print(f"\n⚠️  {e}\n")
        sys.exit(1)

    voz = Voz(ativa=True)
    treinador = Treinador(coach, voz)

    print("=" * 60)
    print("  🎯 Treinador de Entrevista (Gemini)")
    print("=" * 60)
    print(f"Modelo: {coach.model} | Voz: {'ligada' if voz.disponivel else 'indisponível'}")
    print(MENU)

    vaga = ler_bloco("\nCole a descrição da vaga (ou deixe vazio para pular):")
    if vaga:
        print("\nGerando perguntas prováveis para essa vaga...")
        treinador.gerar_perguntas(vaga)
    else:
        treinador.perguntar()

    while True:
        try:
            entrada = input("\n👤 Você (ou um comando): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAté a próxima! 👋")
            break

        if not entrada:
            continue

        cmd = entrada.lower()

        if cmd == "/sair":
            print("Bons treinos e boa sorte na entrevista! 👋")
            break
        elif cmd == "/ajuda":
            print(MENU)
        elif cmd == "/voz":
            voz.engine = None if voz.disponivel else Voz(ativa=True).engine
            print(f"Voz agora: {'ligada' if voz.disponivel else 'desligada'}")
        elif cmd == "/pergunta":
            treinador.perguntar(vaga)
        elif cmd == "/perguntas":
            if not vaga:
                print("Defina a vaga primeiro com /vaga.")
            else:
                treinador.gerar_perguntas(vaga)
        elif cmd == "/vaga":
            nova = ler_bloco("Cole a descrição da vaga:")
            if nova:
                vaga = nova
                print("Vaga atualizada. ✅")
        else:
            # Qualquer outro texto é tratado como resposta do candidato.
            treinador.avaliar(entrada)


if __name__ == "__main__":
    main()
