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

O painel tem: campo para a descrição da vaga, botão para gerar as perguntas
prováveis, um campo onde você digita/cola a pergunta, um botão que gera a
resposta-modelo (STAR) para estudar e um espaço para você escrever a SUA versão
com seus exemplos reais.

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
├── gui.py                # interface gráfica (Tkinter)
├── main.py               # versão de terminal (CLI)
├── src/
│   ├── gemini_client.py  # conversa com o Gemini + system prompt de coach
│   ├── tts.py            # voz local (pyttsx3)
│   └── coach.py          # gera perguntas e conduz a simulação
├── instalar.cmd          # instalação automática (Windows)
├── rodar.cmd             # abre a versão de terminal (Windows)
├── painel.cmd            # abre a interface gráfica (Windows)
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
