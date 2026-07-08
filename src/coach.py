"""
Lógica do treinador de entrevista: gera perguntas a partir da vaga e conduz
a simulação, dando feedback nas respostas do candidato.
"""

from __future__ import annotations

from .gemini_client import GeminiCoach
from .tts import Voz


class Treinador:
    def __init__(self, coach: GeminiCoach, voz: Voz):
        self.coach = coach
        self.voz = voz

    def _responder(self, texto: str) -> str:
        """Mostra na tela e fala a resposta da IA."""
        print(f"\n🧑‍🏫 Treinadora:\n{texto}\n")
        self.voz.falar(texto)
        return texto

    def gerar_perguntas(self, descricao_vaga: str, quantidade: int = 8) -> str:
        prompt = (
            f"Aqui está a descrição de uma vaga:\n\n{descricao_vaga}\n\n"
            f"Liste {quantidade} perguntas prováveis que um recrutador faria "
            "nessa entrevista, misturando perguntas técnicas e comportamentais. "
            "Numere as perguntas. Não responda a elas ainda."
        )
        return self._responder(self.coach.send(prompt))

    def perguntar(self, contexto: str = "") -> str:
        prompt = "Me faça uma pergunta de entrevista para eu praticar agora."
        if contexto:
            prompt += f" Contexto/vaga: {contexto}"
        return self._responder(self.coach.send(prompt))

    def avaliar(self, resposta_candidato: str) -> str:
        prompt = (
            "Esta é a minha resposta à sua última pergunta. Avalie seguindo seu "
            "método (pontos fortes, o que faltou, estrutura STAR e uma resposta-"
            f"modelo para eu estudar):\n\n{resposta_candidato}"
        )
        return self._responder(self.coach.send(prompt))

    def livre(self, mensagem: str) -> str:
        return self._responder(self.coach.send(mensagem))
