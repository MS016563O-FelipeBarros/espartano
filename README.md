# 🛡️ Espartano

Acessório de **login no Emissor Nacional de NFS-e** ([nfse.gov.br](https://www.nfse.gov.br/EmissorNacional)) para quem emite nota de serviço com a ajuda do **Claude** ou do **Muse**, ou sozinho. Ele entra no portal pela empresa escolhida (certificado digital, procuração ou gov.br) e entrega ao assistente um **leia-me** com o que aquela empresa pode emitir.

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
2. No topo, escolha quem trabalha: **Você**, **Espartano** (o robô emite; o Claude e o Muse só preenchem), **Claude** ou **Muse**. Ao clicar em Claude ou Muse abre o **leia-me** da empresa (CNPJ, regime, serviços permitidos, restrições, validador). Copie em Markdown ou baixe o `.md` e entregue ao assistente.
3. Na tela **Prompts**, gere o prompt da tarefa (uma nota, várias notas uma de cada vez, WhatsApp, baixar notas, atualização semanal) e use **✔ Validar nota** antes de emitir.

Uma nota por vez. Nada de lote.

## O que tem aqui

| Pasta ou arquivo | Para quê |
|---|---|
| [baixar/Espartano.zip](baixar/Espartano.zip) | O pacote pronto para baixar e instalar |
| [CLAUDE - LEIA-ME PRIMEIRO.md](<CLAUDE - LEIA-ME PRIMEIRO.md>) | Entregue ao Claude para ele instalar |
| [COMO INSTALAR - passo a passo.txt](<COMO INSTALAR - passo a passo.txt>) | Instalação sem o Claude |
| [1 - LEIA-ME](<1 - LEIA-ME/LEIA-ME.md>) | Comece aqui: guia, novidades e segurança |
| [2 - Instruções para emissão de nota](<2 - Instruções para emissão de nota>) | Treinamentos do Claude e do Muse e prompts de início de nota |
| [3 - Parametrização](<3 - Parametrização>) | Instalar, configurar e a planilha modelo da fila |
| [4 - Skills](<4 - Skills>) | Skill do Claude, validador de CNAE, skill de evolução e instruções do Muse |

## Validador

O validador de CNAE e as regras de emissão vêm da skill **emissao-nfse-whatsapp** ([emissor-nfse-nacional](https://github.com/MS016563O-FelipeBarros/emissor-nfse-nacional)), incluída em `4 - Skills/Claude/emissao-nfse-whatsapp/`.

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
