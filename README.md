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
| Narração | VoxCPM2, com voz feminina e masculina ou a sua própria voz (Kokoro e Piper como reserva) | local, na GPU |
| Narração na nuvem (opcional) | mais de 100 vozes brasileiras do Gemini, com a sua própria chave de API (`scripts/gemini_voice.py`) | Google: o texto do roteiro é enviado |
| Material de tela | captura de sites e cenas desenhadas e animadas, com kit de movimento, câmera e desfoque real (`scripts/shot.mjs`, `scripts/lib/scene-kit.js`) | local |
| Vídeo gravado | corte de silêncios sem estalo, enquadramento vertical (centro escolhido, fundo desfocado ou duas pessoas empilhadas) e escolha de trechos de gravações longas (`scripts/cut_silences.py`); correção de luz e cor e leitura do ritmo de um vídeo de referência (`scripts/footage.py`) | local |
| Legendas | faster-whisper `large-v3-turbo`, com tempo por palavra e grafia corrigida pelo roteiro | local |
| Trilha e efeitos | síntese procedural, com espaço aberto na música só nas frequências da voz (`scripts/music.py`, `scripts/sfx.py`, `scripts/make_room.py`) e sons feitos para cada cena (`scripts/foley.py`) | local |
| Animação e render | motor em Remotion com mais de 25 tipos de elemento (`engine/`) | local |
| Conferência | cenas animadas vistas dez vezes por segundo em busca de texto cortado, coberto, apagado ou rápido demais (`scripts/scene_check.mjs`), validação do layout, quadros em volta de cada corte, folhas de quadros, volume em -14 LUFS, distância entre voz e música, imagem de capa, palavras que não dão para ouvir e sinais de vídeo feito em molde (`scripts/qa.py`, `scripts/finish.py`) | local |

Feita para caber em qualquer plano do Claude, não só no Max: o trabalho pesado roda no seu computador e não gasta tokens, e a skill não abre subagentes a menos que você peça. Não precisa de chave de API nem de serviço pago. Os modelos e o navegador headless são baixados uma vez das
fontes públicas listadas em `references/setup.md`.

## Formatos

talking-head-captions, tutorial-screen, storytime-pov, top-list, fact-bomb, myth-vs-fact, quiz-challenge,
ai-tool-demo, data-story, product-showcase e quote-motivational. Cada um tem guia, timeline de exemplo e
prévia (`formats/README.md`).

## Instalação

```bash
git clone https://github.com/FEJAPA/video-studio "$HOME/.claude/skills/video-studio"
```

Depois siga `references/setup.md` para criar o ambiente local (uma vez só). Numa sessão nova do Claude Code,
peça algo como "faz um reel sobre X" ou digite `/video-studio`.

## Requisitos

Node 22+, FFmpeg 7+, Python 3.12 (num venv próprio) e cerca de 14 GB de disco. Uma GPU NVIDIA com 8 GB ou mais
é recomendada para a voz natural; sem ela, a narração usa o Kokoro, que soa mais robótico em português.
A instalação está em `references/setup.md`, e o passo a passo que o assistente segue está no `SKILL.md`.
