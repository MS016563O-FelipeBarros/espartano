# 🛡️ Espartano: comece por aqui

O Espartano faz o **login no Emissor Nacional de NFS-e** (www.nfse.gov.br), mantém o portal numa aba só e
**emite as notas com um robô que confere cada tela**, uma de cada vez. Quem trabalha no portal você escolhe no topo:

| Quem | O que faz |
|---|---|
| **Você** | O portal abre logado e você mesmo emite. |
| **Espartano** | O robô dele emite. O Claude e o Muse (ou você) só **preenchem** as fichas. |
| **Claude** | Emite pela extensão Claude in Chrome, com o seu "pode" em cada nota. |
| **Muse** | Emite pela janela do portal, com o seu "pode" em cada nota. |

Ele roda **só no seu computador**: sem servidor, sem conta, nenhum dado de cliente sai da máquina por causa dele.
Por isso a segurança também depende do computador (veja [SEGURANCA.md](SEGURANCA.md)).

## Mapa das pastas
| Pasta / arquivo | Para que serve |
|---|---|
| **CLAUDE - LEIA-ME PRIMEIRO.md** | Entregue ao Claude e peça: "leia este arquivo e instale o Espartano". Ele instala, organiza e cadastra as empresas. |
| **COMO INSTALAR - passo a passo.txt** | O passo a passo para instalar sem o Claude. |
| `INSTALAR.bat` | Instala (dois cliques). |
| `espartano.py` e `espartano.html` | O programa e a tela. Para mudar, use o seu Claude com o guia **CLAUDE-ATUALIZAR** (pasta 3). |
| `MANIFESTO.json` | A "impressão digital" da versão oficial: serve para o Espartano saber o que você mudou. |
| **1 - LEIA-ME** | Este guia, as [NOVIDADES](NOVIDADES.md) de cada versão e a [SEGURANÇA](SEGURANCA.md). |
| **2 - Instruções para emissão de nota** | O que você entrega ao Claude e ao Muse: **Treinamento do Claude**, **Treinamento do Muse** (cole uma vez no projeto do Claude ou na conversa do Muse) os **Prompts de início de nota** (modo TESTE ou EMITIR) e o **Teste do Muse** (nota de teste guiada). |
| **3 - Parametrização** | Instalar e configurar: **CLAUDE-INSTALAR** (resumo; o guia completo é o da raiz), **CLAUDE-ATUALIZAR** (como o seu Claude muda e melhora o Espartano e exporta as evoluções), **PARAMETRIZACAO** (todas as opções) e a **planilha modelo** da fila. |
| **4 - Skills** | Os arquivos de skill: `Claude/espartano` (instalada sozinha no Claude), `Claude/emissao-nfse-whatsapp` (validador de CNAE), `Claude/espartano-evolucao` (evoluir o Espartano) e `Muse/MUSE.md`. |

Depois de usar, aparecem também `dados\` (cadastros e configuração), `MD\` (uma pasta por empresa, com o
**LEIA PRIMEIRO** de cada uma) e `perfil_navegador\`. Elas ficam só no computador e nunca vão para o GitHub.

## Instalar
**Se o Windows ou o antivírus bloquear** o download ou o INSTALAR.bat: prefira receber o Espartano por **link** (GitHub
ou Google Drive) em vez de anexo. Na tela "O Windows protegeu o computador", clique em **Mais informações → Executar
assim mesmo**. Não desligue o antivírus. O programa é aberto (código em Python legível) e o único passo com
administrador é um script visível que libera o certificado automático no Chrome.

1. Instale o **Python 3.11 ou mais novo** (python.org, marque *Add python.exe to PATH*) e o **Google Chrome**.
2. Descompacte o `Espartano.zip` na **Área de Trabalho** (fica `Área de Trabalho\Espartano`).
3. Dois cliques em **`INSTALAR.bat`**: instala o que falta, cria o atalho com o capacete na Área de Trabalho (tecla
   **Ctrl+Shift+H** abre ou traz o Espartano para a frente) e copia a skill para o Claude.
4. Abra pelo atalho e siga o **Configurar** (conta do Google, quem emite, certificados, autorização das IAs, que é
   opcional, e liberar a escolha automática).

Recomendado: instale também o app **Baixar NFS-e** (Microsoft Store, CECHINEL). Com ele o Espartano baixa o XML e o
PDF (DANFSe) das notas sem o "não sou robô" do portal.

Prefere que o Claude instale? Entregue a ele o arquivo **`CLAUDE - LEIA-ME PRIMEIRO.md`** (na raiz) e peça: *"Claude,
leia este arquivo e instale o Espartano."*

## Usar
1. **Selecionar empresa** → escolha quem trabalha no topo (Você, Espartano, Claude, Muse) → **Acessar portal**.
2. **Deseja emitir uma nota?** (ou menu ☰ → **Emitir nota**) → Uma nota · Várias em fila · **Muitas notas: planilha,
   texto ou tabela** · Ver a fila · **Testar em rascunho** · **Cancelar nota** (também no menu). Os prompts ficam logo abaixo.
   **Muitas notas**: baixe a planilha modelo, suba a planilha preenchida (mesmo fora de ordem), cole um texto ou monte a
   tabela na tela. O Espartano mostra "Você está tentando emitir…", pergunta o serviço que faltar (o da empresa ou um
   indicado) e se as notas sem CPF/CNPJ vão sem identificar o tomador. Arrume o que precisar (**Editar como tabela**),
   ponha na fila, teste em rascunho e emita. Endereço (CEP, número, complemento) é opcional, também para CPF. A tabela da tela parece o Excel e a coluna Serviço
   tem a lista da empresa (ou digite o código). No texto, o ideal é uma nota por linha (a tela tem exemplos), mas dá
   para colar tudo numa linha só: o Espartano separa as notas e mostra para você conferir. Pontos são opcionais.
3. Enquanto alguém mexe no portal, aparece a **tarja azul** dizendo quem é: não toque no mouse nem no teclado.
4. No fim, a tela volta para a frente e pergunta como baixar: **pelo portal agora** (o "não sou robô" é seu) ou
   **pelo app Baixar NFS-e** (espera ~1 minuto, sem captcha). **📥 Notas para baixar** reabre a lista.
5. Teste em rascunho mostra as mesmas mensagens do fim, marcadas como 🧪 simulação. Nada é emitido.
6. **☰ → Treinamento** é a central de treinamentos por **tema** (Parametrização, Portal, Emissão de nota, Cancelamento,
   Baixar notas, Claude e Muse, Ajuda): clique no tema e veja os treinamentos dele, com o passo a passo de cada tela, com o botão **▶ Quer ver como faz?** (o mouse anda na tela e mostra onde clicar, com dados inventados), e os treinamentos do Claude e do Muse para copiar.
7. **Olhinho** (no topo e em cada pop-up): borra ou mostra os dados. As instruções para o Claude e o Muse nunca
   vêm borradas.

8. **☰ → Cadastros → Modelos de emissão**: o que o Espartano aprendeu de cada empresa (serviços, NBS, local, ISS, descrição,
   regime e alíquota do Simples do mês). Revise e refaça quando mudar.
9. Antes de qualquer emissão sobe o **aviso de responsabilidade**: o Espartano executa o que foi preenchido; quem dá
   o comando responde pela emissão. Serviço fora do recomendado pelo CNAE não trava, mas pede o seu "estou ciente".
10. **☰ → Baixar notas**: escolha a **Empresa** (só desta tela: não troca o login do portal), o período e baixe
   **XML + PDF**, **só XML** ou **só PDF** das notas do app Baixar NFS-e, ou gere o **📊 Relatório (planilha)**. Filtros
   salvos e **Conferir com o portal** (mostra se falta alguma nota no app). O DANFSe do portal pede o seu "não sou robô". No Início, o painel mostra emitidas, canceladas, recebidas e o valor no período
   que você escolher.
11. **Cadastros → 🔐 Autorizações para IAs** (ou o passo 4 da primeira configuração): só você autoriza o Claude a
   emitir de verdade, digitando AUTORIZO, com prazo e quantidade. Revogue quando quiser.

12. **Várias empresas em sequência**: em Muitas notas, **📥 Importe uma planilha de outra empresa** para cada empresa;
   depois, em **🏢 Várias empresas em sequência**, **Conferir antes**, **Testar** e **Emitir todas**. Uma empresa depois da
   outra, conferindo a empresa logada a cada nota, com um relatório só no fim.
   **Tudo numa planilha só** (1.10.3): aba **📚 Várias empresas numa planilha**, com uma coluna **Empresa** (CNPJ ou nome
   do cadastro; baixe a planilha modelo dela). O Espartano separa por empresa e recusa, dizendo o porquê, a linha de
   empresa que ele não reconhece. Só aceita sozinho o CNPJ completo ou o nome igual ao do cadastro; nome parcial vira
   "Você quis dizer…?" e você escolhe na linha (1.10.4). Terminal: `python espartano.py varias <planilha> [--criar]`.

**Regra de ouro:** uma empresa, um login, **uma nota por vez** (mesmo em lote, o Espartano emite uma de cada vez), e nenhuma nota sai sem o seu clique ou o seu "pode".

## IBS/CBS (2027) e retenções
- **Modelos de emissão → 🧾 IBS/CBS desta empresa**: responda uma vez compra governamental, destinatário é o
  adquirente e (Simples) regime de apuração; no MEI, se preenche IBS/CBS em 2027 (o contador decide).
- Em cada serviço do padrão: **cClassTrib**, **CST** (automático) e **Indicador da operação**, com a indicação da tabela
  oficial do Anexo VIII ao clicar. É indicação: confirme com o contador.
- Na ficha: seções **💰 Retenções, descontos e PIS/COFINS** (opcional) e **🧾 IBS/CBS** (abre sozinha quando a nota
  precisa). O que faltar barra a ficha antes de abrir o portal. Lucro Presumido/Real: ainda não testado no portal.

## Procuração, Consulta CNAE e NBS
- **Procuração no certificado**: contador ou pessoa que entra com o e-CPF (ou o e-CNPJ do escritório) e representa
  empresas no portal. Menu ☰ → **Certificados** → **🤝 Procurações** no certificado → digite o CNPJ/CPF representado
  → **Vincular**. O login dessa empresa entra com o certificado e escolhe ela em "Representado por" (o portal abre
  no navegador do Espartano, mesmo que a tela esteja no seu Chrome).
- **🔎 Consulta CNAE** (menu ☰ → Empresas): os CNAEs da empresa (principal e secundários, da Receita) ou um CNAE
  digitado (8219999, 8219-9/99 ou 82.19-9-99), com os códigos de serviço que combinam. Se a Receita não achar o CNPJ
  (MEI ou empresa nova), digite o CNAE principal e os secundários e clique em **Guardar CNAEs da empresa**.
  Só recomenda; confirme com o contador.
- **NBS indicado**: o NBS segue o código de serviço (CNAE → código de serviço → NBS), pela tabela oficial LC 116 x NBS
  (pasta 3 - Parametrização), com os nomes exatos do portal. O portal mostra os 917 NBS para qualquer serviço, por
  isso a indicação vem da tabela. Aparece na Consulta CNAE, no campo NBS da ficha (com o nome de cada um) e nos avisos do
  validador (inclusive o Validar ficha) quando o NBS não combina com o serviço ou foge do padrão da empresa.
- **Nota fora do padrão**: o aviso mostra lado a lado o padrão atual e o que saiu na nota (código, complementar, NBS,
  local, descrição) com o nome de cada código. **Absorver** = vira o padrão; **Foi emitida errada** = o padrão continua.
- Tudo isso é **indicação, não regra** (botão ℹ): pode ser ignorada. Confirme com o seu contador ou responsável técnico
  para evitar multas e autuações. Nada trava a emissão.

## Padrão do contador e alíquota do Simples
- **Padrão de emissão** (☰ → Cadastros → Modelos de emissão, ou 📐 no Editar empresa): adicione, edite e remova serviços;
  **🧭 Sugerir pelo CNAE**; **📤 Exportar** e **📥 Importar** o padrão em Markdown (o contador manda ao cliente; o
  Espartano diz se o arquivo serve para a empresa antes de gravar).
- **Tabela casada**: o código do serviço puxa NBS, complementar e a alíquota do Simples (lista ao clicar; pode digitar outro).
  Trocar o serviço troca também o que veio dele; o que não combina com o serviço fica laranja e com ⚠ na lista.
- **📦 Parâmetros**: cópia automática antes de cada atualização (`dados\backups`); exportar/importar para outro computador.
  A cópia leva empresas, padrões, alíquotas, observações e, de cada empresa, `emissoes.md` e `historico.md`. Não leva a
  fila (pedido temporário, apagado por privacidade), as notas (ficam no app Baixar NFS-e), procuradores nem certificados.
  O pacote para outro computador só leva campos permitidos (1.10.3): sem procurador (CPF e nome), e-mail, telefone,
  endereço, certificado ou pastas do PC; CPF e e-mail escritos em descrições saem como [CPF retirado]. Empresa por
  procuração chega com **🤝 escolha o procurador**: em Cadastros → Empresas → Editar, escolha o certificado.
  Atualizar nunca apaga nada em `dados` nem em `MD`.
- **📝 Observações prontas**: textos da empresa (ex.: honorários referente a {MM/AAAA}) escolhidos na ficha (ao lado
  da Descrição) e na coluna Observação da tabela de notas, editáveis na hora; vão junto no padrão (.md).
- Fechamento de outra empresa é recusado (abre a empresa certa); o Recibo só grava se você confirmar que toda a receita
  foi de serviço; a alíquota que você gravou vence a da nota do mesmo mês (nota diferente vira pergunta).
- **🧾 Importar fechamento do Simples (PDF)**: Extrato ou Declaração do PGDAS-D (ou o Recibo, leitura simples) → alíquota do Simples (total) do mês
  seguinte, com faixa, anexo e 12 meses. No começo do mês o Espartano pergunta se a alíquota mudou.
- Tudo é indicação: confirme com o contador.

## Linha de comando (o Claude pode usar)
```
python espartano.py empresas
python espartano.py status                                   (o Espartano está ocupado?)
python espartano.py login <CNPJ> --executor claude           (ou voce / muse / espartano)
python espartano.py prompt <CNPJ> nota --modo TESTE --pedido "Tomador X, consultoria dez/2026, R$ 1.500"
python espartano.py validar <CNPJ> --tomador <doc> --servico 17.19.01 --valor 1500 --descricao "..."
python espartano.py fila <CNPJ> adicionar --pronta ...  |  fila <CNPJ> listar  |  fila <CNPJ> emitir --teste
python espartano.py fila <CNPJ> lote <planilha|--texto "…"> [--criar]   (muitas notas: resumo; --criar põe na fila)
python espartano.py varias <planilha> [--criar]   (notas de várias empresas numa planilha só, coluna Empresa)
python espartano.py avisar <CNPJ> --quem claude --numero <nº> --chave <chave> [--baixar app]   (ou --fim [--teste])
python espartano.py cnae <CNPJ ou CNAE>                    (códigos de serviço que combinam com o CNAE)
python espartano.py nbs <código do serviço> [CNPJ]          (NBS indicados pela tabela oficial LC 116 x NBS)
python espartano.py simples <CNPJ> <PDF> [--aplicar]       (alíquota do Simples do mês seguinte pelo fechamento)
python espartano.py padrao exportar <CNPJ> | importar <CNPJ> <arquivo.md> [--aplicar]   (padrão do contador)
python espartano.py procuracao <doc do certificado> <CNPJ representado>   (empresa entra por procuração)
python espartano.py configurar | limpar | atualizar | empacotar
```
A emissão de verdade pela fila e o cancelamento são **só pela tela**, com o clique da pessoa.

## Atualizar
`python espartano.py atualizar` (ou **☰ → GitHub e contatos**). Com `git clone`, vira `git pull`. Com ZIP, baixa a
versão nova, troca só os arquivos do programa e guarda a anterior em `dados\copia_versao_<versão>`. Cadastros,
prompts, comunicação e senhas nunca são tocados.

## Privacidade
- Senhas ficam só no Gerenciador de Credenciais do Windows. O Claude e o Muse nunca digitam senha.
- Os arquivos com dados de pedido (prompts, solicitações, fila, validações, captures, lista de notas a baixar) são
  apagados sozinhos depois de 12 horas (`retencao_horas` na configuração).
- **Gerar pacote limpo** (`python espartano.py empacotar`) confere que nenhum dado deste computador está nos
  arquivos do programa antes de gerar o `Espartano.zip`.

---
<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
