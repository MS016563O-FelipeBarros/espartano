# Claude: instalar e parametrizar o Espartano (resumo)

> O guia completo e atualizado fica na raiz: **`CLAUDE - LEIA-ME PRIMEIRO.md`**. Prefira ele.

Você (Claude Code) vai instalar o Espartano no Windows desta pessoa. Siga na ordem e responda em português, com
frases curtas. **Não peça, não digite e não grave senha** (gov.br, portal ou certificado): isso é sempre da pessoa,
na tela do Espartano.

## 1. Conferir o computador
1. `python --version` precisa ser 3.11 ou mais novo. Se faltar, diga para instalar em python.org marcando
   *Add python.exe to PATH* e pare.
2. Confira o Chrome em `C:\Program Files\Google\Chrome\Application\chrome.exe`. Se faltar, peça para instalar e pare.
3. Avise a pessoa, uma vez: "O Espartano roda só neste computador. A segurança dele depende também do
   computador: Windows atualizado, antivírus ligado e usuário do Windows com senha."

## 2. Colocar na Área de Trabalho
- Pasta: `%USERPROFILE%\Desktop\Espartano` (se a Área de Trabalho estiver no OneDrive, use
  `%USERPROFILE%\OneDrive\Área de Trabalho\Espartano`).
- Com git: `git clone <endereço deste repositório> "%USERPROFILE%\Desktop\Espartano"`.
- Sem git: baixe o `Espartano.zip` da última *Release* e descompacte nessa pasta. Confira que `espartano.py`
  ficou direto dentro de `Espartano\` (não numa subpasta).

## 3. Instalar
```
cd /d "%USERPROFILE%\Desktop\Espartano"
python espartano.py instalar
```
Isso instala `playwright` e `pillow` (usa o Chrome do computador, não baixa navegador), cria o ícone, o atalho na
Área de Trabalho e copia a skill (`4 - Skills/Claude/espartano`) para `~/.claude/skills/espartano`.

## 4. Parametrizar sozinho
```
python espartano.py configurar --pre
```
Ele lê os certificados instalados, cadastra as empresas (dados públicos da Receita), escolhe o perfil do Chrome que
tem a extensão do Claude (ou o navegador do próprio Espartano) e grava o **leia-me** de cada empresa em
`MD\<empresa>\LEIA PRIMEIRO\`. Leia o resultado:
- `faltam_senhas_digitadas_pela_pessoa`: empresas por gov.br ou senha do portal. Diga à pessoa que ela mesma digita
  a senha na tela (Empresas → Editar). Nunca peça a senha no chat.
- Se a escolha automática do certificado não estiver liberada, diga: "Na tela, Certificados → Liberar (pede
  administrador uma vez)."

## 5. App Baixar NFS-e (recomendado)
Se não existir `C:\Baixar NFSe`, sugira à pessoa instalar o app **Baixar NFS-e** (Microsoft Store, CECHINEL). Com ele
o Espartano baixa o XML e o PDF (DANFSe) das notas sem o "não sou robô". A instalação é dela.

## 6. Conferir e entregar
1. `python espartano.py empresas` e mostre a lista (só nome e CNPJ).
2. Abra a tela: `python espartano.py` (ou o atalho). A pessoa confere o **Configurar**.
3. **Não emita nota de teste.** Para testar o login, a pessoa escolhe uma empresa e clica em **Entrar**.
4. Diga em poucas linhas o que foi instalado, onde ficou e o que a pessoa ainda precisa fazer.

## Depois de instalado
- Antes de emitir por uma empresa, leia o leia-me dela (clicar em **Claude** no topo, ou
  http://127.0.0.1:8766/leia/claude) e siga `4 - Skills/Claude/espartano/SKILL.md` (o mesmo texto está em `2 - Instruções para emissão de nota/Treinamento do Claude.md`).
- Uma vez por semana, use o prompt **Atualização semanal**.
- Atualizar o programa: `python espartano.py atualizar`.
- Mudar ou melhorar o Espartano a pedido da pessoa: siga `3 - Parametrização/CLAUDE-ATUALIZAR.md`.

---
<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
