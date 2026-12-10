# Video Studio

Uma skill do Claude Code que dirige vídeos curtos verticais para TikTok, Reels e Shorts a partir de uma frase.
Ela escolhe um formato que funciona, escreve o gancho e o roteiro, gera a narração, as legendas animadas palavra
por palavra, os gráficos animados, a trilha e os efeitos sonoros, renderiza o vídeo e confere quadro a quadro.
Também edita vídeos que você gravou: corta os silêncios, passa para 9:16 e coloca legendas e elementos na tela.
Funciona em português e inglês.

> **Licença: uso livre, sem modificação.** Você pode instalar e usar a skill, inclusive para trabalho, e os
> vídeos que fizer são seus. Modificar, copiar para outro projeto, redistribuir ou apresentar como seu exige
> permissão por escrito do dono. Veja a [LICENSE](LICENSE). Sugestões e pedidos de permissão: abra uma issue.

## O que ela faz

| Etapa | Ferramenta | Onde roda |
|---|---|---|
| Formato e roteiro | 11 guias de formato (`formats/`) e referências de gancho e retenção | no assistente de IA |
| Narração | Kokoro-82M (Piper como reserva) | local, na GPU ou CPU |
| Legendas | faster-whisper `large-v3-turbo`, com tempo por palavra e grafia corrigida pelo roteiro | local |
| Trilha e efeitos | síntese procedural (`scripts/music.py`, `scripts/sfx.py`) | local |
| Animação e render | motor em Remotion com mais de 25 tipos de elemento (`engine/`) | local |
| Conferência | validação do layout, folhas de quadros e volume em -14 LUFS (`scripts/qa.py`, `scripts/finish.py`) | local |

Feita para caber em qualquer plano do Claude, não só no Max: o trabalho pesado roda no seu computador e não gasta tokens, e a skill não abre subagentes a menos que você peça. Não precisa de chave de API nem de serviço pago. Os modelos e o navegador headless são baixados uma vez das
fontes públicas listadas em `references/setup.md`.

## Formatos

talking-head-captions, tutorial-screen, storytime-pov, top-list, fact-bomb, myth-vs-fact, quiz-challenge,
ai-tool-demo, data-story, product-showcase e quote-motivational. Cada um tem guia, timeline de exemplo e
prévia (`formats/README.md`).

## Instalação

```bash
git clone https://github.com/FEJAPA/video-studio ~/.claude/skills/video-studio
```

Depois siga `references/setup.md` para criar o ambiente local (uma vez só). Numa sessão nova do Claude Code,
peça algo como "faz um reel sobre X" ou digite `/video-studio`.

## Requisitos

Node 18+, FFmpeg 6+, Python 3.12 (num venv próprio) e cerca de 7 GB de disco. GPU NVIDIA é opcional.
A instalação está em `references/setup.md`, e o passo a passo que o assistente segue está no `SKILL.md`.
