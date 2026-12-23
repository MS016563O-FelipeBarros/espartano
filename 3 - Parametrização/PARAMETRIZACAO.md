# Parametrização do Espartano

Tudo o que dá para ajustar, onde fica e como mudar. A maior parte se faz na tela (**☰ → Configurar**); o Claude
também pode fazer pela linha de comando (`python espartano.py configurar`).

## 1. Primeira configuração (tela "Configurar")
1. **Conta do Google**: onde está o Claude que você usa. A tela do Espartano abre nela.
2. **Quem emite**: Você, Espartano, Claude ou Muse (dá para trocar a qualquer hora no topo).
3. **Certificados**: o Espartano lê os certificados instalados e cadastra empresas (e-CNPJ) e pessoas (e-CPF),
   com os dados públicos da Receita.
4. **Liberar a escolha automática do certificado** (pede administrador uma vez). Sem isso, você escolhe o
   certificado na janelinha do Chrome a cada login.

Pelo Claude: `python espartano.py configurar --executor voce [--perfil <perfil do Chrome>] [--horas 12]`.

## 2. Empresas e acessos (tela Empresas / Procuração e gov.br)
- Cada empresa entra por: **certificado da empresa**, **certificado com procuração**, **gov.br com procuração** ou
  **usuário e senha** do portal.
- Senhas do gov.br e do portal são digitadas **pela pessoa** na tela e ficam no Gerenciador de Credenciais do
  Windows (`Espartano/govbr/<CPF>` e `Espartano/portal/<CNPJ>`). Nunca em arquivo, nunca no chat.
- **Observações** do cadastro vão para os prompts (ex.: "nota sempre para a filial /0002").

## 3. Opções guardadas em `dados\config.json`
| Opção | Padrão | O que faz |
|---|---|---|
| `executor_padrao` | `voce` | Quem trabalha: `voce`, `espartano`, `claude` ou `muse`. |
| `retencao_horas` | `12` | Depois de quantas horas os arquivos de pedido são apagados (privacidade). |
| `minutos_ia` | `30` | Por quanto tempo a tarja "O Claude/Muse está trabalhando" fica sem aviso de fim. |
| `manter_ligado` | desligado | O PC não dorme enquanto o Espartano estiver aberto (botão ⏻ no topo). |
| `privado` | ligado | Começa com o olhinho borrando os dados. |
| `perfil_chrome` | navegador do Espartano | Em qual Chrome a tela abre. |
| `repositorio` | vazio | Endereço do GitHub para `atualizar` (quando veio de ZIP). |
| `consultar_receita` | ligado | Consulta CNAE, situação e optante Simples/MEI na Receita (só o CNPJ da empresa). |
| `aprender_perguntado` | vazio | Se já perguntou "quer que eu aprenda os modelos?" ao abrir. |

## 4. Por empresa (pasta `MD\<CNPJ> <nome>\`)
- `LEIA PRIMEIRO\CLAUDE - LEIA.md` e `MUSE - LEIA.md`: regime, CNAE, serviços permitidos, validador e pós-emissão
  (refeito a cada clique em Claude ou Muse no topo).
- `historico.md`: padrões das notas anteriores (código, NBS, descrição) usados para preencher e validar.
- `aprendizado.md`: passos, erros e soluções, sem dado de cliente.
- `emissoes.md` e `notas\`: registro das notas emitidas e os XML baixados.
- `comunicacao.md`: o que o Espartano, o Claude e o Muse fizeram.

## 5. Fila e planilha
- A **Planilha modelo da fila.csv** (nesta pasta, ou ⬇ na tela Emitir) abre no Excel: uma nota por linha.
  Colunas: competência, tomador, e-mail, telefone, serviço, código complementar, NBS, descrição, valor, ISS retido,
  alíquota do Simples, local da prestação e informações complementares.
- A fila emite só MEI e Simples Nacional, competência 2026, uma de cada vez, e para no primeiro erro.

## 6. Modelos de emissão e regime (☰ → Modelos de emissão)
- **Aprender**: ao abrir, o Espartano pergunta se aprende os modelos das notas já emitidas (XML do app Baixar NFS-e;
  sem ele, leitura do portal de cada certificado). Pode refazer por empresa a qualquer momento.
- **Regime**: identificado pela Receita (optante MEI/Simples) e pelas notas anteriores; a pessoa confirma.
  Emissão de verdade só com regime confirmado. Se a Receita mudar, ele pergunta de novo.
- **Alíquota do Simples**: de cada empresa, do mês dela, editável. MEI não tem alíquota; fora do Simples também não.
- **Serviços**: botões na ficha (verdes = aprendidos; tracejados = permitidos pelo CNAE). Fora do recomendado não
  trava: sobe o aviso de responsabilidade e a pessoa decide.
- **XML da última nota**: importe para ensinar um código; ele pergunta se replica local, ISS e PIS/COFINS para os
  outros códigos, um a um.

## 7. App Baixar NFS-e (opcional)
Se estiver instalado (pasta `C:\Baixar NFSe`), o Espartano espera a nota chegar lá (~1 minuto), copia o XML para
`notas\` e abre o app para o PDF (Zip → PDF/DANFSe). Sem o app, baixe pelo portal.

---
<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
