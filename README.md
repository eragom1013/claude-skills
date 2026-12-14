# Claude Skills

Skills para o Claude Code.

| Skill | O que faz |
|---|---|
| `mapa-lore-medieval` | Vídeo 1920x1080 de lore de fantasia sobre um mapa ilustrado (gravura + aquarela), com câmera, pergaminhos e capitulares sincronizados com a narração. |
| `map-story-collage` | Vídeo 1920x1080 em estilo colagem sobre um mapa de papel gravado, para histórias de história e geografia. |
| `scrolltide-ai-studio` | Sites com animação no scroll (scroll films, parallax, caminhos que se desenham). |

## Instalar

As skills ficam em `~/.claude/skills/<nome>/SKILL.md`.

Windows (PowerShell):

```powershell
git clone https://github.com/eragom1013/claude-skills $env:TEMP\claude-skills
New-Item -ItemType Directory -Force $HOME\.claude\skills | Out-Null
Copy-Item -Recurse -Force $env:TEMP\claude-skills\mapa-lore-medieval, $env:TEMP\claude-skills\map-story-collage, $env:TEMP\claude-skills\scrolltide-ai-studio $HOME\.claude\skills\
```

macOS / Linux:

```bash
git clone https://github.com/eragom1013/claude-skills /tmp/claude-skills
mkdir -p ~/.claude/skills
cp -r /tmp/claude-skills/{mapa-lore-medieval,map-story-collage,scrolltide-ai-studio} ~/.claude/skills/
```

Depois, reinicie o Claude Code. Para usar só uma skill, copie só a pasta dela.

## Fontes

As fontes em `mapa-lore-medieval/scripts/fonts/` vêm do Google Fonts e usam a SIL Open Font License 1.1 (https://openfontlicense.org).
