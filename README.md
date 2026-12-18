# Fatal Labyrinth PT-BR • Mega Drive

Prévia da tradução de [davidcarloss70-oss](https://github.com/davidcarloss70-oss), com assistência do OpenAI Codex na tradução, programação e testes.

[Baixar o patch IPS](Patches/Fatal-Labyrinth-PTBR.ips)

![Crédito](Testes/fc.png) ![Título](Testes/titulo.png)
![Masmorra](Testes/lab.png) ![Inventário](Testes/poder.png)

## Inventário

![Machado de guerra](Testes/armaPT.png) ![Cajado azul](Testes/cajadoPT.png)

O menu de ações usa uma lista contínua com os 91 itens e as cinco ações. A tradução monta os nomes em português tanto na mochila quanto nas mensagens de identificação. As capturas foram feitas no Genesis Plus GX com itens inseridos na memória para teste.

Aplique o IPS à ROM original. Para atualizar um mod, abra o projeto .flmod no editor atualizado e exporte de novo. Evite carregar um estado antigo com o menu já aberto.

## Editor de mods para Windows • versão 0.4

[Baixar FatalLabyrinthEditor.exe](https://github.com/davidcarloss70-oss/Fatal-Labyrinth-PTBR/raw/refs/heads/main/FatalLabyrinthEditor.exe) · [Exemplo com missões](Exemplos/O-Sino-da-Torre.flmod) · [Torre de Gelo](Exemplos/Torre-de-Gelo.flmod)

Abra o executável na pasta do projeto. Se precisar, selecione sua ROM limpa de 128 KiB (USA, Europe, CRC32 `5F0BD984`). A tradução já acompanha o editor. Para experimentar, use **Abrir** e escolha `Exemplos/O-Sino-da-Torre.flmod`. Escolha **Salvar como** para manter o exemplo intacto.

### As Duas Chaves

[Projeto editável](Exemplos/As-Duas-Chaves.flmod) · [Patch IPS](Patches/Mods/As-Duas-Chaves.ips)

![Abertura](Testes/chaves_titulo.png) ![Herói](Testes/chaves_heroi.png) ![Diário](Testes/chaves_missao.png)

Abra o projeto no editor e use **Salvar como** para criar sua própria aventura. Aplique o IPS diretamente à ROM original ou jogue o arquivo .bin exportado. Este exemplo usa 512 KiB, começa com 120 de vida e tem o herói de armadura azul. A tradução comum e os dois exemplos anteriores continuam com 256 KiB.

Na masmorra, abra o diário com **Start** e feche com **Start**. Ao reabrir, pressione **Esquerda + Start** para salvar a fonte ou **Direita + Start** para abrir o portão. No primeiro caminho, alcance o nível 2. No segundo, chegue ao segundo andar. Abra o diário para concluir a missão e torne a abri-lo para ler o desfecho.

![Escolha à esquerda](Testes/chaves_esq.png) ![Escolha à direita](Testes/chaves_dir.png)

### Salas e objetos

![Grade de salas](Testes/editor4-11.png)

Em **Mapas → Ordem dos mapas**, use 1 para fixar a sequência antes de posicionar itens e monstros. Em **Salas e objetos**, escolha o andar, selecione **Sala** e arraste um retângulo de pelo menos 2 × 2. Cada um dos 30 modelos aceita até oito salas extras conectadas ao mapa, com no máximo 890 casas de sala no total. O editor protege as salas originais, as bordas e as passagens especiais.

Selecione **Monstro** ou **Item** e clique em uma casa livre da sala. Os andares 1 a 29 permitem até cinco posições iniciais de cada tipo. Os monstros disponíveis dependem dos gráficos que o jogo carrega naquele andar. Eles podem sair da posição inicial durante o jogo. As posições manuais substituem parte da geração aleatória. O botão direito apaga um objeto ou uma sala extra. **Voltar** desfaz a última ação na grade antes de aplicar.

### Sprites

![Editor de blocos](Testes/editor4-12.png)

Escolha um dos 20 conjuntos gráficos e clique em um bloco de 8 × 8 pixels. Use o botão esquerdo para pintar, o direito para apagar e o central para copiar o índice de cor de um pixel. **Repor bloco** restaura somente o bloco selecionado. As cores mostradas são referências. A paleta da cena determina a cor real. Algumas criaturas compartilham o mesmo conjunto, e uma alteração pode afetar várias animações.

### Rotas e finais

![Rotas e destinos](Testes/editor4-13.png)

Crie as etapas em **Missões**. Em **Rotas e finais**, escreva até quatro finais com quatro linhas de até 20 caracteres cada. Selecione a etapa de origem, indique um destino para seguir diretamente ou defina dois destinos diferentes com nomes de até 22 caracteres para oferecer uma escolha. Cada destino pode ser uma etapa posterior ativa ou um dos finais preenchidos. A sequência original é usada quando não há rota personalizada.

O final selecionado aparece no diário e substitui o texto de despedida no encerramento da campanha. O jogador ainda precisa vencer a campanha normalmente para chegar aos créditos. Inicie um jogo novo após mudar a estrutura das missões.

![Final da fonte](Testes/chaves_final1.png) ![Final do portão](Testes/chaves_final2.png)

A verificação no Genesis Plus GX confirmou a nova sala, dois itens, dois monstros, a alteração do herói e os dois caminhos com comandos do controle. Para verificar os dois finais do diário, foram simulados o nível 2 e a chegada ao segundo andar. A despedida após o chefe e os demais andares ainda precisam de validação em uma campanha completa.

### Como identificar cada versão

O patch principal mantém a tradução comum, com 50 de vida inicial e a pausa simples. Para jogar um exemplo, aplique **apenas um** dos patches abaixo à ROM original em inglês. Também é possível abrir o projeto correspondente no editor e exportar sua própria versão.

| Aventura | Tela de título | Conversa na vila | Start na masmorra |
|---|---|---|---|
| [O Sino da Torre](Patches/Mods/O-Sino-da-Torre.ips) | ![O Sino da Torre](Testes/sinotitulo.png) | ![O sino da escola](Testes/sinovila.png) | Diário de quatro missões |
| [A Torre de Gelo](Patches/Mods/Torre-de-Gelo.ips) | ![A Torre de Gelo](Testes/gelotitulo.png) | ![Patinação no gelo](Testes/gelovila.png) | Pausa simples |

Os exemplos têm prólogos, 19 blocos de diálogo da vila e cinco blocos de cenas finais próprios. A interface e várias mensagens de combate são compartilhadas. A verificação no emulador incluiu a abertura, o título, duas páginas de diálogo do mesmo personagem e a pausa. As cenas finais ainda precisam ser conferidas em campanha.

Em **Prólogo → Nome do mod**, digite até 20 caracteres em uma linha. O nome aparece abaixo de APERTE START. Se o campo estiver vazio, um mod usa a primeira linha disponível do prólogo ou MOD. Uma exportação sem mudanças preserva a tradução comum. O editor avisa antes de gerar essa versão. O botão **Conferir ROM** compara um arquivo com o projeto aberto. Se você já tinha um projeto salvo, abra-o e exporte novamente para incorporar o título.

Para conferir uma versão nova, abra diretamente o arquivo .bin e inicie o jogo desde a abertura, sem carregar um estado antigo.

![Nome do mod e prévia](Testes/editor-title.png)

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

### Criar uma história com missões

![Editor de missões](Testes/editor-quest.png)

1. Abra [O Sino da Torre](Exemplos/O-Sino-da-Torre.flmod) e use **Salvar como**. Em **Missões**, escolha uma das oito etapas. O diário segue a ordem da lista e ignora etapas desligadas.
2. Escreva um título de até 32 caracteres e até quatro linhas de história com 32 caracteres cada. Escolha um objetivo e combine as condições desejadas. Use **Ver diário** para conferir as telas de objetivo e conclusão.
3. Defina experiência, força e cura. Os valores podem ser combinados ou deixados em zero. Cada etapa concede seu prêmio uma vez por partida. A força tem limite de 99. As regras de **Eventos** continuam independentes e podem conceder bônus em cada combate.
4. Em **Prólogo**, apresente a história e avise que Start abre o diário. Edite **Epílogo do diário** para escolher o texto exibido ao reabrir a pausa depois da última missão. A partida continua até o final normal do jogo.
5. Exporte, inicie uma partida nova e aperte **Start na masmorra**. O jogo mostra a missão ativa ou confirma a conclusão de uma etapa por vez. Pressione Start novamente para voltar ao jogo. O progresso fica na memória da partida e acompanha o save state. Use o mesmo mod ao carregar um estado.

| Objetivo | Quando a condição é conferida |
|---|---|
| Derrotar monstros | Cada vitória conta se o inimigo, andar, nível e equipamento coincidirem. Selecione qualquer monstro ou um tipo específico e de 1 a 9 vitórias. Abra o diário para receber o prêmio. |
| Chegar ao andar | Ao abrir o diário no andar escolhido ou acima dele. |
| Atingir nível | Ao abrir o diário no nível escolhido ou acima dele. |
| Equipar item | O personagem precisa estar usando o equipamento ao abrir o diário. |
| Possuir item | Basta ter o equipamento no inventário, equipado ou guardado. |

Os requisitos de andar e nível são mínimos. Nas outras modalidades, especificar um equipamento exige que ele esteja equipado. A seleção cobre os 46 equipamentos das quatro primeiras categorias. Os valores iniciais de andar e nível são 1. Confirme se o monstro ou item exigido pode aparecer na aventura antes de compartilhar o mod.

![Diário](Testes/sinopausa.png) ![Recompensa](Testes/qprize.png) ![Epílogo](Testes/qending.png)

**O Sino da Torre** tem quatro etapas. Derrote ASA, alcance o nível 2, equipe GELO e chegue ao segundo andar. O exemplo usa ordem fixa de mapas e um atalho no primeiro andar. O diário foi testado no Genesis Plus GX com partidas, estados salvos e simulação de condições do inventário e do segundo andar. Falta testar a campanha completa.

### Desenhar corredores

![Editor de corredores](Testes/editor-maps.png)

Em **Mapas**, escolha **Ordem dos mapas**. Com 0, o jogo sorteia os modelos como na versão original. Com 1, cada número corresponde ao andar. A ordem fixa facilita a criação de uma história ligada a um andar específico.

Escolha um dos 30 modelos. O botão esquerdo abre passagens e o direito apaga. As salas verdes e as bordas ficam bloqueadas. O editor impede aplicar um mapa que deixe trechos isolados. A validação verifica a conexão horizontal e vertical entre casas. Faça um teste no jogo para conferir escadas, itens e inimigos, cujas posições continuam sob controle do jogo.

Projetos da versão 0.1 continuam disponíveis. Sem missões ativas, a pausa original em português é preservada. A área do confronto final permanece protegida. É possível criar ramificações em Rotas e finais.

### Torre de Gelo

![Prólogo](Testes/gelointro.png) ![Herói](Testes/gelojogo.png)
![Equipamento](Testes/mod_item.png) ![Subida de nível](Testes/mod_vitoria.png)

O exemplo inicia com 125 de vida, força 15 e o equipamento GELO. No primeiro andar, vencer ASA FRIA concede 4 pontos de experiência mais 12 de bônus e cura o herói. No Genesis Plus GX, a primeira vitória levou o personagem ao segundo nível com 16 pontos acumulados. A campanha completa e todas as combinações de edição ainda não foram testadas.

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
