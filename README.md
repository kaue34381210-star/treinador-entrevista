# 🎯 Treinador de Entrevista com Gemini

> 🚧 **Em desenvolvimento** — este projeto ainda está sendo construído e pode
> passar por mudanças significativas.

Simulador de entrevista de emprego que roda no terminal. Uma IA (Google Gemini)
faz o papel de recrutadora: gera perguntas prováveis a partir da descrição da
vaga, faz perguntas **por texto e por voz**, e dá **feedback** nas suas respostas
para você chegar preparado(a) na entrevista real.

> **Importante:** esta é uma ferramenta de **treino/preparação**, para usar
> *antes* da entrevista. Ela não foi feita para gerar respostas para você ler ao
> vivo durante uma entrevista — isso costuma ser percebido pelo recrutador e te
> coloca numa vaga que talvez você não consiga sustentar. O objetivo aqui é te
> deixar genuinamente melhor: respostas que saem naturais e são *suas*.

## O que faz

- Gera um banco de perguntas prováveis a partir da descrição da vaga
- Conduz uma simulação, uma pergunta por vez
- Avalia suas respostas (pontos fortes, o que faltou, estrutura **STAR**) e mostra
  uma resposta-modelo para você estudar e adaptar
- Lê as perguntas em voz alta (TTS **local**, offline)

## Tudo local / seguro para repositório público

- A **chave da API nunca fica no código**: é lida do arquivo `.env`, que está no
  `.gitignore` e não vai para o Git.
- A **voz (TTS) roda offline** na sua máquina, sem enviar áudio para a internet.
- A única coisa que sai da máquina são os textos enviados à API do Gemini (é o que
  faz a IA funcionar). Se quiser 100% offline de verdade, dá para trocar por um
  modelo local (ex.: Ollama) — veja "Ideias".

## Instalação

```bash
git clone <url-do-seu-repo>
cd treinador-entrevista

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env           # e edite o .env com sua chave
```

Gere sua chave gratuita em: https://aistudio.google.com/app/apikey

No Linux, o TTS depende do `espeak`:

```bash
sudo apt install espeak
```

## Uso

Tem duas formas de usar:

### Interface gráfica (recomendado)

```bash
python app.py
```

No Windows, dê dois cliques em **`rodar_interface.cmd`**.

O painel tem uma barra no topo para a **descrição da vaga** (compartilhada) e
três abas:

- **Estudo** — cole/escolha uma pergunta e gere uma resposta-modelo (STAR) com
  pontos-chave; botão 🔊 para ouvir e um espaço para escrever a SUA versão.
- **Simulado por voz** — a treinadora te faz perguntas **falando em voz alta**,
  você responde (digitando ou por voz) e recebe **feedback STAR** na hora.
- **Flashcards** — gera um banco de perguntas prováveis da vaga; revele a
  resposta-modelo de cada uma e navegue entre elas para revisar.

#### Responder por voz (opcional, offline)

Por padrão você responde digitando. Para responder **falando** no simulado,
instale as dependências opcionais e um modelo de voz pt-BR (tudo local, nada
sai da máquina):

```bash
pip install vosk sounddevice
# baixe um modelo pt-BR em https://alphacephei.com/vosk/models
export VOSK_MODEL_PATH=/caminho/para/vosk-model-small-pt-0.3
```

Se não configurar, o botão de voz fica desativado e o resto funciona normal.

### Terminal

```bash
python main.py
```

Comandos dentro do programa:

| Comando      | O que faz                                        |
|--------------|--------------------------------------------------|
| `[enter]`    | envia o texto digitado como sua resposta         |
| `/pergunta`  | pede uma nova pergunta                           |
| `/perguntas` | gera um banco de perguntas a partir da vaga      |
| `/vaga`      | cola/atualiza a descrição da vaga                |
| `/voz`       | liga/desliga a voz                               |
| `/sair`      | encerra                                          |

## Estrutura

```
treinador-entrevista/
├── app.py                # interface gráfica (Tkinter) — 3 abas
├── main.py               # versão de terminal (CLI)
├── src/
│   ├── gemini_client.py  # conversa com o Gemini + system prompt de coach
│   ├── tts.py            # voz de saída, local (pyttsx3)
│   ├── stt.py            # voz de entrada, local e opcional (Vosk)
│   └── coach.py          # gera perguntas e conduz a simulação
├── instalar.cmd          # instalação automática (Windows)
├── rodar.cmd             # abre a versão de terminal (Windows)
├── rodar_interface.cmd   # abre a interface gráfica (Windows)
├── requirements.txt
├── .env.example
└── .gitignore
```

## Ideias para evoluir

- Entrada por voz (transcrição do áudio das suas respostas)
- Salvar sessões e acompanhar sua evolução ao longo do tempo
- Trocar o Gemini por um modelo local (Ollama) para ficar 100% offline
- Modos "entrevista técnica", "comportamental" e "case"

## Licença

MIT — fique à vontade para usar e adaptar.
