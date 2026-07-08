"""
Voz (Text-to-Speech) 100% local.

Usa o pyttsx3, que fala offline usando o motor de voz do próprio sistema
operacional (SAPI5 no Windows, NSSpeechSynthesizer no macOS, eSpeak no Linux).
Nenhum áudio é enviado para a internet.

Se o TTS não estiver disponível na máquina (falta de motor de voz, ambiente sem
áudio etc.), o programa continua funcionando só com texto.
"""

from __future__ import annotations


class Voz:
    def __init__(self, ativa: bool = True, velocidade: int = 175):
        self.engine = None
        if not ativa:
            return
        try:
            import pyttsx3

            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", velocidade)
            # Tenta escolher uma voz em português, se existir no sistema.
            for voz in self.engine.getProperty("voices"):
                nome = (getattr(voz, "name", "") or "").lower()
                idiomas = " ".join(
                    str(x) for x in (getattr(voz, "languages", []) or [])
                ).lower()
                if "portug" in nome or "pt" in idiomas or "brazil" in nome:
                    self.engine.setProperty("voice", voz.id)
                    break
        except Exception as e:  # noqa: BLE001
            print(f"[voz desativada: {e}]")
            self.engine = None

    @property
    def disponivel(self) -> bool:
        return self.engine is not None

    def falar(self, texto: str) -> None:
        if not self.engine or not texto:
            return
        try:
            self.engine.say(texto)
            self.engine.runAndWait()
        except Exception as e:  # noqa: BLE001
            print(f"[erro ao falar: {e}]")
