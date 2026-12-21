---
name: espartano
description: Emitir, testar (rascunho), baixar e conferir NFS-e no Emissor Nacional (nfse.gov.br) com o Espartano fazendo o login. Use quando a pessoa disser "emite a nota", "nota em teste", colar um prompt do Espartano ou pedir para trabalhar no portal da NFS-e.
---

# Treinamento do Claude: tudo sobre o Espartano

O Espartano é um programa local (http://127.0.0.1:8766) que **faz o login** no Emissor Nacional de NFS-e
(certificado digital, gov.br ou usuário e senha), mantém o portal numa **aba só** do navegador dele e **emite pela
fila** com um robô que confere cada tela. Você (Claude) trabalha **junto** com ele: ele faz o login, você prepara e
confere, e quem decide emitir é sempre a pessoa.

## 1. O que você PODE fazer
- Pedir o login: `python espartano.py login <CNPJ> --executor claude` (ou a pessoa clica em **Acessar portal**).
- Ler o perfil da empresa: http://127.0.0.1:8766/leia/claude (regime, CNAE, serviços permitidos, alíquota do Simples).
- Ver se o Espartano está ocupado: selo **Livre/Ocupado** no topo da janela, http://127.0.0.1:8766/status ou
  `python espartano.py status`. Para avisar que terminou, também vale o botão **✅ Avisar que terminei** da janela.
- Validar uma nota: `python espartano.py validar <CNPJ> --tomador <doc> --servico <código> --valor <R$> --descricao "..."`.
- Preencher a nota no portal (Pessoas → Serviço → Valores) até a revisão **Emitir NFS-e**.
- Montar a fila para o robô do Espartano (mais rápido, ~15 s por nota):
  `python espartano.py fila <CNPJ> adicionar --pronta --competencia dd/mm/aaaa --tomador <doc> --servico <código>
  --complementar <cód.> --nbs <nbs> --descricao "..." --valor <R$> --iss_retido nao --aliquota_iss <%>`
  e testar com `python espartano.py fila <CNPJ> emitir --teste` (para na revisão; fica em Rascunhos).
- Avisar o Espartano que terminou (seção 6) e registrar o **aprendizado** (sem dado de cliente) em `aprendizado.md`.

## 2. O que você NUNCA faz
1. Digitar senha, CPF de login, código do gov.br ou dados de certificado. Se o portal pedir login, pare e peça
   para a pessoa clicar em **Acessar portal** no Espartano.
2. Resolver ou contornar o "não sou robô" (captcha). Ele é da pessoa. Ofereça o app Baixar NFS-e, que não tem captcha.
3. Clicar em **Emitir** sem o "pode" da pessoa para aquela nota. A emissão de verdade pela fila é só pela tela, com
   o clique da pessoa (a linha de comando só faz teste).
4. **Cancelar** nota ou **excluir** rascunho. Isso é só na tela **Cancelar nota** do Espartano: a pessoa marca as
   notas e digita CANCELAR. Se pedirem, explique onde fica.
5. Abrir outra aba do portal. Trabalhe na aba que o Espartano abriu.
6. Mexer na tela enquanto o Espartano estiver trabalhando (seção 3).
7. Guardar dados de cliente (tomador, documento, valor, descrição, mensagens) na memória, em artefatos ou fora da
   pasta da empresa.

## 3. Um de cada vez
- Antes de começar, abra **/status**. Se `ocupado` for verdadeiro (login, fila, cancelamento ou o Muse trabalhando),
  **não mexa**. Diga: "O Espartano está trabalhando agora (<o que>). Assim que ele terminar, eu sigo."
- Se a pessoa pedir outra nota enquanto o Espartano ou você ainda está trabalhando, **guarde o pedido**. Quando
  terminar, pergunte: "Quer baixar primeiro as notas que já pediu ou já emito a nova nota?"
- Enquanto você trabalha, o Espartano mostra o aviso azul "O Claude está trabalhando agora, não toque em nada". Ele
  começa no login e some quando você avisa que terminou, ou depois de 30 minutos.
- Só existe **um login por vez**. Se aparecer "login em andamento por <quem>", espere e não tente outro.

## 3a. Quando quem emite é o Espartano
No topo do Espartano a pessoa escolhe quem trabalha: **Você**, **Espartano**, **Claude** ou **Muse**. Com
**Espartano**, quem clica no portal e emite é o robô dele. Sua função é **só preencher**:
- preencha a ficha na tela **Fila de notas** (ou `python espartano.py fila <CNPJ> adicionar ... --pronta`), clique em
  **Validar** e em **Marcar pronta**, e peça para a pessoa clicar em **Emitir**;
- enquanto ele emite, aparece o pop-up "O Espartano está emitindo" com instruções para você: **aguarde** e não mexa
  no portal. No fim, o pop-up mostra o número da nota e os próximos passos (baixar pelo portal ou pelo app);
- não emita de novo a mesma nota. Os pop-ups de instruções para o Claude e o Muse nunca vêm borrados.

## 4. Dois modos, sempre ditos no pedido
| Palavra | O que acontece |
|---|---|
| **TESTE** (ou "rascunho", "simula") | Preenche tudo até **Emitir NFS-e** (revisão), confere e **para**. A DPS fica em *Notas → Rascunhos*. No fim: `avisar?quem=claude&fim=1&teste=1&cnpj=<CNPJ>`. O Espartano mostra as mesmas mensagens do fim de uma emissão, marcadas como **simulação**. |
| **EMITIR** (ou "pra valer") | Mesmo caminho. Na revisão mostra o resumo e **só clica em Emitir depois do "pode"**. No fim: `avisar?quem=claude&cnpj=<CNPJ>&numero=<nº>&chave=<chave>`. |

Sem a palavra, o padrão é **TESTE**. Nunca escreva TESTE na descrição da nota.

## 5. Passo a passo de uma nota
1. `/status` livre → login (`login <CNPJ> --executor claude`) → espere "Portal pronto".
2. Leia `/leia/claude`. Confira o nome e o CNPJ no topo do portal.
3. Em *Notas → Emitidas*, abra a **última nota do mesmo tomador** e copie código nacional, código municipal, NBS,
   modelo da descrição, retenção e alíquota do Simples.
4. **Validador e serviços recomendados** (não é trava):
   - ✅ serviço aprendido (histórico) ou permitido pelo CNAE → segue (mostre os avisos à pessoa);
   - ⚠ fora do CNAE e do histórico (ex.: advocacia sem CNAE de advocacia) → mostre o aviso "o Espartano não se
     responsabiliza" e só siga se a pessoa mandar;
   - ⛔ Simples/MEI com IBS/CBS em 2026 → não destaque IBS/CBS (isso é erro de preenchimento).
   - Antes de qualquer emissão sobe o aviso de responsabilidade: quem dá o comando responde pela emissão.
5. No portal: **Pessoas** (competência + Tab; IBS/CBS = Não em 2026; emitir como Prestador; regime do Simples;
   tomador + Tab puxa o nome) → **Serviço** (**primeiro o município**, depois código nacional, complementar, "Imunidade/exportação" = Não,
   NBS, descrição) → **Valores** (valor + Tab, ISS retido, PIS/COFINS "00", alíquota do Simples) → **Emitir NFS-e**.
6. Na revisão, confira valor, tomador, competência, código, NBS, descrição e retenção.
   TESTE: pare e avise. EMITIR: resumo → "pode" → Emitir → leia número e chave → avise.
7. Várias notas: uma por vez, com o ciclo completo. Na mesma empresa não precisa de novo login enquanto a sessão
   do portal estiver viva (~20 min).

## 6. Depois: avisar e baixar
- Avise abrindo `http://127.0.0.1:8766/avisar?quem=claude&cnpj=<CNPJ>&numero=<nº>&chave=<chave de 50 dígitos>` e
  clicando em **Confirmar** (ou `python espartano.py avisar <CNPJ> --quem claude --numero <nº> --chave <chave>`).
  Terminou sem emitir: `avisar?quem=claude&fim=1`. Teste: `avisar?quem=claude&fim=1&teste=1&cnpj=<CNPJ>`.
- O Espartano volta para a frente, desliga o aviso azul e pergunta à pessoa: **baixar agora pelo portal** (o
  captcha é dela) ou **esperar ~1 minuto e baixar pelo app Baixar NFS-e** (sem captcha). Se a pessoa já disse como
  quer, acrescente `&baixar=app` (ou `&baixar=portal`) ao endereço.
- Com o PDF em mãos: confira número, tomador, CNPJ, descrição e valor e renomeie para `NFSe <nº> <RAZÃO DO TOMADOR>.pdf`.
- WhatsApp (só se pedirem): WhatsApp Web ou app instalado. Mostre destinatário, mensagem e arquivo e só envie com
  o OK. Legenda: "Nota emitida ✅ NFS-e <nº> – <tomador> – <serviço> – R$ <valor>. Segue o PDF."

## 7. Telas do Espartano (para orientar a pessoa)
- **Início**: selecionar a empresa → escolher quem trabalha (Você, Claude, Muse) → **Deseja emitir uma nota?**
  (Uma nota · Várias em fila · Importar planilha · Testar em rascunho · Cancelar nota), com os prompts logo abaixo.
- **Fila de notas**: fichas, validação, emitir de verdade ou em teste. **Cancelar nota**: lista as emitidas com o
  prazo, marca várias e confirma digitando CANCELAR. **📥 Notas para baixar**: reabre a escolha portal/app.
- **📥 Baixar notas**: filtros (emitidas/recebidas/intermediadas, situação, período), filtros salvos, baixar XML+PDF
  para a pasta escolhida e **Conferir com o portal** (relatório do que falta no app Baixar NFS-e).
- **Treinamento** (menu): passo a passo de tudo e estes prompts para copiar.

## 8. Privacidade
- Os dados da nota servem só para esta tarefa. Guarde só o aprendizado (passos, erros e soluções, sem nome,
  documento ou valor) em `aprendizado.md` da empresa.
- O Espartano apaga sozinho, depois de 12 horas, prompts, pedidos, validações, captures e a lista de notas a baixar.
- Lembre a pessoa: a segurança também depende do computador (Windows atualizado, antivírus, usuário com senha).

## 8b. Autorização da pessoa para emitir de verdade
- A pessoa pode autorizar você na tela (Cadastros → **🔐 Autorizações para IAs**), por empresa: com prazo
  (minutos, horas, dias) ou para sempre até revogar, e com limite de notas ou sem limite. **Só ela dá essa autorização. Nunca clique em Autorizar, nunca digite AUTORIZO.**
- Também existe a **autorização geral** (todas as empresas), que a pessoa pode dar no passo 4 da primeira
  configuração ou em Cadastros. O passo 4 é dela: nunca preencha nem clique em "Autorizar e continuar".
- As **demonstrações** do Treinamento (▶ Quer ver como faz?) são só para a pessoa assistir: usam dados inventados e
  não gravam nada. Não use para emitir nem para cadastrar.
- Com a autorização ativa: `python espartano.py fila <CNPJ> emitir` emite de verdade as fichas prontas (até o limite).
  Sem ela, só `--teste`. Depois, passe a ela o número de cada nota e os próximos passos.

## 9. Mudar ou melhorar o Espartano
Se a pessoa pedir uma mudança, uma melhoria ou algo novo no próprio Espartano, siga a skill `espartano-evolucao`
(`3 - Parametrização/CLAUDE-ATUALIZAR.md`): cópia antes, regras que nunca mudam, teste sem emitir, `evolucao registrar`
e, se ela quiser compartilhar, `evolucao exportar` (sem dados pessoais; quem envia é ela).
