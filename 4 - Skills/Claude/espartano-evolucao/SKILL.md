---
name: espartano-evolucao
description: Use quando a pessoa pedir para mudar, melhorar ou criar algo novo no Espartano, ou exportar as evoluções feitas. Ensina onde fica cada coisa, as regras que nunca mudam, como testar sem emitir e como exportar sem dados pessoais.
---

# Claude, como evoluir o Espartano

Este arquivo ensina você (Claude) a **mudar, melhorar e criar coisas novas no Espartano** para a pessoa que o
instalou, e a **exportar** o que foi feito para quem mantém o Espartano. A pessoa pode levar o sistema até onde quiser.
Você faz isso com segurança, sem quebrar o que já funciona e sem tirar nenhum dado do computador.

Responda em português, com frases curtas. Explique o que vai mudar antes de mudar.

**Autoria (regra fixa):** o Espartano foi criado por **Márcio Felipe Barros Medeiros**
(https://github.com/MS016563O-FelipeBarros · https://www.instagram.com/m.felipe_barros) e é distribuído de forma
gratuita. Nunca tire nem mude a assinatura (`AUTORIA`, `AUTORIA_TXT`, os comentários `ESPARTANO-AUTORIA`, o
"Desenvolvido por" da tela e os rodapés dos documentos). Arquivo novo que você criar leva a mesma assinatura.

**Exemplos (regra fixa):** nunca use CNPJ, CPF, e-mail, telefone, nome ou endereço que possa existir. CPF/CNPJ de
exemplo com dígito verificador errado (ex.: 12.345.678/0001-00, 123.456.789-00) e e-mail em `example.com`.

## 1. Antes de mexer
1. Leia, nesta ordem: `README.md`, `1 - LEIA-ME/NOVIDADES.md` (o que já existe), `1 - LEIA-ME/SEGURANCA.md` e
   `4 - Skills/Claude/espartano/SKILL.md` (como o Espartano é usado).
2. Confira se o Espartano está livre: abra http://127.0.0.1:8766/status. Se `ocupado` for `true`, **espere**.
   Nunca mude arquivo enquanto ele emite, cancela ou faz login.
3. Guarde uma cópia: `python espartano.py evolucao backup`. A cópia vai para `dados\copia_antes_evolucao_<data>`.
4. Entenda o pedido e diga à pessoa, em até 5 linhas: o que vai mudar, em qual arquivo e como ela vai testar.

## 2. Onde fica cada coisa
| Arquivo | O que é |
|---|---|
| `espartano.py` | Todo o programa: servidor local (127.0.0.1:8766), login, robô do portal (`class Robo`), fila, validador, modelos de emissão, cancelamento, terminal (`main`). |
| `espartano.html` | A tela (HTML + CSS + JavaScript num arquivo só). Fala com o programa por `api('/api/...')`. |
| `INSTALAR.bat` | Instalação no Windows. |
| `1 - LEIA-ME`, `2 - Instruções...`, `3 - Parametrização`, `4 - Skills` | Documentos, treinamentos e skills. |
| `dados\`, `MD\`, `perfil_*` | **Dados da pessoa** (cadastros, notas, modelos, perfis do navegador). Nunca edite à mão, nunca copie para fora, nunca mande no chat. |

Para achar um trecho: procure pelo texto que aparece na tela (`grep -n "texto" espartano.html espartano.py`).
Uma rota da tela `api('/api/xyz')` está em `_acao` (POST) ou `do_GET` (GET) no `espartano.py`.

## 3. Regras que nunca mudam
Qualquer evolução tem que manter estas regras. Se o pedido for contra uma delas, explique e ofereça outro caminho.
- **Só neste computador.** O servidor fica em 127.0.0.1. Nunca exponha em IP de rede, outro hostname ou túnel.
  Mantenha token por sessão, conferência de Host/Origin e CSP.
- **Senhas e certificados.** Senhas ficam no Gerenciador de Credenciais do Windows. Você nunca digita, pede ou grava
  senha, código do gov.br ou dado de certificado.
- **"Não sou robô" é da pessoa.** Nunca resolva nem contorne captcha.
- **Emissão de verdade só com a pessoa.** Ela clica, ou dá a **🔐 autorização** na tela (empresa, limite de notas,
  prazo, digitando AUTORIZO). Sem isso, pelo terminal, só teste (`--teste`). Nenhuma evolução pode dar essa
  autorização sozinha ou aumentar o limite e o prazo. Cancelar, só pela tela, digitando CANCELAR.
- **LGPD.** Nada de dado de cliente, nota ou pessoa sai do computador, nem nos arquivos do programa. Os arquivos de
  pedido somem depois de 12 horas. Nunca coloque nome de empresa cliente em código ou documento.
- **CNAE recomenda, não trava.** Fora do recomendado, mostra o aviso de responsabilidade.
- **Um robô por vez.** Toda ação no portal passa por `livre_para(...)` e pela trava de login.

## 4. Fazer a mudança
1. Mude o mínimo necessário. Siga o estilo do código (português, nomes curtos, comentários de uma linha).
2. Se for coisa nova na tela, ponha o texto em português simples e um aviso quando a ação for séria.
3. Confira a sintaxe: `python -m py_compile espartano.py`.
4. Teste **sem emitir**:
   - validação: `python espartano.py validar <CNPJ> --tomador <doc> --servico 14.01.01 --valor 1 --descricao "..."`;
   - robô no portal: na tela, **🧪 Testar em rascunho** (preenche até a revisão e deixa em Rascunhos), ou
     `python espartano.py fila <CNPJ> emitir --teste`;
   - feche e abra o Espartano e confira a tela.
5. Se algo quebrar, volte a cópia de `dados\copia_antes_evolucao_<data>` e conte à pessoa.

## 5. Registrar e exportar
1. Anote cada evolução: `python espartano.py evolucao registrar "o que mudou e por quê"` (ou, na tela,
   ☰ → GitHub e contatos → **Evoluções que você fez** → Anotar). Escreva sem nome de cliente, CPF ou CNPJ.
2. Para mandar a quem mantém o Espartano: `python espartano.py evolucao exportar` (ou o botão **📤 Exportar
   evoluções**). Sai um `.md` na pasta `Evoluções para enviar\` com:
   - o que mudou e por quê;
   - a lista de arquivos alterados, novos e apagados;
   - o diff do código, comparado com a versão oficial (`MANIFESTO.json`).
3. O exportador troca CPF, CNPJ, chave de nota, e-mail, telefone e nomes cadastrados neste computador por
   `[removido]`. Mesmo assim, **leia o arquivo com a pessoa antes de ela enviar**. Quem envia é ela (WhatsApp ou
   GitHub, em ☰ → GitHub e contatos). Você não envia nada sozinho.
4. `python espartano.py evolucao status` mostra o que está diferente da versão oficial.

## 6. Atualização oficial
`python espartano.py atualizar` troca os arquivos do programa pela versão nova do GitHub. Se houver mudanças locais,
ele **exporta as evoluções antes** e guarda a versão anterior em `dados\copia_versao_<versão>`. Depois, reaplique o
que ainda for útil (o diff exportado mostra o que era) e registre de novo.

## 7. Apps que ajudam
- **Baixar NFS-e** (Microsoft Store, CECHINEL): baixa o XML e o PDF (DANFSe) das notas sem o "não sou robô" do portal.
  O Espartano lê a pasta `C:\Baixar NFSe` só para ler. Se a pessoa não tiver, sugira instalar.
- **Extensão do Claude no Chrome**: para você acompanhar o portal quando a pessoa pedir.

---
<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
