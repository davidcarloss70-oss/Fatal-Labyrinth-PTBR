# Fatal Labyrinth PT-BR • Mega Drive

Prévia da tradução de [davidcarloss70-oss](https://github.com/davidcarloss70-oss), com assistência do OpenAI Codex na tradução, programação e testes.

[Baixar o patch IPS](Patches/Fatal-Labyrinth-PTBR.ips)

![Crédito](Testes/fc.png) ![Título](Testes/titulo.png)
![Masmorra](Testes/lab.png) ![Inventário](Testes/poder.png)

## Como jogar

Aplique o IPS à sua cópia limpa de Fatal Labyrinth (USA, Europe) de 128 KiB, CRC32 `5F0BD984`. O patch expande a ROM para 256 KiB para incluir o crédito antes da abertura. Inicie um novo jogo no emulador. O repositório não contém ROMs.

## Cobertura

O catálogo inclui diálogos da vila, nomes de itens e monstros, mensagens da masmorra, títulos de nível e cenas finais. A fonte de 8 × 8 pixels recebeu Á, À, Â, Ã, Ç, É, Ê, Í, Ó, Ô, Õ e Ú. As letras acentuadas ocupam posições de pontuação reservadas pelo compilador. Há abreviações, siglas e elementos gráficos originais. Os nomes da equipe original foram preservados. A revisão inclui as funções de produção e a despedida nos créditos finais.

O teste no Genesis Plus GX cobriu a tela de crédito, o título, a entrada na masmorra a consulta ao item equipado, duas páginas de diálogo na vila e o combate com um morcego. Falta validar todos os diálogos, combinações de itens, andares e finais numa partida completa. Relate cortes ou termos incorretos com uma captura e o andar em que ocorreram.

![Vila](Testes/fv18.png) ![Combate](Testes/golpe.png)

## Recompilar

Coloque a cópia original em `ROM/Fatal Labyrinth (USA, Europe).md`. Use Python 3.11 e execute na pasta do projeto.

```sh
python Ferramentas/compilar.py
python Testes/testar.py
```

O catálogo em `Textos/pt-BR.json` usa endereço hexadecimal, tamanho reservado e texto. A barra vertical separa entradas e a barra comum separa linhas. Mantenha a ordem, os separadores e os limites de cada bloco. O teste compara a aplicação independente do IPS com a compilação e verifica tamanho e checksum.
