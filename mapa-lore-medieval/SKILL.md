---
name: mapa-lore-medieval
description: Transforma uma narração em vídeo 1920x1080 de lore de fantasia medieval sobre um mapa ilustrado (gravura + aquarela) de um mundo existente, como a Terra-média, com câmera voando entre lugares, pergaminhos, capitulares iluminadas, banderolas, figuras em gravura e tinta de pena. Use para vídeos do canal de lore de fantasia (Terra-média, e outros mundos como Westeros depois de criar o world.py deles).
---

# Mapa de lore medieval

O vídeo inteiro acontece sobre UM mapa ilustrado, desenhado em código: gravura em hachura, pintado em aquarela de mapa antigo. Uma câmera com keyframes voa entre os lugares, e pergaminhos, capitulares iluminadas, banderolas, figuras em gravura e traços de pena aparecem na palavra falada. Nada de modelo de imagem, foto ou vídeo de terceiros.

`scripts/` tem um exemplo completo e aprovado pelo usuário: "A jornada do Um Anel" (8 trechos, ~31 s). Copie a pasta para a pasta de trabalho e adapte. Não reescreva do zero. Copie a estrutura, não a história.

## 0. Direitos autorais (obrigatório)

O canal fala de mundos que não são do usuário (Tolkien, Martin). Pode: nomes, lugares, datas e eventos do lore, recontados com palavras próprias, e personagens como figuras genéricas com banderola de nome. Não pode:
- traçar ou imitar mapas oficiais (livros, filmes, abertura de série). O mapa em `world.py` é uma interpretação própria das posições relativas;
- rosto ou figurino de atores, imagens oficiais, trechos de filme, trilha sonora, logos ou a fonte oficial dos títulos;
- o "Olho" flamejante dos filmes ou outros designs icônicos das adaptações.

## 1. Entradas

- Tema: peça um ou sugira 3. Um bom tema é uma história que SE MOVE pelo mapa (uma jornada, uma guerra, a queda de um reino) com uma revelação final. Para cada sugestão: o gancho, os lugares e um título que esconde o final.
- Duração (curto 25-45 s por padrão, ou longo 2-4 min) e formato (16:9 por padrão, ou 9:16).
- Voz: o usuário envia um mp3 (gravação própria ou ElevenLabs). Sem voz, escreva o roteiro e pare. Para testar ritmo antes da voz real, use a voz provisória do Windows (`tts.py`) e avise que é provisória.

## 2. Pesquisa e roteiro

- Confira cada fato no cânone: os livros primeiro; Tolkien Gateway (tolkiengateway.net) e A Wiki of Ice and Fire (awoiaf.westeros.org) como apoio. Quando livro, filme e série divergem, siga os livros e diga isso no roteiro.
- Uma frase curta por trecho, com nomes e datas do lore (Terceira Era, T.E. 3019...). Sem frases com cara de IA: nada de "não é X, é Y", listas forçadas de três ou moral de uma linha.
- Mostre o roteiro com um trecho por linha, contagem de palavras, duração estimada, notas sobre divergências e as fontes. Espere a voz.

## 3. Preparação

Copie `scripts/` para a pasta de trabalho e coloque a voz lá como `vo.mp3`. As fontes já vêm em `scripts/fonts/` (Google Fonts, licença OFL). Neste PC o `python` do PATH não tem pip: crie um ambiente virtual com `py -3.12 -m venv .venv` e instale `numpy opencv-python Pillow` nele. Confira se o `ffmpeg` está instalado. Rode tudo com `PYTHONIOENCODING=utf-8` (há acentos nos nomes).

## 4. Arquivos

| Arquivo | O que faz | Mudar numa história nova |
|---|---|---|
| `world.py` | o mundo: costa, lagos, rios, cordilheiras, florestas, colinas, lugares desenhados (`SITES`), lava, navios, cartela, nomes no mapa | só para outro mundo ou para acrescentar lugares |
| `atlas.py` | desenha o mapa uma vez (gravura + aquarela) e guarda em `atlas_cache/` com 4 níveis | normalmente nada (novos tipos de lugar entram em `site()`) |
| `medieval.py` | pergaminho, banderola, capitular iluminada, moldura da tela, filtro de gravura das figuras | nada |
| `figures.py` | figuras desenhadas em código: anel, hobbit, mago, espada, fortaleza (inteira e destruída)... | acrescente as figuras da história |
| `lib.py` | paleta, papel envelhecido, tinta de pena, títulos iluminados (`ransom()`), texto | nada |
| `scene.py` | timing, `cue()`, peças, pergaminhos e banderolas | nada |
| `mapscene.py` | keyframes da câmera e todos os elementos de cada trecho | a história |
| `timing.py` | trechos de fala -> quadro de cada palavra (`timing.json`) | `SPANS`, `BEATS`, `DURATION` |
| `tts.py` | voz provisória do Windows: gera `vo.mp3` e imprime `SPANS` exatos | nada |
| `render.py` | 2 processos -> ffmpeg, efeitos sonoros, mixagem -> `out/map-story.mp4` | nada |
| `sheet.py` | folha de quadros para conferir: `python sheet.py 60,200,400 sheet.png` | nada |

## 5. Timing

1. Voz provisória: escreva uma fala por linha num `lines.txt` e rode `python tts.py lines.txt "0,2,4"` (linhas onde começa cada trecho). Cole a saída em `timing.py`.
2. Voz real: `ffmpeg -i vo.mp3 -af silencedetect=n=-35dB:d=0.15 -f null -`. Associe cada trecho de fala às palavras do roteiro à mão e deixe o `timing.py` distribuir as palavras por sílaba.
3. Cada deixa é `cue(trecho, "palavra", ±quadros)`. Acentos são ignorados na busca ("destruído" vira `"destruido"`). Palavras repetidas usam `nth=`.

## 6. O visual (aprovado pelo usuário: manter exatamente)

- **Nada moderno.** Sem bilhete de papel, etiqueta amarela, marcador, marca-texto, letra recortada de revista, pontilhado de impressão ou fundo escuro.
- **Paleta:** pergaminho #ECE2CC, tinta sépia #241C16, ouro velho #CE9A2A, vermelho rubrica #96261C e azul ultramarino #2E4276 só nas capitulares.
- **Mapa:** gravura em hachura com aquarela de mapa antigo.
  - Mar azulado, mais escuro junto à costa.
  - Montanhas em duas fileiras, com face de sombra hachurada e neve.
  - Florestas ilustradas: escuras na Floresta das Trevas, douradas em Lórien.
  - Lugares desenhados no lugar de pontinhos.
  - Mordor com montanhas negras, cinza em Gorgoroth, vulcão com lava e fumaça, e Barad-dûr enorme.
  - Cartela, escala em léguas, rosa dos ventos, navios e serpente.
- **Cartão do trecho, no canto superior esquerdo:** pergaminho enrolado, "CAPÍTULO I" em vermelho (Cinzel), a primeira letra como capitular iluminada e o resto escrito letra a letra (Almendra).
- **Nomes de lugares:** banderolas com pontas de rabo de andorinha (Cinzel).
- **Número grande e frase final:** título iluminado com capitular dourada e o resto em uncial vermelha, letra a letra (`ransom()`).
- **Notas de humor:** escritas à pena (Almendra itálico), curtas, opcionais.
- **Traços:** tinta de pena com espessura de pena caligráfica. Rotas tracejadas, sublinhados em vermelho, nunca marca-texto.
- **Figuras:** gravura em hachura, luz da esquerda, sem borda branca de recorte. Pessoas reais ou personagens são figuras genéricas com banderola de nome.
- **Tela:** moldura ornamental com cantos em losango, bordas de pergaminho queimado e manchas leves.
- **Animação:** de 2 em 2 quadros. Tudo treme ±1,5 px a cada 8 quadros. As peças entram com um carimbo leve (1,05 -> 0,99 -> 1,0), nunca com fade.
- **Pintura de região:** dourado (amigo) ou vermelho translúcido (inimigo), varrendo de sul para norte na palavra que nomeia a região.

## 7. Estrutura da história

1. **Gancho:** região de origem (zoom ~0,8), que pinta de dourado, e a era em título iluminado.
2. **Abertura:** vista geral (~0,29) com o arco tracejado até o vilão ou destino.
3. **Jornada:** trechos curtos, cada um num lugar, com zoom de 0,6 a 1,0 e uma peça e uma banderola por trecho.
4. **Clímax:** zoom no lugar decisivo.
5. **Desfecho:** volta para a vista geral, título iluminado no pergaminho de baixo e a figura do vilão derrotada.

Segure 1,3 s depois da última palavra. Vídeos longos repetem esse arco em capítulos (I, II, III...).

## 8. Loop de produção

1. Antes de renderizar, mostre uma tabela dos trechos (fala / lugar e zoom da câmera / o que entra em cada palavra) e espere o OK.
2. Edite `timing.py` e rode. Depois edite `mapscene.py`, e `figures.py` se precisar.
3. Se mudar `world.py` ou `atlas.py`, apague `atlas_cache/` (o mapa leva ~25 s para refazer).
4. Renderize de 10 a 12 quadros com `sheet.py` e OLHE. Corrija:
   - sobreposições e texto fora da tela;
   - cartões cobrindo a ação;
   - peça fora do quadro no zoom aberto;
   - borda do mapa aparecendo (o mapa vai de x -14 a 100).
5. `python render.py` (~5 min para 30 s). Faça uma folha de quadros do MP4 final e confira.
6. Envie o MP4 e a folha com uma legenda curta: resolução, fps, duração, áudio e se a voz é provisória.

## 9. Outro mundo (ex.: Westeros)

Copie `world.py` (ex.: `world_westeros.py`) com os mesmos nomes de variáveis e troque o `import world as WD` em `atlas.py` e `mapscene.py`. Desenhe a geografia como interpretação própria, nunca traçando o mapa oficial. Ajuste `X0..Y1` e `K` para o mapa ficar abaixo de ~50 MP.

## 10. Armadilhas

- O cartão do trecho ocupa o canto superior esquerdo. Enquadre a ação no centro e à direita.
- Dê um `until` a todo elemento, senão as banderolas de um trecho se acumulam no próximo.
- Uma peça presa ao mapa (`ll=` + `dx/dy` em pixels) muda de lugar na tela quando o zoom muda. Confira cada peça em todas as posições de câmera.
- Lugares em `SITES` abrem um espaço onde montanhas e árvores não entram. Se um pico sumir, é isso.
- Na vista geral, dx grande joga a peça para fora da tela.
- Cada nome, data e evento na tela precisa existir no cânone.
