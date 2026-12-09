# Pacote leve para o Claude chat

O `wibx-presentations.skill` tem 554 arquivos e 15 MB descompactado; o upload do Claude Desktop
recusa zip com mais de 200 arquivos (relato no diagram-design #525, sem número oficial) e o
claude.ai pede descrição de até 200 caracteres (a atual tem 863).

Descartado: mover assets para outra pasta do repo. Quebra os caminhos relativos de SKILL.md,
`build.py` e da instalação local, e o chat continuaria sem eles.

- [x] `package_skill.py --chat`: zip com um `SKILL.md` que clona a skill do GitHub (sparse,
  fixado no SHA do `origin/main`) e passa para o `SKILL.md` completo.
  O que saiu: zip de 1 arquivo; bootstrap rodado em ambiente limpo (`env -i`), clone de 554
  arquivos no commit fixado; descrição acima de 200 caracteres falha.
- [x] README: como gerar e subir.
- [ ] Teste real no claude.ai: subir o zip, pedir um deck, ver o clone e o build.
