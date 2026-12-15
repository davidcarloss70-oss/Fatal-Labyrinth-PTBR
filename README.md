# Fatal Labyrinth PT-BR • Mega Drive

Prévia da tradução de [davidcarloss70-oss](https://github.com/davidcarloss70-oss), com assistência do OpenAI Codex na tradução, programação e testes.

[Baixar o patch IPS](Patches/Fatal-Labyrinth-PTBR.ips)

![Crédito](Testes/fc.png) ![Título](Testes/titulo.png)
![Masmorra](Testes/lab.png) ![Inventário](Testes/poder.png)

## Editor de mods para Windows • versão 0.1

[Baixar FatalLabyrinthEditor.exe](https://github.com/davidcarloss70-oss/Fatal-Labyrinth-PTBR/raw/refs/heads/main/FatalLabyrinthEditor.exe) · [Projeto de exemplo](Exemplos/Torre-de-Gelo.flmod)

Abra o executável na pasta do projeto. Se precisar, selecione sua ROM limpa de 128 KiB (USA, Europe, CRC32 `5F0BD984`). A tradução já acompanha o editor. Para experimentar, use **Abrir** e escolha `Exemplos/Torre-de-Gelo.flmod`. Escolha **Salvar como** para manter o exemplo intacto.

![Editor com uma regra de recompensa](Testes/editor.png)

1. Escolha uma seção à esquerda. O campo de busca filtra a seção. Um ponto marca entradas alteradas.
2. Digite o texto em português ou ajuste os valores. A prévia usa a fonte do jogo. O editor converte o texto em maiúsculas. Preserve as quebras internas e observe o espaço compartilhado no bloco. Aplique as alterações ou mude de entrada para confirmá-las.
3. Use **Salvar** para guardar as alterações em um arquivo `.flmod`. O projeto guarda apenas diferenças em relação a esta versão da tradução. **Restaurar entrada** recupera os valores da tradução. Ctrl+Z e Ctrl+Y percorrem as alterações durante a sessão.
4. **Exportar ROM + IPS** grava dois arquivos na pasta escolhida. Por padrão, o editor usa `Edicoes`. Inicie a ROM .bin em um novo jogo. Para distribuir o mod, compartilhe o IPS ou o projeto. O IPS contém tradução e mod juntos e deve ser aplicado à ROM limpa.

### O que pode ser editado

- **Prólogo** inclui até quatro cenas antes da abertura, depois dos créditos da tradução. Cada cena de até oito linhas de 28 caracteres dura 300 quadros.
- **Vila e final** altera as falas e a história dentro dos espaços originais.
- **Itens** permite renomear 91 itens e ajustar o poder base de 51 equipamentos. Os efeitos especiais seguem as regras do jogo.
- **Monstros** permite ajustar nome, vida, experiência e fator de combate de 37 tipos. Alguns encontros especiais podem alterar esses valores.
- **Herói e níveis** configura vida, força e equipamento inicial, os 17 títulos e os 16 limites de experiência. Para o equipamento inicial, use um número de 1 a 24 da seção Itens.
- **Eventos** reúne mensagens e três regras opcionais de recompensa. Cada regra vale a cada vitória sobre o monstro selecionado. Use andar 0 para todos e monstro 0 para desligar a regra. Os bônus se somam. A cura restaura a vida até o máximo anterior à subida de nível.
- **Menus e créditos** inclui comandos, cores de objetos, pausa e textos finais.
- **Fonte 8 × 8** permite desenhar cada letra com o botão esquerdo e apagar pixels com o direito. **Paleta** permite ajustar 64 cores da tabela associada à tela de títulos de nível. Confira o resultado no emulador.

O editor ainda não cria mapas, sprites, personagens, objetivos encadeados ou condições de vitória. A prévia de texto não simula os valores que o jogo insere durante a partida. Teste as mensagens longas, itens e alterações de dificuldade antes de distribuir um mod.

### Torre de Gelo

![Prólogo](Testes/mod_intro.png) ![Herói](Testes/mod_inicio.png)
![Equipamento](Testes/mod_item.png) ![Subida de nível](Testes/mod_vitoria.png)

O exemplo inicia com 125 de vida, força 15 e o equipamento GELO. No primeiro andar, vencer ASA concede 4 pontos de experiência mais 12 de bônus e cura o herói. No Genesis Plus GX, a primeira vitória levou o personagem ao segundo nível com 16 pontos acumulados. A campanha completa e todas as combinações de edição ainda não foram testadas.

### Executar pelo código-fonte

Com Python 3.11 e Tkinter, use `python Ferramentas/editor.py`. Para executar os testes ou recriar o programa no Windows com PyInstaller, use os comandos abaixo na raiz do projeto.

```sh
python Testes/editor_test.py
python -m PyInstaller --onefile --windowed --name FatalLabyrinthEditor --add-data "Textos/pt-BR.json;Textos" Ferramentas/editor.py
```

## Como jogar

Aplique o IPS à sua cópia limpa de Fatal Labyrinth (USA, Europe) de 128 KiB, CRC32 `5F0BD984`. O patch expande a ROM para 256 KiB para incluir o crédito antes da abertura. Inicie um novo jogo no emulador. O repositório não contém ROMs.

## Cobertura

O catálogo inclui diálogos da vila, nomes de itens e monstros, mensagens da masmorra, títulos de nível e cenas finais. A fonte de 8 × 8 pixels recebeu Á, À, Â, Ã, Ç, É, Ê, Í, Ó, Ô, Õ e Ú. As letras acentuadas ocupam posições de pontuação reservadas pelo compilador. Há abreviações, siglas e elementos gráficos originais. Os nomes da equipe original foram preservados. A pausa agora exibe PAUSA e a ação VESTE tem seu próprio terminador antes da cor RUBRO. A revisão inclui as funções de produção e a despedida nos créditos finais.

O teste no Genesis Plus GX cobriu a tela de crédito, o título, a entrada na masmorra, a consulta ao item equipado, duas páginas de diálogo na vila e o combate com um morcego. Falta validar todos os diálogos, combinações de itens, andares e finais numa partida completa. Relate cortes ou termos incorretos com uma captura e o andar em que ocorreram.

![Vila](Testes/fv18.png) ![Combate](Testes/golpe.png)

## Recompilar

Coloque a cópia original em `ROM/Fatal Labyrinth (USA, Europe).md`. Use Python 3.11 e execute na pasta do projeto.

```sh
python Ferramentas/compilar.py
python Testes/testar.py
```

O catálogo em `Textos/pt-BR.json` usa endereço hexadecimal, tamanho reservado e texto. A barra vertical separa entradas e a barra comum separa linhas. Mantenha a ordem, os separadores e os limites de cada bloco. O teste compara a aplicação independente do IPS com a compilação e verifica tamanho e checksum.
