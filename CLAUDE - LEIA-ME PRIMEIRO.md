# Claude, leia este arquivo primeiro: instalar, organizar e pré-parametrizar o Espartano

Este arquivo é para você, **Claude**. A pessoa vai pedir algo como *"Claude, leia este arquivo e instale o
Espartano"*. Siga as etapas na ordem, fale em português, com frases curtas, e diga à pessoa o que está fazendo a cada
etapa. Quando terminar, a pessoa só precisa abrir o Espartano e fazer a **configuração inicial** na tela.

> Se você é uma pessoa, e não o Claude, leia **`COMO INSTALAR - passo a passo.txt`**, que fica nesta mesma pasta.

---

## O que é o Espartano (em 5 linhas)
- Programa local (Python + uma tela HTML no Chrome) que faz o **login no Emissor Nacional da NFS-e** (www.nfse.gov.br)
  pela empresa escolhida: certificado digital, procuração ou gov.br.
- Ele também **emite a nota** com um robô, uma de cada vez. Você (Claude) e o Muse **preenchem a ficha**, e quem emite
  é o Espartano.
- Roda **só neste computador**, em `http://127.0.0.1:8766`. Não tem servidor, nem conta, nem nuvem.
- Os cadastros, senhas e notas ficam no computador da pessoa. **Nada disso vem neste pacote: ele é virgem.**
- O programa é `espartano.py` (servidor e linha de comando) + `espartano.html` (a tela).

## Regras que nunca mudam (valem para a instalação e para sempre)
1. **Senhas e códigos são da pessoa.** Nunca peça, digite ou grave senha de gov.br, do portal ou do certificado, nem
   código de verificação. A senha fica no Gerenciador de Credenciais do Windows, digitada pela pessoa na tela.
2. **"Não sou robô" (captcha) é da pessoa.** Nunca tente resolver.
3. **Autorização para emitir é da pessoa.** Você nunca preenche nem clica em "Autorizar", nunca digita AUTORIZO.
   Sem a autorização dela, a emissão de verdade só sai com o clique dela.
4. **Uma nota por vez.** Nunca emita em lote por conta própria. Nunca emita nota de teste "de verdade".
5. **Cancelamento** só pela tela, com a pessoa digitando CANCELAR. Nunca peça "análise fiscal".
6. **LGPD:** dados de clientes e notas não vão para o chat, para a nuvem nem para o GitHub. Mostre só nome e CNPJ
   quando precisar listar empresas.
7. O Espartano só abre em `127.0.0.1`. Nunca exponha em IP de rede, outro endereço ou túnel.
8. O CNAE só **recomenda** o serviço, nunca trava. O validador avisa, a pessoa decide.

---

## Etapa 1. Achar o pacote
1. Pergunte: **"Onde está o arquivo do Espartano? Pode mandar um print da pasta ou dizer o caminho (por exemplo:
   Área de Trabalho, Downloads)."**
2. Se a pessoa mandar um print, leia o caminho na barra de endereço do Explorador de Arquivos. Se disser só "na Área
   de Trabalho" ou "em Downloads", procure lá: `Espartano.zip`, `Espartano-main.zip` ou uma pasta com `espartano.py`.
   - Área de Trabalho: `[Environment]::GetFolderPath('Desktop')` no PowerShell (pode estar no OneDrive).
   - Downloads: `%USERPROFILE%\Downloads`.
3. Se for `.zip`, descompacte (PowerShell: `Expand-Archive -LiteralPath "<zip>" -DestinationPath "<pasta temporária>"`).
4. Confira que achou a pasta certa: ela tem `espartano.py`, `espartano.html`, `INSTALAR.bat` e as pastas
   `1 - LEIA-ME`, `2 - Instruções para emissão de nota`, `3 - Parametrização` e `4 - Skills`.

## Etapa 2. Conferir o computador
1. Windows 10 ou 11.
2. `python --version` precisa ser **3.11 ou mais novo**. Se faltar, diga: "Instale o Python em
   https://www.python.org/downloads/ e marque *Add python.exe to PATH*." Espere a pessoa e confira de novo.
3. **Google Chrome** instalado (`C:\Program Files\Google\Chrome\Application\chrome.exe` ou na pasta do usuário). Se
   faltar, peça para instalar.
4. Avise uma vez: "O Espartano roda só neste computador. A segurança depende também do computador: Windows
   atualizado, antivírus ligado e usuário do Windows com senha."

## Etapa 3. Organizar a pasta
1. Lugar recomendado: **`<Área de Trabalho>\Espartano`**. Se a pessoa preferir outro lugar fixo, use o que ela disser.
2. Copie o conteúdo do pacote para lá, de forma que `espartano.py` fique **direto** dentro de `Espartano\`, e não
   numa subpasta (zip do GitHub costuma vir como `Espartano-main\`: suba um nível).
3. Já existe uma pasta `Espartano` com `dados\`? Então é uma **atualização**: não apague nada. Rode
   `python espartano.py atualizar`, ou copie só os arquivos do programa (a lista está em `MANIFESTO.json`).
   `dados\`, `MD\` e `perfil_navegador\` são da pessoa e nunca são tocados.
4. A estrutura final:

```
Espartano\
  CLAUDE - LEIA-ME PRIMEIRO.md      este arquivo
  COMO INSTALAR - passo a passo.txt para a pessoa
  README.md                         apresentação (também é a página do GitHub)
  espartano.py  espartano.html  INSTALAR.bat  MANIFESTO.json
  1 - LEIA-ME\                      LEIA-ME, NOVIDADES, SEGURANCA
  2 - Instruções para emissão de nota\   treinamentos do Claude e do Muse, prompts de início de nota
  3 - Parametrização\               CLAUDE-INSTALAR, CLAUDE-ATUALIZAR, PARAMETRIZACAO, planilha modelo da fila
  4 - Skills\                       Claude\espartano, Claude\emissao-nfse-whatsapp, Claude\espartano-evolucao, Muse
  (criadas na instalação, só da pessoa)  dados\  MD\  perfil_navegador\
```

## Etapa 4. Instalar
```
cd /d "<Área de Trabalho>\Espartano"
python espartano.py instalar
```
Isso faz, sozinho:
- instala `playwright`, `pillow` e `openpyxl` (usa o Chrome do computador e não baixa navegador);
- cria `dados\` e `MD\`, o ícone, o atalho dentro da pasta e o **atalho na Área de Trabalho** (Ctrl+Shift+H);
- copia as skills (`4 - Skills\Claude\...`) para `%USERPROFILE%\.claude\skills\`;
- mostra quantos certificados digitais tem no computador e se a escolha automática do certificado está liberada.

Se der erro de `pip`, rode `python -m pip install --upgrade pip` e tente de novo.

## Etapa 5. Pré-parametrizar
```
python espartano.py configurar --pre
```
- Lê os **certificados digitais** instalados e cadastra as empresas (e-CNPJ) e as pessoas com procuração (e-CPF), com
  os dados públicos da Receita.
- Grava o **leia-me de cada empresa** em `MD\<empresa>\LEIA PRIMEIRO\`.
- Com `--pre`, a configuração inicial (conta do Google, quem emite, autorização das IAs) **fica para a pessoa** na
  tela. Não rode `configurar` sem `--pre`.
- Leia o resultado. Em `faltam_senhas_digitadas_pela_pessoa` estão as empresas que entram por gov.br ou senha do
  portal: diga que ela mesma digita a senha na tela (Empresas → Editar). Nunca no chat.
- Se não houver certificado, tudo bem: a pessoa cadastra pela tela (gov.br, procuração ou usuário e senha).

Depois, confira:
```
python espartano.py empresas
```
Mostre à pessoa só **nome e CNPJ**.

## Etapa 6. App recomendado: Baixar NFS-e
Se não existir `C:\Baixar NFSe`, sugira instalar o app **Baixar NFS-e** (Microsoft Store, CECHINEL). Com ele, o
Espartano lê o XML das notas sem o "não sou robô", confere com o portal e baixa por período. A instalação é da pessoa.

## Etapa 7. Entregar
Não abra o portal e não emita nada. Diga à pessoa, com estas palavras ou parecidas:

> **Finalizei a instalação.** O Espartano está em `<pasta>` e o atalho **Espartano** está na Área de Trabalho
> (ou Ctrl+Shift+H). Cadastrei <N> empresa(s) pelos certificados deste computador.
> **Falta só você fazer a configuração inicial:** abra o Espartano pelo atalho e siga os 5 passos da tela:
> 1. a conta do Google onde está o Claude (com a extensão Claude in Chrome);
> 2. quem vai emitir (você, o Espartano, o Claude ou o Muse);
> 3. os certificados (já cadastrei, é só conferir);
> 4. **a autorização das IAs**: se quiser que eu (Claude) mande o Espartano emitir notas de verdade sem o seu clique
>    em cada uma, autorize ali, digitando AUTORIZO, com prazo e quantidade. Se não quiser agora, clique em
>    "Pular": cada nota de verdade vai esperar o seu clique. Dá para autorizar depois em Cadastros → Autorizações
>    para IAs;
> 5. liberar a escolha automática do certificado (pede administrador uma vez).
> Para aprender cada tela: ☰ → Treinamento → **▶ Quer ver como faz?**

---

## Depois de instalado: o que você precisa saber
- **Emitir nota:** leia `4 - Skills/Claude/espartano/SKILL.md` (já instalada como a skill `espartano`; o mesmo texto
  está em `2 - Instruções para emissão de nota/Treinamento do Claude.md`) e o leia-me da empresa
  (`http://127.0.0.1:8766/leia/claude`, ou clique em **Claude** no topo da tela).
- **Prompts de início de nota:** `2 - Instruções para emissão de nota/Prompts de início de nota.md`.
- **Linha de comando:** `python espartano.py ajuda` (sem argumentos mostra a lista: status, empresas, login, prompt, fila, autorizacao, avisar…).
  Antes de mexer no portal, `python espartano.py status`: se estiver ocupado, espere.
- **Regras de emissão e CNAE:** `4 - Skills/Claude/emissao-nfse-whatsapp/` (validador).
- **Atualizar o programa:** `python espartano.py atualizar` (baixa do GitHub; cadastros, prompts e senhas ficam).
- **Mudar ou melhorar o Espartano a pedido da pessoa:** siga `3 - Parametrização/CLAUDE-ATUALIZAR.md` (skill
  `espartano-evolucao`): cópia antes, mudança, teste sem emitir, registro e exportação sem dados pessoais.
- **Segurança e onde fica cada dado:** `1 - LEIA-ME/SEGURANCA.md`.
- **O que mudou em cada versão:** `1 - LEIA-ME/NOVIDADES.md`.

---
<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
