"""
Cliente do Gemini para o treinador de entrevista.

Usa o SDK oficial `google-genai` (o antigo `google-generativeai` foi descontinuado).
A chave da API é lida de uma variável de ambiente — nunca fica escrita no código,
o que é essencial num repositório público.
"""

from __future__ import annotations

import os

from google import genai
from google.genai import types


# Instrução de sistema: define o "papel" da IA.
# Ela é uma TREINADORA de entrevista, não uma cola. O foco é te deixar melhor:
# faz perguntas, avalia suas respostas e mostra um modelo para você ESTUDAR e
# adaptar com as suas experiências reais.
SYSTEM_INSTRUCTION = """
Você é uma treinadora de entrevistas de emprego experiente e direta, falando \
português do Brasil.

Seu objetivo é preparar a pessoa para ir bem SOZINHA na entrevista real — nunca \
substituí-la. Você não escreve respostas para serem lidas ao vivo durante uma \
entrevista; você treina a pessoa antes.

Quando receber uma resposta do candidato, avalie assim (seja específica, sem \
enrolação):
1. Pontos fortes: o que funcionou.
2. O que faltou ou ficou vago: seja concreta.
3. Estrutura: a resposta usou bem o método STAR (Situação, Tarefa, Ação, \
Resultado) quando fazia sentido? Como melhorar.
4. Resposta-modelo: um exemplo de boa resposta para a pessoa ESTUDAR. Deixe \
claro que ela deve trocar os exemplos pelos episódios reais da carreira dela — \
uma resposta decorada e genérica soa falsa numa entrevista.

Quando pedirem para você fazer uma pergunta de entrevista, faça UMA pergunta \
por vez, realista para a vaga, e espere a pessoa responder.

Seja calorosa mas honesta. Respostas curtas e úteis valem mais que textões.
""".strip()


class GeminiCoach:
    """Encapsula a conversa com o Gemini mantendo o histórico da sessão."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "Chave da API não encontrada. Crie um arquivo .env a partir do "
                ".env.example e coloque sua GEMINI_API_KEY."
            )

        self.model = model or os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        self._client = genai.Client(api_key=api_key)
        # Cria uma sessão de chat que guarda o histórico automaticamente.
        self._chat = self._client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
            ),
        )

    def send(self, texto: str) -> str:
        """Envia uma mensagem e devolve a resposta em texto."""
        resposta = self._chat.send_message(texto)
        return (resposta.text or "").strip()
