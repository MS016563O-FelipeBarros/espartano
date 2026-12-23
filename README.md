# 🛡️ Espartano

Acessório de **login no Emissor Nacional de NFS-e** ([nfse.gov.br](https://www.nfse.gov.br/EmissorNacional)) para quem emite nota de serviço com a ajuda do **Claude** ou do **Muse**, ou sozinho. Ele entra no portal pela empresa escolhida (certificado digital, procuração ou gov.br) e entrega ao assistente um **leia-me** com o que aquela empresa pode emitir.

> [!NOTE]
> **✅ Material atualizado: versão 1.10.9 · última atualização em 23 de dezembro de 2026.**

<details>
<summary><b>🆕 O que tem nesta atualização (clique para abrir)</b></summary>

<br>

**Novidades da 1.10.9**
- A assinatura fica fixa no rodapé do menu ☰, em qualquer altura de tela.
- Os exemplos aparecem na tela como "documento de EXEMPLO (inventado)", em vez de "CPF/CNPJ inválido".

**Novidades da 1.10.8**
- **Exemplos que não são de ninguém:** os exemplos da tela usam CPF/CNPJ com dígito errado de propósito (12.345.678/0001-00, 123.456.789-00), que não existem na Receita, e e-mails em `example.com`. Essas linhas nunca viram nota.
- O script do certificado automático sai com quebras de linha corretas no Windows.

**Novidades da 1.10.7**
- **Assinatura do autor** no programa, na tela, no instalador e em todos os documentos.
- **Menos alarme do antivírus:** o passo que pede administrador agora usa um script visível e comentado, que diz o que faz e é apagado no fim.

**Tudo o que há de novo desde a versão anterior do GitHub (1.7.3)**
- Janelinha de aviso quando uma nota sair.
- Muitas notas por planilha, texto colado ou lista, com anti-duplicada e tomador CPF (CEP e número).
- Aviso azul sempre visível quando algo mexe na tela, com selo lateral.
- Resumo "Você está tentando emitir…" e ajuste das colunas lidas.
- Depois do teste em rascunho: "Emitir de verdade" ou "Cancelar estas notas".
- Complementar municipal com a lista do portal.
- Menu "Emitir nota", tabela tipo Excel (com colar do Excel) e texto bagunçado separado em notas.
- Ajuda por temas e layout ajustado para a tela dividida.
- Procurações no certificado e Consulta CNAE.
- NBS indicado pelo serviço e aviso "fora do padrão" lado a lado.
- Padrão do contador em .md (exportar e importar) e fechamento do Simples por PDF (alíquota do mês).
- Lembrete de início do mês e observações prontas por empresa.
- Modelos de emissão em Cadastros e tabela casada (serviço puxa NBS, complementar e alíquota).
- Aviso de responsabilidade antes de emitir.
- Atualização que nunca apaga dados e exportar/importar parâmetros.
- Baixar notas por empresa (XML, PDF ou os dois, com planilha).
- Várias empresas em sequência, com um relatório só no fim.
- IBS/CBS de 2027 (ficha, modelos, robô) e retenções e descontos.
- Planilha única com várias empresas: só aceita a empresa pelo CNPJ ou pelo nome exato.
- Privacidade: o pacote de parâmetros não leva procurador, e-mail, telefone nem CPF.
- Correções do portal: lista do IBS que carregava, líquido com retenção e conferência da revisão pelo rótulo.
- Exemplos da tela com documentos inventados, que não são de ninguém.

O detalhe de cada versão está em [1 - LEIA-ME/NOVIDADES.md](<1 - LEIA-ME/NOVIDADES.md>).

</details>

> [!CAUTION]
> ## ⚠️ O Espartano auxilia. Ele não substitui o seu contador.
>
> Este repositório **ajuda você a emitir a nota**, mas **não substitui a orientação de um contador ou do responsável técnico da sua empresa**. É esse profissional quem diz quais informações devem ser preenchidas em cada campo da nota: código do serviço, NBS, tributação, retenções e local da prestação.
>
> **Antes de emitir, consulte sempre o seu contador ou o responsável técnico da sua empresa.** Assim você evita emitir a nota de forma errada. Quem emite responde pelas informações enviadas ao fisco.

### ⬇️ [Baixar o Espartano.zip](https://github.com/MS016563O-FelipeBarros/espartano/raw/main/baixar/Espartano.zip)

**Veio do vídeo? Comece aqui.** Baixe o arquivo acima e siga os 3 passos abaixo.

> **O Espartano roda só no seu computador.** Não existe servidor do Espartano na internet, não há conta, e nenhum dado de cliente sai da sua máquina por causa dele. Por isso, **a segurança também depende do seu computador**: Windows atualizado, antivírus ligado, usuário do Windows com senha e certificado digital guardado com cuidado. Leia [1 - LEIA-ME/SEGURANCA.md](<1 - LEIA-ME/SEGURANCA.md>).

---

## Instalar em 3 passos

Precisa de: **Windows 10 ou 11**, **Python 3.11 ou mais novo** (na instalação, marque *Add python.exe to PATH*) e **Google Chrome**.

1. **Baixe e descompacte** o `Espartano.zip` na Área de Trabalho, numa pasta chamada `Espartano`.
2. **Dois cliques em `INSTALAR.bat`.** Ele instala o que falta e cria o atalho **Espartano** (Ctrl+Shift+H).
3. **Abra pelo atalho** e siga o **Configurar** (5 passos).

O passo a passo completo está em [COMO INSTALAR - passo a passo.txt](<COMO INSTALAR - passo a passo.txt>).

> O Windows pode mostrar o aviso "O Windows protegeu o computador" ao abrir o `INSTALAR.bat`. Isso acontece com todo arquivo baixado da internet. Clique em **Mais informações** e depois em **Executar assim mesmo**.

### Prefere que o Claude instale?

Abra o Claude Code no seu computador, entregue o arquivo **[CLAUDE - LEIA-ME PRIMEIRO.md](<CLAUDE - LEIA-ME PRIMEIRO.md>)** e peça:

> Claude, leia este arquivo e instale o Espartano.

O Claude pergunta onde está o pacote, confere o Python e o Chrome, instala, cadastra as empresas pelos certificados do computador e avisa: **"Finalizei. Falta só você fazer a configuração inicial."** A configuração inicial (conta do Google, quem emite, certificados, autorização das IAs e liberação do certificado) é sempre sua, na tela.

**Com git:** `git clone` deste repositório. Assim a atualização vira `git pull`.

---

## Como usar
1. Escolha a empresa e clique em **Entrar**: o portal abre logado.
2. No topo, escolha quem trabalha: **Você**, **Espartano** (o robô emite; o Claude e o Muse só preenchem), **Claude** ou **Muse**. Ao clicar em Claude ou Muse abre o
   **leia-me** da empresa (CNPJ, regime, serviços permitidos, restrições, validador). Copie em Markdown ou baixe
   o `.md` e entregue ao assistente.
3. Menu **Emitir nota**: uma nota, várias em fila ou **muitas notas de uma vez** (planilha modelo, planilha sua
   mesmo fora de ordem, texto colado ou tabela montada na tela). O Espartano mostra o que entendeu, você confere e
   ele emite em fila, uma nota de cada vez. Texto bagunçado ou numa linha só também é separado nota por nota.
   O **☰ → Treinamento** é por temas (Parametrização, Portal, Emissão, Cancelamento, Baixar, Claude e Muse, Ajuda),
   cada treinamento com o passo a passo e o **▶ Ver como faz**.
   Em **Empresas**, a **🔎 Consulta CNAE** mostra os códigos de serviço de cada CNAE e os **NBS** que combinam (tabela
   oficial LC 116 x NBS); a nota **fora do padrão** aparece lado a lado com o padrão, com o nome de cada código. Tudo
   é indicação: confirme com o contador; em **Modelos de emissão** o contador monta o **padrão de emissão**, exporta e
   importa em Markdown (com as **📝 observações prontas** da empresa; a tabela de notas puxa NBS e complementar pelo código;
   os parâmetros ficam guardados ao atualizar e podem ir para outro computador), e o **fechamento do Simples (PDF)** dá a alíquota
   do mês seguinte (fechamento de outra empresa é recusado; Recibo só com confirmação); em **Certificados**, o botão
   **🤝 Procurações** liga ao certificado (e-CPF ou e-CNPJ do escritório) as empresas que ele representa no portal.
4. Na tela **Prompts**, gere o prompt da tarefa (uma nota, várias, muitas notas, WhatsApp, baixar notas,
   atualização semanal) e use **✔ Validar nota** antes de emitir.
5. **Várias empresas em sequência**: em Muitas notas, **📥 Importe uma planilha de outra empresa** para cada empresa e
   emita todas em **🏢 Várias empresas em sequência** (confere a empresa logada a cada nota, um relatório só no fim).
   Ou traga **tudo numa planilha só** com a coluna **Empresa** (aba 📚 Várias empresas numa planilha): o Espartano separa
   e recusa empresa não reconhecida. O pacote de parâmetros não leva dados de pessoa (procurador, e-mail, telefone).
   **Baixar notas** tem empresa própria (não troca o login), XML / PDF / ambos e **📊 Relatório (planilha)**.
6. **IBS/CBS a partir de 2027**: responda o card 🧾 IBS/CBS em Modelos de emissão e confira cClassTrib e indicador da
   operação em cada serviço (indicação pela tabela oficial do Anexo VIII). A ficha tem também retenções e descontos.
   Lucro Presumido e Lucro Real ainda não foram testados no portal.

## O que tem aqui

| Pasta ou arquivo | Para quê |
|---|---|
| [baixar/Espartano.zip](baixar/Espartano.zip) | O pacote pronto para baixar e instalar |
| [CLAUDE - LEIA-ME PRIMEIRO.md](<CLAUDE - LEIA-ME PRIMEIRO.md>) | Entregue ao Claude para ele instalar |
| [COMO INSTALAR - passo a passo.txt](<COMO INSTALAR - passo a passo.txt>) | Instalação sem o Claude |
| [1 - LEIA-ME](<1 - LEIA-ME/LEIA-ME.md>) | Comece aqui: guia, novidades e segurança |
| [2 - Instruções para emissão de nota](<2 - Instruções para emissão de nota>) | Treinamentos do Claude e do Muse e prompts de início de nota |
| [3 - Parametrização](<3 - Parametrização>) | Instalar, configurar, a planilha modelo da fila e as tabelas do portal (NBS, códigos de serviço, complementares e IBS/CBS) |
| [4 - Skills](<4 - Skills>) | Skill do Claude, validador de CNAE, skill de evolução e instruções do Muse |

## Validador

O validador de CNAE e as regras de emissão vêm da skill **emissao-nfse-whatsapp** ([emissor-nfse-nacional](https://github.com/MS016563O-FelipeBarros/emissor-nfse-nacional)), incluída em `4 - Skills/Claude/emissao-nfse-whatsapp/`.

As tabelas de IBS/CBS (`3 - Parametrização`) vêm do repositório oficial da Receita Federal (github.com/ReceitaFederal/calculadora-rtc-regime-regular, Anexo VIII) e das listas do portal.

## Evoluir o Espartano com o seu Claude

O Espartano é seu: peça ao seu Claude para mudar, melhorar ou criar coisas novas. Ele segue [3 - Parametrização/CLAUDE-ATUALIZAR.md](<3 - Parametrização/CLAUDE-ATUALIZAR.md>) (também instalada como a skill `espartano-evolucao`): guarda uma cópia, muda, testa sem emitir e anota a evolução. Para compartilhar o que você fez, **☰ → GitHub e contatos → 📤 Exportar evoluções** (ou `python espartano.py evolucao exportar`): sai um `.md` só com o que mudou no programa, sem cadastro, nota ou cliente. Confira e envie pelo WhatsApp ou GitHub.

## App recomendado

**Baixar NFS-e** (Microsoft Store, CECHINEL): baixa o XML e o PDF (DANFSe) das notas sem o "não sou robô" do portal. O Espartano só lê a pasta `C:\Baixar NFSe`.

## Atualizar

`python espartano.py atualizar` (ou ☰ → GitHub e contatos). Cadastros, prompts e senhas não são tocados.

## Privacidade, em uma frase

Senhas ficam no Gerenciador de Credenciais do Windows, o certificado é escolhido pelo Chrome, o Claude e o Muse nunca digitam senha, e os arquivos com dados de pedido de nota são apagados sozinhos depois de 12 horas. Detalhes em [SEGURANCA.md](<1 - LEIA-ME/SEGURANCA.md>).

## Aviso

As sugestões de código de serviço, NBS e tributação **não substituem** a análise de um contador ou do responsável técnico fiscal da empresa, que deve validar as informações antes da emissão. Quem emite responde pelas informações enviadas ao fisco.

---

Feito por **Felipe Barros**, contador, sócio da [Camargo & Barros Contabilidade Integrada](https://www.instagram.com/camargoebarros). Mais materiais em [ia-para-empresarios](https://github.com/MS016563O-FelipeBarros/ia-para-empresarios). Fale comigo no [WhatsApp](https://wa.me/5567991034567) ou no [Instagram](https://www.instagram.com/m.felipe_barros).

<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
