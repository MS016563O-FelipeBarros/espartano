# Espartano: prompts de início de nota e aprendizado do portal (20/12/2026)

Material para entrar no pacote do Espartano: prompts que a pessoa (ou o WhatsApp) manda, regras para o Claude e o
Muse, a trava CNAE × serviço e o passo a passo do portal testado em 19 e 20/12/2026. Sem dados de cliente.

---

## 1. Dois modos, sempre ditos no prompt

| Palavra no pedido | O que acontece |
|---|---|
| **TESTE** (ou "em rascunho", "simula") | Preenche tudo até a tela **Emitir NFS-e** (revisão), confere e **para**. A DPS fica em *Notas → Rascunhos*. No fim: botão **✅ Avisar que terminei → Terminei o teste** na janela do Espartano (o Claude também pode usar `avisar?quem=claude&fim=1&teste=1&cnpj=<CNPJ>`). |
| **EMITIR** (ou "pra valer") | Mesmo caminho; na revisão mostra o resumo e **só clica em Emitir depois do "pode"** da pessoa. No fim: **✅ Avisar que terminei → Emiti a nota** (ou, só o Claude, `avisar?...&numero=&chave=`). |

Sem a palavra, o padrão é **TESTE**. Nunca escreva a palavra TESTE na descrição da nota.

---

## 2. Prompt de início: Claude (chat ou pedido vindo do WhatsApp)

```
ESPARTANO · NOTA · MODO: TESTE            (ou: EMITIR)
Empresa (prestador): <CNPJ ou nome como está no Espartano>
Tomador: <CNPJ/CPF> <nome, se souber>
Serviço: <o que foi feito>             Código/NBS: <se souber; senão o padrão do serviço no Espartano>
Valor: R$ <0,00>                        Competência: <dd/mm/aaaa; vazio = hoje>
ISS retido: <não/sim>                   Observação: <matriz/filial, e-mail do tomador, etc.>
```

O Claude faz, nesta ordem:
1. `python espartano.py login <CNPJ> --executor claude` (o Espartano faz o login e acende o aviso azul).
2. Lê `http://127.0.0.1:8766/leia/claude` (regime, CNAE, serviços permitidos, alíquota do Simples).
3. Usa o **padrão do serviço** (em /leia/claude): código nacional, complementar e NBS. Confere com a **última nota do
   mesmo tomador**; se ela tiver código, complementar ou NBS diferente do padrão, **para e pergunta** antes de emitir.
4. Roda o **validador** e confere os **serviços recomendados** (seção 4). Fora do recomendado: mostra o aviso e só segue se a pessoa mandar.
5. Preenche o portal pelo passo a passo da seção 5.
6. Na revisão, confere valor, tomador, competência, código, NBS, descrição e retenção.
   - TESTE: para aí e chama `avisar?quem=claude&fim=1&teste=1&cnpj=<CNPJ>`.
   - EMITIR: mostra o resumo, espera o "pode", clica em **Emitir NFS-e**, lê número e chave e chama `avisar?...`.
7. O Espartano volta para a frente. Registrar o aprendizado (sem dados de cliente) em `aprendizado.md`.

**Várias notas**: uma por vez, sempre o ciclo completo (1 a 7). Mesma empresa: não precisa repetir o login enquanto
a sessão do portal (20 min) estiver viva.

**Usar o robô do Espartano** (mais rápido, ~15 s por nota): em vez dos passos 5 e 6, o Claude cria as fichas e manda
a fila: `python espartano.py fila <CNPJ> adicionar --pronta --competencia ... --tomador ... --servico ...
--complementar ... --nbs ... --descricao "..." --valor ... --iss_retido nao --aliquota_iss ...` e depois
`python espartano.py fila <CNPJ> emitir --teste`. A emissão de verdade pela fila é sempre com o clique da pessoa na tela.

---

## 3. Prompt de início: Muse (🧪 fase de TESTE: o Muse preenche a ficha, o Espartano emite)

```
Você vai preparar uma NFS-e no Espartano. Você está em fase de TESTE: você só preenche a ficha na janela do
Espartano e quem emite é o Espartano. Não preencha nem clique no portal. MODO: TESTE  (TESTE = a caixa "Emitir em
teste" marcada: o Espartano preenche o portal e para na revisão; a nota fica em Rascunhos. EMITIR = deixe a ficha
pronta e eu clico em Emitir.)

1. Abra o Espartano (atalho na Área de Trabalho ou Ctrl+Shift+H). Confira o selo do topo: "Livre".
2. Clique em "Selecionar empresa", escolha <EMPRESA>, clique em "Muse" no topo e leia o pop-up "Muse, leia-me".
   Não digite endereço local.
3. No alto do pop-up, clique em "Já li: fechar e preencher a ficha".
4. Na ficha, clique no botão do serviço (os aprendidos já preenchem quase tudo). Se escolher um serviço fora do
   recomendado, aparece o aviso de responsabilidade: me mostre e só siga se eu mandar.
5. Preencha a ficha, clique em "Validar" e em "Marcar pronta" e me mostre o resultado.
6. MODO TESTE: com "Emitir em teste" marcado e o meu OK, clique em "Emitir" e não mexa em nada até o Espartano
   avisar. MODO EMITIR: não clique; me diga "Ficha pronta".
Dados da nota: tomador <CNPJ>, serviço <...>, valor R$ <...>, competência <...>.
```

---

## 3a. Prompt de início: muitas notas (Claude ou Muse)

```
Vou emitir várias notas pela empresa <EMPRESA> de uma vez. Quem emite é o Espartano. MODO: TESTE
1. Abra o Espartano → menu ☰ → Emitir nota → "Muitas notas: planilha, texto ou tabela".
2. Use a lista abaixo (ou a planilha que eu mandei): cole em "Colar um texto" ou suba em "Subir a planilha
   preenchida" e clique em "Montar a lista". (Claude pelo terminal: fila <CNPJ> lote <arquivo> e, com meu OK, --criar.)
3. Me mostre o quadro "Você está tentando emitir…". Se leu errado, ajuste as colunas ou use "Editar como tabela".
4. Se faltar serviço, me pergunte: o da empresa ou um indicado. Sem CPF/CNPJ: me pergunte se é sem identificar o tomador.
   Nunca invente CPF/CNPJ, valor ou CEP.
5. Ponha as notas sem problema na fila e rode o teste em rascunho. Emitir de verdade é comigo.
Lista: <cole aqui, uma nota por linha: CPF/CNPJ, valor, serviço, observação, e-mail, CEP, número e complemento se quiser (opcional)>
(Pode vir bagunçado ou numa linha só: o Espartano separa as notas e mostra para conferir.)
```

### Várias empresas em sequência (Claude ou Muse)

```
Vou emitir notas de várias empresas, uma depois da outra. Quem emite é o Espartano. MODO: TESTE
1. Espartano → ☰ → Emitir nota → "Muitas notas". Para cada empresa: "📥 Importe uma planilha de outra empresa",
   escolha a empresa e traga a lista dela. Cada nota fica na fila da própria empresa; nunca misture.
2. Em "🏢 Várias empresas em sequência", clique em "🔎 Conferir antes" e me mostre o que faltar (certificado,
   cadastro, regime, notas). (Claude pelo terminal: sequencia <CNPJ> <CNPJ> … --checar.)
3. Com o meu OK, "🧪 Testar em sequência". Emitir de verdade é comigo (botão "Emitir todas em sequência").
4. Me mostre o relatório final como ele está: feitas, valor total, erros, sem confirmação e não tentadas.
Empresas e listas: <empresa 1: lista> · <empresa 2: lista> …
```

### Várias empresas numa planilha só (Claude ou Muse)

```
Tenho uma planilha com notas de várias empresas misturadas. Quem emite é o Espartano. MODO: TESTE
1. Espartano → ☰ → Emitir nota → "Muitas notas" → "📚 Várias empresas numa planilha". A planilha precisa da coluna
   Empresa (CNPJ ou nome do cadastro); se não tiver, baixe a planilha modelo dela e me peça para preencher.
2. Suba a planilha e me mostre o quadro por empresa e as linhas recusadas (empresa não reconhecida) com o motivo.
   Nunca troque a empresa de uma linha por conta própria. Nome parcial ("Você quis dizer…?") é recusado: quem escolhe
   a empresa da linha sou eu. A empresa que emite é sempre pelo CNPJ completo. (Claude pelo terminal: varias <arquivo>; com meu OK, --criar.)
3. Com o meu OK, "Pôr na fila de cada empresa" e depois "🏢 Várias empresas em sequência" → "🔎 Conferir antes" →
   "🧪 Testar em sequência". Emitir de verdade é comigo.
4. Me mostre o relatório final como ele está.
```

### Baixar notas de uma empresa

```
No Espartano → ☰ → Baixar notas: escolha a empresa <EMPRESA> no campo Empresa (não troque o login do portal), o
período <PERÍODO>, e baixe <XML / PDF / os dois>. Gere também o "📊 Relatório (planilha)". Se faltar PDF, me avise:
o PDF vem do app Baixar NFS-e e o DANFSe do portal pede o "não sou robô", que é comigo.
```

---

### Nota de 2027 com IBS/CBS (Claude ou Muse)
```
Emita pelo Espartano uma nota de 2027 da empresa [CNPJ]. Antes, confira em Modelos de emissão o card 🧾 IBS/CBS e,
no serviço, cClassTrib, CST e indicador da operação. O que for indicação, mostre para mim e espere eu confirmar.
Se a ficha barrar por falta de algo, me pergunte: não escolha sozinho.
```

## 4. Serviços recomendados (não é trava) e responsabilidade

| Resultado | Ação |
|---|---|
| ✅ Serviço **aprendido** (já emitido pela empresa; vem com todos os campos) | Segue. |
| ✅ Serviço **permitido pelo CNAE** e nunca emitido | Segue; confira NBS, complementar e descrição. |
| ⚠ Serviço **fora do CNAE e do histórico** (ex.: advocacia numa empresa sem CNAE de advocacia) | Aviso: "o Espartano não se responsabiliza". Só segue se a pessoa clicar em **OK, estou ciente**. |
| ⛔ Simples/MEI com IBS/CBS destacado em 2026 | Erro de preenchimento: não destaque. |

Os parâmetros que o Espartano preenche sozinho (código, NBS, complementar, alíquota, observações) são **indicação**.
Antes de **qualquer** emissão (teste ou de verdade) sobe o aviso de responsabilidade: quem dá o comando responde pela
emissão. O Muse e o Claude só confirmam no teste e com o OK da pessoa.

---|---|
| ✅ Código na lista de **Serviços permitidos** do leia-me (item da LC 116 compatível com o CNAE) | Segue. |
| ✅ Código **já usado** em nota anterior da empresa (histórico) | Segue, citando a nota de origem. |
| ⚠ Código fora da lista, mas parecido (mesmo item, subitem diferente) | Pergunta antes de preencher; mostra o sugerido. |
| ⛔ Código fora das atividades da empresa e fora do histórico | **Não preenche.** Explica e pede validação do contador. |
| ⛔ MEI com serviço fora da lista do MEI, ou atividade regulamentada sem registro | **Não preenche.** |
| ⛔ Simples/MEI com IBS/CBS destacado em 2026 | **Não preenche.** |

Visto no teste: numa empresa com "regime não informado" o validador avisou "código diferente do CNAE" e mesmo assim
deu PODE EMITIR, porque o código vinha do histórico. Está certo, mas o prompt deve mostrar esse aviso à pessoa.

---

## 5. Passo a passo do portal (Emissor Nacional, versão 1.8, dezembro/2026)

**Pessoas** (`/DPS/Pessoas`)
1. Data de competência (dd/mm/aaaa) + Tab. Só depois aparece **"Preencher as informações IBS/CBS?"** → **Não** em 2026
   (Simples/MEI). A partir de 01/01/2027: Simples e regime regular = **Sim**; MEI = o que o contador decidiu (Modelos de emissão).
2. **"Você irá emitir esta NFS-e como?"** → Prestador. O portal carrega município, CNPJ e razão social do prestador.
3. **Regime de apuração do Simples** (select "chosen") → "federais e municipal pelo Simples Nacional".
4. "Compra governamental" fica travada quando IBS/CBS = Não (não mexer). Com IBS/CBS = Sim: **compra governamental** e
   **destinatário é o próprio adquirente** (respostas da empresa em Modelos de emissão → 🧾 IBS/CBS).
5. Tomador: "Brasil" já vem marcado. Digitar CPF/CNPJ + Tab → o portal **puxa nome e endereço sozinho**.
   Conferir o nome. E-mail só se o pedido trouxer.
6. Avançar.

**Serviço** (`/DPS/Servico`)
1. **Primeiro** o município da prestação (select2; buscar pelo nome). O código só aparece certo depois dele. Outro município (ex.: obra em outra cidade) funciona.
2. Código de tributação nacional (select2; buscar "17.14.01" ou "171401" ou parte do nome).
3. Código complementar municipal (chosen) → mesmo da última nota (ex.: "17.14.01.001").
4. "Imunidade, exportação ou não incidência?" → **Não**. Isso libera o NBS e a descrição.
5. NBS (chosen) → o do **padrão da empresa** para o serviço (se a última nota fugir dele, pergunte). Descrição → modelo do
   padrão trocando mês/valor; se a pessoa pedir uma **observação pronta** (ex.: honorários), use a da empresa com o mês.
   Com IBS/CBS = Sim: **CST** (3 primeiros números do cClassTrib) → **cClassTrib** (carrega depois do CST) → **Indicador da
   operação**, do padrão do serviço ou da indicação do Anexo VIII. Mais de uma opção e nada no padrão: **pergunte**.
6. Avançar.

**Valores** (`/DPS/Tributacao`)
1. Valor do serviço + Tab (aparecem as perguntas do ISS).
2. Retenção do ISSQN → Não (ou Sim, se o histórico/pedido disser). Ajuste da base de cálculo → Não.
3. PIS/COFINS → "00 - Nenhum"; tipo de retenção → "0 - Não retidos". IRRF, CSLL, CP e descontos só se a ficha trouxer.
   Suspensão da exigibilidade e benefício municipal → Não (se for Sim, a pessoa emite direto no portal).
4. Valor aproximado dos tributos → "Informar alíquota do Simples Nacional" e digitar a alíquota (ex.: 6,00).
5. Avançar → tela **Emitir NFS-e** (revisão). A DPS já está salva em Rascunhos.

**Rascunhos**: *Notas → Rascunhos*, menu ⋮ da linha → Editar ou Excluir (confirma com SIM).

## Que códigos de serviço posso usar? (Consulta CNAE)
```
Abra o Espartano → Empresas → 🔎 Consulta CNAE, escolha a empresa <nome/CNPJ> (ou digite o CNAE <código>) e me diga
quais códigos de serviço ele indica para cada CNAE (principal e secundários). Claude pelo terminal:
python espartano.py cnae <CNPJ>. É só recomendação: eu confirmo com o contador.
```

## Montar o padrão de emissão (contador)
```
Abra o Espartano → Modelos de emissão da empresa <nome/CNPJ>. Use "Sugerir pelo CNAE", confira código, complementar e
NBS de cada serviço e me mostre o resumo. Depois exporte o padrão (.md) para eu mandar ao cliente.
Claude pelo terminal: python espartano.py padrao exportar <CNPJ>. Não grave nada sem eu confirmar.
```

## Alíquota do Simples do mês (fechamento)
```
Leia o fechamento do Simples (Declaração ou Extrato do PGDAS-D) da empresa <nome/CNPJ> e me diga a alíquota do Simples
para as notas do mês seguinte, a faixa e os avisos. Claude: python espartano.py simples <CNPJ> "<caminho do PDF>".
Só grave (--aplicar) depois que eu confirmar.
```

## Que NBS uso neste serviço?
```
Abra o Espartano → Empresas → 🔎 Consulta CNAE (ou o campo NBS da ficha) e me diga os NBS indicados para o serviço
<código, ex. 14.01.01> da empresa <nome/CNPJ>, com o nome de cada um e qual é o padrão da empresa. Claude pelo
terminal: python espartano.py nbs <código> <CNPJ>. É indicação: eu confirmo com o contador.
```

---
<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
