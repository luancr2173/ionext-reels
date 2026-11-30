# Motor de Reels da IONEXT

Monta Reels 9:16 (1080x1920, 30 fps) a partir de um arquivo JSON: cenas animadas, trilha sintetizada (sem música de terceiros), efeitos sonoros, voz opcional e clipes de vídeo, como as cenas 3D feitas no Blender. Roda só com `python3` + Pillow + numpy + `ffmpeg` (scipy opcional), sem internet e sem créditos da ElevenLabs. Um Reel de 22 s leva cerca de 25 s para renderizar.

```
python3 motor/render.py spec.json --out reel.mp4 [--voz voz.mp3] [--stills pasta_conferencia]
```

A saída termina com um JSON: `video_seconds`, `lufs` (alvo −16) e `true_peak` (≤ −2). Com `--stills`, salva um quadro do meio de cada cena para conferir antes de publicar.

## Spec

```json
{
  "slug": "2026-12-04-tema",
  "tema": "noite",
  "music": {"style": "piano", "seed": 20261204},
  "scenes": [ ... ]
}
```

- `tema`: `noite` (azul-marinho), `preto`, `azul` (fundo azul da marca), `papel` (creme, destaque em itálico serifado), `branco` (destaque com marca-texto).
- `music.style`: `lofi`, `pop`, `piano`, `groove`, `ambient` ou `tropical`. `seed` muda o tom, o andamento e a progressão de acordes (use a data AAAAMMDD).
- Em todo texto, `**palavra**` vira destaque. A pontuação colada no destaque (`**avaliação**.`) fica junto.
- `dur` (segundos) é opcional em toda cena. Sem ele, a duração vem da fala `line` (2,5 palavras/s + 0,7 s, mínimo 2,4 s). Com `--voz`, as cenas se esticam para caber a fala inteira mais 1,3 s no fim.
- `line` é a frase falada naquela cena. Ela não aparece na tela, mas serve para gerar a voz e calcular a duração.

### Tipos de cena

| type | campos | uso |
|---|---|---|
| `video` | `clip` (caminho do mp4), `from` (s), `kicker`, `title`, `pos` (`top`/`bottom`), `text_at` (s), `ding_at` (s) | clipe de fundo (ex.: cena 3D). Sem `dur`, usa a duração do clipe; se a cena for mais longa que o clipe, segura o último quadro. `ding_at` toca o som de notificação. |
| `hook` / `statement` | `kicker`, `title`, `body`, `photo` (jpg local), `pos` (`top`/`center`/`bottom`), `big` | texto com revelação palavra a palavra. Com `photo`: foto em tela cheia com zoom lento e texto embaixo. `big` põe um número/palavra gigante e translúcido no fundo (ex.: o horário no molde relógio). |
| `frase` | `text`, `body`, `kicker` | uma frase grande e centralizada em tela cheia (molde "uma frase", mito entre aspas). |
| `chat` | `kicker`, `title`, `contact`, `status`, `messages: [{from: "cliente"/"agente", text, time, at}]` | conversa com bolhas entrando no tempo `at` (s desde o início da cena). Antes de cada mensagem do agente aparece "digitando…". |
| `list` | `kicker`, `title`, `items` (até 4) | itens com check entrando um a um. Use pouco (no máximo 1 a cada 3 Reels). |
| `cta` | `title`, `body`, `button`, `footer` | logo da IONEXT + frase + botão. Padrão do botão: "Entre em contato conosco". |

Exemplo completo: `exemplos/relogio_clinica_3d.json`.

## Cenas 3D (Blender)

`cenas3d/cena.py` monta no Blender (instalado com `pip install bpy`, sem interface) a recepção de clínica à noite: relógio 21:47, celular acendendo no balcão e câmera se aproximando. `cenas3d/tela.py` gera a imagem da tela do celular. O clipe pronto está em `clipes/recepcao_noite_3d.mp4`.

- Teste rápido de câmera: `python3 cenas3d/cena.py --frame 60 --pct 30 --samples 12` (8 s por quadro).
- Render final: em blocos de ~20 quadros (`--start/--end`, um quadro sim e outro não), em 50% com 12 amostras, ~20 s por quadro em CPU de 2 núcleos. Depois interpole para 30 fps e amplie com ffmpeg (`minterpolate` + `scale=1080:1920:flags=lanczos`).
- Sem placa de vídeo, o Eevee é mais lento que o Cycles: use Cycles.

Para variar, troque a mensagem em `tela.py` e o horário em `cena.py`.

## Voz

Com créditos da ElevenLabs, gere a fala (voz "Gabriel", `BECjFqjKpX1jVslC0trK`, modelo `eleven_multilingual_v2`) com todas as `line` juntas e passe o mp3 em `--voz`. O motor nivela a voz, abaixa a trilha embaixo da fala e normaliza o resultado em −16 LUFS.
