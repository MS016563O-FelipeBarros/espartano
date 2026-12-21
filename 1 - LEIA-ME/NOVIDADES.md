# 🛡️ Espartano: novidades de cada versão

A versão mais nova fica no topo. Para começar, leia o [LEIA-ME](LEIA-ME.md).

## Novidades da 1.7.3: pacote pronto para o GitHub e instalação pelo Claude
- **CLAUDE - LEIA-ME PRIMEIRO.md** na raiz: o Claude lê, pergunta onde está o pacote, confere o Python e o Chrome,
  organiza a pasta, instala, cadastra as empresas e entrega dizendo que falta só a configuração inicial.
- **COMO INSTALAR - passo a passo.txt** na raiz, para quem instala sem o Claude.
- `python espartano.py configurar --pre`: cadastra empresas e leia-mes, mas deixa a configuração inicial da tela
  (conta do Google, quem emite, autorização das IAs) para a pessoa.
- A instalação copia também a skill do validador (`emissao-nfse-whatsapp`) para o Claude.

## Novidades da 1.7.2: excluir empresa e procurador
- Ao excluir uma empresa, se o procurador dela não representar mais nenhuma empresa, o Espartano pergunta se remove o
  cadastro dele também (e a senha do gov.br guardada no Windows). Nada é removido sem você confirmar.

## Novidades da 1.7.1: documentação em dia
- LEIA-ME, treinamento do Claude e skill atualizados com Baixar notas, painel por período, autorização geral no
  primeiro acesso e as demonstrações do Treinamento. O programa é o mesmo da 1.7.0.

## Novidades da 1.7.0: central de treinamentos e autorização na primeira configuração
- **Central de treinamentos** (menu ☰ → Treinamento): cada passo a passo tem o botão **▶ Quer ver como faz?**. O mouse
  anda pela tela, mostra onde clicar e preenche com dados **inventados**: configurar, selecionar a empresa, cadastrar
  empresa, emitir uma nota, autorizar o Claude, cancelar nota e baixar notas. Dá para **pausar** (ou barra de espaço),
  mudar a **velocidade**, **rever** e **sair** (ou Esc). Nada é salvo, emitido, autorizado ou cancelado na
  demonstração: o mouse só aponta os botões finais e, ao sair, a tela volta como estava. Os dados reais da tela ficam
  borrados durante a demonstração.
- **Primeira configuração** ganhou o passo **Autorização das IAs** (opcional, dá para pular): autorização geral para
  todas as empresas, com quantidade e prazo, digitando AUTORIZO. Depois continua em Cadastros → Autorizações para IAs.

## Novidades da 1.6.4: conferência de períodos longos corrigida
- O filtro de datas do portal agora é lido do jeito certo (a lista filtrada, de 30 em 30 dias). Períodos de 60 dias
  ou mais são conferidos por inteiro, sem o aviso de "parcial".

## Novidades da 1.6.3: conferência de períodos longos e valor do mês inteiro
- **Conferência com o portal** de períodos maiores que 30 dias: o filtro do portal aceita no máximo 30 dias, então o
  Espartano consulta em janelas de 30 dias e soma tudo. Acaba o aviso de "conferência parcial".
- **Painel da tela inicial**: o card "Emitido no mês" ficou mais largo e a fonte se ajusta ao valor, que aparece
  inteiro até R$ 1 milhão ou mais.
- **Período do painel**: escolha ver as notas deste mês, dos últimos 30 ou 60 dias, deste ano ou de todo o período.
  Os cards (emitidas, canceladas, recebidas e valor emitido) seguem o período, e a escolha fica guardada.

## Novidades da 1.6.2: recebidas na conferência e notas canceladas no download
- **Conferência com o portal** agora usa o filtro de período do próprio portal, para Emitidas e Recebidas: o número de
  recebidas do portal aparece no relatório e a conferência vale para períodos maiores que 30 dias. Se o filtro não
  responder, volta para a lista padrão (últimos 30 dias) e avisa que a conferência foi parcial.
- **Download de nota cancelada**: o arquivo sai com "CANCELADA" no nome e vem junto o XML do evento de cancelamento.

## Novidades da 1.6.1: correções do cancelamento e do Baixar notas
- **Cancelar nota** voltou a funcionar: a janela de cancelamento do portal abre com a caixa de motivo escondida (campo
  "chosen"), e o Espartano achava que a janela não tinha aberto.
- **Ocupado entre processos**: enquanto a tela cancela, confere ou aprende, `python espartano.py status` (e o Claude)
  veem que o Espartano está ocupado.
- **PDF (DANFSe)**: o portal só entrega o PDF depois do "não sou robô", e o app Baixar NFS-e guarda só o XML. O
  Espartano não tenta mais baixar o PDF sozinho: gere no app (Zip > PDF/DANFSe) ou baixe no portal.
- **Cancelamentos** lidos pelos eventos do app (`Eventos\<chave>101101001.xml`).
- **Conferência com o portal**: sem filtro, o portal lista só os últimos 30 dias; a conferência avisa quando o período
  é maior (conferência parcial).

## Novidades da 1.6.0: Baixar notas e painel de notas
- **📥 Baixar notas** (menu, logo abaixo de Cancelar nota): escolha **Emitidas, Recebidas, Intermediadas** ou todas;
  **situação** (todas, só regulares, canceladas/substituídas); **período** (últimos 3, 7, 30 ou 60 dias, um mês, um ano
  ou personalizado). **Salvar filtro** guarda o filtro para usar com um clique.
- Marque as notas (ou **Marcar todas**) → **Baixar marcadas**: escolha a **pasta Downloads** (padrão) ou **outra
  pasta** (e "usar sempre esta"). Vão o **XML** e o **PDF (DANFSe)**, numa pasta "NFS-e <empresa>".
  O XML vem do app Baixar NFS-e; o PDF se gera no app (Zip > PDF/DANFSe) ou no portal (com o seu "não sou robô").
- **🔎 Conferir com o portal**: o Espartano lê (só lendo) as notas do portal no período e compara com o app Baixar
  NFS-e: quantas emitidas, autorizadas, canceladas/substituídas e recebidas em cada um, e **quais faltam**. Gera o
  relatório em `MD\<empresa>\relatorios\conferencia <período>.md`.
- **Painel na tela inicial**: com a empresa selecionada, mostra notas emitidas (mês e ano), canceladas, recebidas
  contra o CNPJ, intermediadas, valor emitido no mês e se o app bate com o portal.

## Novidades da 1.5.7: correções do teste real (10 notas emitidas e conferidas)
- **Cancelar nota** voltou a listar as notas: a chave agora vem do link "Visualizar" (o `data-chave` do portal é um
  código cifrado, não a chave).
- **PDF (DANFSe)**: ao baixar, o Espartano também pega o PDF pelo portal já logado (`Notas/Download/DANFSe`). Se o
  portal não entregar o PDF direto, ele fica para o app Baixar NFS-e (Zip > PDF/DANFSe). Nunca contorna o "não sou robô".
- **App Baixar NFS-e já aberto**: o Espartano não consegue clicar nele (app Java); o aviso agora diz para clicar em
  **Sincronizar**. No teste, os XML chegaram na 1ª sincronização (até ~6 min).
- **Aprendizado contínuo**: nota em outro município compara o complementar com o daquele município (não mais com o
  padrão de outra cidade), sem pergunta falsa de "fora do padrão".
- O registro (`espartano.log`) agora mostra a mensagem dos erros das ações (sem CPF, CNPJ, e-mail ou telefone).

## Novidades da 1.5.6: Autorizações para IAs no Cadastro
- A autorização saiu da Fila de notas e foi para **☰ → Cadastros → 🔐 Autorizações para IAs**: por empresa ou para
  **todas as empresas**, por minutos, horas, dias, semanas, meses ou **tempo indeterminado** (até revogar), com ou sem
  limite de notas. A página lista as autorizações em uso, com quantas notas já saíram, e revoga cada uma.
- **Na tela inicial**, ao escolher o **Claude**, aparece logo abaixo dos prompts: **"Incluir autorização?"** → Sim leva
  direto para autorizar. Com autorização ativa, mostra até quando vale.
- Fora da Fila de notas: lá não aparece mais nada de autorização.
- **Aviso quando acaba**: a autorização por tempo (ou por quantidade) se encerra sozinha e, ao abrir o Espartano, aparece
  "Sua autorização para emissão de nota pelo Claude foi encerrada por tempo". A de tempo indeterminado só acaba quando
  você revogar.
- **O prompt do Claude** (uma nota, várias, fila) já sai com a situação da autorização: ativa (até quando, quantas
  notas) ou não. No terminal: `python espartano.py autorizacao [CNPJ]` confere na hora.

## Novidades da 1.5.5: autorização geral
- **🔐 Autorizar o Claude a emitir** ganhou a opção **TODAS as empresas**: uma autorização só vale para todos os
  certificados e logins cadastrados, pelo prazo que você escolher (minutos, horas, dias, uma semana, um mês, até
  1 ano) ou **para sempre**, com ou sem limite de notas. Pede uma confirmação a mais. Revogue quando quiser.
- Cada empresa recebe o registro da autorização na Comunicação.

## Novidades da 1.5.4: correção urgente da emissão real
- **Chave de acesso com letras**: as chaves da NFS-e terminam com letras (ex.: `...700000NVI6`). O robô só aceitava
  números e marcava como erro uma nota que **tinha sido emitida**. Corrigido na emissão, no aviso, no cancelamento, na
  leitura dos XMLs e da lista de Notas Emitidas.
- Se a tela de sucesso aparecer e a chave não for lida, a ficha fica **emitida** com um alerta (nunca "erro"), para não
  emitir de novo.
- **✔ Já saiu no portal**: numa ficha com erro, marca como emitida com a chave ou o número (terminal:
  `fila <CNPJ> marcar-emitida <id> --chave <chave>`), sem emitir de novo.

## Novidades da 1.5.3: autorização por empresa, com prazo à sua escolha
- **🔐 Autorizar o Claude a emitir** agora fica salvo **por empresa**: prazo em minutos, horas ou dias (até 1 ano), ou
  **para sempre, até revogar**; quantidade de notas ou **sem limite** (deixe em branco). Para sempre e sem limite pede
  uma confirmação a mais. A tela mostra todas as empresas autorizadas e quantas notas já saíram por cada uma.
- Revogue desta empresa ou de todas, quando quiser. Só você dá a autorização, na tela, digitando AUTORIZO.

## Novidades da 1.5.2
- **Exportar evoluções**: só olha os arquivos do programa (raiz e pastas 1 a 4). Cópias e pacotes antigos guardados
  na pasta (ex.: `pacote_original\`) não aparecem mais como "novos".

## Novidades da 1.5.1: autorização para o Claude emitir
- **🔐 Autorizar o Claude a emitir** (Fila de notas): você escolhe a empresa, quantas notas (até 20) e por quantos
  minutos, e digita AUTORIZO. Com isso, o Claude pode mandar o Espartano emitir de verdade as fichas prontas pelo
  terminal (`fila <CNPJ> emitir`), sem o seu clique em cada uma. Acabou o prazo ou as notas, volta a valer só o clique.
  Revogue quando quiser. Só a pessoa dá a autorização, na tela.

## Novidades da 1.5.0: o Espartano evolui com o seu Claude
- **Guia CLAUDE-ATUALIZAR** (pasta 3, e a skill `espartano-evolucao`, instalada sozinha no Claude): ensina o seu
  Claude a mudar, melhorar e criar coisas novas no Espartano com segurança. Ele guarda uma cópia antes, segue as regras
  que nunca mudam (127.0.0.1, senhas, captcha, emissão só com você, LGPD), testa sem emitir e anota o que fez.
- **📤 Exportar evoluções** (☰ → GitHub e contatos, ou `python espartano.py evolucao exportar`): gera um `.md` com o
  que mudou, por quê e o diff do código, comparado com a versão oficial (`MANIFESTO.json`). CPF, CNPJ, chave de nota,
  e-mail, telefone e nomes cadastrados no computador saem trocados por [removido]. Quem envia é você.
- Terminal: `evolucao backup`, `evolucao registrar "..."`, `evolucao status`, `evolucao exportar`.
- **Atualizar** exporta as suas evoluções antes de trocar os arquivos.
- A instalação sugere o app **Baixar NFS-e** quando ele não está no computador.

## Novidades da 1.4.20: correção do tomador não identificado
- O bloco do tomador fecha com animação: o robô agora espera até 8 s o campo CPF/CNPJ sumir antes de seguir (na
  1.4.19 conferia cedo demais e parava com erro, mesmo com "Não informado" marcado).

## Novidades da 1.4.19: nota sem identificação do tomador
- Na ficha, abaixo do CPF/CNPJ: **"Tomador NÃO identificado"**. O robô marca "Não informado" na tela Pessoas do
  portal e segue; a revisão não confere documento nem e-mail do tomador. O validador mostra um aviso para confirmar.
- Na planilha, escreva `não identificado` na coluna do tomador. No terminal: `--sem-tomador` em `validar` e em
  `fila adicionar`.
- O robô marca `Tomador.LocalDomicilio = 0` (conferido na tela do portal de 12/2026) e confere que o campo CPF/CNPJ
  sumiu. Se o portal mudar, procura o botão pelo texto do rótulo; se o portal mudar e o robô não achar, o erro lista os botões
  que viu; dá para fixar em `dados\config.json`: `"portal_tomador_nao_informado": {"name": "...", "value": "..."}`.
- Lembrete: o validador trava descrição com a palavra TESTE (nota real não pode sair com ela).

## Novidades da 1.4.18: correções do reteste no PC
- **Modelos antigos atualizam sozinhos**: ao abrir, o Espartano relê os XMLs das empresas aprendidas antes da 1.4.17 e
  completa o complementar de cada cidade e o regime de cada mês (o resto do que foi aprendido fica). Sem XML, aproveita
  o que o modelo já tem. Não precisa mais "Refazer o aprendizado".
- **Serviços com ISS fora do local (art. 3º da LC 116, ex.: 17.05 cessão de mão de obra)**: o portal põe a incidência
  no município do tomador. A revisão agora aceita isso e confere o local da prestação/fornecimento. Nos outros
  serviços, a conferência continua igual.
- **Aviso de fim de teste na hora**: com a janela atrás do portal, o Chrome segurava a checagem por até 1 minuto.
  Agora a tela confere assim que volta para a frente.
- **Tabela CNAE × serviço**: comércio varejista (4781400, 4729699, 4755502, 4759899, 4763604, 4772500, 4782201) sem
  serviço próprio; beneficiamento têxtil (1340599) → 14.05; confecção (1412601) → 14.09 e 14.05. Só recomenda, não trava.

## Novidades da 1.4.17: correções do teste no PC
- **Complementar por município**: o modelo guarda o código complementar de cada cidade. Nota em outra cidade não herda
  o complementar errado. Se o código não existir na cidade, o erro diz: "Código complementar 003 não existe em
  Figueirão/MS" em ~8 s (antes: espera de 45 s sem dizer o campo).
- **Regime pelas notas recentes**: a nota mais recente manda (ex.: MEI até 08/2026, Simples desde 09/2026), e o
  pop-up mostra o conflito com a Receita. Modelos antigos são recalculados sozinhos a partir dos XMLs.
- **Botões de serviço**: os usados mais recentemente vêm primeiro; os da época de MEI ou sem uso há mais de 6 meses
  ficam apagados e marcados.
- **Alíquota**: empresa do Simples sem alíquota aprendida (XML sem a alíquota ou sem notas) tem que digitar no pop-up
  do regime antes de confirmar.
- **Tabela CNAE × serviço**: tirada a recomendação errada de Informática e Ourivesaria para reparação (divisão 95);
  novos CNAEs 8219999, 1813001 e 4789001 (comércio, sem serviço próprio).
- **Terminal**: `validar` usa a alíquota e os campos aprendidos; `fila adicionar` grava quem pediu.
- **Login**: o certificado do último login fica lembrado entre a tela e o terminal, então a troca de empresa reinicia
  o navegador de cara (sem a tentativa perdida de ~10 s); a aba `chrome://policy` não fica mais aberta.
- O aprendizado de hora em hora espera o Espartano estar livre (não disputa com o login).

## Novidades da 1.4.16: revisão geral, LGPD e velocidade
- **Instalação virgem conferida**: o pacote não traz cadastro, nota, modelo nem dado de cliente; só os contatos de
  quem mantém o Espartano (GitHub, Instagram, WhatsApp), de propósito.
- **Consulta à Receita pode ser desligada** (Modelos de emissão). Ligada, vai só o CNPJ da empresa emissora.
- **SEGURANCA.md** com a tabela de onde fica cada dado e por quanto tempo (inclusive os modelos aprendidos).
- **Mais rápido no portal**: digitação 15 → 6 ms por tecla, busca de código e de município mais ágeis (a lista de
  municípios é olhada a cada 0,1 s). Todas as conferências continuam iguais (cada campo é conferido depois).
- Documentos (LEIA-ME, Parametrização, Segurança, treinamentos) atualizados com modelos, regime e responsabilidade.

## Novidades da 1.4.15: regime tributário identificado e confirmado
- O Espartano identifica o regime de cada empresa por duas pistas: a **Receita** (optante pelo MEI / pelo Simples,
  como já trazia os dados do CNPJ) e as **notas emitidas** nos meses anteriores (o XML diz se a nota é de MEI, do
  Simples ou de fora dele).
- Ao abrir a ficha de uma empresa sem regime confirmado, sobe: "Identifiquei que esta empresa é Simples Nacional,
  alíquota tal (pode não ser fixa, pode variar e ser alterada a qualquer momento)". A pessoa dá **OK** (ou escolhe o
  certo) e segue. Botão para abrir a **consulta oficial de optantes** da Receita (o "não sou robô" de lá é da pessoa).
- **MEI**: a ficha não tem campo de alíquota, é só emitir. **Fora do Simples**: outro tipo de emissão.
- Se a Receita mudar o regime depois, o Espartano pergunta de novo. Emissão de verdade só com o regime confirmado.
- Em Modelos de emissão: **Rever o regime tributário**, e a tabela por empresa mostra se o regime está confirmado.

## Novidades da 1.4.14: alíquota do Simples por empresa
- A alíquota do Simples é **de cada empresa**: aprendida das notas dela, do mês dela. Em **Modelos de emissão** aparece
  com o nome da empresa, o mês, de onde veio e o histórico dos últimos meses; é editável e revisável.
- Nova tabela **Alíquota do Simples por empresa**: todas as empresas, uma por linha, para conferir que nenhuma usa a
  alíquota de outra.
- Só empresa do **Simples Nacional** mostra e pede a alíquota. **MEI**: sem alíquota (ISS fixo no DAS). **Outros
  regimes**: outro tipo de emissão, sem alíquota do Simples.
- **Refazer o aprendizado desta empresa**: apaga só o que foi aprendido dela e aprende de novo.
- Os modelos aprendidos na 1.4.13 continuam valendo (mesmo arquivo), não precisa aprender de novo.

## Novidades da 1.4.13: o Espartano aprende os modelos de emissão
- **Aprendizado inicial**: ao abrir, o Espartano pergunta se pode aprender os modelos de nota já emitidos. Ele lê os
  XMLs do app Baixar NFS-e (sem portal e sem captcha) e, para quem não tiver notas lá, entra no portal de cada
  certificado e lê as notas emitidas (só lendo). Organiza por empresa e por código: complementar, NBS, local, ISS
  retido, PIS/COFINS, descrição padrão (com o mês trocado sozinho) e a alíquota do Simples do mês.
- **Ficha com botões de serviço**: verdes = aprendidos (preenchem tudo, inclusive a alíquota de verdade, não só de
  exemplo); tracejados = permitidos pelo CNAE e nunca emitidos.
- **Modelos de emissão** (menu ☰): editar a alíquota do mês e os campos de cada código, importar o XML da última nota
  (e escolher, código a código, se replica local, ISS retido e PIS/COFINS) e ver o que o CNAE recomenda e as barreiras
  do regime (MEI, Simples, demais). A base fica em `dados\cnae_servicos.json`.
- **Aprendizado contínuo**: de hora em hora e ao emitir, nota fora do padrão vira pergunta: **Absorver padrão novo**
  ou **Foi emitida errada**.
- **Serviços recomendados, sem trava**: serviço fora do CNAE e do histórico (ex.: advocacia sem CNAE de advocacia) não
  bloqueia mais; sobe o aviso "o Espartano não se responsabiliza" e a pessoa decide (**OK, estou ciente**).
- **Antes de qualquer emissão** sobe o aviso de responsabilidade: quem dá o comando responde pela emissão.
- Correções do teste: NBS e alíquota do Simples agora são obrigatórios na ficha (o portal parava em Serviço com
  "campo obrigatório"); o erro do portal diz qual campo; a fila entra no portal sozinha se precisar; o pop-up
  "O Espartano está testando" virou um quadro no canto (não tampa a tela); o leia-me abre sozinho só na 1ª vez.
- **Muse em fase de TESTE**: faixa laranja fixa no alto da tela quando o Muse está escolhido.

## Novidades da 1.4.12: Muse em fase de TESTE
- O **Muse** ganhou uma tag grande **TESTE** (no topo, em "Quem vai trabalhar no portal?", nos Prompts e no leia-me).
- Com o Muse escolhido, o fluxo é sempre: **o Muse preenche a ficha e o Espartano emite**. O Muse não preenche nem
  emite mais direto no portal. Escolher Muse abre a ficha com **Emitir em teste** marcado, e o botão do leia-me
  vira **🧾 Já li: fechar e preencher a ficha**.
- Login com o Muse não liga mais o aviso "Muse trabalhando no portal" (ele travava a emissão pelo Espartano).
- Treinamento do Muse, Teste do Muse, prompts de nota do Muse e o leia-me do Muse reescritos nesse fluxo.

## Novidades da 1.4.11: janela estável para o Muse
- O pop-up **leia-me** abre no alto, com tamanho fixo e os botões em cima (**🔑 Já li: fechar e acessar portal** e
  **✕ Fechar**): eles não mudam de lugar quando o texto carrega. Clicar fora do quadro ou Esc também fecha.
- Botão **🔑 Acessar portal** fixo na barra do topo, que fica sempre clicável, mesmo com um pop-up aberto.
- **Ctrl+Shift+H** abre o Espartano ou traz a janela dele para a frente, de qualquer tela (tecla do próprio atalho
  do Windows, sem programa escutando o teclado). Abrir o atalho de novo também só traz a janela para a frente.
- O fim do menu ☰ mostra **onde o Espartano está instalado** e como abrir.
- Correção: o instalador sempre cria o atalho na Área de Trabalho, mesmo com a pasta do Espartano nela.

## Novidades da 1.4.10: o Muse trabalha pela janela
- O Muse não precisa mais abrir endereço local nenhum: ele usa a **janela do Espartano** (atalho na Área de
  Trabalho), como uma pessoa.
- No topo há um selo **🟢 Livre / 🔴 Ocupado** que mostra se o Espartano está trabalhando (antes só pelo /status).
- Novo botão **✅ Avisar que terminei** (no topo e na tarja de quem trabalha): o Claude ou o Muse escolhem
  "terminei o teste", "emiti a nota" (com número e chave) ou "terminei por hoje". Substitui o /avisar para o Muse.
- Prompts e treinamento do Muse reescritos sem URLs locais; o Claude continua podendo usar as URLs ou a janela.

## Novidades da 1.4.9
- Novo prompt **Teste do Muse** (pasta `2 - Instruções para emissão de nota` e ☰ → Treinamento): guia uma nota de
  teste nas duas formas, com o Muse preenchendo no portal ou o Muse preenchendo a ficha e o Espartano testando.

## Novidades da 1.4.8
- O instalador manda colar o `Treinamento do Muse.md` da pasta `2 - Instruções para emissão de nota` (não mais `skill\MUSE.md`).
- Some a listinha de datas solta na tela: os campos não mostram mais as sugestões antigas do Chrome, e trocar de tela fecha qualquer sugestão aberta.

## Novidades da 1.4.7: pacote organizado e a tela acompanha tudo
- **Pacote em 4 pastas**: `1 - LEIA-ME` (comece aqui), `2 - Instruções para emissão de nota` (treinamentos do
  Claude e do Muse e prompts de início de nota), `3 - Parametrização` (instalar, configurar, planilha modelo) e
  `4 - Skills` (Claude e Muse). O programa continua na raiz. A atualização move os arquivos antigos da raiz para a
  cópia da versão anterior.
- **A tela acompanha sozinha**: se a emissão, o login ou o trabalho do Claude/Muse começar pelo terminal ou por um
  prompt, a tela troca para a empresa e para quem está trabalhando, abre a fila e o pop-up de instruções.
- **Velocidade**: as esperas do passo Pessoas agora têm o mesmo teto dos tempos antigos (1,5 s e 0,8 s), para não
  ficar mais lento quando o portal demora a "sossegar".
- Com a tela aberta, a tarja azul de uma fila rodada pelo terminal é mostrada pela tela (um aviso só, sem piscar).

## Novidades da 1.4.6
- As notas de **teste** (simulação/rascunho) não entram mais no contador **📥 Notas para baixar**.
- Prompts e treinamentos dizem a ordem do passo Serviço: **primeiro o município, depois o código** (o robô já fazia assim).

## Novidades da 1.4.5: o Espartano emite
- Em **Quem vai trabalhar no portal?** (e no topo) há uma 4ª opção: **Espartano**. Com ela, quem clica no portal e
  emite é o robô do Espartano; o Claude e o Muse ficam só no **preenchimento** das fichas. Ao escolher Espartano, a
  ficha da nota já abre para preencher e emitir.
- Ao emitir, sobe o pop-up **"O Espartano está emitindo"** com instruções para o Claude e o Muse (aguardar, não mexer).
  No fim, a escolha de como baixar traz também os próximos passos para eles. Esses pop-ups nunca vêm borrados.
- **Olhinho em todos os pop-ups**: mostra ou esconde os dados borrados sem fechar a janela.

## Novidades da 1.4.4: cancelar nota, simulação no teste, treinamento e agilidade
- **Cancelar nota** (menu ☰ ou Início → Deseja emitir uma nota?): o Espartano lê as notas emitidas no portal (só
  lendo) e mostra o prazo de cada uma: **pode cancelar**, **mês anterior** (a contabilidade pode ter fechado, fale com
  o contador) ou **fora do prazo**. Marque várias, escolha o motivo, escreva a justificativa e digite **CANCELAR**.
  Ele cancela uma por uma e confere na lista do portal. Nunca pede "análise fiscal" sozinho. Opção de conferir e
  clicar você mesmo no portal (recomendado na primeira vez). O Claude e o Muse não cancelam.
- **Testar em rascunho** virou um card na escolha de emissão. No fim do teste aparecem as **mesmas mensagens** de
  uma emissão de verdade (inclusive a escolha portal/app), marcadas como 🧪 simulação. Nada é emitido nem baixado.
- **Início**: depois de selecionar a empresa, os prompts ficam logo abaixo do card "Deseja emitir uma nota?".
- **Treinamento** (menu): novos temas (emitir, teste, baixar, cancelar, tarja azul) e os botões **Treinamento do
  Claude** e **Treinamento do Muse** para copiar e colar uma vez no projeto do Claude ou na conversa do Muse
  (`skill/espartano/SKILL.md` e `skill/MUSE.md`). Os prompts de início de nota estão em `skill/PROMPTS-INICIO-DE-NOTA.md`.
- **Um de cada vez**: `http://127.0.0.1:8766/status` (ou `python espartano.py status`) diz se o Espartano está
  ocupado. A fila e o cancelamento não começam enquanto o Claude ou o Muse está trabalhando. Trava única de login
  entre a tela e o terminal: o segundo recebe "login em andamento por <quem>".
- Prompts "Uma nota" e "Várias notas" com **MODO: TESTE / EMITIR** no topo (escolha na tela Prompts ou `--modo`).
- **Agilidade**: o passo Pessoas espera o portal terminar em vez de tempos fixos; o login confere a política do
  certificado em ciclos curtos (antes 2,4 s fixos, duas vezes) e vê o portal a cada 0,5 s (antes 2 s); tarja azul
  mais leve. A mensagem final do `fila emitir --teste` sai uma vez só.
- `avisar` aceita `teste=1` (simulação) e `baixar=app` ou `baixar=portal` (quando a pessoa já escolheu).

## Novidades da 1.4.3: download depois de emitir e aviso do Claude/Muse
- **Depois de emitir** (pelo Espartano, Claude ou Muse) a tela do Espartano volta para a frente e pergunta como baixar:
  - **Baixar agora pelo portal**: abre Notas Emitidas na aba do portal (o "não sou robô" é com você);
  - **Esperar e baixar pelo app Baixar NFS-e**: o portal leva mais ou menos 1 minuto para atualizar a nota. O
    Espartano olha a pasta do app (`C:\Baixar NFSe\XML`, só leitura) e avisa **"Nota atualizada, clique para baixar"**.
    Aí ele copia o XML para `notas\` da empresa e abre o app para o PDF (Zip > PDF/DANFSe).
  - Na fila, você marca quais notas quer baixar. O botão **📥 Notas para baixar** reabre a lista.
- Nota emitida pelo **Claude ou Muse**: ao terminar, eles abrem `http://127.0.0.1:8766/avisar?...` e clicam em
  Confirmar (ou `python espartano.py avisar <CNPJ> --quem claude --numero <nº> --chave <chave>`). O Espartano mostra:
  "A nota emitida pelo Claude/Muse já foi finalizada. Basta baixar. Deseja baixar agora ou espera o portal atualizar?"
- **Aviso azul com o nome de quem está trabalhando**: no login para o Claude ou o Muse aparece "O Espartano está
  fazendo o login para o Muse"; depois, "O Muse está trabalhando agora. Não toque em nada." Ele some quando o Claude
  ou o Muse avisa que terminou, no botão **Ele já terminou** no topo do Espartano, ou depois de 30 minutos
  (`minutos_ia` na configuração).
- A lista de notas a baixar também é apagada depois de 12 horas (privacidade).

## Novidades da 1.4.2: modo teste (rascunho)
- Na Fila e na emissão de uma nota: **Emitir em teste** preenche tudo até a revisão e deixa a nota em **Rascunhos**
  no portal. Nada é emitido e nada vai para `emissoes.md`. A ficha fica como **🧪 testada (rascunho)**, com o link do
  rascunho e o tempo de cada etapa. "Emitir de verdade" devolve a ficha para a fila (apague antes o rascunho de teste).
- Linha de comando: `python espartano.py fila <CNPJ> emitir --teste [--ids a,b]`. A emissão de verdade continua só
  pela tela, com o clique da pessoa.

## Correções da 1.4.1 (teste em rascunho)
- O robô da fila quebrava antes de começar (faltava um campo interno da ficha): corrigido.
- CPF/CNPJ do tomador: a conferência compara só os números, com ou sem pontuação.
- Passo Serviço: o município é escolhido sem depender de acento ou maiúsculas, e NBS e código complementar vão no
  formato do portal (9 e 3 números). Era isso que podia deixar o portal esperando 45 s.

## Novidades da 1.4
- **Aviso "Espartano trabalhando"**: durante o login e a emissão aparece uma borda azul na tela e a faixa "Não mexa
  no mouse nem no teclado". É um processo leve à parte, o mouse atravessa (dá para resolver o "não sou robô") e some
  sozinho no fim.
- **Deseja emitir uma nota?**: card grande na tela inicial, depois de escolher a empresa. Leva para **Uma nota**,
  **Várias em fila** ou **Importar planilha**. Quem emite é o Espartano.
- **Planilha**: baixe o modelo (abre no Excel), uma nota por linha, e importe (.csv ou .xlsx). Cada linha passa pelo
  validador: as certas entram como prontas, as com erro ficam como rascunho para corrigir.
- **No fim**: uma nota → "A nota foi emitida. Acesse o portal para baixar o PDF e o XML"; fila → "Fila concluída…
  baixe em lote em Notas Emitidas", com o botão que leva o portal até lá.

## Novidades da 1.3: validador do emissor-nfse-nacional
- O validador agora segue a skill **emissao-nfse-whatsapp** (repositório emissor-nfse-nacional), que vem junto em
  `skill/emissao-nfse-whatsapp/` e é instalada no Claude pelo `INSTALAR.bat`:
  tabela fina CNAE × item da LC 116, serviço **regulamentado** (OAB, CRC, conselhos de saúde) só para empresa do ramo,
  alerta de desenquadramento no MEI, **Preencher IBS/CBS** por competência (2026: Não no Simples/MEI e Sim no regime
  normal; a partir de 2027: Sim) e o aviso fiscal em todo resultado.
- Devolução no WhatsApp com a legenda padrão: "Bom dia/Boa tarde/Boa noite! Segue a nota conforme solicitado."

## Novidades da 1.2
- **Leia-me no topo:** clicar em **Claude** ou **Muse** (mesmo já marcado) abre o leia-me da empresa, para copiar
  em Markdown ou baixar o `.md`. O Espartano abre em **Você**.
- **Fila de notas** (menu ☰): crie quantas fichas quiser, o Claude, o Muse ou você preenchem, e o Espartano emite
  **uma de cada vez**, na ordem, conferindo a revisão do portal campo a campo. Para no primeiro erro. Nesta versão a
  emissão automática é para MEI e Simples Nacional.
- **Atualização semanal:** prompt para revisar uma vez por semana serviços, clientes, regime e alíquota com quem pede as notas.
- **Segurança:** token por sessão, conferência de endereço e origem, cabeçalhos de proteção. Veja `SEGURANCA.md`.
- **Instalar pelo Claude:** `CLAUDE-INSTALAR.md` e `python espartano.py configurar`.

## Novidades da 1.1: Leia primeiro, validador e privacidade de 12 horas
- **📖 Claude, leia / 📖 Muse, leia** (tela Prompts): abre o perfil da empresa (regime, CNAE, serviços permitidos,
  regras de ISS/IBS/CBS, validador e pós-emissão). Também fica em `MD\<empresa>\LEIA PRIMEIRO\` e em
  http://127.0.0.1:8766/leia/claude ou /leia/muse. O Claude e o Muse leem isso antes da primeira nota.
- **✔ Validar nota**: confere o CPF/CNPJ do tomador, o serviço × CNAE, o regime (MEI e Simples sem IBS/CBS
  destacados), valor, competência, descrição e matriz × filial. Linha de comando: `python espartano.py validar ...`.
- **Privacidade**: todo prompt leva as regras de privacidade (não guardar dados da nota na memória, ficar só com o
  aprendizado). O Espartano apaga sozinho, depois de 12 horas, os arquivos de pedido: `prompt_*.md`,
  `solicitacoes.md`, `fila.md`, `analise.md`, `validacao_*.json` e `capturas\`. Ficam `historico.md`,
  `aprendizado.md`, `emissoes.md` e `notas\`. O prazo muda em `dados\config.json` (`retencao_horas`).
  O texto do pedido não vai mais para a `comunicacao.md`.

