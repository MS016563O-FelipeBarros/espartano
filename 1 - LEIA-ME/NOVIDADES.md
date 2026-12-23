# 🛡️ Espartano: novidades de cada versão

A versão mais nova fica no topo. Para começar, leia o [LEIA-ME](LEIA-ME.md).

## Novidades da 1.10.9: correções do teste da 1.10.8
- A assinatura agora fica mesmo fixa no rodapé do menu ☰ (na 1.10.8 a mudança não tinha entrado no pacote).
- Os exemplos mostram "documento de EXEMPLO (inventado)" também na tela (antes aparecia "CPF/CNPJ inválido") e, em
  Várias empresas, "é o CNPJ do EXEMPLO" em vez de "não é um CNPJ/CPF válido".

## Novidades da 1.10.8: exemplos que não são de ninguém
- Os exemplos da tela (Colar texto, Várias empresas, tutoriais) usavam CNPJ, CPF e e-mails que podiam existir. Agora
  usam CPF/CNPJ com dígito **errado de propósito** (12.345.678/0001-00, 98.765.432/0001-00, 123.456.789-00), que não
  existem na Receita, e e-mails em `example.com` (domínio reservado para exemplos). Ao montar a lista com o exemplo,
  essas linhas ficam com o erro "documento de EXEMPLO (inventado)" e nunca viram nota.
- A assinatura no menu ☰ fica sempre visível no rodapé do menu, em qualquer altura de tela.
- O script do certificado automático sai com quebras de linha corretas no Windows.

## Novidades da 1.10.7: assinatura do autor e menos alarme do antivírus
- **Autoria**: o Espartano agora traz a assinatura de quem o criou, **Márcio Felipe Barros Medeiros** (GitHub e
  Instagram), no código, na tela, no instalador e em todos os documentos. No menu ☰, embaixo de Treinamento e do
  "Instalado em": **Desenvolvido por Márcio Felipe Barros Medeiros · Distribuído de forma gratuita**.
- **Antivírus**: o passo que pede administrador uma vez (para o Chrome escolher o certificado sozinho) rodava um
  PowerShell escondido e codificado, padrão que antivírus confundem com vírus. Agora é um script **visível e
  comentado**, que diz o que faz, e é apagado no fim. Se o Windows ainda avisar ao baixar, veja "Se o Windows ou o
  antivírus bloquear" no LEIA-ME.

## Novidades da 1.10.6: endereço do tomador opcional
- **CPF não exige mais CEP e número** (pedido do Felipe: o portal emite nota para CPF sem endereço). Na ficha, na
  lista, na tabela e na planilha modelo, **CEP, número e complemento ficam abertos e opcionais**. Se você puser o CEP,
  o Espartano preenche o endereço no portal e pede também o número (o portal exige quando o endereço é informado).
  CEP inválido continua sendo avisado. Número sem CEP: avisa que o endereço não vai para a nota.

## Novidades da 1.10.5: conferência da revisão pelo rótulo (IBS/CBS em 2027)
- Com IBS/CBS = Sim, a revisão do portal mostra os percentuais do IBS e da CBS, e o Espartano parava com falso alarme
  "alíquota do Simples". Agora cada valor é conferido **pelo rótulo dele**, nunca por qualquer "%" da página.
- O que a revisão **não mostra** é conferido antes, lendo de volta o que ficou no portal: a **alíquota do Simples** na
  etapa Valores e o **indicador da operação** na etapa Serviço. Se não deu para conferir em lugar nenhum, a nota para
  (a conferência não é pulada). Cada nota registra onde cada valor foi conferido.
- "Emitir de verdade" depois do teste usa o que foi conferido no teste em rascunho, só se o valor da ficha for o mesmo.

## Novidades da 1.10.4: quem emite só pelo CNPJ ou pelo nome exato
- **Grave (planilha de várias empresas)**: um pedaço de nome na coluna Empresa (uma palavra do nome, ou o nome
  com algo a mais) era aceito quando só uma empresa batia, e a nota podia ir para o cliente errado. Agora só entra sozinho o
  **CNPJ completo e válido** de uma empresa cadastrada ou o **nome igual** (razão social ou fantasia; acento, maiúscula,
  espaço e pontuação não contam) de **uma** empresa só. Nome parcial ou parecido é **recusado com sugestão** ("Você quis
  dizer …?") e você escolhe a empresa na própria linha. CNPJ e nome que não batem, matriz e filial com o mesmo nome,
  CNPJ inválido ou pela metade também são recusados. O resumo mostra o **nome e o CNPJ** de quem vai emitir.
- **CNPJ com 13 números** (o Excel tirou o zero da frente): o Espartano avisa e sugere, sem corrigir sozinho.
- **Selecionar empresa**: o Enter só escolhe quando sobra uma empresa na busca; com mais de uma, clique na certa.
- **Nota sem tomador repetida** (mesma planilha importada duas vezes): avisa "parece repetida" e a linha vem
  desmarcada; duas vendas iguais sem tomador podem ser verdadeiras, então a decisão é sua.
- **Texto com Tab e sem cabeçalho** reconhece "Não Identificado" como sem tomador.
- **Pacote de parâmetros**: telefone escrito em observação ou descrição também sai (como CPF e e-mail).

## Novidades da 1.10.3: privacidade, IBS/CBS no portal e planilha de várias empresas
- **Privacidade (grave)**: o pacote de **Exportar parâmetros** levava o CPF e o nome do procurador das empresas que
  entram por procuração. Agora o pacote só leva uma **lista fechada de campos permitidos** (empresa, padrões, alíquotas,
  observações, IBS/CBS): procurador, e-mail, telefone, endereço, certificado, senha, notas e pastas do computador ficam
  de fora, e um campo novo nunca sai sem querer. CPF e e-mail escritos em descrições e observações saem como
  [CPF retirado] / [e-mail retirado] (o CNPJ fica). O mesmo vale para o padrão .md. Ao importar (também um pacote antigo),
  a empresa por procuração entra **sem o vínculo** e aparece com **🤝 escolha o procurador** em Cadastros → Empresas.
- **IBS/CBS no passo Serviço (grave para janeiro)**: o portal recarrega a lista do cClassTrib depois do CST (e a do
  indicador depois do cClassTrib) e apagava o valor já escolhido. O robô agora espera a lista assentar, escolhe, confere
  se ficou e tenta de novo; antes de avançar confere os três juntos. Na revisão, confere também **CST, cClassTrib e
  indicador** antes de Emitir.
- **Retenções na revisão**: nota com IRRF, CSLL, CP ou desconto não para mais com falso erro: o líquido esperado é o
  valor menos as retenções e descontos (com ISS retido, o líquido não pode passar desse valor).
- **Importar parâmetros** traz de volta o quadro IBS/CBS da empresa (o seu vence; diferença vira escolha).
- **📚 Várias empresas numa planilha** (Emitir nota → Muitas notas): uma planilha só, com uma coluna **Empresa** (CNPJ ou
  nome do cadastro). O Espartano separa por empresa, confere cada uma e **recusa a linha** de empresa não reconhecida,
  dizendo o porquê. Depois põe na fila de cada empresa e leva para **Várias empresas em sequência**. Tem planilha
  modelo própria (com a aba Empresas) e o comando `python espartano.py varias <planilha> [--criar]`.
- **Conferência da lista** avisa já no resumo: empresa do Simples sem alíquota do mês (⛔ resolva antes) e empresa MEI
  (⚠ sem alíquota de ISS, soma alta para o limite do MEI). A linha diz se ficaria como rascunho na fila.
- **Texto livre**: "não identificado", "consumidor final" ou "sem tomador" viram nota sem identificação do tomador.
- **Tabela**: trocou o serviço e o NBS/complementar foi digitado à mão? A célula pergunta **"Usar o do serviço novo"**
  ou **"Manter o meu"**.
- **Pequenos**: PIS/COFINS inválido ("ab", "-1") agora é erro; o aviso do NBS fora da tabela não indica mais o mesmo NBS
  que acabou de apontar; sobras de edição (.orig) saíram do pacote e a conferência acusa arquivo que não deveria estar lá.

## Novidades da 1.10.2: IBS/CBS de 2027 e impostos da etapa Valores
- **IBS/CBS (obrigatório a partir de 01/01/2027)**: com "Preencher IBS/CBS = Sim" o portal exige compra governamental,
  destinatário é o adquirente, CST, cClassTrib e indicador da operação. Agora estão na ficha (seção 🧾 IBS/CBS), em
  Modelos de emissão (card 🧾 IBS/CBS desta empresa e, em cada serviço, cClassTrib / CST / Indicador) e no padrão .md.
  O robô preenche esses campos no portal.
- **Quem preenche** (Ato Conjunto RFB/CGIBS nº 7/2026): regime regular (Presumido/Real) desde 01/10/2026; Simples a
  partir de 01/01/2027; em 2026, Simples e MEI = Não. **MEI em 2027: não achei fonte oficial clara**: o contador decide
  em Modelos de emissão, e sem essa decisão a ficha barra.
- **Indicação pelo Anexo VIII**: cClassTrib e indicador da operação vêm da tabela oficial da Receita Federal (por serviço
  e NBS). Com uma opção só, entra sozinha; com mais de uma, a ficha barra até você escolher. Sempre é indicação:
  confirme com o contador. O CST sai dos 3 primeiros números do cClassTrib.
- **Retenções e descontos** (seção 💰 da ficha): IRRF, CSLL, contribuição previdenciária, descontos condicionado e
  incondicionado e situação do PIS/COFINS. Suspensão do ISS ou benefício municipal = emita direto no portal (a ficha
  avisa). **Lucro Presumido e Lucro Real ainda não foram testados no portal com o Espartano**: a ficha avisa.
- **Simples sem alíquota do mês** agora barra a ficha: importe o fechamento ou peça ao contador.
- **Mais rápido e mais claro**: o erro do portal ao avançar uma etapa aparece na hora (antes esperava 45 s); na
  sequência de empresas, as do mesmo certificado vão juntas (menos reinícios do navegador); a fila no terminal não faz
  login de novo se o navegador já está na empresa.
- **Parâmetros**: a cópia automática leva também `emissoes.md` e `historico.md` de cada empresa (a fila não: é
  temporária). O pacote exportado leva os CNAEs de serviço e os complementares exigidos (sem procuradores). Ao importar,
  o Espartano mostra o que está diferente e você marca o que quer trocar.
- **Baixar notas**: período sem datas, invertido ou inválido (mês 13, ano com letra) é explicado na tela.
- **Linha de comando**: `fila <CNPJ> emitir --teste --ids …` cita no resumo as fichas pedidas que não foram testadas.

## Novidades da 1.10.1: correções do teste no PC
- **Tabela de notas: NBS e complementar sempre do serviço da linha.** Trocar o serviço (escolhendo, digitando ou colando
  do Excel por cima) apaga o NBS, o complementar e a alíquota que tinham vindo do serviço antigo e puxa os do novo. O que
  você digitou à mão fica, mas a célula fica **laranja** quando não bate com o indicado para o serviço.
- **Segunda barreira**: ao montar a lista (e no validador da ficha), um NBS ou complementar que não combina com o serviço
  aparece na própria linha com ⚠ ("pode ter vindo de outro serviço").
- **Alíquota do Simples na tabela**: nova coluna no fim da tabela, puxada de Modelos de emissão.
- **Limpar** limpa de verdade, mesmo com um campo em edição ou uma busca ainda em andamento.
- **Colar do Excel com cabeçalho**: a 1ª linha só com textos (CPF/CNPJ, Nome, Valor…) é pulada e o aviso diz isso.
- **Uma pergunta por vez**: as perguntas que o Espartano abre sozinho (regime, nota fora do padrão, alíquota do mês)
  esperam o aviso de responsabilidade e aparecem uma depois da outra, sem tampar botões.
- **Procuração que não existe**: quando o portal responde "Não foi encontrada procuração…", o Espartano para na hora e
  explica que este certificado não tem procuração desta empresa (antes esperava ~1 minuto).
- **Baixar notas**: se nenhum arquivo foi salvo (ex.: "só PDF" sem PDF pronto), a mensagem começa com ⚠ e o motivo;
  com parte dos PDFs faltando, 🟡.

## Novidades da 1.10.0: baixar notas de qualquer empresa e várias empresas em sequência
- **Baixar notas com empresa própria**: em ☰ → Baixar notas, o campo **Empresa** escolhe de qual empresa baixar, sem
  trocar o login do portal (e trocar a empresa no topo não muda esta escolha).
- **XML, PDF ou os dois**: escolha **XML + PDF (DANFSe)**, **só XML** ou **só PDF** antes de **📥 Baixar marcadas**. O PDF
  vem do app Baixar NFS-e (Zip > PDF/DANFSe). O DANFSe do portal pede o "não sou robô", que é sempre seu: o Espartano
  não resolve. A coluna PDF mostra ✓ (já gerado) ou "falta".
- **📊 Relatório (planilha)**: planilha .xlsx das notas da lista (ou só das marcadas), como a lista do portal: número,
  chave, datas, prestador, tomador, serviço, descrição, valor, situação e total.
- **Várias empresas em sequência**: em Muitas notas, **📥 Importe uma planilha de outra empresa** traz a planilha, o
  texto ou a tabela de outra empresa (sem trocar o login). Em **🏢 Várias empresas em sequência**: **🔎 Conferir antes**
  (certificado, cadastro, regime e notas de todas), **🧪 Testar em sequência** e **Emitir todas em sequência**, uma
  empresa depois da outra.
- **Segurança da sequência**: a cada nota o Espartano lê no portal qual empresa está logada, antes de preencher e de
  novo logo antes de clicar em Emitir. Empresa diferente (ou ilegível) = nada é emitido e a sequência para. Erro que
  deixa dúvida para tudo; nenhuma nota passa para outra empresa. Login que falha só pula aquela empresa.
- **Um relatório só no fim**: notas feitas, valor total, erros, sem confirmação e não tentadas por empresa, com
  **📥 Baixar** de cada uma. Só diz "sem pendências" quando tudo deu certo. Terminal: `sequencia <CNPJ> <CNPJ> … --checar | --teste`.
- **Treinamento**: guias e demonstrações novas "Várias empresas em sequência" e "Baixar notas de qualquer empresa".
- Correções: colar do Excel na tabela de notas voltou a cair nas colunas certas (na 1.9.9 a observação ia para o NBS;
  NBS e Complementar agora ficam no fim, na ordem da planilha modelo); tabelas estreitas mostram o nome de cada campo.

## Novidades da 1.9.9: tabela casada, parâmetros guardados e layout revisado
- **Tabela de notas casada**: digitou o código (ex.: 1401), o Espartano já põe o **NBS** e o **complementar municipal**
  indicados (o padrão da empresa primeiro; sem padrão, pela tabela oficial e pelo CNAE). Clicando no campo aparecem os
  indicados com o nome; dá para digitar outro por sua conta e risco (NBS inexistente é erro; fora da tabela é aviso).
  A planilha e o texto também aceitam as colunas NBS e Complementar.
- **Aviso de responsabilidade** ao emitir (nota única, fila ou lista, e no terminal): os parâmetros preenchidos sozinhos
  são indicação; usar ou validar antes com o contador é decisão de quem dá o comando.
- **Modelos de emissão** agora fica em **Cadastros** (menu ☰), e há atalhos no Início para Emitir nota e Modelos.
- **Parâmetros nunca se perdem**: ao abrir uma versão nova e antes de atualizar, o Espartano faz uma cópia de empresas,
  padrões, alíquotas e observações em `dados\backups` (guarda 15). **📦 Exportar / Importar parâmetros** leva tudo para
  outro computador (sem senhas, sem certificados, sem notas); importar só junta o que falta, nunca apaga nem troca.
- **Layout**: o ✕ não fica mais embaixo do olhinho; toda janela tem ✕ para fechar e responder depois; a lista de
  Prompts ficou compacta (explicação ao passar o mouse); revisão automática de todas as telas e janelas em 1920, 1280,
  960, 640 e 480 px.
- **Treinamento**: demonstrações novas de Modelos de emissão (padrão, fechamento do Simples, observações, parâmetros),
  Certificados e Prompts; os avisos do mês e da nota fora do padrão não abrem no meio de uma demonstração.
- Enquanto o Espartano trabalha, o Windows não entra em descanso nem desliga por inatividade.
- Correções: 0,06 na planilha avisa na linha; alíquota acima de 33 fica marcada na ficha; terminal mostra mensagem
  simples em vez de erro técnico; "mudou" sem alíquota é recusado; observação acima de 500 caracteres avisa; CNPJ/CPF
  com dígito errado e regime inválido são recusados no cadastro; erro de certificado explicado.

## Novidades da 1.9.8: correções do teste da 1.9.7 e observações prontas
- **Fechamento do Simples de outra empresa é recusado** (tela, API e terminal): o Espartano mostra as duas empresas e
  oferece abrir a certa, se ela estiver cadastrada. Matriz e filial (mesma raiz de CNPJ) continuam valendo.
- **Recibo do PGDAS-D**: a conta continua, mas nada vem marcado. O Recibo não separa comércio de serviço, então só grava se
  você confirmar que toda a receita do mês foi de serviço, ou se digitar a alíquota do contador. Prefira a Declaração ou o Extrato.
- **Guia DAS** agora explica: é o boleto de pagamento, não traz a receita dos 12 meses; mande a Declaração ou o Extrato.
- **A alíquota que você digitou ou trouxe do fechamento vence a nota do mesmo mês.** Se uma nota lida vier com outra
  alíquota, o Espartano pergunta em Modelos de emissão: manter a gravada ou usar a da nota.
- **Mesma regra de alíquota em todo lugar**: 6, 6%, 6,00 e 0,06 (célula de porcentagem do Excel) viram 6,00%. Quando o
  valor é convertido, o Espartano mostra como entendeu antes de gravar.
- **📝 Observações prontas por empresa** (Modelos de emissão): textos como "Honorários contábeis referente a {MM/AAAA}".
  Na ficha, escolha em **📝 Observação pronta…** ao lado da Descrição: o texto entra já com o mês e você edita à vontade,
  sem mudar o cadastro. Na tabela de notas, a coluna Observação sugere as mesmas. Vão junto no padrão (.md).
- **🧭 Sugerir pelo CNAE** também sugere o código complementar do município, com o nome.
- Lista completa de complementares do portal (Campo Grande/MS, 2044 opções em 295 códigos).
- Padrão (.md) mais tolerante e mais seguro: aceita 1401, 140101, NBS sem pontos e complementar 11; avisa quando o
  arquivo parece colado pela metade; ignora linhas com senha ou certificado.
- **Validar ficha**: NBS com letras, com menos de 9 números ou fora da lista do portal agora é erro claro (o portal
  não deixa escolher). NBS que existe mas não combina com o serviço continua só aviso. Alíquota acima de 33% é erro;
  acima de 22% ou em decimal (0,06) avisa. Não quebra mais quando a pasta da empresa ainda não existe.
- **Padrão**: não grava NBS inexistente, complementar com letras nem PIS/COFINS fora do formato (2 dígitos).
- Na ficha, digitar 0,06 na alíquota pergunta "você quis dizer 6,00%?".
- Padrão (.md) com "Validado pelo responsável técnico: sim" aparece como **declaração de quem mandou** (não verificada).
- **Layout**: Modelos de emissão arrumado para tela dividida (o botão da alíquota não corta mais); tabelas de Empresas,
  Certificados, Procuradores e Procurações viram cartões em 1/3 e 1/4 de tela, sem esconder os botões; o quadro
  "Se você é o Claude ou o Muse" na fila fica recolhido para você (abre sozinho quando o Claude ou o Muse está no
  comando); textos longos de Modelos viraram dicas ao passar o mouse.

## Novidades da 1.9.7: padrão do contador, alíquota pelo fechamento do Simples e NBS explicado
- **Padrão de emissão** (menu ☰ → Cadastros → Modelos de emissão, ou **📐 Padrão de emissão** no Editar empresa): adicione,
  edite ou remova serviços (código, complementar, NBS com a lista dos indicados e o nome, local, ISS, descrição);
  **🧭 Sugerir pelo CNAE** monta um pré-cadastro com o código e o NBS indicado.
- **📤 Exportar / 📥 Importar padrão (.md)**: o contador monta o padrão, exporta em Markdown e manda ao cliente, que
  importa no Espartano dele. O Espartano mostra o resumo antes de gravar; se o arquivo for de outra empresa, compara CNPJ,
  regime e CNAEs e diz se serve ou não, com o motivo (dá para absorver mesmo assim). O arquivo não leva senha nem certificado.
- **🧾 Importar fechamento do Simples (PDF)**: o Extrato ou a Declaração do PGDAS-D (recomendados) ou o Recibo
  (leitura simples: receita e total do DAS, sem anexo nem faixa; a guia DAS não serve). O Espartano calcula a **alíquota do
  Simples** (efetiva total, a do campo da nota) para o **mês seguinte**, mostra a faixa, o anexo, os 12 meses e a
  alíquota do próprio fechamento; quando as duas diferem, você escolhe. Empresa com menos de 12 meses usa a receita
  proporcionalizada. Avisa em vez de calcular quando há mais de um anexo, ISS retido, fator r ou competência de 2027
  (as tabelas mudam). A parte do ISS aparece só para conferir.
- **Começo do mês**: na 1ª vez que você usa a empresa no mês, o Espartano lembra de confirmar a alíquota com o
  contador (Continua a mesma / Mudou / Importar o fechamento). A alíquota vista nas notas antigas virou pergunta.
- **Nota fora do padrão**: explica o NBS da nota (ex.: 1.2606.00.00 é o "outros" só dos serviços pessoais, não um
  genérico para tudo), mostra o "outros" certo do serviço e tem o botão **✏️ Definir outro padrão**.
- **Validar ficha** (tela Prompts) ganhou o campo NBS.
- Terminal: `simples <CNPJ> <PDF> [--aplicar]` e `padrao exportar|importar`.

## Novidades da 1.9.6: ajustes do teste da 1.9.5
- O **Validar ficha** (tela Prompts e o validador que o Claude e o Muse usam) agora também avisa quando o NBS não
  aparece na tabela oficial para o serviço ou foge do padrão da empresa. É só aviso, nunca trava.
- O aviso **fora do padrão** mostra o **nome do código complementar** (ex.: 011 = manutenção de máquinas de
  refrigeração), pela lista do portal em `3 - Parametrização/Complementares municipais do portal.csv`. A mesma lista
  aparece no campo complementar da ficha antes da 1ª nota; município sem lista se completa sozinho quando o portal mostrar.

## Novidades da 1.9.5: NBS indicado e nota fora do padrão explicada
- **Nota fora do padrão**: o aviso agora mostra lado a lado o **padrão atual** e o que saiu **na nota** (código de
  serviço, complementar, NBS, local, descrição), com o **nome de cada código**, e alerta quando o NBS da nota não
  combina com o serviço na tabela oficial (ex.: um NBS de "serviços pessoais" numa nota de manutenção). Aí fica fácil
  decidir entre **Absorver** e **Foi emitida errada**.
- **NBS indicado**: o NBS segue o código de serviço (CNAE → código de serviço → NBS), pela tabela oficial LC 116 x NBS
  (nova `3 - Parametrização/Tabela NBS x LC 116.csv`), com os **nomes exatos do portal** (lista de 917 NBS e dos 337 códigos de tributação nacional, lida do Emissor Nacional em 22/12/2026). O portal não filtra o NBS pelo serviço: por isso a indicação vem da tabela. Aparece na **🔎 Consulta CNAE** (embaixo de cada código), no
  campo **NBS da ficha** (lista com nomes, o padrão da empresa primeiro, e "✓ combina" ou "⚠ não aparece na tabela")
  e nos avisos do validador. Terminal: `python espartano.py nbs <código> [CNPJ]`.
- **Indicação, não regra** (botão ℹ): pode ser ignorada; confirme com o seu contador ou responsável técnico para evitar
  multas e autuações. Nada trava a emissão.
- O Claude e o Muse agora usam o **padrão do serviço** (código, complementar e NBS) e só olham a última nota do tomador
  para conferir: se ela fugir do padrão, perguntam antes de emitir (antes copiavam a última nota, que podia estar errada).
- Treinamento: guia **NBS indicado e nota fora do padrão** (tema Parametrização); skills, prompts, LEIA-ME e README.

## Novidades da 1.9.4: ajustes do teste da 1.9.3
- **Consulta CNAE**: se a Receita não acha o CNPJ (MEI ou empresa nova), a tela avisa e você digita o CNAE principal e
  os secundários e clica em **Guardar CNAEs da empresa**. Ficam no cadastro e a "Atualizar CNAEs da Receita" só troca
  quando você pedir.
- CNAE escrito como no cartão CNPJ (**82.19-9-99**) é aceito; o que não for CNAE aparece como "Não entendi".
- **Procurações**: a lista atualiza na hora depois de **Vincular**.
- Login por procuração: o Espartano agora reconhece o cabeçalho do portal "CNPJ: … / Representado por: …", não
  escolhe de novo se o portal já está na empresa certa e avisa que o portal abre no navegador do Espartano (mesmo com a
  tela no seu Chrome), que é o que deixa a escolha da empresa ser automática.

## Novidades da 1.9.3: procuração no certificado e Consulta CNAE
- **🤝 Procurações no certificado** (menu ☰ → Certificados): no certificado de uma pessoa (e-CPF) ou de um escritório
  (e-CNPJ), digite os CNPJ ou CPF que ele representa no portal e clique em **Vincular**. A empresa passa a entrar com
  esse certificado e o Espartano escolhe ela em "Representado por". Mostra a lista, com **Acessar** e
  **Tirar procuração**. O cadastro da empresa por procuração agora aceita e-CNPJ (escritório) e CPF representado.
- **🔎 Consulta CNAE** (menu ☰ → Empresas, no topo ou na linha da empresa): os CNAEs da empresa (principal e
  secundários, da Receita) ou um CNAE digitado (do Simples ou do MEI), com os códigos de serviço que combinam e os
  outros desdobros do mesmo item (ex.: 17.02.01 a 17.02.05). Só recomenda, nunca trava.
- Tabela de CNAE ampliada (ensino e treinamento, informática, engenharia, apoio administrativo, manutenção e outros).
  Apoio administrativo (8219-9/99) agora indica 17.02.02 (expediente, secretaria e apoio administrativo).
- Terminal: `python espartano.py cnae <CNPJ ou CNAE>` e `python espartano.py procuracao <certificado> <representado>`.
- Treinamento: guias e "Ver como faz" de **Procuração no certificado** e **Consulta CNAE** (tema Parametrização);
  skills do Claude e do Muse, prompts, LEIA-ME e README atualizados.

## Novidades da 1.9.2: ajustes do teste da 1.9.1
- Valor com espaço no milhar (**1 500,00**) agora vira 1.500,00 (antes virava 500,00 sem avisar) e a linha avisa
  para conferir. Vale também para "R$ 1 500,00" e valor antes do CPF/CNPJ.
- Planilha ou texto com as colunas trocando de lugar a cada linha (CPF/CNPJ;valor e valor;CPF/CNPJ) é lida certo,
  inclusive valor que o Excel encurtou (2300,4 ou 99.9).
- Texto com linhas separadas por espaço e só algumas com Tab não perde mais a 1ª nota.
- CPF/CNPJ escrito só com espaços ("111 444 777 35") é reconhecido; se os dígitos estiverem errados, a linha aparece
  com "CPF/CNPJ inválido" em vez de sumir.
- Lista de Serviço mostra o nome de cada código (ex.: 14.01 Manutenção e conserto, 14.06 Instalação e montagem,
  14.02 Assistência técnica).
- Janela estreita: "Muse TESTE" não quebra mais em duas linhas no seletor.

## Novidades da 1.9.1: tabela com cara de planilha, tela que se ajusta e treinamento por temas
- **Tabela como o Excel** em "🧱 Montar a tabela aqui": linhas e colunas divididas, cabeçalho e coluna do CPF/CNPJ
  fixos ao rolar, célula vermelha onde falta algo. CPF/CNPJ, valor (1000, 10000,00) e CEP podem ir com ou sem pontos:
  o Espartano arruma sozinho. Enter desce para a próxima linha.
- **Coluna Serviço com lista**: serviços que a empresa já usou e os indicados pelo CNAE, **Preenchimento automático**
  e, no fim, **Nenhum desses: digitar o código** (com ou sem pontos, ex. 1401).
- **Colar um texto** agora explica como escrever, com 3 exemplos prontos (dados inventados). Dá para colar tudo numa
  linha só, do WhatsApp ou do e-mail: o Espartano separa as notas, junta nota quebrada em duas linhas, entende valor
  antes do CPF/CNPJ e avisa "Separei N notas que estavam juntas: confira". Bateria de 36 textos bagunçados: 36 certos.
- Planilha com colunas trocadas só em algumas linhas: o Espartano acha o CPF/CNPJ ou o valor fora do lugar e avisa
  na linha. Mesmo CPF/CNPJ com nomes diferentes (ou o contrário) na lista também gera aviso.
- **Tela que se ajusta ao Windows** (metade, terço, quarto e tela cheia): o seletor Você/Espartano/Claude/Muse vira
  uma faixa fixa logo abaixo do topo e os cartões de "Emitir nota" ficam compactos.
- "Cancelar nota" saiu da tela Emitir nota (continua no menu ☰).
- **Central de treinamento por temas**: Parametrização, Portal, Emissão de nota, Cancelamento, Baixar notas, Claude e
  Muse, Ajuda. Clique no tema e aparece a lista compacta dos treinamentos dele, cada um com o passo a passo e
  **▶ Ver como faz**. A tela em que você está já abre no tema certo. Novos guias: uma nota, fila, modelos, portal.
- Tutorial animado não mostra mais "Clique em ." vazio. Terminal: `fila <CNPJ> lote` dá mensagem clara se o arquivo
  não existe, mostra as colunas numeradas e conta os CPF/CNPJ inválidos.

## Novidades da 1.9.0: muitas notas de uma vez, mais fácil
- **Menu ☰ → Emitir nota** (no lugar de "Fila de notas"): uma nota, várias em fila, **muitas notas** (planilha, texto ou
  tabela), ver a fila e testar em rascunho. **Cancelar nota** continua direto no menu.
- **Muitas notas: planilha, texto ou tabela**: quatro jeitos de trazer as notas: baixar a planilha modelo, subir a
  planilha preenchida (até uma planilha sua, fora de ordem), colar um texto ou **🧱 montar a tabela na tela**. Na tabela,
  CPF pede CEP e número (ficam em vermelho até preencher) e dá para colar do Excel dentro dela.
- **🧱 Editar como tabela**: depois de ler o texto ou a planilha, leva as notas para a tabela para arrumar o que ficou
  bagunçado e ler de novo.
- **Serviço em branco**: o Espartano pergunta se usa o **serviço desta empresa** ou se **indica outro** (lista pelo
  histórico e pelo CNAE).
- Lista sem cabeçalho: o número do endereço (sem "nº") é reconhecido pela coluna que anda junto com o CEP.
- **Pelo terminal (Claude)**: `fila <CNPJ> lote <planilha>` ou `--texto "…"` mostra o resumo; `--criar` põe na fila.
- **Treinamento**: novo guia e tutorial animado "Muitas notas de uma vez", prompt **Muitas notas (planilha, texto ou
  tabela)** e as skills do Claude e do Muse com o passo a passo da emissão em lote.

## Novidades da 1.8.9: valores sem centavos
- Lista com todos os valores sem centavos (ex.: 500, 700, 800): uma 1ª linha sem CPF/CNPJ continua sendo nota (não é
  confundida com título), também quando há código do cliente na 1ª coluna.
- Texto livre: CPF/CNPJ colado no valor com vírgula ("…-09,250" ou "…-09,1.250,00") é lido.

## Novidades da 1.8.8: complementar certo e nenhuma nota some
- Escolher o complementar pela lista da ficha grava só os 3 dígitos (ex.: 009), como o portal espera. Código que não
  está na lista do portal deixa a ficha como rascunho, com exemplos certos.
- A lista de complementares guardada se completa sozinha quando o portal mostra mais opções.
- Lista: uma 1ª linha que é nota sem documento (ex.: "Fulano;;500") não é mais tratada como título. Quando a 1ª
  linha é ignorada como título, o Espartano avisa qual foi.
- A mensagem de erro do teste não é mais cortada (mostra as opções de complementar).
- Texto livre: CPF colado na vírgula ("12.345.678-09,250,00") é lido.

## Novidades da 1.8.7: lista de complementares na ficha
- O campo **Código complementar municipal** da ficha mostra a lista completa de opções que o portal já apresentou
  para aquele município e serviço, com as do ramo da empresa (pelo CNAE) primeiro. A mensagem de erro também mostra
  primeiro as do seu ramo.
- Tela estreita com a página rolada: a folga abaixo da faixa azul não cresce mais.
- Texto livre: CPF seguido de vírgula (ex.: "12.345.678-09, 250,00") é lido; título só com número na 1ª linha não
  vira nota.

## Novidades da 1.8.6: complementar e lista
- **Código Complementar Municipal**: quando o portal barra por falta dele, a mensagem mostra as opções que o portal
  oferece para escolher na ficha. O Espartano guarda que aquele município pede complementar para aquele serviço: da
  próxima vez a ficha já avisa antes e não fica "pronta" sem ele. Em empresa sem notas, a ficha avisa para conferir
  quando o município costuma pedir complementar.
- **Lista**: título curto na 1ª linha ("Nº", "R$", uma letra) não vira nota; CPF que perdeu o zero da frente
  (ex.: 12.345.678-09) é lido também no texto livre.
- **Aviso**: ao ler as notas para cancelar, o aviso diz "lendo as notas no portal" (cancelando só quando cancela).
- **Tela estreita**: a faixa azul não cobre mais o título da página.

## Novidades da 1.8.5: pergunta do fim do teste só em quem testou
- A pergunta "Emitir de verdade ou cancelar estas notas?" do fim do teste em rascunho agora aparece **só na tela que
  mandou testar**. Se o teste foi feito pelo Claude, pelo Muse ou por outra tela aberta, a sua tela não abre a
  pergunta: a fila mostra as notas testadas, cada uma com o seu botão, para você decidir com calma.

## Novidades da 1.8.4: correções do reteste
- **Aviso de trabalhando na hora**: o aviso azul e o selo lateral aparecem no mesmo instante em que o trabalho começa
  (antes demorava alguns segundos) e ficam até 3 segundos depois do fim. Também aparecem no login feito pelo terminal
  com a tela fechada, ao abrir o portal e ao baixar notas. Ler notas para cancelar ou conferir já não trava a tela.
- **Lista/planilha mais esperta**: colunas separadas de CNPJ e CPF; linha de total sem documento é pulada; título na
  primeira linha é ignorado; linha com CNPJ e CPF usa o CNPJ e avisa; linha com dois documentos pede uma nota por
  linha; código de serviço que não existe na LC 116 ou alíquota estranha ficam marcados para corrigir (nada é trocado
  em silêncio); mais nomes reconhecidos para a coluna de valor (honorários, mensalidade, preço…).
- **Empresa sem notas aprendidas**: o serviço é sugerido pelo CNAE (ex.: conserto/manutenção → 14.09.01, 14.05.01).
- **Mensagens mais claras** quando o portal pede código complementar ou NBS que não está na lista dele, e quando o
  navegador não conecta. A busca do tomador tenta 3 vezes. Trava de login de um programa que já fechou é solta sozinha.
- **Revisão**: a conferência da alíquota só é feita quando o portal mostra a porcentagem na revisão.
- **Tela**: o aviso da tela não cobre o topo, o botão de baixar some quando há uma janela aberta e as tabelas rolam
  na tela estreita.

## Novidades da 1.8.3: selo de "trabalhando" e lista que conversa
- **Selo na lateral direita** da tela ("🛡️ Espartano / Claude / Muse · trabalhando agora · não mexa no mouse nem no
  teclado") enquanto qualquer um deles mexe na tela. A faixa, o selo e a borda azul aparecem juntos (antes a borda
  vinha primeiro e a mensagem depois).
- **"Você está tentando emitir…"**: ao montar a lista, o Espartano resume o que entendeu (quantas notas, para CNPJ,
  CPF ou sem identificar, total, serviço, competência e como leu cada coluna). **Sim, é isso** segue; **Não, ajustar
  as colunas** abre a tabela de colunas.
- **Tabela de colunas ajustável**: diga o que é cada coluna pelo menu ou **arrastando o rótulo** de uma coluna para
  outra; "Ler de novo com estas colunas" refaz a lista. As colunas podem estar em qualquer ordem (ex.: valor na
  primeira, CNPJ na última); só cada linha precisa ter os dados da mesma nota. Cabeçalho com nomes diferentes (ex.:
  "Doc", "Total") é completado pelo formato das linhas.

## Novidades da 1.8.2: aviso "estou trabalhando" sempre visível
- O aviso azul (borda na tela e faixa "O Espartano está trabalhando. Não mexa no mouse nem no teclado.") aparece em
  **tudo** o que mexe no portal ou no teclado: fila, nota única, teste em rascunho, login (também o feito pelo
  terminal ou pelo Claude), cancelar, conferir/baixar notas, ler notas no portal, trocar de empresa e colar o pedido
  no Claude. Quando o Claude ou o Muse estão trabalhando, o aviso diz quem é.
- O aviso volta para cima de todas as janelas a cada 3 segundos (o navegador do portal não o cobre mais) e não some
  no meio de uma nota demorada feita pelo terminal. A tela do Espartano mostra a mesma faixa no topo.
- Se o aviso não conseguir abrir, o motivo fica em dados\aviso_erro.txt.

## Novidades da 1.8.1: lista mais esperta, fim do teste e janela de qualquer tamanho
- **Depois do teste em rascunho** o Espartano pergunta: **emitir estas notas de verdade** (pede a sua confirmação de
  responsabilidade e usa os rascunhos que o teste deixou) ou **cancelar estas notas** (saem da fila; nada é emitido).
- **Janela pequena, de lado ou no canto**: o topo se arruma sozinho (esconde textos e botões secundários conforme o
  espaço) e as páginas viram uma coluna; nada fica sobreposto.
- **Leitura da lista**: lista sem cabeçalho é lida pelo formato de todas as linhas (o código do cliente não vira mais o
  valor; com duas colunas de números, o Espartano pergunta qual é o valor). Valores "1.500", "1,500.00" e "R$ 1500"
  ficam certos. Alíquota "6", "6%" ou célula em porcentagem vira 6,00 (e avisa se for diferente da do mês). Código do
  serviço "1401" ou "14.01" é aceito. CPF que perdeu os zeros é reconhecido. Linha de TOTAL é pulada. Texto livre,
  separado por vírgula ou por espaço também é lido. CSV do Excel (ANSI) mantém a Observação. Planilha .xls ou
  corrompida dá uma mensagem clara.
- **Validação na lista**: dígito do CPF/CNPJ, e-mail, CEP (00000-000 não vale), alíquota; corrigir um campo atualiza a
  situação da linha; "Marcar todas" não marca as com problema; nota que já está na fila é avisada. O código de serviço
  sugerido já vem preenchido (o mais usado nos últimos 3 meses).
- **Robô**: endereço do tomador CPF (marca "Informar endereço", CEP + Tab, número e complemento); CNPJ com CEP da
  Receita inexistente usa o CEP da lista; travessão, aspas curvas, reticências, < e > são trocados antes de digitar;
  a revisão confere também o local da prestação e a alíquota do Simples.
- **Local da prestação** da lista = o município da empresa (ou o da coluna Município), não o da última nota.
- **A fila não para por causa de uma nota**: erro só daquela nota fica marcado e a fila segue; ela para quando não dá
  para saber se a nota saiu, quando o portal cai ou depois de 3 erros seguidos.

## Novidades da 1.8.0: fila por planilha ou lista, e fila sem nota duplicada
- **Emitir → Planilha ou lista**: baixe a planilha **desta empresa** (.xlsx, com a empresa no topo, os serviços dela e a
  alíquota do mês) ou **cole uma lista** de qualquer lugar (Excel, TXT, e-mail), com ou sem cabeçalho. Colunas:
  CPF/CNPJ* e valor* (obrigatórios), código do serviço, alíquota, observação, e-mail, e **CEP e número para CPF**.
  Planilhas de clientes com colunas CNPJ e CPF separadas, "Valor atual" e "E-mail" também são reconhecidas; colunas que
  não interessam (código do cliente, NF…) são ignoradas.
- O Espartano monta a lista com o padrão da empresa e **sugere**: o código de serviço que a empresa mais usa (nas linhas
  sem código), a alíquota do Simples do mês e a descrição do modelo (para CPF troca "uso industrial e comercial" por
  "uso residencial e doméstico"). Você confere, muda na própria lista, marca as notas e põe na fila. Linhas repetidas
  (mesmo CPF/CNPJ e valor) são avisadas.
- **Sem CPF/CNPJ na lista**: se a planilha ou a lista não traz o CPF/CNPJ do tomador (coluna faltando ou vazia), o
  Espartano pergunta se é uma emissão **sem identificação do tomador**. Sim = as notas vão como "Tomador NÃO
  identificado"; não = você digita o CPF/CNPJ na própria lista. Escrever "não identificado" na coluna também vale.
- **Observação e forma de faturamento** (opcionais): dá para aplicar uma observação e a forma de faturamento (boleto,
  PIX…) em todas as notas que estão sem; as duas entram no fim da descrição. Sem observação também emite.
- **Tomador pessoa física (CPF)**: a ficha pede CEP e número; o robô preenche o endereço no portal (busca pelo CEP).
- **Sem nota duplicada**: se o portal cair ou travar no meio da fila, o Espartano entra de novo, **confere em Notas
  Emitidas se a nota saiu** (mesmo tomador e valor, no dia) e só então decide: se saiu, marca como emitida e segue; se
  não saiu, tenta a mesma nota de novo (até 2 vezes) e continua de onde parou. Se não der para conferir, a fila para e
  pede para você conferir. Uma nota que ficou "emitindo" (o Espartano fechou no meio) é conferida no portal antes de
  qualquer outra coisa e nunca é emitida de novo sozinha.

## Novidades da 1.7.4: aviso de nota emitida por cima de tudo
- Quando uma nota **de verdade** é emitida (pela fila, ou quando o Claude ou o Muse avisam), abre uma janelinha
  **sempre por cima de todas as outras**, com o número da nota e a hora, que só some quando você clica em
  **Abrir o Espartano** ou **Fechar**. Antes, o Windows às vezes não deixava a tela do Espartano vir para a frente.
- A tela do Espartano também vem para a frente com mais força e, se o Windows segurar, pisca na barra de tarefas.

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

---
<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
