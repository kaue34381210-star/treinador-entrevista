"""
Reconhecimento de voz (Speech-to-Text) 100% local e OPCIONAL.

Serve para você RESPONDER falando durante o simulado, em vez de digitar — um
treino mais próximo da entrevista real. Nada é enviado para a internet: a
transcrição roda offline com o Vosk.

É totalmente opcional. Se as bibliotecas (`vosk`, `sounddevice`) ou o modelo de
voz não estiverem instalados, o app continua funcionando normalmente só com
texto — igual ao que o `tts.py` faz com a voz de saída.

Como habilitar (offline, pt-BR):
    pip install vosk sounddevice
    # baixe um modelo pt-BR em https://alphacephei.com/vosk/models
    # (ex.: vosk-model-small-pt-0.3) e aponte a variável de ambiente:
    #   VOSK_MODEL_PATH=/caminho/para/vosk-model-small-pt-0.3
"""

from __future__ import annotations

import json
import os
import queue


class Ouvido:
    """Captura o microfone e transcreve a fala offline (Vosk).

    Uso:
        ouvido = Ouvido()
        if ouvido.disponivel:
            texto = ouvido.ouvir(segundos=20)
    """

    def __init__(self, taxa: int = 16000, modelo_path: str | None = None):
        self.taxa = taxa
        self._modelo = None
        self._sd = None
        self._erro: str | None = None

        modelo_path = modelo_path or os.environ.get("VOSK_MODEL_PATH")
        if not modelo_path:
            self._erro = (
                "modelo de voz não configurado (defina VOSK_MODEL_PATH ou instale "
                "vosk/sounddevice — veja src/stt.py)"
            )
            return

        try:
            import sounddevice as sd
            from vosk import Model

            if not os.path.isdir(modelo_path):
                self._erro = f"pasta do modelo Vosk não encontrada: {modelo_path}"
                return

            self._sd = sd
            self._modelo = Model(modelo_path)
        except Exception as e:  # noqa: BLE001
            self._erro = str(e)
            self._modelo = None

    @property
    def disponivel(self) -> bool:
        return self._modelo is not None and self._sd is not None

    @property
    def motivo_indisponivel(self) -> str | None:
        return self._erro

    def ouvir(self, segundos: int = 30, ao_parar=None) -> str:
        """Grava do microfone e devolve o texto reconhecido.

        Para quando detecta uma pausa longa (fim da fala) ou ao atingir o limite
        de `segundos`. `ao_parar`, se passado, deve ser uma função que retorna
        True para interromper a captura (ex.: usuário clicou em "parar").
        """
        if not self.disponivel:
            return ""

        from vosk import KaldiRecognizer

        rec = KaldiRecognizer(self._modelo, self.taxa)
        rec.SetWords(False)

        fila: queue.Queue[bytes] = queue.Queue()

        def _callback(indata, _frames, _time, status):  # noqa: ANN001
            if status:
                # sobrecarga/underrun do buffer — não fatal, apenas seguimos.
                pass
            fila.put(bytes(indata))

        partes: list[str] = []
        blocos_max = int(self.taxa / 8000 * segundos)  # ~limite de tempo
        try:
            with self._sd.RawInputStream(
                samplerate=self.taxa,
                blocksize=8000,
                dtype="int16",
                channels=1,
                callback=_callback,
            ):
                for _ in range(blocos_max):
                    if ao_parar is not None and ao_parar():
                        break
                    dados = fila.get()
                    if rec.AcceptWaveform(dados):
                        trecho = json.loads(rec.Result()).get("text", "")
                        if trecho:
                            partes.append(trecho)
        except Exception as e:  # noqa: BLE001
            self._erro = str(e)
            return " ".join(partes).strip()

        final = json.loads(rec.FinalResult()).get("text", "")
        if final:
            partes.append(final)
        return " ".join(p for p in partes if p).strip()
