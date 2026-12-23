# Segurança da informação no Espartano

## Onde o Espartano roda
- É um **programa local**: um servidor em `127.0.0.1:8766` (só este computador) e uma tela aberta no Chrome.
- **Não há servidor do Espartano na internet**, nem conta, nem coleta de dados. As únicas saídas para a internet
  são: o portal da NFS-e (gov.br), a consulta pública de CNPJ da empresa na Receita (BrasilAPI e, se ela não
  disser se é optante, CNPJ.ws; vai **só o CNPJ da empresa emissora**, nunca dado de tomador ou de nota) e o GitHub,
  para procurar atualização. A consulta à Receita pode ser desligada em **Modelos de emissão** (aí nada sai do
  computador além do portal e da atualização).
- **Instalação virgem:** o pacote não traz cadastro, nota, modelo aprendido nem dado de ninguém. Tudo nasce no seu
  computador depois de instalado, e nada é publicado em lugar nenhum.
- **A segurança também depende do seu computador.** Se o Windows estiver sem senha, desatualizado, com vírus ou
  com acesso remoto aberto para estranhos, nenhum programa local consegue proteger os dados. Mínimo recomendado:
  Windows atualizado, antivírus ligado, usuário do Windows com senha e bloqueio de tela, e certificado A1 só no
  computador de quem emite.

## Como o programa é organizado
| Camada | O que faz | Proteção |
|---|---|---|
| Tela (front-end, `espartano.html`) | Mostra empresas, prompts, leia-me e validador | Só abre pelo próprio servidor; não carrega código de fora (Content-Security-Policy); não pode ser embutida em outro site; o olhinho borra dados para gravar vídeo |
| Servidor local (back-end, `espartano.py`) | Login no portal, cadastros, prompts, validador, limpeza | Escuta só em 127.0.0.1; confere o endereço (Host) contra *DNS rebinding*; **token secreto novo a cada abertura** exigido em toda rota `/api`; POST só da própria tela (Origin) e só JSON; tamanho máximo de pedido; erros sem detalhes internos |
| Senhas | gov.br e portal | Ficam no **Gerenciador de Credenciais do Windows**, nunca em arquivo; o Claude e o Muse nunca veem |
| Certificado digital | Login por e-CNPJ/e-CPF | Fica no Windows; o Chrome escolhe sozinho pela política `AutoSelectCertificateForUrls`; o Espartano não exporta a chave |
| Captcha | "Não sou robô" | O Espartano para e espera a pessoa resolver; nunca é contornado |
| Dados locais | `dados\`, `MD\`, `perfil_*\` | Só no computador; fora do GitHub (`.gitignore`); o empacotador recusa gerar pacote se achar dado deste computador |

## O que o Claude e o Muse veem
- **Não veem:** senha, código do gov.br, arquivo ou senha do certificado, captcha.
- **Veem durante a emissão:** CNPJ da empresa emissora, dados do tomador, valor, descrição e, se você pedir, as
  mensagens do WhatsApp com o pedido.
- Todo prompt leva regras de privacidade: não guardar dados da nota na memória e guardar só o aprendizado (passos,
  erros e soluções, sem dado de cliente).
- O **Muse** (fase de teste) trabalha pela janela do Espartano, só na ficha: quem preenche e emite no portal é o
  robô do Espartano. O **Claude** lê o leia-me pela página `/leia` ou pela janela.

## Onde ficam os dados (só neste computador)
| Onde | O que tem | Quanto tempo |
|---|---|---|
| Gerenciador de Credenciais do Windows | senhas do gov.br e do portal | até você apagar |
| `dados\empresas.json` | cadastro das empresas (CNPJ, regime confirmado, CNAE, via de login) | até você apagar |
| `dados\config.json` | opções (quem trabalha, retenção, consulta à Receita) | até você mudar |
| `dados\modelos.json` | **modelos de emissão aprendidos**: por empresa e código, complementar, NBS, local, ISS, PIS/COFINS, descrição padrão, alíquota do Simples por mês, chaves das notas já lidas e as perguntas pendentes | até você refazer ou apagar |
| `dados\cnae_servicos.json` | serviços recomendados por CNAE e barreiras do regime (sem dado de cliente) | refeito a cada abertura |
| `dados\downloads.json`, `fila_estado.json`, `login.lock`, `ia_trabalhando.json` | controle do que está acontecendo agora | apagados sozinhos |
| `MD\<CNPJ> <empresa>\` | leia-me, histórico, aprendizado, emissões, comunicação, fila, prompts e capturas | pedidos: 12 h; registros: até você apagar |
| `perfil_*\` | perfil do navegador do Espartano (sessão do portal) | até você apagar |
| `dados\evolucoes.md`, `dados\oficial_*`, `dados\copia_antes_evolucao_*` | anotações das evoluções (sem dado de cliente) e cópias do programa para comparar | até você apagar |
| `dados\indice_notas.json`, `dados\conferencia_<CNPJ>.json` | índice das notas do app Baixar NFS-e (número, data, valor, CNPJ/CPF das partes) e a última conferência com o portal | refeitos sozinhos; até você apagar |
| `MD\<empresa>\relatorios\` | relatórios de conferência portal × app | até você apagar |
| `dados\emitida_aviso.txt` | o texto da última janelinha de "nota emitida" (número e hora, sem cliente) | trocado a cada nota |
| `dados\aviso_erro.txt` | só se o aviso azul falhar ao abrir: a hora e o erro (sem cliente) | trocado a cada falha |
| `dados\aviso.vivo` | sinal de vida do aviso azul (só a hora, sem cliente) | trocado a cada 0,3 s; some quando o programa fecha |
| `dados\complementar_exigido.json` | município + código do serviço que o portal barrou sem complementar, e as opções públicas do portal (sem cliente) | fica para avisar nas próximas notas |
| `dados\autorizacao.json` | a autorização que você deu na tela (empresa, quantas notas faltam, até que horas) | some no prazo ou ao revogar |
| `Evoluções para enviar\` | o `.md` exportado das evoluções: só o programa, com CPF/CNPJ/e-mail/telefone/nomes trocados por [removido]; **confira antes de enviar** | até você apagar (fora do GitHub) |
| Pacote **Exportar parâmetros** (.zip) e padrão **.md** | só campos permitidos (empresa, padrões, alíquotas, observações, IBS/CBS). **Não leva** procurador (CPF e nome), e-mail, telefone, endereço, certificado, senha, notas nem pastas do PC; CPF/e-mail escritos em textos saem como [CPF retirado] / [e-mail retirado] (1.10.3) | onde você salvar; confira antes de mandar |
| `dados\backups\` | cópia automática dos parâmetros antes de cada atualização (fica no seu PC) | guarda as 15 últimas |

A descrição padrão dos modelos pode conter o nome de um cliente (se a nota original tinha). Ela fica só aqui e é
usada só para preencher a próxima nota; para limpar, use **Refazer o aprendizado desta empresa** ou edite o modelo.

## Regra das 12 horas
O Espartano apaga sozinho, depois de 12 horas (muda em `dados\config.json`, `retencao_horas`), os arquivos com
dados de pedido: `prompt_*.md`, `solicitacoes.md`, `fila.md`, `analise.md`, `validacao_*.json` e `capturas\`.
Ficam `historico.md`, `aprendizado.md`, `emissoes.md` e `notas\` (registro fiscal do escritório).

**Limite honesto:** um prompt não consegue apagar dados dos servidores do Claude ou do Muse. Ele faz o assistente
não guardar na memória e não repetir os dados depois do prazo. Para apagar de verdade, **exclua a conversa**
depois de conferir a nota. No Claude, prefira uma conversa só para a emissão e não coloque dados de cliente em
projetos com memória.

## WhatsApp
- As mensagens são criptografadas entre as pessoas, mas o PDF fica no celular e no backup de quem recebe.
- Mande só para o grupo ou contato confirmado do cliente. O Claude/Muse sempre mostram destinatário, mensagem e
  arquivo e esperam o seu OK antes de enviar.

## Limites conhecidos (próximas versões)
- O olhinho borra a tela, mas o texto continua na página. Quem lê a página (como a extensão do Claude) ainda
  conseguiria ver. Grave vídeos com o olhinho ligado e sem assistente lendo a página.
- A leitura das notas pela tela **Visualizar** do portal ainda não foi validada numa nota real; o XML do app
  Baixar NFS-e é a fonte segura do aprendizado.
- A pasta `MD\` não é criptografada: quem entra no seu usuário do Windows consegue ler. Proteja o usuário com senha.

## Achou um problema de segurança?
Fale direto pelo WhatsApp ou Instagram da tela **GitHub e contatos**, sem publicar detalhes antes da correção.

---
<!-- ESPARTANO-AUTORIA -->
*Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.*
