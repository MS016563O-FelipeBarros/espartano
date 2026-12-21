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
2. **Deseja emitir uma nota?** → Uma nota · Várias em fila · Importar planilha · **Testar em rascunho** · **Cancelar nota**.
   Os prompts para o Claude e o Muse ficam logo abaixo.
3. Enquanto alguém mexe no portal, aparece a **tarja azul** dizendo quem é: não toque no mouse nem no teclado.
4. No fim, a tela volta para a frente e pergunta como baixar: **pelo portal agora** (o "não sou robô" é seu) ou
   **pelo app Baixar NFS-e** (espera ~1 minuto, sem captcha). **📥 Notas para baixar** reabre a lista.
5. Teste em rascunho mostra as mesmas mensagens do fim, marcadas como 🧪 simulação. Nada é emitido.
6. **☰ → Treinamento** tem o passo a passo de cada tela, com o botão **▶ Quer ver como faz?** (o mouse anda na tela e mostra onde clicar, com dados inventados), e os treinamentos do Claude e do Muse para copiar.
7. **Olhinho** (no topo e em cada pop-up): borra ou mostra os dados. As instruções para o Claude e o Muse nunca
   vêm borradas.

8. **☰ → Modelos de emissão**: o que o Espartano aprendeu de cada empresa (serviços, NBS, local, ISS, descrição,
   regime e alíquota do Simples do mês). Revise e refaça quando mudar.
9. Antes de qualquer emissão sobe o **aviso de responsabilidade**: o Espartano executa o que foi preenchido; quem dá
   o comando responde pela emissão. Serviço fora do recomendado pelo CNAE não trava, mas pede o seu "estou ciente".
10. **☰ → Baixar notas**: XML das notas do app Baixar NFS-e por período, filtros salvos e **Conferir com o portal**
   (mostra se falta alguma nota no app). No Início, o painel mostra emitidas, canceladas, recebidas e o valor no período
   que você escolher.
11. **Cadastros → 🔐 Autorizações para IAs** (ou o passo 4 da primeira configuração): só você autoriza o Claude a
   emitir de verdade, digitando AUTORIZO, com prazo e quantidade. Revogue quando quiser.

**Regra de ouro:** uma empresa, um login, **uma nota por vez**, e nenhuma nota sai sem o seu clique ou o seu "pode".

## Linha de comando (o Claude pode usar)
```
python espartano.py empresas
python espartano.py status                                   (o Espartano está ocupado?)
python espartano.py login <CNPJ> --executor claude           (ou voce / muse / espartano)
python espartano.py prompt <CNPJ> nota --modo TESTE --pedido "Tomador X, consultoria dez/2026, R$ 1.500"
python espartano.py validar <CNPJ> --tomador <doc> --servico 17.19.01 --valor 1500 --descricao "..."
python espartano.py fila <CNPJ> adicionar --pronta ...  |  fila <CNPJ> listar  |  fila <CNPJ> emitir --teste
python espartano.py avisar <CNPJ> --quem claude --numero <nº> --chave <chave> [--baixar app]   (ou --fim [--teste])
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
