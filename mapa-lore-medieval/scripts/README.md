# Mapa de lore medieval: código de referência

Exemplo completo: "A jornada do Um Anel" (1920x1080, 30 fps, ~31 s), sobre um mapa da Terra-média desenhado em código
(gravura + aquarela). Feito com Python 3, numpy, opencv-python, Pillow e FFmpeg. As instruções completas estão no SKILL.md.

## Rodar
    py -3.12 -m venv .venv && .venv/Scripts/python -m pip install numpy opencv-python Pillow
    python tts.py lines.txt "0,2,4,5,6,7,8,9"   # voz provisória (ou coloque o vo.mp3 real e ajuste timing.py)
    python timing.py
    python atlas.py                             # mapa + prévia out_atlas_preview.png (apague atlas_cache/ ao mudar o mundo)
    python sheet.py 130,250,480 sheet.png       # confira quadros
    python render.py                            # -> out/map-story.mp4

Fontes em fonts/: Libre Caslon, Cinzel, Uncial Antiqua, Almendra, MedievalSharp, Pirata One (Google Fonts, OFL).
O mapa é uma interpretação própria da geografia descrita nos livros, não traçado de nenhum mapa oficial.
