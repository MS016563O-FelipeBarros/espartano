"""Espartano: acessório de login do Emissor Nacional de NFS-e para o Claude, o Muse ou você mesmo.

O Espartano NÃO emite nota. Ele:
  1. cadastra as empresas (certificado A1 da empresa, certificado de pessoa com procuração, gov.br com procuração,
     ou usuário e senha do portal) e lê os certificados digitais instalados no computador;
  2. faz o login no Emissor Nacional e deixa o portal aberto no navegador de quem vai trabalhar
     (Claude: Chrome com a extensão Claude in Chrome · Muse: navegador próprio · Você: navegador próprio);
  3. gera prompts prontos (.md) na pasta da empresa e guarda a comunicação com o Claude/Muse (comunicacao.md).

Uso:
  python espartano.py                      abre a tela
  python espartano.py instalar             instala o que falta, cria o ícone e o atalho
  python espartano.py empresas             lista as empresas
  python espartano.py login <CNPJ> [--executor voce|claude|muse]
  python espartano.py prompt <CNPJ> <tipo> [--executor claude|muse] [--pedido "..."] [--contato "..."]
  python espartano.py atualizar            procura e instala a versão nova (GitHub)
  python espartano.py empacotar            gera o pacote limpo para publicar
  python espartano.py evolucao backup      guarda uma cópia dos arquivos do programa antes de mudar
  python espartano.py evolucao registrar "o que mudou e por quê"   anota a evolução (sem dado de cliente)
  python espartano.py evolucao exportar    gera o .md das evoluções para enviar (sem dados pessoais)
  python espartano.py validar <CNPJ> --tomador <doc> --servico <código> --valor <R$> --descricao "..."   (ou --sem-tomador)
                     [--competencia MM/AAAA] [--aliquota 2,01] [--retido sim] [--ibs 0] [--cbs 0]
  python espartano.py leia <CNPJ>          grava "LEIA PRIMEIRO" (Claude e Muse) com o perfil fiscal da empresa
  python espartano.py configurar [--pre] [--executor voce|claude|muse] [--perfil <id do Chrome>] [--horas 12]
      (--pre: só cadastra empresas e leia-mes; a configuração inicial na tela fica para a pessoa)
                                           parametriza sem a tela (certificados, empresas, leia-me)
  python espartano.py fila <CNPJ> adicionar --competencia 2026-12-19 --tomador <doc> --servico 17.19.01 --valor 1500
                     --descricao "..." [--email ..] [--nbs ..] [--aliquota_iss 6,00] [--iss_retido sim] [--pronta]
  python espartano.py fila <CNPJ> listar
  python espartano.py fila <CNPJ> emitir --teste [--ids a,b]   (modo teste: para na revisão, fica em Rascunhos)
                                           a emissão de verdade é sempre pela tela, com o clique da pessoa
  python espartano.py avisar <CNPJ> --quem claude --numero <nº> --chave <chave> [--baixar app]   (Claude/Muse avisam que emitiram)
  python espartano.py avisar <CNPJ> --quem claude --fim --teste   (terminou o teste em rascunho)
  python espartano.py status   (o Espartano está ocupado? consulte antes de mexer no portal)
  python espartano.py limpar [--horas 12]  apaga os arquivos de pedido mais velhos que o prazo de privacidade
Tipos de prompt: leia, privacidade, varredura, analise, nota, varias, whatsapp_pedido, whatsapp_envio, baixar
"""
import asyncio
import base64
import ctypes
import ctypes.wintypes as w
import getpass
import hmac
import secrets
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import webbrowser
import winreg
import zipfile
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

VERSAO = "1.7.3"
NOME = "Espartano"
BASE = Path(__file__).resolve().parent
DADOS = BASE / "dados"
PASTA_MD = BASE / "MD"
TELA = BASE / "espartano.html"
PORTA_TELA = 8766
# Pacote organizado (1.4.7): programa na raiz (o atualizador lê o espartano.py da raiz) e a documentação em 4 pastas.
P_LEIA, P_INSTR, P_PARAM, P_SKILLS = ("1 - LEIA-ME", "2 - Instruções para emissão de nota", "3 - Parametrização", "4 - Skills")
SKILL_CLAUDE = f"{P_SKILLS}/Claude/espartano/SKILL.md"
SKILL_VALIDADOR = f"{P_SKILLS}/Claude/emissao-nfse-whatsapp/SKILL.md"
SKILL_MUSE = f"{P_SKILLS}/Muse/MUSE.md"
SKILL_EVOLUCAO = f"{P_SKILLS}/Claude/espartano-evolucao/SKILL.md"
ARQUIVOS_DO_PROGRAMA = ["espartano.py", "espartano.html", "INSTALAR.bat", "README.md", ".gitignore", ".gitattributes",
                        "CLAUDE - LEIA-ME PRIMEIRO.md", "COMO INSTALAR - passo a passo.txt",
                        f"{P_LEIA}/LEIA-ME.md", f"{P_LEIA}/NOVIDADES.md", f"{P_LEIA}/SEGURANCA.md",
                        f"{P_INSTR}/Treinamento do Claude.md", f"{P_INSTR}/Treinamento do Muse.md",
                        f"{P_INSTR}/Prompts de início de nota.md", f"{P_INSTR}/Teste do Muse.md",
                        f"{P_PARAM}/CLAUDE-INSTALAR.md", f"{P_PARAM}/PARAMETRIZACAO.md", f"{P_PARAM}/Planilha modelo da fila.csv",
                        f"{P_PARAM}/CLAUDE-ATUALIZAR.md", f"{P_INSTR}/Como o Claude atualiza o Espartano.md",
                        SKILL_CLAUDE, SKILL_VALIDADOR, SKILL_MUSE, SKILL_EVOLUCAO, "MANIFESTO.json"]
# arquivos de versões antigas (até 1.4.6) que a atualização tira da raiz (vão para a cópia da versão anterior)
ARQUIVOS_ANTIGOS = ["LEIA-ME.md", "SEGURANCA.md", "CLAUDE-INSTALAR.md", "skill/espartano/SKILL.md", "skill/MUSE.md",
                    "skill/emissao-nfse-whatsapp/SKILL.md", "skill/PROMPTS-INICIO-DE-NOTA.md"]
PORTAL = "https://www.nfse.gov.br/EmissorNacional"
URL_CERT = "https://certificado.nfse.gov.br/EmissorNacional/Certificado"
URL_GOVBR = PORTAL + "/AcessoGovBR/AcessarGovBR"
EXTENSAO_CLAUDE = "https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn"
VIAS = {"certificado": "certificado digital da empresa",
        "procuracao": "certificado digital de pessoa com procuração",
        "govbr": "gov.br com procuração",
        "senha": "usuário e senha do portal"}
# Contatos de quem mantém o Espartano (aparecem na tela "GitHub e contatos"). Em branco = o botão fica "em breve".
CONTATOS = {"github": "https://github.com/MS016563O-FelipeBarros", "instagram": "https://www.instagram.com/m.felipe_barros", "whatsapp": "https://wa.me/5567991034567"}
EXECUTORES = {"voce": {"nome": "Você"}, "claude": {"nome": "Claude"}, "muse": {"nome": "Muse"},
              "espartano": {"nome": "Espartano"}}  # espartano: ele emite; o Claude e o Muse só preenchem as fichas


def so_digitos(v):
    return "".join(c for c in str(v or "") if c.isdigit())


def so_chave(v):
    """Chave de acesso da NFS-e: 50 caracteres; os últimos podem ser LETRAS (ex.: ...700000NVI6). Nunca use
    so_digitos numa chave. Aceita "NFS" + chave (Id do XML): fica com os 50 do fim."""
    c = re.sub(r"[^0-9A-Za-z]", "", str(v or "")).upper()
    return c[-50:] if len(c) > 50 else c


def doc_fmt(d):
    d = so_digitos(d)
    if len(d) == 14:
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}"
    if len(d) == 11:
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"
    return d


def _ler(p, padrao):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return padrao


def _gravar(p, v):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")


def _ps(cmd, env=None, timeout=60):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + cmd],
                       capture_output=True, timeout=timeout, creationflags=0x08000000, env=env)
    return r.returncode, r.stdout.decode("utf-8", "replace").strip(), r.stderr.decode("utf-8", "replace").strip()


# =====================================================================================================================
# Senhas: Gerenciador de Credenciais do Windows (nunca em arquivo, nunca no log)
# =====================================================================================================================
class _CRED(ctypes.Structure):
    _fields_ = [("Flags", w.DWORD), ("Type", w.DWORD), ("TargetName", w.LPWSTR), ("Comment", w.LPWSTR),
                ("LastWritten", w.FILETIME), ("CredentialBlobSize", w.DWORD),
                ("CredentialBlob", ctypes.POINTER(ctypes.c_char)), ("Persist", w.DWORD),
                ("AttributeCount", w.DWORD), ("Attributes", ctypes.c_void_p), ("TargetAlias", w.LPWSTR),
                ("UserName", w.LPWSTR)]


_adv = ctypes.WinDLL("advapi32", use_last_error=True)
_adv.CredWriteW.argtypes = [ctypes.POINTER(_CRED), w.DWORD]
_adv.CredReadW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, ctypes.POINTER(ctypes.POINTER(_CRED))]
_adv.CredDeleteW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD]
_adv.CredFree.argtypes = [ctypes.c_void_p]


def alvo_govbr(cpf):
    return f"{NOME}/govbr/{so_digitos(cpf)}"


def alvo_portal(doc):
    return f"{NOME}/portal/{so_digitos(doc)}"


def senha_gravar(alvo, conta, senha):
    blob = senha.encode("utf-16-le")
    buf = ctypes.create_string_buffer(blob, len(blob))
    c = _CRED(Type=1, TargetName=alvo, UserName=conta, Persist=2, CredentialBlobSize=len(blob),
              CredentialBlob=ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)), Comment=f"{NOME} NFS-e")
    if not _adv.CredWriteW(ctypes.byref(c), 0):
        raise OSError("não consegui gravar a senha no Gerenciador de Credenciais do Windows")


def senha_ler(alvo):
    p = ctypes.POINTER(_CRED)()
    if not _adv.CredReadW(alvo, 1, 0, ctypes.byref(p)):
        return None
    try:
        c = p.contents
        return ctypes.string_at(c.CredentialBlob, c.CredentialBlobSize).decode("utf-16-le")
    finally:
        _adv.CredFree(p)


def senha_existe(alvo):
    p = ctypes.POINTER(_CRED)()
    if not _adv.CredReadW(alvo, 1, 0, ctypes.byref(p)):
        return False
    _adv.CredFree(p)
    return True


def senha_apagar(alvo):
    return bool(_adv.CredDeleteW(alvo, 1, 0))


# =====================================================================================================================
# Certificados digitais (Windows) e escolha automática no login (política do Chrome, só durante o login)
# =====================================================================================================================
CHAVE_POLITICA = r"Software\Policies\Google\Chrome\AutoSelectCertificateForUrls"
PADRAO_CERT = "https://certificado.nfse.gov.br"


_CACHE_CERT = {"t": 0, "v": []}


def certificados(novo=False):
    """Lista em cache por 30 s (ler o Windows leva 1 a 2 s)."""
    if not novo and time.time() - _CACHE_CERT["t"] < 30:
        return _CACHE_CERT["v"]
    _CACHE_CERT.update(t=time.time(), v=_certificados())
    return _CACHE_CERT["v"]


def _certificados():
    cmd = ("Get-ChildItem Cert:\\CurrentUser\\My | ForEach-Object { [pscustomobject]@{ s=$_.Subject; "
           "fim=$_.NotAfter.ToString('yyyy-MM-dd'); ini=$_.NotBefore.ToString('yyyy-MM-dd'); chave=$_.HasPrivateKey; "
           "emissor=$_.Issuer; tp=$_.Thumbprint } } | ConvertTo-Json -Compress")
    try:
        lista = json.loads(_ps(cmd)[1] or "[]")
    except Exception:
        return []
    if isinstance(lista, dict):
        lista = [lista]
    hoje = datetime.now().strftime("%Y-%m-%d")
    out = []
    for c in lista:
        s = c.get("s") or ""
        m = re.search(r"CN=([^,]+)", s)
        cn = (m.group(1) if m else s).strip()
        nome, _, doc = cn.partition(":")
        doc = so_digitos(doc)
        if "ICP-Brasil" not in s + (c.get("emissor") or "") and not doc:
            continue
        emissor = re.search(r"CN=([^,]+)", c.get("emissor") or "")
        out.append({"nome": nome.strip(), "doc": doc, "cn": cn, "validade": c["fim"], "inicio": c.get("ini", ""),
                    "dias": (datetime.strptime(c["fim"], "%Y-%m-%d") - datetime.now()).days,
                    "vencido": c["fim"] < hoje, "chave": bool(c.get("chave")),
                    "tipo": "empresa" if len(doc) == 14 else ("pessoa" if len(doc) == 11 else "outro"),
                    "emissor": emissor.group(1) if emissor else "", "tp": c.get("tp") or ""})
    out.sort(key=lambda x: (x["vencido"], x["tipo"] != "empresa", x["nome"]))
    return out


def cn_do_documento(doc):
    d = so_digitos(doc)
    cs = sorted([c for c in certificados() if c["doc"] == d and c["chave"] and not c["vencido"]],
                key=lambda c: c["validade"], reverse=True)
    return cs[0]["cn"] if cs else ""


def instalar_pfx(nome_arquivo, conteudo_b64, senha):
    """Instala um certificado A1 (.pfx/.p12) no Windows deste usuário. A senha vai por variável de ambiente."""
    tmp = Path(tempfile.mkdtemp()) / (re.sub(r"[^\w.\-]", "_", nome_arquivo) or "certificado.pfx")
    try:
        tmp.write_bytes(base64.b64decode(conteudo_b64))
        env = {**os.environ, "ESP_PFX": str(tmp), "ESP_SENHA": senha or ""}
        cod, out, err = _ps("$s=ConvertTo-SecureString $env:ESP_SENHA -AsPlainText -Force;"
                            "Import-PfxCertificate -FilePath $env:ESP_PFX -CertStoreLocation Cert:\\CurrentUser\\My "
                            "-Password $s | Select-Object -ExpandProperty Subject", env=env)
        if cod != 0 or not out:
            raise ValueError("Não consegui instalar o certificado: confira a senha do arquivo. " + err[:160])
        certificados(novo=True)
        return {"ok": True, "certificado": out}
    finally:
        senha = None
        shutil.rmtree(tmp.parent, ignore_errors=True)


def excluir_certificado(tp):
    tp = re.sub(r"[^0-9A-Fa-f]", "", tp or "")
    if len(tp) != 40:
        raise ValueError("Certificado inválido.")
    cod, _, err = _ps(f"Remove-Item -Path 'Cert:\\CurrentUser\\My\\{tp}' -ErrorAction Stop")
    if cod != 0:
        raise ValueError("Não consegui excluir o certificado: " + err[:160])
    certificados(novo=True)
    return {"ok": True}


def cert_auto_liberado():
    try:
        winreg.OpenKey(winreg.HKEY_CURRENT_USER, CHAVE_POLITICA, 0, winreg.KEY_SET_VALUE).Close()
        return True
    except OSError:
        return False


def cert_auto_ligar(cn):
    regra = json.dumps({"pattern": PADRAO_CERT, "filter": {"SUBJECT": {"CN": cn}}}, ensure_ascii=False)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CHAVE_POLITICA, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, "1", 0, winreg.REG_SZ, regra)


def cert_auto_desligar():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CHAVE_POLITICA, 0, winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE) as k:
            winreg.DeleteValue(k, "1")
    except OSError:
        pass


def cert_auto_liberar():
    """Pede administrador uma vez para criar a chave da política e dar permissão de escrita a este usuário."""
    sid = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "[Security.Principal.WindowsIdentity]::GetCurrent().User.Value"],
                         capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
    script = (f"New-PSDrive -Name HKU -PSProvider Registry -Root HKEY_USERS -ErrorAction SilentlyContinue|Out-Null;"
              f"$k='HKU:\\{sid}\\{CHAVE_POLITICA}';if(-not(Test-Path $k)){{New-Item -Path $k -Force|Out-Null}};"
              f"$a=Get-Acl $k;$q=New-Object Security.Principal.SecurityIdentifier('{sid}');"
              "$r=New-Object Security.AccessControl.RegistryAccessRule($q,'SetValue,QueryValues,Delete,ReadKey','None','None','Allow');"
              "$a.AddAccessRule($r);Set-Acl -Path $k -AclObject $a")
    enc = base64.b64encode(script.encode("utf-16-le")).decode()
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    f"Start-Process powershell -Verb RunAs -Wait -WindowStyle Hidden -ArgumentList '-NoProfile -EncodedCommand {enc}'"],
                   creationflags=0x08000000)
    return {"ok": cert_auto_liberado()}


async def recarregar_politicas(ctx, cn=""):
    for velha in [p for p in ctx.pages if p.url.startswith("chrome://policy")]:  # sobras de vezes anteriores
        try:
            await velha.close()
        except Exception:
            pass
    pg = await ctx.new_page()
    try:
        await pg.goto("chrome://policy", wait_until="domcontentloaded")
        achar = """() => { const f = n => { if (!n) return null; if (n.id === 'reload-policies') return n;
            for (const c of [...(n.shadowRoot ? n.shadowRoot.children : []), ...n.children]) { const r = f(c); if (r) return r; }
            return null; }; return f(document.body); }"""
        for _ in range(20):  # espera o botão existir (antes: 0,6 s fixos)
            if await pg.evaluate(f"!!({achar})()"):
                break
            await pg.wait_for_timeout(50)
        await pg.evaluate(f"() => {{ const b = ({achar})(); b && b.click(); }}")
        ler = """() => { const out = []; const walk = n => { if (!n) return;
            if (n.nodeType === 3 && n.textContent.trim()) out.push(n.textContent.trim());
            (n.shadowRoot ? [n.shadowRoot] : []).concat([...(n.childNodes || [])]).forEach(walk); };
            walk(document.body); return out.join(' | '); }"""
        ok = False
        for _ in range(12):  # confere em ciclos curtos (antes: 1,8 s fixos)
            await pg.wait_for_timeout(200)
            txt = await pg.evaluate(ler)
            i = txt.find("AutoSelectCertificateForUrls")
            ok = (i >= 0 and cn.split(":")[-1] in txt[i:i + 600]) if cn else i < 0
            if ok:
                break
        return ok if cn else True
    finally:
        try:
            await asyncio.wait_for(pg.close(), 3)
        except Exception:
            pass


# =====================================================================================================================
# Navegador e login no portal
# =====================================================================================================================
PORTA_NAV = 9461
PERFIL_NAV = "perfil_navegador"
NAV = {"id": "", "cert": ""}  # certificado já usado nesta sessão do navegador (o Chrome reaproveita a escolha)


def url_tela():
    return f"http://127.0.0.1:{PORTA_TELA}/"


def achar_navegador(executor=None):
    la = os.path.expandvars(r"%LOCALAPPDATA%")
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", la + r"\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if os.path.exists(p):
            return p
    raise FileNotFoundError("Não achei o Google Chrome neste computador. Instale o Chrome e tente de novo.")


def perfis_chrome():
    """Perfis do Chrome da pessoa (cada conta do Google é um perfil) e se a extensão do Claude está instalada."""
    raiz = Path(os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data"))
    try:
        info = json.loads((raiz / "Local State").read_text(encoding="utf-8"))["profile"]["info_cache"]
    except Exception:
        return []
    ext = "fcoeoabgfenejglbffodgkkbkcdhcgfn"
    out = [{"id": k, "nome": v.get("name") or k, "conta": v.get("user_name") or "",
            "foto": (raiz / k / "Google Profile Picture.png").exists(),
            "claude": (raiz / k / "Extensions" / ext).exists()} for k, v in info.items()]
    return sorted(out, key=lambda x: (not x["claude"], x["nome"].lower()))


def perfil_escolhido():
    """'' = navegador próprio do Espartano (login 100% automático); senão, o perfil do Chrome da pessoa."""
    return config().get("perfil_chrome", "")


def chrome_normal_pids():
    """Processo principal do Chrome normal da pessoa (sem --user-data-dir próprio, como o do Espartano ou de outros programas)."""
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { $_.CommandLine -notmatch "
                        "'--type=|--user-data-dir' } | ForEach-Object { $_.ProcessId }"],
                       capture_output=True, text=True, creationflags=0x08000000)
    return [int(x) for x in r.stdout.split() if x.isdigit()]


def reiniciar_chrome_normal():
    """O Chrome só lê a regra do certificado quando abre. Fecha o Chrome normal com calma (como clicar no X), para
    reabrir já com a regra; as abas voltam com --restore-last-session."""
    pids = set(chrome_normal_pids())
    if not pids:
        return False
    u = ctypes.windll.user32
    portal = re.compile(r"NFS-e|nfse|Emissor Nacional|Carregando|Sem título|Untitled|gov\.br", re.I)
    def fechar(so_portal):
        def cada(h, _):
            pid = w.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if pid.value in pids and u.IsWindowVisible(h):
                t = ctypes.create_unicode_buffer(300); u.GetWindowTextW(h, t, 300)
                if not so_portal or portal.search(t.value):
                    u.PostMessageW(h, 0x0010, 0, 0)
            return True
        u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, w.HWND, w.LPARAM)(cada), 0)
    fechar(True)  # janelas do portal primeiro: assim não voltam quando o Chrome reabre (não acumula guias)
    time.sleep(1.5)
    fechar(False)
    for _ in range(30):
        time.sleep(0.5)
        if not chrome_normal_pids():
            return True
    for pid in chrome_normal_pids():  # ficou rodando em segundo plano: encerra
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, creationflags=0x08000000)
    time.sleep(1.5)
    return True


def chrome_perfil(url, perfil):
    """Abre uma aba no Chrome normal da pessoa, no perfil escolhido (a conta do Google onde está o Claude)."""
    subprocess.Popen([achar_navegador(), f"--profile-directory={perfil}", "--new-window", url],
                     creationflags=0x00000008 | 0x00000200, close_fds=True)


def nav_info():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORTA_NAV}/json/version", timeout=1) as r:
            return json.loads(r.read())
    except Exception:
        return None


def nav_ativo(executor=None):
    return nav_info() is not None


def nav_aba(url):
    """Abre uma aba nova no navegador do Espartano (na mesma janela)."""
    from urllib.parse import quote
    req = urllib.request.Request(f"http://127.0.0.1:{PORTA_NAV}/json/new?{quote(url, safe=':/?=&')}", method="PUT")
    urllib.request.urlopen(req, timeout=5).close()


def mostrar_url(url):
    """Abre uma página onde a pessoa trabalha: no perfil do Chrome escolhido ou no navegador do Espartano."""
    if perfil_escolhido():
        chrome_perfil(url, perfil_escolhido())
    else:
        nav_abrir(url)


INICIO = str(time.time())  # muda a cada vez que o Espartano abre: a tela recarrega sozinha
ABERTO_EM = {"perfil": None}  # onde a janela do Espartano foi aberta por último


def janelas_espartano():
    """Janelas do Chrome com o título "Espartano" (a tela do app aberta como aplicativo)."""
    u = ctypes.windll.user32; achadas = []
    def cada(h, _):
        if u.IsWindowVisible(h):
            t = ctypes.create_unicode_buffer(200); u.GetWindowTextW(h, t, 200)
            c = ctypes.create_unicode_buffer(100); u.GetClassNameW(h, c, 100)
            if t.value == "Espartano" and c.value.startswith("Chrome_WidgetWin"):
                achadas.append(h)
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, w.HWND, w.LPARAM)(cada), 0)
    return achadas


def fechar_janelas_espartano():
    for h in janelas_espartano():
        ctypes.windll.user32.PostMessageW(h, 0x0010, 0, 0)  # WM_CLOSE: fecha só a janela do Espartano, não o Chrome
    time.sleep(0.8)


def abrir_app(url=None, perfil=None):
    """A tela do Espartano abre como aplicativo (janela própria, sem abas) na conta do Google escolhida.
    Antes da escolha (primeiro acesso), abre no Chrome normal da pessoa, nunca no navegador separado."""
    url = url or url_tela()
    perfil = perfil_escolhido() if perfil is None else perfil
    exe = achar_navegador()
    fechar_janelas_espartano()  # nunca deixa duas telas do Espartano abertas
    if perfil:
        args = [exe, f"--profile-directory={perfil}", f"--app={url}", "--start-maximized"]
    elif not config().get("configurado"):
        args = [exe, f"--app={url}", "--start-maximized"]  # Chrome normal, no perfil que a pessoa usa por último
    else:
        if not nav_ativo():
            ABERTO_EM["perfil"] = ""
            return nav_abrir(app=url)
        args = [exe, f"--user-data-dir={BASE / PERFIL_NAV}", f"--app={url}", "--start-maximized"]
    ABERTO_EM["perfil"] = perfil
    subprocess.Popen(args, creationflags=0x00000008 | 0x00000200, close_fds=True)


def reabrir_na_conta():
    """Depois de escolher a conta do Google: abre o Espartano nela (se a janela atual estiver em outro lugar)."""
    perfil = perfil_escolhido()
    if ABERTO_EM["perfil"] == perfil:
        return {"ok": True, "reabriu": False}
    abrir_app(perfil=perfil)
    return {"ok": True, "reabriu": True}


def nav_abrir(url=None, executor=None, app=None):
    """Um navegador só: a tela do Espartano (janela de aplicativo) e o portal ficam no mesmo Chrome (perfil próprio,
    onde a pessoa instala a extensão do Claude uma vez). O Chrome não deixa programa nenhum controlar o perfil normal."""
    if executor is not None and url in EXECUTORES:  # compatibilidade: nav_abrir(executor, url)
        url, executor = executor, url
    if nav_ativo():
        if app:
            abrir_app(app)
        elif url:
            nav_aba(url)
        return
    perfil = BASE / PERFIL_NAV
    perfil.mkdir(exist_ok=True)
    inicio = [url] if url else [f"--app={app or url_tela()}"]
    args = [achar_navegador(), f"--remote-debugging-port={PORTA_NAV}", f"--user-data-dir={perfil}",
            "--no-first-run", "--no-default-browser-check", "--start-maximized", *inicio]
    try:
        subprocess.Popen(args, creationflags=0x00000008 | 0x00000200 | 0x01000000, close_fds=True)
    except OSError:
        subprocess.Popen(args, creationflags=0x00000008 | 0x00000200, close_fds=True)
    for _ in range(60):
        if nav_ativo():
            return
        time.sleep(0.5)
    raise RuntimeError("O navegador não respondeu. Feche as janelas dele e tente de novo.")


def nav_fechar(executor=None):
    if not nav_ativo():
        return

    async def _f():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA_NAV}")
            try:
                await (await b.new_browser_cdp_session()).send("Browser.close")
            except Exception:
                pass
    asyncio.run(_f())
    for _ in range(30):
        if not nav_ativo():
            return
        time.sleep(0.3)
    NAV.update(id="", cert="")
    try:
        (DADOS / "nav_cert.json").unlink()
    except OSError:
        pass


JS_IDENTIDADE = """() => {
  const t = document.body.innerText || '';
  const log = (t.match(/LOGADO COMO:\\s*([\\d./-]+)/i) || [])[1] || '';
  const rep = (t.match(/(?:REPRESENTANDO|REPRESENTADO|EM NOME DE|CONTRIBUINTE)[^\\d\\n]{0,40}(\\d{2}\\.?\\d{3}\\.?\\d{3}\\/?\\d{4}-?\\d{2})/i) || [])[1] || '';
  return {logado: log, representado: rep};
}"""


def _logado(url):
    u = (url or "").lower()
    return u.startswith("https://www.nfse.gov.br/emissornacional") and "/login" not in u


async def _identidade(pg):
    d = await pg.evaluate(JS_IDENTIDADE)
    return so_digitos(d.get("representado") or d.get("logado")), d


async def _aguardar_login(browser, minutos, log):
    iniciais = {}
    for ctx in browser.contexts:
        for x in ctx.pages:
            try:
                iniciais[x] = await x.evaluate("location.href")
            except Exception:
                pass
    fim = time.time() + minutos * 60
    while time.time() < fim:
        await asyncio.sleep(0.5)
        for ctx in browser.contexts:
            for x in ctx.pages:
                try:
                    url = await x.evaluate("location.href")
                except Exception:
                    continue
                if _logado(url) and iniciais.get(x) != url:
                    await x.goto(PORTAL + "/Dashboard")
                    if _logado(x.url):
                        log("ok|Login confirmado no portal.")
                        return x
                    iniciais[x] = x.url
    return None


async def _representar(pg, cnpj, log):
    alvo = doc_fmt(cnpj)
    log(f"passo|Procuração: escolhendo a empresa representada {alvo}…")
    try:
        if "/Dashboard" not in pg.url:
            await pg.goto(PORTAL + "/Dashboard", wait_until="domcontentloaded")
        rapido = pg.locator("#btnModalProcuracoesAcessoRapido")
        if await rapido.count() and await rapido.is_visible():
            await rapido.click(timeout=8000)
        else:
            await pg.evaluate("() => { const a = document.getElementById('btnModalProcuracoes'); a && a.click(); }")
        campo = pg.locator("#modalProcuracoes #Inscricao")
        await campo.wait_for(state="visible", timeout=10000)
        await pg.wait_for_timeout(500)
        await campo.fill(so_digitos(cnpj), timeout=8000)
        await pg.wait_for_timeout(400)
        await pg.locator("#modalProcuracoes #btnRepresentar").click(timeout=8000)
        try:
            await pg.wait_for_function("t => (document.body.innerText || '').includes('REPRESENTANDO') && "
                                       "(document.body.innerText || '').includes(t)", arg=alvo, timeout=20000)
        except Exception:
            pass
        await pg.wait_for_timeout(800)
    except Exception as e:
        log(f"aviso|Não consegui escolher a empresa sozinho ({str(e)[:90]}). Na janela do portal: seta ao lado do nome → "
            f"Procuração/Representação → CNPJ {alvo} → Representar.")


async def _login_govbr(pg, cpf, log):
    log(f"passo|Entrando pelo gov.br do procurador {doc_fmt(cpf)}…")
    await pg.goto(URL_GOVBR, wait_until="domcontentloaded")
    await pg.locator("#accountId").wait_for(state="visible", timeout=20000)
    await pg.locator("#accountId").fill(so_digitos(cpf))
    await pg.locator("#enter-account-id").click()
    try:
        await pg.locator("#password").wait_for(state="visible", timeout=15000)
    except Exception:
        await pg.bring_to_front()
        log("aviso|O gov.br pediu uma verificação ('não sou robô'): resolva você na janela do navegador. Eu espero até 5 minutos.")
        await pg.locator("#password").wait_for(state="visible", timeout=300000)
    senha = senha_ler(alvo_govbr(cpf))
    if not senha:
        await pg.bring_to_front()
        log("aviso|Senha do gov.br não está guardada: digite a senha na janela do navegador.")
        return
    await pg.locator("#password").fill(senha)
    senha = None
    await pg.locator("#submit-button, button[type=submit]:has-text('Entrar')").first.click(timeout=10000)
    await pg.wait_for_timeout(3000)
    if "acesso.gov.br" in pg.url:
        await pg.bring_to_front()
        log("aviso|O gov.br pediu mais uma etapa (código no celular/app ou senha errada): termine na janela do navegador.")


async def _login_senha(pg, doc, log):
    log(f"passo|Entrando com usuário e senha do portal ({doc_fmt(doc)})…")
    await pg.goto(PORTAL + "/Login", wait_until="domcontentloaded")
    await pg.locator("#Inscricao").fill(so_digitos(doc), timeout=15000)
    senha = senha_ler(alvo_portal(doc))
    if not senha:
        await pg.bring_to_front()
        log("aviso|Senha do portal não está guardada: digite a senha na janela do navegador e clique em Entrar.")
        return
    await pg.locator("#Senha").fill(senha)
    senha = None
    await pg.locator("form button[type=submit]").first.click(timeout=10000)
    await pg.wait_for_timeout(2500)
    if "/login" in pg.url.lower():
        await pg.bring_to_front()
        log("aviso|O portal não aceitou o login (senha errada ou verificação): termine na janela do navegador.")


async def _login(emp, executor, log, minutos):
    from playwright.async_api import async_playwright
    cnpj, via = emp["cnpj"], emp.get("via", "certificado")
    cpf = so_digitos(emp.get("procurador_cpf"))
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA_NAV}")
        ctx = browser.contexts[0]
        # o portal abre numa aba do mesmo navegador da tela; a aba do portal que já existir é reaproveitada
        pg = (next((x for x in ctx.pages if re.search(r"nfse\.gov\.br|acesso\.gov\.br", x.url or "")), None)
              or next((x for x in ctx.pages if x.url in ("about:blank", "chrome://newtab/", "")), None) or await ctx.new_page())
        for x in ctx.pages:  # nunca mais de uma aba do portal: fecha as que sobraram
            if x is not pg and re.search(r"nfse\.gov\.br|acesso\.gov\.br|about:blank|newtab", x.url or ""):
                await x.close()
        # sai do login anterior: apaga só os cookies do portal e do gov.br (a conta do Claude e o resto ficam)
        cdp = await ctx.new_cdp_session(pg)
        for ck in (await cdp.send("Network.getAllCookies"))["cookies"]:
            if re.search(r"(^|\.)(nfse\.gov\.br|acesso\.gov\.br)$", ck["domain"].lstrip(".")):
                await cdp.send("Network.deleteCookies", {"name": ck["name"], "domain": ck["domain"], "path": ck["path"]})
        await cdp.detach()
        await pg.bring_to_front()
        auto = False
        try:
            if via == "govbr":
                await _login_govbr(pg, cpf, log)
            elif via == "senha":
                await _login_senha(pg, cnpj, log)
            else:
                doc = cpf if via == "procuracao" else cnpj
                cn = cn_do_documento(doc)
                if cn and cert_auto_liberado():
                    cert_auto_ligar(cn)
                    for _ in range(3):
                        auto = await recarregar_politicas(ctx, cn)
                        if auto:
                            break
                        cert_auto_ligar(cn)
                        await asyncio.sleep(1)
                    log(f"passo|Certificado escolhido sozinho: {cn.split(':')[0]}." if auto else
                        "aviso|O Chrome não confirmou a escolha automática: escolha o certificado na janelinha do Chrome.")
                elif not cn:
                    log(f"aviso|Não achei certificado válido instalado para {doc_fmt(doc)}: escolha na janelinha do Chrome.")
                else:
                    log("aviso|Escolha automática do certificado não liberada (menu Certificados → Liberar): "
                        "escolha o certificado na janelinha do Chrome.")
                log("passo|Abrindo o login por certificado digital…")
                await pg.evaluate("u => { location.href = u; }", URL_CERT)
            log("passo|Esperando o portal confirmar o login…")
            pg2 = await _aguardar_login(browser, minutos, log)
        finally:
            if auto:
                cert_auto_desligar()
                try:
                    await recarregar_politicas(ctx)
                except Exception:
                    pass
        if not pg2:
            return {"ok": False, "erro": f"Login não concluído em {minutos} minutos."}
        if via in ("procuracao", "govbr"):
            await _representar(pg2, cnpj, log)
        atual, ident = await _identidade(pg2)
        await pg2.bring_to_front()
        ok = atual == cnpj or (via == "senha" and bool(atual))
        return {"ok": ok, "logado_como": doc_fmt(ident.get("logado")), "representando": doc_fmt(ident.get("representado")),
                "erro": "" if ok else f"O portal mostra {doc_fmt(atual) or '?'}, não {doc_fmt(cnpj)}. Confira na janela."}


# =====================================================================================================================
# Cadastro
# =====================================================================================================================
EMPRESAS = DADOS / "empresas.json"
PESSOAS = DADOS / "pessoas.json"
CONFIG = DADOS / "config.json"


def empresas():
    return _ler(EMPRESAS, {})


def pessoas():
    return _ler(PESSOAS, {})


def config():
    return {"executor_padrao": "voce", "repositorio": "https://github.com/MS016563O-FelipeBarros/espartano", **_ler(CONFIG, {})}


def salvar_config(campos):
    c = _ler(CONFIG, {})
    c.update(campos)
    _gravar(CONFIG, c)
    return config()


def empresa(cnpj):
    e = empresas().get(so_digitos(cnpj))
    if not e:
        raise KeyError(f"Empresa {doc_fmt(cnpj)} não está cadastrada no {NOME}.")
    return e


def pasta_empresa(e):
    nome = re.sub(r"[^\w\- ]", "", (e.get("fantasia") or e.get("razao") or "").strip())[:40].strip()
    return PASTA_MD / f"{e['cnpj']} {nome}".strip()


def consultar_receita_ligado():
    return config().get("consultar_receita", True) is not False


def dados_publicos(cnpj):
    """Dados cadastrais públicos do CNPJ (BrasilAPI, base da Receita Federal) para a pré-emissão."""
    if not consultar_receita_ligado():
        raise ValueError("A consulta à Receita está desligada (Modelos de emissão). Preencha à mão.")
    req = urllib.request.Request(f"https://brasilapi.com.br/api/cnpj/v1/{so_digitos(cnpj)}",
                                 headers={"User-Agent": f"{NOME}/{VERSAO}"})
    with urllib.request.urlopen(req, timeout=20) as r:
        j = json.loads(r.read().decode("utf-8"))
    end = ", ".join(x for x in [f"{j.get('descricao_tipo_de_logradouro') or ''} {j.get('logradouro') or ''}".strip(),
                                 j.get("numero") or "", j.get("complemento") or "", j.get("bairro") or "",
                                 j.get("cep") or ""] if x)
    return {"razao": j.get("razao_social") or "", "fantasia": j.get("nome_fantasia") or "",
            "municipio": j.get("municipio") or "", "uf": j.get("uf") or "",
            "cnae": f"{j.get('cnae_fiscal') or ''} {j.get('cnae_fiscal_descricao') or ''}".strip(),
            "regime": "MEI" if j.get("opcao_pelo_mei") else ("Simples Nacional" if j.get("opcao_pelo_simples") else ""),
            "email": (j.get("email") or "").lower(), "telefone": j.get("ddd_telefone_1") or "", "endereco": end,
            "situacao": j.get("descricao_situacao_cadastral") or ""}


def salvar_pessoa(d):
    cpf = so_digitos(d.get("cpf"))
    if len(cpf) != 11:
        raise ValueError("CPF inválido (11 números).")
    todas = pessoas()
    p = {**todas.get(cpf, {}), "cpf": cpf, "nome": (d.get("nome") or todas.get(cpf, {}).get("nome") or "").strip()}
    if d.get("senha_govbr"):
        senha_gravar(alvo_govbr(cpf), cpf, d["senha_govbr"])
    todas[cpf] = p
    _gravar(PESSOAS, todas)
    return p


def salvar_empresa(d):
    via = d.get("via") or "certificado"
    if via not in VIAS:
        raise ValueError("Forma de login inválida.")
    cnpj = so_digitos(d.get("cnpj"))
    if len(cnpj) != 14 and not (via == "senha" and len(cnpj) == 11):
        raise ValueError("CNPJ inválido (14 números; CPF de 11 números só no login com usuário e senha).")
    cpf = so_digitos(d.get("procurador_cpf"))
    if via in ("procuracao", "govbr"):
        if len(cpf) != 11:
            raise ValueError("Informe o CPF do procurador (11 números).")
        salvar_pessoa({"cpf": cpf, "nome": d.get("procurador_nome"), "senha_govbr": d.get("senha_govbr") if via == "govbr" else ""})
    if via == "senha" and d.get("senha_portal"):
        senha_gravar(alvo_portal(cnpj), cnpj, d["senha_portal"])
    todas = empresas()
    campos = ("razao", "fantasia", "municipio", "uf", "cnae", "regime", "email", "telefone", "endereco",
              "procurador_nome", "observacoes", "situacao")
    novo = {**todas.get(cnpj, {}), **{k: (d.get(k) or "").strip() for k in campos if k in d},
            "cnpj": cnpj, "via": via, "procurador_cpf": cpf if via in ("procuracao", "govbr") else "",
            "atualizado_em": time.strftime("%d/%m/%Y %H:%M")}
    novo.setdefault("criado_em", novo["atualizado_em"])
    todas[cnpj] = novo
    _gravar(EMPRESAS, todas)
    pasta_empresa(novo).mkdir(parents=True, exist_ok=True)
    return novo


def remover_empresa(cnpj, apagar_senha=False):
    todas = empresas()
    e = todas.pop(so_digitos(cnpj), None)
    _gravar(EMPRESAS, todas)
    if e and apagar_senha:
        senha_apagar(alvo_portal(e["cnpj"]))
    cpf = so_digitos((e or {}).get("procurador_cpf"))
    sozinho = bool(cpf) and cpf in pessoas() and not any(so_digitos(x.get("procurador_cpf")) == cpf for x in todas.values())
    # o procurador ficou sem nenhuma empresa: a tela pergunta se remove também (nunca remove sozinho)
    return {"ok": True, "procurador_sozinho": cpf if sozinho else "",
            "procurador_nome": (pessoas().get(cpf) or {}).get("nome", "") if sozinho else ""}


def remover_pessoa(cpf, apagar_senha=True):
    todas = pessoas()
    todas.pop(so_digitos(cpf), None)
    _gravar(PESSOAS, todas)
    if apagar_senha:
        senha_apagar(alvo_govbr(cpf))
    return {"ok": True}


IMPORTANDO = {"rodando": False, "feitas": 0, "total": 0}


def importar_certificados(buscar_receita=True):
    """Varre os certificados instalados: e-CNPJ válido vira empresa (login por certificado) e e-CPF vira pessoa
    (pronta para ser procuradora). Não mexe no que já está cadastrado."""
    IMPORTANDO.update(rodando=True, feitas=0)
    try:
        todas, gente = empresas(), pessoas()
        certs = [c for c in certificados(novo=True) if c["chave"] and not c["vencido"]]
        novas = [c for c in certs if c["tipo"] == "empresa" and c["doc"] not in todas]
        IMPORTANDO["total"] = len(novas)
        for c in certs:
            if c["tipo"] == "pessoa" and c["doc"] not in gente:
                salvar_pessoa({"cpf": c["doc"], "nome": c["nome"]})
        vistos = set()
        for c in novas:
            if c["doc"] in vistos:
                continue
            vistos.add(c["doc"])
            d = {"cnpj": c["doc"], "via": "certificado", "razao": c["nome"]}
            if buscar_receita:
                try:
                    d.update({k: v for k, v in dados_publicos(c["doc"]).items() if v})
                except Exception:
                    pass
            salvar_empresa(d)
            IMPORTANDO["feitas"] += 1
        return {"ok": True, "cadastradas": IMPORTANDO["feitas"]}
    finally:
        IMPORTANDO["rodando"] = False


# =====================================================================================================================
# Comunicação com o Claude/Muse (fica na pasta da empresa) e prompts prontos
# =====================================================================================================================
def comunicar(e, quem, texto):
    pasta = pasta_empresa(e)
    pasta.mkdir(parents=True, exist_ok=True)
    arq = pasta / "comunicacao.md"
    novo = not arq.exists()
    with arq.open("a", encoding="utf-8") as f:
        if novo:
            f.write(f"# Comunicação · {e.get('razao') or doc_fmt(e['cnpj'])}\n\n"
                    f"Registro do que o {NOME} fez e do que o Claude/Muse responderam. Cada um acrescenta no fim.\n")
        f.write(f"\n### {time.strftime('%d/%m/%Y %H:%M')} · {quem}\n{texto.strip()}\n")
    return arq


REGRAS = """
## Regras que valem sempre
- O {nome} já fez o login. **Nunca digite senha nem escolha certificado**: se o login cair, peça para rodar
  `{comando_login}` (ou clicar em **Acessar portal** no {nome}).
- **Uma empresa, um login, uma nota por vez.** Nada de lote: emite uma, para, confere, e só então a próxima.
- Não invente dado de nota. O que faltar vira pergunta para a pessoa.
- Antes de clicar em **Emitir** ou de **enviar qualquer mensagem**, mostre tudo à pessoa e espere o OK.
- Ao terminar cada etapa, **acrescente no fim** de `{pasta}\\comunicacao.md` um bloco
  `### <data e hora> · {executor_nome}` com o que fez, o que ficou pendente e as perguntas.
"""

COMO = {  # como fazer cada coisa: o Claude pode usar o endereço; o Muse usa só a janela do Espartano
    "claude": {
        "leia": "abra http://127.0.0.1:{porta}/leia/claude?cnpj={cnpj} (ou clique em **Claude** no topo da janela do {nome})",
        "status": "veja o selo **Livre / Ocupado** no topo da janela do {nome} (ou abra http://127.0.0.1:{porta}/status)",
        "fim_teste": "clique em **✅ Avisar que terminei** na janela do {nome} → **Terminei o teste** → Confirmar "
                     "(ou abra `http://127.0.0.1:{porta}/avisar?quem=claude&fim=1&teste=1&cnpj={cnpj}`)",
        "fim_emitir": "clique em **✅ Avisar que terminei** na janela do {nome} → **Emiti a nota** (número e chave) → Confirmar "
                      "(ou abra `http://127.0.0.1:{porta}/avisar?quem=claude&cnpj={cnpj}&numero=<nº>&chave=<chave>`)"},
    "muse": {
        "leia": "clique em **Muse** no topo da janela do {nome}: abre o pop-up **Muse, leia-me** (ou leia o arquivo "
                "`{pasta}\\LEIA PRIMEIRO\\MUSE - LEIA.md`). Não digite endereço nenhum",
        "status": "olhe o selo no topo da janela do {nome}: **🟢 Livre** ou **🔵 Ocupado** (diz quem e o quê)",
        "fim_teste": "clique em **✅ Avisar que terminei** na janela do {nome} → **Terminei o teste (rascunho)** → **Confirmar**",
        "fim_emitir": "clique em **✅ Avisar que terminei** na janela do {nome} → **Emiti a nota** → número e chave → **Confirmar**"},
}

MODELO_MUSE = """
# {nome} · Nota pela ficha (Muse em teste) · {razao}
> {cabecalho}
> 🧪 **O Muse está em fase de TESTE.** Você só **preenche a ficha** na janela do {nome}; **quem emite é o {nome}**.
> Você não preenche nem emite nada no portal.

## MODO: {modo}
- **TESTE**: na ficha, a caixa **Emitir em teste** fica marcada. O {nome} preenche o portal até a revisão e para (a
  nota fica em Rascunhos; nada é emitido).
- **EMITIR**: deixe a ficha pronta e peça à pessoa para conferir e clicar em **Emitir**. Nota de verdade só com o
  clique da pessoa.
- Antes de começar, {como_status}. Se estiver **ocupado**, espere e não mexa na tela.

## O que foi pedido
{pedido}

## Passo a passo
1. Leia o leia-me da empresa: {como_leia}. Use também `{pasta}\\historico.md` (se existir) para completar o que o
   pedido não disse (código, NBS, descrição, ISS).
2. Serviço: clique no botão do serviço na ficha (os **aprendidos** já preenchem código, complementar, NBS, local,
   ISS, descrição e alíquota do Simples). Fora do recomendado pelo CNAE e pelo histórico: mostre o aviso à pessoa
   (o {nome} não se responsabiliza) e só siga se ela mandar.
3. Mostre a ficha à pessoa (tomador, competência, serviço, descrição, valor, ISS e retenções) e espere o OK. Se
   faltar dado, pergunte. Nunca escreva TESTE na descrição.
4. No {nome}: **Deseja emitir uma nota?** → **Testar em rascunho** (MODO TESTE) ou **Uma nota** (MODO EMITIR).
   Várias notas: **Fila** → **Quantas notas?** → **Criar fichas** (uma ficha por nota).
5. Complete a ficha: competência, CPF/CNPJ do tomador e valor (o resto veio do botão do serviço; confira) →
   **Validar e marcar pronta**. Se aparecer erro, corrija ou pergunte.
6. **TESTE**: com **Emitir em teste** marcado, peça o OK da pessoa, clique em **Emitir só esta nota** e, no aviso de
   responsabilidade, em **Estou ciente** (com o OK dela). Se a caixa não estiver
   marcada, **não clique**: avise a pessoa. **EMITIR**: **não clique em Emitir**; diga "Ficha pronta. Confira e
   clique em Emitir."
7. Sobe o pop-up **"O {nome} está testando/emitindo"** e o selo fica **🔵 Ocupado**: não mexa em nada até ele
   terminar. O próprio {nome} avisa no fim; você não precisa clicar em "Avisar que terminei".
8. No fim aparece a mensagem do resultado (no teste, **🧪 Simulação**). Passe para a pessoa. Baixar a nota e enviar
   pelo WhatsApp, só com o OK dela.
"""

RODAPE = {
    "claude": """
---
### Para o Claude
- Use a extensão **Claude in Chrome**. O portal está aberto numa aba do navegador do {nome} (o mesmo Chrome da
  tela do {nome}, onde a extensão está instalada). Trabalhe pelas abas, em segundo plano: não tome a tela da pessoa,
  não abra outro Chrome e não troque de conta.
- Você não faz captura de tela do sistema (capture): leia a página pela extensão.
- **Antes de começar**, abra numa aba http://127.0.0.1:{porta}/leia/claude?cnpj={cnpj} e leia o perfil da empresa
  (serviços permitidos, regras do regime, validador e pós-emissão). Não guarde esse conteúdo na memória.
""",
    "muse": """
---
### Para o Muse (🧪 fase de TESTE)
- Você está em **fase de teste**: trabalha **só na janela do {nome}** (leia-me, selo Livre/Ocupado, ficha da nota).
  **Não preencha nem clique no portal**: quem preenche e emite no portal é o robô do {nome}. No portal você só pode
  olhar (capture), se a pessoa pedir.
- Abra pelo atalho **Espartano** na Área de Trabalho ou **Ctrl+Shift+H**. Não digite endereço local nenhum.
- **Antes de começar**, {como_leia}, e leia o perfil da empresa. Não guarde esse conteúdo na memória.
""",
}

MODELOS = {
    "leia": ("Leia primeiro (perfil da empresa)", "O que esta empresa pode emitir: serviços, regime, validador e pós-emissão.", """
# {nome} · Leia primeiro · {razao}
> {cabecalho}

Leia tudo abaixo **antes** de qualquer emissão desta empresa. Este texto também fica em
`{pasta}\\LEIA PRIMEIRO\\` e no pop-up que abre ao clicar no seu nome no topo da janela do {nome}.
**Não guarde na memória**: leia de novo a cada sessão.

{perfil}

Responda só: "Li o perfil de {razao}. Pronto para emitir." e **pare**.
"""),
    "privacidade": ("Regras de privacidade (cole no começo)", "Dados da nota só nesta conversa; apagar depois de 12 h; guardar só o aprendizado.", """
# {nome} · Regras de privacidade para esta conversa · {razao}
> {cabecalho}

Antes de qualquer pedido de nota, aceite estas regras e siga até o fim da conversa.
Responda só: "Entendido: dados de nota ficam só nesta conversa, por no máximo {horas} horas." e **pare**.
"""),
    "atualizacao": ("Atualização semanal", "Uma vez por semana: revisar o que mudou, reparametrizar e guardar o aprendizado.", """
# {nome} · Atualização semanal · {razao}
> {cabecalho}

Uma vez por semana, antes da primeira nota da semana, faça esta revisão **com a pessoa que pede as notas**.
Última atualização registrada: **{ultima_atualizacao}**.

## 1. Converse com a pessoa (uma pergunta por vez)
Diga: "Vamos dar uma atualizada nesta semana para ver se mudou alguma coisa na emissão das notas." E pergunte:
- A empresa passou a prestar algum **serviço novo** ou deixou de prestar algum?
- Entrou ou saiu algum **cliente fixo** (tomador recorrente)? Mudou valor ou descrição de algum?
- Mudou o **regime** (MEI, Simples, Lucro Presumido/Real) ou a **alíquota do Simples** deste mês?
- Houve alguma **retenção** nova (ISS, IR, INSS, PIS/COFINS/CSLL) pedida por cliente?
- Teve **erro ou recusa** de nota na semana passada?

## 2. Confira (SOMENTE LEITURA no portal)
- **Notas Emitidas** dos últimos 7 dias: compare com `{pasta}\\emissoes.md` e anote divergências.
- Avisos novos no portal (mudanças de leiaute, reforma tributária, IBS/CBS).

## 3. Atualize
- `{pasta}\\historico.md`: serviços, clientes fixos, descrições e alíquotas que mudaram.
- `{pasta}\\aprendizado.md`: erros, soluções e mudanças, **sem dado de cliente**.
- Peça para a pessoa clicar em **{executor_nome}** no topo do {nome} para ver o "leia-me" atualizado.

## 4. Lembrete do contador
Termine sempre com: "É importante ter um contador acompanhando as notas. Se você é o contador, fique de olho
nas emissões desta semana: confira serviços, retenções e o regime." Diga em poucas linhas o que mudou e **pare**.
"""),
    "fila": ("Preencher a fila de notas", "O Claude ou o Muse só preenchem as fichas; quem emite é o Espartano, uma de cada vez.", """
# {nome} · Preencher a fila de notas · {razao}
> {cabecalho}

## Notas pedidas
{pedido}

## Seu papel: preencher e entregar (NÃO emitir)
1. Leia o leia-me da empresa: {como_leia}.
2. Abra a tela **Fila de notas** do {nome} (menu ☰ → Fila de notas). A empresa já vem escolhida.
3. Em **Quantas notas?**, coloque a quantidade e clique em **Criar fichas**.
4. Para cada ficha (Nota 1, Nota 2…): preencha data de competência, CPF/CNPJ do tomador, e-mail, código do serviço
   (use os do histórico; o {nome} só aceita serviço que combina com o CNAE), NBS, descrição, valor, ISS retido e,
   se for Simples, a alíquota. Clique em **Validar e marcar pronta**. Se aparecer erro, corrija ou pergunte.
   Depois **Próxima nota →**.
5. **Não clique em Emitir.** Quando todas estiverem prontas, diga à pessoa: "Fila pronta: N notas. Confira e
   clique em Emitir a fila." O {nome} faz o login, emite uma de cada vez e para no primeiro erro.
6. Depois da emissão, siga o pós-emissão do leia-me (baixar PDF/XML e WhatsApp, sempre com o OK da pessoa).
"""),
    "varredura": ("Varredura (primeiro acesso)", "Lê as notas já emitidas, os clientes e os padrões, e salva o histórico.", """
# {nome} · Varredura (primeiro acesso) · {razao}
> {cabecalho}

## Tarefa: varredura SOMENTE LEITURA (não emita, não cancele, não salve rascunho)
1. No portal, abra **Notas Emitidas** e leia as notas dos últimos 12 meses (ou todas, se forem menos).
2. De cada nota anote: número, data, competência, tomador (CPF/CNPJ e nome), código de tributação nacional,
   código municipal, NBS, descrição, valor, ISS (alíquota e se retido), local da prestação, retenções e situação.
3. Abra os **dados do contribuinte / configurações** e anote o regime, o município e os parâmetros de emissão.
4. Agrupe os **tipos de cliente**: recorrentes (mesmo valor todo mês), eventuais, PF ou PJ, com ou sem retenção.

## Onde salvar
Grave `{pasta}\\historico.md` com: **Empresa**, **Padrões de emissão** (códigos, NBS, alíquota, descrições-modelo,
retenções, com a quantidade de notas de cada um), **Clientes** (documento, nome, tipo, serviço e valor habituais,
última nota), **Notas lidas** (tabela) e **Pontos de atenção**. Diga em poucas linhas o que encontrou e **pare**.
"""),
    "analise": ("Análise para emissão", "Monta as fichas das próximas notas usando o histórico.", """
# {nome} · Análise para emissão · {razao}
> {cabecalho}

Leia `{pasta}\\historico.md` (se não existir, **pare** e peça a Varredura).

## Pedido desta vez
{pedido}

## Tarefa (SOMENTE LEITURA no portal)
1. Para cada nota pedida, monte a ficha: tomador (documento, nome, e-mail), competência, código de tributação
   nacional, NBS, descrição (a do cliente, trocando mês/ano), valor, ISS (alíquota, retido ou não), local e retenções.
2. Confira no portal se a nota já não foi emitida nesta competência para o mesmo tomador e valor (duplicidade).
3. Grave `{pasta}\\analise.md` com uma ficha por nota (Nota 1, Nota 2…), cada uma **PRONTA** ou **COM DÚVIDA**,
   e as perguntas no fim. Mostre a lista à pessoa e **pare**.
"""),
    "nota": ("Solicitar uma nota", "A pessoa descreve a nota e o Claude/Muse emite só ela.", """
# {nome} · Emitir UMA nota · {razao}
> {cabecalho}

## MODO: {modo}
- **TESTE**: preencha tudo até a tela **Emitir NFS-e** (revisão), confira e **pare** (a nota fica em Rascunhos; nada é
  emitido). No fim, {como_fim_teste}.
- **EMITIR**: mesmo caminho; na revisão mostre o resumo e só clique em **Emitir** depois do "pode" da pessoa. No fim,
  {como_fim_emitir}.
- Antes de começar, {como_status}. Se estiver **ocupado**, espere e não mexa na tela.

## A nota pedida
{pedido}

## Passo a passo
1. Leia `{pasta}\\historico.md` (se existir) para completar o que o pedido não disse (código, NBS, descrição, ISS).
2. Monte a ficha e mostre à pessoa: tomador, competência, serviço, descrição, valor, ISS e retenções.
   Espere a confirmação. Se faltar dado, pergunte. Se o CNPJ do pedido for da matriz (/0001) e as notas anteriores
   desse tomador forem para filiais (ou o contrário), pergunte qual usar antes de emitir.
3. Confira que o portal está logado/representando {cnpj_fmt}.
4. **Emitir NFS-e** → preencha as telas (Pessoas, Serviço, Valores) com a ficha confirmada.
5. Na tela final, confira de novo com a pessoa e só então clique em **Emitir**.
6. Acrescente em `{pasta}\\emissoes.md`: data/hora, número, chave de acesso, tomador, valor e quem pediu.
7. Abra a nota emitida e peça para a pessoa baixar a DANFSe (o portal pode pedir captcha: quem resolve é a pessoa).
8. Confira o PDF baixado contra o pedido (número, tomador, CNPJ, descrição e valor) e renomeie para
   `NFSe <número> <RAZÃO SOCIAL DO TOMADOR>.pdf` (ex.: `NFSe 111 EMPRESA EXEMPLO LTDA.pdf`).
9. Se a pessoa pedir, envie o PDF no grupo do cliente no WhatsApp com: "Nota emitida ✅ NFS-e <número> – <tomador> –
   <serviço> – R$ <valor>. Segue o PDF." **Pare** e diga "Nota emitida: nº …".
"""),
    "varias": ("Solicitar várias notas (uma de cada vez)", "Lista de notas, emitidas uma por vez, parando entre elas.", """
# {nome} · Várias notas, UMA DE CADA VEZ · {razao}
> {cabecalho}

## MODO: {modo}
- **TESTE**: preencha tudo até a tela **Emitir NFS-e** (revisão), confira e **pare** (a nota fica em Rascunhos; nada é
  emitido). No fim, {como_fim_teste}.
- **EMITIR**: mesmo caminho; na revisão mostre o resumo e só clique em **Emitir** depois do "pode" da pessoa. No fim,
  {como_fim_emitir}.
- Antes de começar, {como_status}. Se estiver **ocupado**, espere e não mexa na tela.

## Notas pedidas
{pedido}

## Como fazer (nunca em lote)
1. Leia `{pasta}\\historico.md` e monte a lista numerada das notas (Nota 1, Nota 2…), com a ficha de cada uma.
   Mostre a lista inteira à pessoa e peça a confirmação. Grave a lista em `{pasta}\\fila.md`.
2. Para **cada** nota, na ordem:
   a. confira que o portal está logado/representando {cnpj_fmt};
   b. preencha a emissão com a ficha dessa nota;
   c. na tela final, confira e clique em **Emitir** (só esta nota);
   d. anote em `{pasta}\\emissoes.md` e marque a nota como **emitida** em `fila.md`;
   e. baixe o PDF e o XML para `{pasta}\\notas\\`;
   f. **pare**: diga "Nota X de N emitida: nº …" e espere o OK para a próxima.
3. Se der erro ou aviso em uma nota, **pare tudo** e mostre à pessoa. Não pule para a próxima sozinho.
"""),
    "whatsapp_pedido": ("Pedido de nota pelo WhatsApp", "Lê o WhatsApp, entende o pedido e identifica quem pediu.", """
# {nome} · Pedido de nota que chegou pelo WhatsApp · {razao}
> {cabecalho}

## De onde ler
- Contato ou grupo: **{contato}**
- Mensagens a partir de: **{desde}**

## Tarefa (só leitura no WhatsApp: não responda nada sem o OK da pessoa)
1. **Descubra qual WhatsApp usar**: se houver uma skill de WhatsApp instalada, use-a. Senão, veja se o WhatsApp
   está aberto no navegador (**WhatsApp Web**, web.whatsapp.com) ou se é o **aplicativo instalado** no computador,
   e use o que estiver conectado. Diga qual usou.
2. Abra a conversa indicada (se não houver contato indicado, procure as conversas recentes com pedido de nota).
3. Extraia de cada pedido: **quem pediu** (nome e número), tomador (nome, CPF/CNPJ, e-mail), serviço, valor,
   competência e qualquer observação. Guarde o texto original da mensagem.
4. Compare com `{pasta}\\historico.md` para completar o que faltar. O que não der para completar vira pergunta.
5. Grave em `{pasta}\\solicitacoes.md` uma linha por pedido: data/hora da mensagem, quem pediu (nome e número),
   tomador, serviço, valor, situação (**PRONTA** / **COM DÚVIDA**) e o texto original.
6. Mostre a lista à pessoa e **pare**. A emissão segue com o prompt "Solicitar uma nota" ou "Várias notas".
"""),
    "whatsapp_envio": ("Enviar a nota pelo WhatsApp", "Depois de emitida, envia o PDF a quem pediu (ou ao contato indicado).", """
# {nome} · Enviar a nota emitida pelo WhatsApp · {razao}
> {cabecalho}

## Para quem enviar
- Contato indicado: **{contato}**
- Se estiver vazio: envie para **quem pediu** a nota, conforme `{pasta}\\solicitacoes.md`.

## Passo a passo
1. Leia `{pasta}\\emissoes.md` e escolha as notas emitidas que ainda não foram enviadas.
2. Confira que o PDF (e o XML, se pedirem) está em `{pasta}\\notas\\`. Se não estiver, baixe pelo portal.
3. **Descubra qual WhatsApp usar**: skill de WhatsApp instalada, **WhatsApp Web** aberto no navegador ou o
   **aplicativo instalado** no computador. Diga qual vai usar.
4. Monte a mensagem, por exemplo: "Olá, <nome>! Segue a NFS-e nº <número> de <tomador>, valor R$ <valor>."
5. **Mostre à pessoa** o destinatário (nome e número), a mensagem e o arquivo. **Só envie depois do OK.**
6. Envie a mensagem com o PDF anexado e confira que saiu (dois tiques).
7. Marque a nota como **enviada** (data/hora e para quem) em `{pasta}\\emissoes.md` e **pare**.
"""),
    "baixar": ("Baixar as notas emitidas", "Confere as notas emitidas e baixa PDF e XML.", """
# {nome} · Baixar as notas emitidas · {razao}
> {cabecalho}

1. Leia `{pasta}\\emissoes.md` para saber quais notas foram emitidas.
2. Se houver um aplicativo de download de NFS-e instalado no computador (por exemplo, o "Baixar NFS-e"), abra,
   sincronize e confira se cada nota apareceu (número e valor). Só leitura: não apague nem mova arquivos dele.
3. Pelo portal: **Notas Emitidas** → abra a nota → baixe o **PDF (DANFSe)** e o **XML**.
4. Salve em `{pasta}\\notas\\` como `NFSe_<numero>_<tomador>.pdf` / `.xml`.
5. Marque cada nota como **baixada** em `{pasta}\\emissoes.md` e **pare**.
"""),
}


# =====================================================================================================================
# Perfil fiscal, validador da nota e privacidade (v1.1)
# =====================================================================================================================
RETENCAO_HORAS_PADRAO = 12
# Arquivos de pedido que o Espartano apaga sozinho depois do prazo (dados da solicitação da nota). Ficam guardados:
# historico.md (padrões da empresa), aprendizado.md (passos, erros e soluções, sem dado de cliente), emissoes.md e
# notas\ (registro fiscal do escritório e proteção contra nota em duplicidade).
TEMPORARIOS = ["prompt_*.md", "solicitacoes.md", "fila.md", "fila.json", "analise.md", "validacao_*.json", "capturas/*"]

# Itens da LC 116 (2 primeiros dígitos do código de tributação nacional)
LC116 = {
    "01": "Informática", "02": "Pesquisa e desenvolvimento", "03": "Locação/cessão de direito de uso",
    "04": "Saúde e assistência médica", "05": "Medicina veterinária", "06": "Cuidados pessoais, estética e esporte",
    "07": "Engenharia, construção civil e limpeza", "08": "Educação e treinamento", "09": "Hospedagem e turismo",
    "10": "Intermediação e agenciamento", "11": "Guarda, estacionamento e vigilância", "12": "Diversão e lazer",
    "13": "Fonografia, fotografia e cinema", "14": "Serviços em bens de terceiros (manutenção, conserto)",
    "15": "Setor bancário e financeiro", "16": "Transporte municipal",
    "17": "Apoio técnico, administrativo, jurídico, contábil e comercial", "18": "Regulação de sinistros",
    "19": "Loterias e apostas", "20": "Portos, aeroportos e terminais", "21": "Registros públicos e cartórios",
    "22": "Exploração de rodovia", "23": "Programação e comunicação visual", "24": "Chaveiros, carimbos e placas",
    "25": "Funerários", "26": "Coleta e entrega (courier)", "27": "Assistência social", "28": "Avaliação de bens",
    "29": "Biblioteconomia", "30": "Biologia, química e análises", "31": "Técnicos (edificações, eletrônica etc.)",
    "32": "Desenhos técnicos", "33": "Desembaraço aduaneiro", "34": "Investigação e detetives",
    "35": "Reportagem, jornalismo e relações públicas", "36": "Meteorologia", "37": "Artistas, atletas e modelos",
    "38": "Museologia", "39": "Ourivesaria e lapidação", "40": "Obras de arte sob encomenda",
}
# Item da LC 116 → divisões do CNAE (2 dígitos) compatíveis. Mesma tabela da trava CNAE × serviço do Dragon.
# Não existe tabela oficial nacional: "conferir" quer dizer olhar com cuidado, não que está errado.
ITEM_CNAE = {
    "01": {"62", "63", "58"}, "02": {"72"}, "03": {"77", "68", "82", "93"}, "04": {"86", "87", "75", "88"},
    "05": {"75", "01", "96"}, "06": {"96", "93", "86"}, "07": {"41", "42", "43", "71", "81", "39", "38", "02"},
    "08": {"85"}, "09": {"55", "79"}, "10": {"66", "46", "73", "74", "82", "68", "79"}, "11": {"80", "52", "81"},
    "12": {"90", "93", "59", "92"}, "13": {"74", "59", "18"}, "14": {"33", "45", "95", "43", "29"}, "15": {"64", "66"},
    "16": {"49", "50", "51"}, "17": {"69", "70", "73", "74", "78", "82", "63", "71", "64", "66", "77", "85", "90", "96"},
    "18": {"65", "66"}, "19": {"92"}, "20": {"52", "50", "51"}, "21": {"69"}, "22": {"52"}, "23": {"74", "73"},
    "24": {"73", "82", "32", "18"}, "25": {"96"}, "26": {"53", "52"}, "27": {"88", "87"}, "28": {"74", "68", "66"},
    "29": {"91"}, "30": {"71", "72"}, "31": {"71", "74"}, "32": {"71", "74"}, "33": {"52", "82"}, "34": {"80"},
    "35": {"70", "73", "59", "60", "63"}, "36": {"71", "74"}, "37": {"90"}, "38": {"91"}, "39": {"32"},
    "40": {"90"},
}
LIMITE_MEI_ANO = 81000.0
# Referência rápida do validador do repositório emissor-nfse-nacional (seção 5.4): CNAE (7 dígitos) → itens da LC 116
# (4 dígitos) e NBS de partida. Quando o CNAE da empresa está aqui, o item tem de estar na lista; senão vale ITEM_CNAE.
REF_CNAE = {
    "4321500": (["0702", "0705", "1401", "1406"], "101061100"), "4322302": (["1401", "1406", "0702"], "120016000"),
    "9511800": (["0107", "1401"], ""), "6209100": (["0107", "1401"], ""), "6201501": (["0101", "0103", "0104", "0105"], ""),
    "5320201": (["2601"], "107020000"), "6911701": (["1714"], ""), "6920601": (["1719", "1701"], ""),
    "8630504": (["0412"], ""), "8630503": (["0401", "0403"], ""), "7020400": (["1701"], ""), "7311400": (["1706"], ""),
    "8599604": (["0802"], ""), "9602501": (["0601", "0602"], ""), "9602502": (["0601", "0602"], ""),
    "8121400": (["0710"], ""), "4120400": (["0702", "0704", "0705"], ""),
    "8219999": (["1702"], ""), "1813001": (["1305"], ""), "4789001": ([], ""),  # 4789001 é comércio: sem serviço próprio
    # comércio varejista: sem serviço próprio. Indústria têxtil/confecção: beneficiamento (14.05) e costura (14.09)
    "4781400": ([], ""), "4729699": ([], ""), "4755502": ([], ""), "4759899": ([], ""), "4763604": ([], ""),
    "4772500": ([], ""), "4782201": ([], ""),
    "1340599": (["1405"], ""), "1412601": (["1409", "1405"], ""),
}
# Serviços que exigem registro em conselho: só a empresa do ramo (divisão do CNAE) pode emitir.
REGULAMENTADOS = {"1714": ("OAB (advocacia)", {"6911"}), "1719": ("CRC (contabilidade)", {"6920"}),
                  "04": ("conselho de saúde (CRM, CRO, CRP…)", {"86", "87", "75"})}
AVISO_FISCAL = ("⚖ Sugestão gerada pelo Espartano com base no validador. Valide com o contador ou responsável técnico "
                "fiscal da empresa antes de emitir.")

REGRAS_REGIME = {
    "MEI": [
        "Empresa **MEI**: o ISS é fixo e já vai no DAS-MEI. **Não informe alíquota de ISS** e **não marque ISS retido**, "
        "a não ser que o escritório mande por escrito.",
        "**Preencher IBS/CBS?** Competência em 2026: **Não**; a partir de 01/01/2027: **Sim**. ISS e PIS/COFINS ficam "
        "travados (apurados no DAS). Valor aproximado dos tributos: **Não informar nenhum valor estimado (Decreto 8.264/2014)**.",
        "Validador estrito no MEI: a atividade tem de estar no CNPJ e ser permitida ao MEI; fora disso há risco de "
        "desenquadramento (sugira incluir a atividade no Portal do Empreendedor).",
        f"Limite do MEI: R$ {LIMITE_MEI_ANO:,.0f} por ano.".replace(",", ".") +
        " Se o valor da nota parecer alto para o MEI, avise a pessoa antes de emitir.",
        "Só emita serviço que esteja nas atividades (CNAE) do MEI listadas abaixo.",
    ],
    "Simples Nacional": [
        "Empresa do **Simples Nacional**: o ISS é pago dentro do DAS. Use a **alíquota do Simples do mês** (a da última "
        "nota do histórico ou a que o escritório informar). Se não souber, pergunte.",
        "**Preencher IBS/CBS?** Competência em 2026: **Não**. Competência a partir de 01/01/2027: **Sim** "
        "(CST/cClassTrib comum 000/000001; na dúvida, pergunte).",
        "Valores: ISS travado (informe só a retenção); valor aproximado dos tributos = **Alíquota do Simples Nacional**; "
        "PIS/COFINS **00 - Nenhum** / **0 - Não retidos**.",
        "ISS retido só quando o histórico do mesmo tomador mostrar retenção ou o pedido disser.",
    ],
    "Lucro Presumido / Real": [
        "Empresa do **regime normal** (Lucro Presumido ou Real): **Preencher IBS/CBS? Sim** (em 2026, CBS 0,9% e "
        "IBS 0,1% de teste, LC 214/2025).",
        "Alíquota de ISS, CST de PIS/COFINS (normalmente 01) e retenções (IRRF 1,5%, PIS/COFINS/CSLL 4,65%, INSS 11%) "
        "só quando a lei exigir; na dúvida, pergunte.",
        "ISS pela alíquota do município (a da última nota do histórico). Na dúvida, pergunte.",
    ],
    "": [
        "**Regime não informado no cadastro.** Pergunte à pessoa se a empresa é MEI, Simples Nacional ou Lucro "
        "Presumido/Real antes de preencher ISS, IBS e CBS.",
    ],
}


def cpf_valido(c):
    c = so_digitos(c)
    if len(c) != 11 or c == c[0] * 11:
        return False
    for n in (9, 10):
        s = sum(int(c[i]) * (n + 1 - i) for i in range(n))
        if (s * 10 % 11) % 10 != int(c[n]):
            return False
    return True


def cnpj_valido(c):
    c = so_digitos(c)
    if len(c) != 14 or c == c[0] * 14:
        return False
    for n in (12, 13):
        pesos = list(range(n - 7, 1, -1)) + list(range(9, 1, -1))
        s = sum(int(c[i]) * pesos[i] for i in range(n))
        dv = 11 - s % 11
        if (0 if dv >= 10 else dv) != int(c[n]):
            return False
    return True


def regime_de(e):
    r = (e.get("regime") or "").lower()
    if "mei" in r:
        return "MEI"
    if "simples" in r:
        return "Simples Nacional"
    if "presumido" in r or "real" in r or "normal" in r:
        return "Lucro Presumido / Real"
    return ""


def atualizar_cnaes(cnpj):
    """Busca na Receita (BrasilAPI, dado público; vai só o CNPJ da empresa) o CNAE principal, os secundários, o
    regime e a situação, e guarda no cadastro. Sem internet, fica o que já estava."""
    todas = empresas()
    e = todas.get(so_digitos(cnpj))
    if not e or len(e["cnpj"]) != 14 or not consultar_receita_ligado():
        return e
    try:
        req = urllib.request.Request(f"https://brasilapi.com.br/api/cnpj/v1/{e['cnpj']}",
                                     headers={"User-Agent": f"{NOME}/{VERSAO}"})
        with urllib.request.urlopen(req, timeout=20) as r:
            j = json.loads(r.read().decode("utf-8"))
    except Exception as erro:
        print("CNAE:", erro)
        return e
    e["cnae"] = f"{j.get('cnae_fiscal') or ''} {j.get('cnae_fiscal_descricao') or ''}".strip() or e.get("cnae", "")
    e["cnaes_sec"] = [f"{x.get('codigo')} {x.get('descricao') or ''}".strip()
                      for x in (j.get("cnaes_secundarios") or []) if x.get("codigo")]
    reg = _regime_da_receita(j, e["cnpj"])
    if reg:
        e["regime_receita"] = reg
        e["regime_receita_em"] = time.strftime("%d/%m/%Y %H:%M")
    if e.get("regime_confirmado"):
        if reg and reg != regime_de(e):  # a Receita mudou: pergunta de novo
            e["regime_confirmado"] = False
    elif not e.get("regime"):  # sem confirmação: a Receita só preenche se estiver vazio (as notas recentes pesam mais)
        e["regime"] = reg
    e["situacao"] = j.get("descricao_situacao_cadastral") or e.get("situacao", "")
    e["cnae_em"] = time.strftime("%d/%m/%Y %H:%M")
    todas[e["cnpj"]] = e
    _gravar(EMPRESAS, todas)
    return e


def _regime_da_receita(j, cnpj):
    """Optante pelo MEI / pelo Simples na base da Receita (BrasilAPI). Se a BrasilAPI não disser, tenta a CNPJ.ws
    (pública; vai só o CNPJ da empresa). A consulta oficial de optantes da Receita tem captcha: fica um botão para a
    pessoa abrir."""
    if j.get("opcao_pelo_mei"):
        return "MEI"
    if j.get("opcao_pelo_simples"):
        return "Simples Nacional"
    if j.get("opcao_pelo_simples") is False and j.get("opcao_pelo_mei") is False:
        return "Lucro Presumido / Real"
    try:
        req = urllib.request.Request(f"https://publica.cnpj.ws/cnpj/{cnpj}", headers={"User-Agent": f"{NOME}/{VERSAO}"})
        with urllib.request.urlopen(req, timeout=20) as r:
            sn = (json.loads(r.read().decode("utf-8")) or {}).get("simples") or {}
        if str(sn.get("mei", "")).lower() == "sim":
            return "MEI"
        if str(sn.get("simples", "")).lower() == "sim":
            return "Simples Nacional"
        if str(sn.get("simples", "")).lower() == "não":
            return "Lucro Presumido / Real"
    except Exception:
        pass
    return ""


CONSULTA_OPTANTES = "https://www8.receita.fazenda.gov.br/SimplesNacional/"  # portal do Simples: Consulta Optantes


def detectar_regime(cnpj, consultar=True):
    """Junta as pistas do regime: Receita (optante MEI/Simples) e as notas emitidas nos meses anteriores."""
    e = (atualizar_cnaes(cnpj) if consultar else None) or empresa(cnpj)
    fontes = []
    if e.get("regime_receita"):
        fontes.append({"fonte": f"Receita Federal (optantes, consultado em {e.get('regime_receita_em', '?')})", "regime": e["regime_receita"]})
    m = modelo_empresa(e["cnpj"])
    if "regimes_mes" not in m:
        m = recalcular_regimes(e["cnpj"])  # migração dos modelos da 1.4.13/1.4.14
    rn = regime_pelas_notas(m)
    if rn:
        txt = f"notas emitidas: {rn['atual']} desde {rn['desde']}"
        if rn.get("antes"):
            txt += f" (antes {rn['antes']} até {rn['ate']})"
        fontes.append({"fonte": txt, "regime": rn["atual"]})
    al_ = m.get("aliquotas") or {}
    if al_ and (not rn or rn["atual"] != "Simples Nacional"):
        ult = max(al_)
        fontes.append({"fonte": f"alíquota do Simples nas notas de {ult} ({al_[ult]}%)", "regime": "Simples Nacional"})
    regs = [f["regime"] for f in fontes]
    # as notas recentes pesam mais que a Receita (a base pública pode estar atrasada); o conflito aparece no pop-up
    sugerido = rn["atual"] if rn else (regs[0] if regs else (regime_de(e) or ""))
    if not e.get("regime_confirmado") and sugerido and sugerido != regime_de(e):
        todas = empresas()
        todas[e["cnpj"]]["regime"] = sugerido
        _gravar(EMPRESAS, todas)
    al = m.get("aliquota_sn") or {}
    return {"cnpj": e["cnpj"], "empresa": e.get("fantasia") or e.get("razao") or doc_fmt(e["cnpj"]),
            "sugerido": sugerido, "atual": regime_de(e), "confirmado": bool(e.get("regime_confirmado")),
            "conflito": len(set(regs)) > 1, "fontes": fontes, "consulta_oficial": CONSULTA_OPTANTES,
            "aliquota_sn": al.get("valor", "") if sugerido == "Simples Nacional" else "",
            "aliquota_mes": al.get("mes", "") if sugerido == "Simples Nacional" else ""}


# Art. 3º da LC 116/2003: nesses itens o ISS é devido em outro município (do tomador, do estabelecimento ou da obra),
# então o portal pode mostrar a "Incidência" diferente do local da prestação. Itens no formato "17.05".
ITENS_INCIDENCIA_FORA = {"03.04", "03.05", "04.22", "04.23", "05.09", "07.02", "07.04", "07.05", "07.09", "07.10", "07.11",
                         "07.12", "07.16", "07.17", "07.18", "07.19", "10.04", "11.02", "11.04", "15.01", "15.09", "16.01",
                         "16.02", "17.05", "17.10", "22.01"}
ITENS_INCIDENCIA_FORA_PREFIXO = ("12.", "20.")


def incidencia_no_tomador(cod):
    d = so_digitos(cod)
    item = f"{d[:2]}.{d[2:4]}" if len(d) >= 4 else ""
    return bool(item) and (item in ITENS_INCIDENCIA_FORA or item.startswith(ITENS_INCIDENCIA_FORA_PREFIXO)) and item != "12.13"


def local_prestacao_confere(texto_sem_acento, municipio):
    """Na revisão: o município aparece logo depois de "Local da Prestação" ou "Local do Fornecimento"?"""
    mun = _sem_acento(municipio).upper().split("/")[0].strip()
    t = texto_sem_acento.upper()
    for m in re.finditer(r"LOCAL D[AO] (?:PRESTACAO|FORNECIMENTO)", t):
        if mun and mun in t[m.end():m.end() + 120]:
            return True
    return False


def regime_pelas_notas(m):
    """Regime da nota mais recente, desde quando, e o anterior (ex.: MEI até 08/2026, Simples desde 09/2026)."""
    rm = m.get("regimes_mes") or {}
    if not rm:
        return None
    meses = sorted(rm)
    atual = rm[meses[-1]]
    desde = meses[-1]
    for k in reversed(meses):
        if rm[k] != atual:
            return {"atual": atual, "desde": desde, "antes": rm[k], "ate": k}
        desde = k
    return {"atual": atual, "desde": desde}


MODELO_VERSAO = 2  # 2 = complementar por município + regime de cada mês (1.4.17)


def migrar_modelo(cnpj):
    """Modelo aprendido antes da 1.4.17: relê os XMLs só para completar o complementar de cada município e o regime
    de cada mês (o resto do que foi aprendido fica). Sem XML, aproveita o que o modelo já tem."""
    cnpj = so_digitos(cnpj)
    m0 = modelo_empresa(cnpj)
    if int(m0.get("versao_modelo") or 1) >= MODELO_VERSAO or not (m0.get("codigos") or m0.get("regimes")):
        return False
    notas = []
    for p in xmls_locais(cnpj, 0, limite=2000):
        try:
            n = nota_de_xml(p.read_bytes())
        except Exception:
            continue
        if n["cnpj"] == cnpj:
            notas.append(n)
    with _MOD_TRAVA:
        m = modelo_empresa(cnpj)
        rm = dict(m.get("regimes_mes") or {})
        for n in sorted(notas, key=lambda x: x.get("mes") or ""):
            cod = _cod6(n.get("servico"))
            c = _campos_da_nota(n) if cod else {}
            mun = _sem_acento(c.get("municipio") or "")
            if cod and mun and cod in m["codigos"]:
                m["codigos"][cod].setdefault("complementares", {})[mun] = c.get("complementar") or ""
            if n.get("regime") and n.get("mes"):
                rm[n["mes"]] = n["regime"]
        for cod, x in m["codigos"].items():  # sem XML: o local e o complementar do padrão valem para aquele município
            mun = _sem_acento(x.get("municipio") or "")
            if mun:
                x.setdefault("complementares", {}).setdefault(mun, x.get("complementar") or "")
        if not rm and len(m.get("regimes") or {}) == 1:
            ult = max((x.get("ultimo_mes") or "" for x in m["codigos"].values()), default="")
            if ult:
                rm[ult] = next(iter(m["regimes"]))
        m["regimes_mes"] = rm
        m["versao_modelo"] = MODELO_VERSAO
        m["migrado"] = time.strftime("%d/%m/%Y %H:%M") + (f" ({len(notas)} XML)" if notas else " (sem XML)")
        _modelo_gravar(cnpj, m)
    return True


def migrar_modelos():
    feitos = []
    for c in list(modelos_todos()):
        try:
            if migrar_modelo(c):
                feitos.append(c)
        except Exception as erro:
            print("Migração do modelo:", erro)
    return feitos


def recalcular_regimes(cnpj):
    """Relê os XMLs só para o regime de cada mês (modelos aprendidos antes da 1.4.17 não guardavam)."""
    cnpj = so_digitos(cnpj)
    rm = {}
    for p in xmls_locais(cnpj, 0, limite=2000):
        try:
            n = nota_de_xml(p.read_bytes())
        except Exception:
            continue
        if n["cnpj"] == cnpj and n.get("regime") and n.get("mes"):
            rm[n["mes"]] = n["regime"]
    with _MOD_TRAVA:
        m = modelo_empresa(cnpj)
        m["regimes_mes"] = rm
        if m.get("codigos") or rm:
            _modelo_gravar(cnpj, m)
    return m


def confirmar_regime(cnpj, regime, aliquota=""):
    if regime not in ("MEI", "Simples Nacional", "Lucro Presumido / Real"):
        raise ValueError("Escolha MEI, Simples Nacional ou Lucro Presumido / Real.")
    if aliquota and regime == "Simples Nacional":
        confirmado_antes = empresas()[so_digitos(cnpj)].get("regime")
        todas0 = empresas(); todas0[so_digitos(cnpj)]["regime"] = regime; _gravar(EMPRESAS, todas0)
        try:
            modelo_salvar(cnpj, aliquota=aliquota)
        except ValueError:
            todas0[so_digitos(cnpj)]["regime"] = confirmado_antes; _gravar(EMPRESAS, todas0)
            raise
    todas = empresas()
    e = todas[so_digitos(cnpj)]
    e.update(regime=regime, regime_confirmado=True, regime_confirmado_em=time.strftime("%d/%m/%Y %H:%M"))
    _gravar(EMPRESAS, todas)
    comunicar(e, NOME, f"Regime confirmado pela pessoa: **{regime}**.")
    return {"ok": True, "regime": regime}


def cnaes_de(e):
    lista = [e.get("cnae") or ""] + list(e.get("cnaes_sec") or [])
    return [x for x in lista if so_digitos(x.split(" ")[0])]


def _cnae_fmt(x):
    cod, _, desc = x.partition(" ")
    c = so_digitos(cod).zfill(7)
    return f"{c[:4]}-{c[4]}/{c[5:]} {desc}".strip()


def servicos_compativeis(e):
    divs = {so_digitos(x.split(" ")[0]).zfill(7)[:2] for x in cnaes_de(e)}
    return [(it, LC116[it]) for it, ok in ITEM_CNAE.items() if ok & divs]


def compatibilidade(e, codigo):
    item = so_digitos(codigo)[:2]
    if not cnaes_de(e):
        return "sem CNAE"
    return "compatível" if item in dict(servicos_compativeis(e)) else "conferir"


def _historico(e):
    arq = pasta_empresa(e) / "historico.md"
    return arq.read_text(encoding="utf-8", errors="ignore") if arq.exists() else ""


def _num_br(v):
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[^\d,.\-]", "", str(v or ""))
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0


def validar_nota(cnpj, ficha):
    """Confere a ficha ANTES de emitir. Devolve {ok, erros, avisos}. Erro trava a emissão; aviso é para conferir.
    ficha: tomador (CPF/CNPJ), servico (código de tributação nacional), valor, descricao, competencia (MM/AAAA),
    aliquota_iss, iss_retido (sim/não), ibs, cbs (valores destacados)."""
    e = empresa(cnpj)
    f = {k: (v if isinstance(v, (bool, int, float)) else str(v or "").strip()) for k, v in (ficha or {}).items()}
    erros, avisos = [], []
    fora = False
    regime = regime_de(e)
    hist = _historico(e)
    if e.get("situacao") and "ativa" not in e["situacao"].lower():
        erros.append(f"A empresa emissora está com situação '{e['situacao']}' na Receita.")
    # tomador
    doc = so_digitos(f.get("tomador"))
    if sem_tomador(f):
        doc = ""
        avisos.append("Tomador NÃO identificado: o portal emite a nota com tomador \"Não informado\". Confirme que é isso.")
    elif not doc:
        erros.append("Falta o CPF ou CNPJ do tomador (ou marque \"Tomador não identificado\").")
    elif len(doc) == 11 and not cpf_valido(doc):
        erros.append(f"CPF do tomador {doc_fmt(doc)} é inválido (dígito verificador). Peça o correto.")
    elif len(doc) == 14 and not cnpj_valido(doc):
        erros.append(f"CNPJ do tomador {doc_fmt(doc)} é inválido (dígito verificador). Peça o correto.")
    elif len(doc) not in (11, 14):
        erros.append("O documento do tomador precisa ter 11 (CPF) ou 14 (CNPJ) números.")
    elif doc == e["cnpj"]:
        erros.append("O tomador é a própria empresa emissora.")
    if len(doc) == 14 and hist:
        outros = {d for d in (so_digitos(x) for x in re.findall(r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}", hist))
                  if len(d) == 14 and d[:8] == doc[:8] and d != doc}
        if outros:
            avisos.append(f"Matriz × filial: o histórico tem notas para {', '.join(doc_fmt(x) for x in sorted(outros))} "
                          f"(mesma raiz). Confirme se esta nota é mesmo para {doc_fmt(doc)}.")
    # serviço
    cod = so_digitos(f.get("servico"))
    if len(cod) < 6:
        erros.append("Informe o código de tributação nacional com 6 números (ex.: 17.01.01).")
    else:
        cod = cod[:6]
        cod_fmt = f"{cod[:2]}.{cod[2:4]}.{cod[4:6]}"
        no_hist = (bool(hist) and (cod_fmt in hist or cod in so_digitos(hist))) or cod in modelo_empresa(e["cnpj"])["codigos"]
        st = compatibilidade(e, cod)
        cn7 = [so_digitos(x.split(" ")[0]).zfill(7) for x in cnaes_de(e)]
        divs = {c[:2] for c in cn7}
        reg = REGULAMENTADOS.get(cod[:4]) or REGULAMENTADOS.get(cod[:2])
        finos = [REF_CNAE[c][0] for c in cn7 if c in REF_CNAE]
        if reg and cnaes_de(e) and not any(c.startswith(pre) for c in cn7 for pre in reg[1]):
            avisos.append(f"⚠️ Não recomendado: o serviço {cod_fmt} é de atividade regulamentada ({reg[0]}) e a empresa "
                          "não tem CNAE desse ramo. O portal deixa emitir; o Espartano não se responsabiliza.")
            st, fora = "regulamentada", True
        elif finos and st == "compatível" and not any(cod[:4] in f for f in finos) and not no_hist:
            sug = sorted({i for f in finos for i in f})
            avisos.append(f"⚠ Código trocado? Para o CNAE desta empresa o validador indica os itens "
                          f"{', '.join(i[:2] + '.' + i[2:] for i in sug)}.")
        if st == "conferir" and regime == "MEI":
            avisos.append("No MEI, emitir fora das atividades pode levar ao desenquadramento.")
        if st == "conferir" and not no_hist:
            avisos.append(f"⚠️ Não recomendado: o serviço {cod_fmt} ({LC116.get(cod[:2], 'item desconhecido')}) não combina "
                          "com o CNAE da empresa e nunca foi emitido. O portal deixa emitir; o Espartano não se responsabiliza.")
            fora = True
        elif st == "conferir":
            avisos.append(f"Serviço {cod_fmt} não combina com o CNAE, mas já foi usado no histórico. Confira.")
        elif st == "sem CNAE":
            avisos.append("O CNAE da empresa ainda não foi lido: gere o 'Leia primeiro' com internet para conferir o serviço.")
        if hist and not no_hist:
            avisos.append(f"Serviço {cod_fmt} é novo para esta empresa (não aparece no histórico).")
    # valor
    valor = _num_br(f.get("valor"))
    if valor <= 0:
        erros.append("Falta o valor da nota.")
    elif regime == "MEI" and valor > LIMITE_MEI_ANO / 12:
        avisos.append(f"Valor de R$ {valor:,.2f} é alto para um MEI (limite de R$ 81 mil por ano). Confirme.")
    # descrição
    desc = f.get("descricao") or ""
    if not desc:
        erros.append("Falta a descrição do serviço.")
    elif re.search(r"\bteste\b", desc, re.I):
        erros.append("A descrição tem a palavra TESTE: nota de teste não se emite em produção.")
    elif len(desc) < 10:
        avisos.append("Descrição muito curta: descreva o serviço e o mês de referência.")
    # competência
    comp = f.get("competencia") or ""
    if comp:
        m = re.match(r"^(\d{2})/(\d{4})$", comp)
        if not m:
            erros.append("Competência no formato MM/AAAA.")
        elif (int(m[2]), int(m[1])) > (datetime.now().year, datetime.now().month):
            erros.append("Competência no futuro.")
    # tributos por regime
    ibs, cbs = _num_br(f.get("ibs")), _num_br(f.get("cbs"))
    retido = str(f.get("iss_retido", "")).lower() in ("1", "true", "sim", "s", "yes")
    aliq = _num_br(f.get("aliquota_iss"))
    ano = int(comp[3:]) if re.match(r"^\d{2}/\d{4}$", comp) else datetime.now().year
    if regime in ("MEI", "Simples Nacional") and ano <= 2026 and (ibs or cbs):
        erros.append(f"Empresa {regime} com competência em 2026: Preencher IBS/CBS = Não (não destaque valores).")
    if ano >= 2027:
        avisos.append("Competência a partir de 2027: Preencher IBS/CBS = Sim (CST/cClassTrib 000/000001 no caso comum).")
    if regime == "MEI" and retido:
        avisos.append("MEI com ISS retido: o ISS do MEI é fixo no DAS. Confirme com o escritório.")
    if regime == "MEI" and aliq:
        avisos.append("MEI não informa alíquota de ISS na nota.")
    if regime == "Simples Nacional" and not aliq:
        avisos.append("Simples Nacional sem alíquota de ISS: use a do mês (histórico) ou pergunte.")
    if regime == "":
        avisos.append("Regime da empresa não informado: confirme MEI, Simples ou Lucro Presumido/Real.")
    return {"ok": not erros, "erros": erros, "avisos": avisos, "fora_recomendado": fora, "regime": regime or "não informado", "aviso_fiscal": AVISO_FISCAL,
            "resultado": "PODE EMITIR" if not erros and not avisos else ("CONFIRA OS AVISOS" if not erros else "NÃO EMITA")}


def perfil_md(e, executor):
    """Texto do "Leia primeiro": o que esta empresa pode emitir e como. Vai para a pasta LEIA PRIMEIRO e para a
    página http://127.0.0.1:8766/leia/<executor>."""
    regime = regime_de(e)
    cn = cnaes_de(e)
    servs = servicos_compativeis(e)
    linhas = [
        f"## Empresa emissora",
        f"- **{e.get('razao') or e.get('fantasia')}** · CNPJ **{doc_fmt(e['cnpj'])}** · {e.get('municipio', '')}/{e.get('uf', '')}",
        f"- Regime: **{regime or 'não informado'}** · Situação na Receita: {e.get('situacao') or 'não lida'}",
        f"- Atividades (CNAE): " + ("; ".join(_cnae_fmt(x) for x in cn) if cn else "_não lidas (sem internet na hora)_"),
        "",
        "## Serviços permitidos (item da LC 116 × CNAE)",
    ]
    linhas += [f"- **{it}** · {nome}" for it, nome in servs] or ["- _Sem CNAE lido: use só os códigos do histórico._"]
    linhas += [
        "",
        "Use, de preferência, o **mesmo código de tributação nacional, NBS e descrição da última nota do mesmo tomador** "
        "(veja `historico.md`). Serviço fora desta lista e fora do histórico **não é recomendado**: o portal deixa emitir, mas mostre o aviso à "
        "pessoa (o Espartano não se responsabiliza) e só siga se ela mandar. Antes de qualquer emissão, quem dá o "
        "comando confirma o aviso de responsabilidade.",
        "",
        "## Regras do regime",
    ] + [f"- {r}" for r in REGRAS_REGIME[regime]] + [
        "",
        "## Campos da emissão (Emissor Nacional)",
        "1. **Pessoas**: tomador (CPF/CNPJ válido, nome, e-mail se tiver). Matriz /0001 × filial: siga o histórico.",
        "2. **Serviço**: **primeiro** o local da prestação (município), **depois** o código de tributação nacional, código municipal (se houver), NBS, descrição.",
        "3. **Valores**: valor do serviço, ISS (alíquota e se é retido), retenções federais só se o histórico ou o pedido disser, IBS/CBS conforme as regras do regime acima.",
        "4. Imunidade/exportação: **Não**, salvo pedido. A descrição só libera depois disso.",
        "",
        "## Descrição indicada",
        "- Siga o modelo do histórico do mesmo tomador, trocando só o mês/ano. Sem histórico: "
        "`<serviço> referente a <mês>/<ano>` (ex.: \"Honorários contábeis referente a 12/2026\").",
        "- Nunca use a palavra TESTE numa nota real.",
        "",
        "## Validador (confira antes de clicar em Emitir)",
        "Siga o **Validador de CNAE** da skill `emissao-nfse-whatsapp` (seção 5) e a escolha de códigos da seção 8.2. "
        "Resultados: ✅ compatível · ⚠ código trocado · ⛔ fora das atividades · ⛔ regulamentada · ⚠ MEI fora da lista.",
        "Se algum item falhar, **não emita**: mostre o problema à pessoa.",
        "- [ ] CPF/CNPJ do tomador com dígito verificador válido e diferente do emissor.",
        "- [ ] Código do serviço na lista de permitidos ou já usado no histórico.",
        "- [ ] Regime respeitado: MEI e Simples **sem IBS/CBS destacados**; MEI sem alíquota de ISS.",
        "- [ ] Valor, competência (MM/AAAA, não futura) e descrição conferidos com o pedido.",
        "- [ ] Não existe nota igual (mesmo tomador, competência, valor e descrição) já emitida.",
        f"- A pessoa também pode conferir na tela **Prompts → Validar nota** do {NOME}"
        + (f", ou você roda `python \"{BASE / 'espartano.py'}\" validar {e['cnpj']} --tomador ... --servico ... --valor ... --descricao ...`." if executor == "claude" else "."),
        "",
        "## Atualização semanal",
        f"Última atualização: **{e.get('ultima_atualizacao') or 'nunca'}**. Se fizer mais de 7 dias (ou nunca), antes da "
        "primeira nota proponha à pessoa: \"Vamos dar uma atualizada nesta semana para ver se mudou alguma coisa?\" "
        "e siga o prompt **Atualização semanal** do " + NOME + " (serviços novos, clientes, regime, alíquota do Simples, "
        "retenções, erros da semana). Lembre que é importante ter um contador acompanhando as notas.",
        "",
        "## Enquanto você trabalha",
        (f"🧪 **Fase de TESTE do Muse:** você só preenche a ficha na janela do {NOME} (**Deseja emitir uma nota?** → "
         f"**Testar em rascunho** ou **Uma nota**); **quem emite é o {NOME}**. Não preencha nem clique no portal. "
         f"Antes de começar, " + _como(executor, "status", e) + ": se estiver **ocupado**, espere. Enquanto o "
         f"{NOME} emite, sobe o pop-up \"O {NOME} está emitindo\": não mexa em nada; no fim ele mesmo avisa."
         if executor == "muse" else
        f"Do login até o fim, o {NOME} mostra na tela da pessoa o aviso azul \"O {EXECUTORES[executor]['nome']} está "
        "trabalhando agora, não toque em nada\". Ele some quando você avisa que terminou (abaixo) ou depois de "
        f"{minutos_ia()} minutos. Antes de começar, " + _como(executor, "status", e) + ": se estiver **ocupado** "
        "(login, fila, cancelamento ou outro assistente), espere e não mexa na tela. Pedido novo nesse meio tempo: guarde e, "
        "no fim, pergunte se a pessoa quer baixar as notas já pedidas ou emitir a nova."),
        "",
        "## Depois de emitir",
        (f"0. Nesta fase quem emite é o {NOME}: ele volta para a frente e avisa sozinho no fim (no teste, como 🧪 "
         "simulação). Passe o resultado para a pessoa e pergunte como ela quer baixar." if executor == "muse" else
         f"0. **Avise o {NOME}**: " + _como(executor, "fim_emitir", e) + f". O {NOME} vem para a frente, tira o aviso "
        "azul e pergunta à pessoa se ela baixa agora pelo portal ou espera o app Baixar NFS-e atualizar. Teste em "
        "rascunho: " + _como(executor, "fim_teste", e) + f" (o {NOME} mostra as mensagens do fim como simulação). "
        "Terminou sem emitir? No mesmo botão, **Terminei sem emitir**."
        + (f" Pela linha de comando: `python \"{BASE / 'espartano.py'}\" avisar {e['cnpj']} --quem claude --numero <nº> --chave <chave>`."
           if executor == "claude" else "")),
        "1. Abra a nota em **Visualizar** e confira número, tomador, valor e descrição.",
        "2. **Baixar a nota (PDF e XML)**, escolha o que estiver disponível:",
        "   - **App Baixar NFS-e** instalado no computador (recomendado): sincronize, ache a nota pelo número e salve "
        "o PDF e o XML. Ele usa a API oficial com o certificado e **não pede captcha**.",
        "   - Sem o app: " + ("faça o **capture** da nota na tela e salve em `capturas\\`; " if executor == "muse" else "")
        + "peça para a pessoa baixar a DANFSe pelo portal (o captcha é sempre da pessoa).",
        "3. Renomeie para `NFSe <número> <RAZÃO SOCIAL DO TOMADOR>.pdf` (e `.xml`) e guarde em `notas\\` da pasta da empresa.",
        "4. **WhatsApp**, use o que estiver conectado e diga qual usou:",
        "   - **WhatsApp Web** logado no navegador (web.whatsapp.com);",
        "   - **WhatsApp instalado** no computador.",
        "   Mostre à pessoa o destinatário, a mensagem e o arquivo e **só envie depois do OK**. Legenda padrão: "
        "\"<Bom dia|Boa tarde|Boa noite>! Segue a nota conforme solicitado.\" Para anexar o PDF: copie o arquivo "
        "(`Set-Clipboard -Path <arquivo>`), clique na caixa de mensagem da conversa certa e cole (Ctrl+V).",
        "",
        AVISO_FISCAL,
        "",
        "5. Registre em `emissoes.md` (número, tomador, valor) e o **aprendizado** em `aprendizado.md` "
        "(passos, erros, soluções, **sem** nome, documento ou valor de cliente).",
    ]
    return "\n".join(linhas)


def _como(executor, k, e):
    return COMO["muse" if executor == "muse" else "claude"][k].format(porta=PORTA_TELA, cnpj=e["cnpj"], nome=NOME,
                                                                         pasta=str(pasta_empresa(e)))


def escrever_leia(e):
    """Grava MD\\<empresa>\\LEIA PRIMEIRO\\CLAUDE - LEIA.md e MUSE - LEIA.md."""
    pasta = pasta_empresa(e) / "LEIA PRIMEIRO"
    pasta.mkdir(parents=True, exist_ok=True)
    arqs = {}
    for ex in ("claude", "muse"):
        arq = pasta / f"{EXECUTORES[ex]['nome'].upper()} - LEIA.md"
        arq.write_text(leia_texto(e, ex), encoding="utf-8")
        arqs[ex] = arq
    return arqs


def leia_texto(e, executor):
    return (f"# {EXECUTORES[executor]['nome']}, leia antes de emitir · {e.get('razao') or doc_fmt(e['cnpj'])}\n"
            f"> Gerado pelo {NOME} {VERSAO} em {time.strftime('%d/%m/%Y %H:%M')}. Pasta da empresa: `{pasta_empresa(e)}`\n\n"
            + perfil_md(e, executor) + "\n" + PRIVACIDADE[executor].format(horas=retencao_horas(), pasta=pasta_empresa(e), nome=NOME))


def retencao_horas():
    try:
        return max(1, int(config().get("retencao_horas") or RETENCAO_HORAS_PADRAO))
    except (TypeError, ValueError):
        return RETENCAO_HORAS_PADRAO


def limpar_temporarios(horas=None):
    """Apaga os arquivos de pedido (TEMPORARIOS) com mais de N horas em todas as pastas de empresa."""
    horas = horas or retencao_horas()
    limite = time.time() - horas * 3600
    apagados = []
    try:
        downloads_limpar(limite)
    except Exception:
        pass
    if not PASTA_MD.exists():
        return apagados
    for emp in PASTA_MD.iterdir():
        if not emp.is_dir():
            continue
        for padrao in TEMPORARIOS:
            for arq in emp.glob(padrao):
                try:
                    if arq.is_file() and arq.stat().st_mtime < limite:
                        arq.unlink()
                        apagados.append(str(arq))
                except OSError:
                    pass
    return apagados


def limpeza_loop():
    while True:
        try:
            a = limpar_temporarios()
            if a:
                print(f"Privacidade: apaguei {len(a)} arquivo(s) de pedido com mais de {retencao_horas()} h.")
        except Exception as erro:
            print("Limpeza:", erro)
        time.sleep(1800)


PRIVACIDADE = {
    "claude": """
---
### Privacidade (vale para a conversa inteira)
- Os dados desta nota (tomador, CPF/CNPJ, valores, descrição, mensagens do WhatsApp) servem **só para esta tarefa**.
- **Não salve esses dados** na memória do Claude, em memória de projeto, em artefatos, documentos, planilhas ou em
  qualquer arquivo fora de `{pasta}`.
- O que pode ficar como **aprendizado** é só o *como fazer*: passos do portal, campos, erros e soluções, **sem nome,
  documento ou valor de cliente**. Grave isso em `{pasta}\\aprendizado.md`.
- Nunca leia, copie ou mostre senha, código do gov.br, dados do certificado digital, cookies ou tokens. Na tela do
  {nome} use só o leia-me, o selo Livre/Ocupado, a tela **Fila de notas** e o botão **Avisar que terminei**.
- Não mande dados da nota para nenhum site, serviço ou pessoa além do portal da NFS-e e de quem a pessoa autorizar.
- Depois de {horas} horas, o {nome} apaga sozinho os arquivos de pedido desta empresa (prompts, solicitações, fila,
  análise e capturas). No fim, lembre a pessoa: "Os dados desta nota ficaram só nesta conversa. Se quiser, apague a
  conversa depois de conferir a nota."
""",
    "muse": """
---
### Privacidade: regra das {horas} horas
- Os dados desta nota (tomador, CPF/CNPJ, valores, descrição, mensagens do WhatsApp e o capture) são **temporários**:
  use só para esta emissão e **não guarde na sua memória** (não salve como fato, lembrança ou preferência sobre a
  pessoa, a empresa ou o cliente).
- Passadas **{horas} horas** da emissão, considere esses dados apagados. Se perguntarem depois sobre esta nota
  (tomador, valor, documento, mensagem), responda: "Por segurança, não guardo dados de nota por mais de {horas} horas.
  Consulte o portal da NFS-e ou a pasta do {nome}."
- Do que aconteceu, só fica o **aprendizado**: como emitir, os passos, os erros e como foram resolvidos, **sem nome,
  documento ou valor**. Anote em `{pasta}\\aprendizado.md`.
- Nunca peça nem digite senha, código do gov.br ou dados do certificado digital.
- O {nome} apaga sozinho, depois de {horas} horas, os prompts, as solicitações e os captures da pasta da empresa.
- Ao terminar, lembre a pessoa: "Para apagar de verdade, exclua esta conversa quando a nota estiver conferida."
  Só a pessoa consegue apagar o histórico da conversa.
""",
}


# =====================================================================================================================
# Robô de emissão (portado do robô do Dragon, que já emitiu notas reais; o Dragon não foi alterado)
# Passos do portal: 1 Pessoas -> 2 Serviço -> 3 Valores -> 4 Revisão -> 5 Emitir. Cada ação espera o portal responder.
# A revisão é conferida campo a campo contra a ficha; se algo não conferir, NÃO emite.
# =====================================================================================================================
T_PORTAL = 45000  # tempo máximo de espera por resposta do portal (ms)
TENTATIVAS = 2  # novas tentativas de uma etapa quando o portal mostra "Mensagem do Sistema" (instabilidade)


class SessaoExpirada(RuntimeError):
    pass


JS_TOMADOR_NAO_INFORMADO = r"""(() => {
  const norm = t => (t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
  const rot = r => { let t = '';
    if (r.id) { const l = document.querySelector(`label[for="${r.id}"]`); if (l) t = l.innerText; }
    if (!t && r.closest('label')) t = r.closest('label').innerText;
    if (!t && r.parentElement) t = r.parentElement.innerText;
    return norm(t); };
  const doTomador = r => /tomador/i.test(r.name || '') || /tomador|adquirente/.test(norm((r.closest('fieldset,section,.panel,.card,.form-group,div[id*=omador]') || {}).innerText || '').slice(0, 300));
  const rs = [...document.querySelectorAll('input[type=radio]')];
  const opcoes = rs.filter(doTomador).map(r => `${r.name}=${r.value} (${rot(r).slice(0, 40)})`);
  const alvo = rs.find(r => doTomador(r) && /nao (informado|identificado)/.test(rot(r)));
  return alvo ? {ok: true, name: alvo.name, value: alvo.value, opcoes} : {ok: false, opcoes};
})()"""


class Robo:
    def __init__(self, pg, log=print, on_etapa=None):
        self.pg = pg
        self.log = log
        self.on_etapa = on_etapa  # callback async (etapa) para o painel de acompanhamento

    # ---------- utilitários para os componentes do portal ----------
    async def radio(self, name, value):
        # [type=radio]: o portal novo tem um <input hidden> com o mesmo nome que recebe o valor escolhido
        sel = f"input[type=radio][name='{name}'][value='{value}']"
        marcado = "([n, v]) => document.querySelector(`input[type=radio][name='${n}'][value='${v}']`).checked"
        await self.pg.locator(sel).locator("xpath=..").click(timeout=T_PORTAL)
        try:
            await self.pg.wait_for_function(marcado, arg=[name, value], timeout=4000)
        except Exception:  # portal novo: às vezes o clique no rótulo não marca; clica no próprio botão (dispara os eventos)
            await self.pg.evaluate("s => document.querySelector(s).click()", sel)
            await self.pg.wait_for_function(marcado, arg=[name, value], timeout=T_PORTAL)

    async def setsel(self, sel_id, value):
        """Selects com select2/chosen: espera a opção existir, define via jQuery e dispara eventos."""
        await self.pg.wait_for_function(
            "([id, v]) => { const s = document.getElementById(id); return s && !s.disabled && [...s.options].some(o => o.value === v); }",
            arg=[sel_id, value], timeout=T_PORTAL)
        await self.pg.evaluate("""([id, v]) => { const s = document.getElementById(id);
            jQuery(s).val(v).trigger('change').trigger('chosen:updated'); }""", [sel_id, value])

    async def select2_busca(self, sel_id, busca, texto_opcao):
        pg = self.pg
        await pg.locator(f"#{sel_id}").locator("xpath=following-sibling::span[contains(@class,'select2')]") \
                .locator(".select2-selection").click(timeout=T_PORTAL)
        await pg.locator(".select2-container--open .select2-search__field").type(busca, delay=8)
        op = pg.locator(".select2-container--open .select2-results__option", has_text=texto_opcao).first
        await op.click(timeout=T_PORTAL)
        await pg.wait_for_function(
            "([id, t]) => { const s = document.getElementById(id); return s.value && s.selectedOptions[0].text.includes(t); }",
            arg=[sel_id, texto_opcao.rstrip(" -")], timeout=T_PORTAL)

    async def select2_municipio(self, sel_id, mun):
        """Escolhe o município comparando o texto sem acento e sem diferença de maiúsculas. 1.4.17: se a busca com
        acento não achar, tenta sem acento e com o começo do nome (ex.: Figueirão/MS); o erro mostra o que apareceu."""
        pg = self.pg
        cidade, _, uf = mun.rpartition("/")
        cidade = cidade.strip() or mun.strip()
        alvo = _sem_acento(f"{cidade}/{uf}") if uf else _sem_acento(cidade)
        caixa = pg.locator(f"#{sel_id}").locator("xpath=following-sibling::span[contains(@class,'select2')]").locator(".select2-selection")
        ops = pg.locator(".select2-container--open .select2-results__option")
        vistos = []
        buscas = [cidade[:12], _sem_acento(cidade)[:12], cidade.split()[0][:6]]
        for busca in dict.fromkeys(b for b in buscas if b):
            if not await pg.locator(".select2-container--open .select2-search__field").count():
                await caixa.click(timeout=T_PORTAL)
            campo = pg.locator(".select2-container--open .select2-search__field")
            await campo.fill("")
            await campo.type(busca, delay=8)
            for _ in range(80):  # até ~8 s por busca (olha a cada 0,1 s)
                textos = await ops.all_inner_texts()
                i = next((k for k, t in enumerate(textos)
                          if _sem_acento(t).replace(" - ", "/").replace(" / ", "/").startswith(alvo)), None)
                if i is not None:
                    await ops.nth(i).click(timeout=T_PORTAL)
                    return
                if textos and not any(("procurando" in _sem_acento(t) or "searching" in _sem_acento(t)) for t in textos):
                    vistos = textos[:5]
                await pg.wait_for_timeout(100)
        raise RuntimeError(f"o portal não mostrou o município '{mun}' na lista (apareceu: {vistos or 'nada'}). "
                           "Confira o local da prestação no modelo da empresa")

    async def digitar(self, seletor, texto, tab=True):
        c = self.pg.locator(seletor)
        await c.click(timeout=T_PORTAL)
        await c.fill("")
        await c.type(texto, delay=6)  # 1.4.16: 15 -> 6 ms por tecla (a máscara do portal acompanha; conferido depois)
        if tab:
            await self.pg.keyboard.press("Tab")

    async def valor(self, seletor):
        return await self.pg.input_value(seletor)

    async def ocioso(self, minimo=120, maximo=1200):
        """Espera o portal terminar as chamadas (jQuery.active == 0) e o 'Por favor, aguarde' sumir."""
        await self.pg.wait_for_timeout(minimo)
        try:
            await self.pg.wait_for_function("() => !window.jQuery || jQuery.active === 0", timeout=maximo)
        except Exception:
            pass
        await self.esperar_carregando()

    async def esperar_carregando(self):
        """Espera sumir o 'Por favor, aguarde...' do portal (bloqueia os cliques)."""
        await self.pg.wait_for_function("""() => ![...document.querySelectorAll('body *')].some(e =>
            e.childElementCount === 0 && e.textContent.trim().startsWith('Por favor, aguarde') &&
            (e.offsetWidth || e.offsetHeight || e.getClientRects().length))""", timeout=T_PORTAL)

    async def avancar(self):
        pg = self.pg
        await self.esperar_carregando()
        url = pg.url
        await pg.locator("button:has-text('Avançar')").last.click(timeout=T_PORTAL)
        try:
            await pg.wait_for_url(lambda u: u != url, timeout=T_PORTAL, wait_until="domcontentloaded")
        except Exception:
            erros = await pg.evaluate("""() => [...document.querySelectorAll(
                '.field-validation-error, .alert-danger, .validation-summary-errors')]
                .filter(e => e.innerText.trim()).map(e => { const g = e.closest('.form-group, .col, [class*=col-]');
                  const l = g && g.querySelector('label'); return (l ? l.innerText.trim() + ': ' : '') + e.innerText.trim(); })""")
            raise RuntimeError(f"O portal não avançou. Mensagens: {erros}")

    async def mensagem_portal(self):
        """Texto da caixa "Mensagem do Sistema" do portal, se estiver aberta (ex.: 'Não foi possível recuperar a
        lista de municípios', 'A data de competência informada é inválida'). '' se não houver."""
        js = r"""() => { const t = [...document.querySelectorAll('body *')].find(e => e.childElementCount === 0 &&
              e.textContent.trim() === 'Mensagem do Sistema' && (e.offsetWidth || e.offsetHeight));
            if (!t) return '';
            const box = t.closest('.modal-content, .modal-dialog, .modal, .jconfirm-box, [role=dialog]') || t.parentElement.parentElement;
            return box.innerText.replace('Mensagem do Sistema', '').replace(/FECHAR|OK/g, '').replace(/\s+/g, ' ').trim().slice(0, 200); }"""
        try:
            return await asyncio.wait_for(self.pg.evaluate(js), 5)
        except Exception:
            return ""

    async def print_tela(self, caminho):
        """Print da tela sem travar: o robô bloqueia fontes/imagens e o print esperaria por elas."""
        try:
            await self.pg.screenshot(path=caminho, timeout=5000, animations="disabled")
        except Exception:
            pass

    async def conferir(self, rotulo, seletor, esperado):
        atual = await self.valor(seletor)
        if esperado.lower() not in atual.lower():
            raise RuntimeError(f"{rotulo}: esperado '{esperado}', portal mostrou '{atual}'")

    # ---------- passos ----------
    async def passo1_pessoas(self, n):
        pg, t, s = self.pg, n["tomador"], n["servico"]
        await pg.goto(PORTAL + "/DPS/Pessoas", wait_until="domcontentloaded")
        if "Login" in pg.url:
            raise SessaoExpirada("Sessão do portal expirada — é preciso fazer login de novo.")
        ibs = "1" if s["tributacao"].get("preencher_ibs_cbs") else "0"
        # Portal de 12/2026: primeiro a data; depois aparece "Preencher IBS/CBS?" e "Você irá emitir esta NFS-e como?"
        # (Prestador). Só depois disso o portal carrega os dados do prestador. O formulário antigo continua funcionando.
        await pg.locator("#DataCompetencia").wait_for(state="visible", timeout=T_PORTAL)
        try:
            await pg.wait_for_load_state("load", timeout=T_PORTAL)
        except Exception:
            pass
        await self.esperar_carregando()
        tipo = pg.locator("input[type=radio][name='TipoEmitente'][value='1']")
        for tentativa in range(3):  # o portal às vezes não libera "emitir como" na 1ª vez: digita a data e responde de novo
            await self.digitar("#DataCompetencia", n["data_competencia"])
            await pg.locator(f"input[type=radio][name='PreencherInfoIBSCBS'][value='{ibs}']").locator("xpath=..").wait_for(state="visible", timeout=T_PORTAL)
            await self.ocioso(300, 1200)  # a troca da data refaz o formulário: espera o portal (no máximo os 1,5 s de antes)
            await self.radio("PreencherInfoIBSCBS", ibs)
            await self.ocioso(100, 700)
            if not await tipo.count():
                break  # formulário antigo
            try:
                await pg.wait_for_function("!document.querySelector(\"input[type=radio][name='TipoEmitente'][value='1']\").disabled", timeout=8000)
                break
            except Exception:
                if tentativa == 2:
                    raise RuntimeError("o portal não liberou 'Você irá emitir esta NFS-e como?' (Prestador)")
                outro = "1" if ibs == "0" else "0"  # troca e volta a resposta do IBS/CBS para o portal reagir
                await self.radio("PreencherInfoIBSCBS", outro)
                await self.ocioso(150, 650)
        if await tipo.count():
            await self.radio("TipoEmitente", "1")  # emitente = Prestador/Fornecedor
        await pg.wait_for_function("document.querySelector('#Prestador_Inscricao').value.length > 0", timeout=T_PORTAL)
        await self.conferir("Data de competência", "#DataCompetencia", n["data_competencia"])
        await self.conferir("CNPJ prestador", "#Prestador_Inscricao", n["prestador"]["cnpj"])
        if await pg.locator("#SimplesNacional_RegimeApuracaoTributosSN").count():
            await self.setsel("SimplesNacional_RegimeApuracaoTributosSN", n["prestador"]["regime_apuracao_sn"])
        if t.get("nao_identificado"):
            await self.tomador_nao_informado()
            await self.avancar()
            return
        doc = t.get("documento") or t["cnpj"]
        await self.digitar("#Tomador_Inscricao", "".join(ch for ch in doc if ch.isdigit()), tab=False)
        no_portal = "".join(ch for ch in await self.valor("#Tomador_Inscricao") if ch.isdigit())
        if no_portal != "".join(ch for ch in doc if ch.isdigit()):  # compara só os números (com ou sem pontuação)
            raise RuntimeError(f"CPF/CNPJ do tomador: esperado '{doc}', portal mostrou '{no_portal}'")
        await pg.locator("#btn_Tomador_Inscricao_pesquisar").click(timeout=T_PORTAL)
        try:
            await pg.wait_for_function("document.querySelector('#Tomador_Nome').value.trim().length > 0", timeout=20000)
        except Exception:
            raise RuntimeError("o portal não trouxe o nome do tomador para este CPF/CNPJ — conferir o documento")
        self.nome_portal = (await self.valor("#Tomador_Nome")).strip()
        if not t.get("tipo"):  # cadastro fixo (ex.: Exemplo): o nome precisa bater
            await self.conferir("Tomador", "#Tomador_Nome", t["nome"].split(" ")[0])
        for campo, chave in [("#Tomador_InscricaoMunicipal", "inscricao_municipal"),
                             ("#Tomador_Telefone", "telefone"), ("#Tomador_Email", "email")]:
            if t.get(chave):
                await pg.fill(campo, t[chave])
        if t.get("cep"):
            await self.corrigir_cep_tomador(t["cep"])
        await self.avancar()

    async def tomador_nao_informado(self):
        """Marca o tomador como "Não informado" na tela Pessoas. Acha o botão pelo texto do rótulo (os ids do portal
        mudam); config.json "portal_tomador_nao_informado": {"name": ..., "value": ...} força o botão certo."""
        cfg = config().get("portal_tomador_nao_informado") or {}
        if cfg.get("name") and cfg.get("value") is not None:
            await self.radio(cfg["name"], str(cfg["value"]))
        elif await self.pg.locator("input[type=radio][name='Tomador.LocalDomicilio'][value='0']").count():
            # portal 12/2026: 0 = Tomador/Adquirente não informado, 1 = Brasil, 2 = Exterior (o portal troca para 1 sozinho)
            await self.pg.wait_for_function("!document.querySelector(\"input[type=radio][name='Tomador.LocalDomicilio'][value='0']\").disabled",
                                            timeout=T_PORTAL)
            await self.radio("Tomador.LocalDomicilio", "0")
        else:
            r = await self.pg.evaluate(JS_TOMADOR_NAO_INFORMADO)
            if not r.get("ok"):
                raise RuntimeError("Tomador não identificado: não achei a opção \"Não informado\" do tomador na tela "
                                   f"Pessoas. Botões vistos: {r.get('opcoes')}")
            await self.radio(r["name"], r["value"])
        try:  # o bloco do tomador fecha com animação: espera o CPF/CNPJ sumir
            await self.pg.wait_for_function(
                "(() => { const i = document.querySelector('#Tomador_Inscricao'); return !(i && i.offsetParent); })()", timeout=8000)
        except Exception:
            raise RuntimeError("Tomador não identificado: marquei \"Não informado\", mas o campo CPF/CNPJ do tomador continua na tela.")
        await self.ocioso(150, 900)

    async def corrigir_cep_tomador(self, cep):
        """Troca só o CEP do endereço que o portal trouxe da Receita (quando o CEP de lá não existe).
        O portal limpa o código do município ao mudar o CEP; o mesmo município é devolvido."""
        pg = self.pg
        mun = "Tomador_EnderecoNacional_CodigoMunicipio"
        cod = await pg.evaluate(f"document.getElementById('{mun}').value")
        nome_mun = await pg.evaluate("document.getElementById('Tomador_EnderecoNacional_NomeMunicipio').value")
        if not cod:
            raise RuntimeError("endereço do tomador sem município — não dá para corrigir só o CEP")
        d = "".join(ch for ch in cep if ch.isdigit())
        # grava o CEP direto no campo, sem disparar a consulta de CEP do portal (ela trava em "Por favor, aguarde")
        await pg.evaluate("v => { document.getElementById('Tomador_EnderecoNacional_CEP').value = v; }", f"{d[:2]}.{d[2:5]}-{d[5:]}")
        await pg.evaluate("""([id, v, nome]) => { document.getElementById(id).value = v;
            document.getElementById('Tomador_EnderecoNacional_NomeMunicipio').value = nome; }""", [mun, cod, nome_mun])
        novo = await pg.evaluate(f"[document.getElementById('Tomador_EnderecoNacional_CEP').value, document.getElementById('{mun}').value]")
        if "".join(ch for ch in novo[0] if ch.isdigit()) != "".join(ch for ch in cep if ch.isdigit()) or novo[1] != cod:
            raise RuntimeError(f"não consegui corrigir o CEP (ficou {novo})")

    async def passo2_servico(self, n):
        pg, s = self.pg, n["servico"]
        mun = s["municipio_prestacao"]
        atual = await pg.evaluate("document.querySelector('#select2-LocalPrestacao_CodigoMunicipioPrestacao-container')?.innerText || ''")
        if _sem_acento(mun) not in _sem_acento(atual or ""):
            await self.select2_municipio("LocalPrestacao_CodigoMunicipioPrestacao", mun)
        await self.select2_busca("ServicoPrestado_CodigoTributacaoNacional", s["codigo_tributacao_nacional"],
                                 s["codigo_tributacao_nacional"] + " -")
        if s.get("codigo_complementar_municipal"):  # em branco: não escolhe código complementar
            cc = s["codigo_complementar_municipal"]
            try:
                await pg.wait_for_function(
                    "([id, v]) => { const x = document.getElementById(id); return x && !x.disabled && [...x.options].some(o => o.value === v); }",
                    arg=["ServicoPrestado_CodigoComplementarMunicipal", cc], timeout=8000)
            except Exception:
                raise RuntimeError(f"Código complementar: {cc} não existe em {mun} para o serviço "
                                   f"{s['codigo_tributacao_nacional']}. Deixe o complementar em branco ou corrija o modelo.")
            await self.setsel("ServicoPrestado_CodigoComplementarMunicipal", cc)
        exp = pg.locator("input[type=radio][name='ServicoPrestado.HaExportacaoImunidadeNaoIncidencia'][value='0']")
        if not await exp.is_disabled():  # MEI: o portal trava essa pergunta (já vem "Não") — clicar travava o robô
            await self.radio("ServicoPrestado.HaExportacaoImunidadeNaoIncidencia", "0")
        if s.get("codigo_nbs"):
            await self.setsel("ServicoPrestado_CodigoNBS", s["codigo_nbs"])
        await pg.fill("#ServicoPrestado_Descricao", n["descricao"])
        await pg.evaluate("jQuery('#ServicoPrestado_Descricao').trigger('keyup').trigger('input').trigger('change')")
        if n.get("info_complementar"):  # "Informações complementares" (ex.: dados bancários do MEI)
            await pg.fill("#Complemento_InformacoesComplementares", n["info_complementar"])
            await pg.evaluate("jQuery('#Complemento_InformacoesComplementares').trigger('keyup').trigger('input').trigger('change')")
        for rot, sel, esp in [("Cód. tributação", "#ServicoPrestado_CodigoTributacaoNacional", s["codigo_tributacao_nacional"]),
                              ("Cód. complementar", "#ServicoPrestado_CodigoComplementarMunicipal", s.get("codigo_complementar_municipal") or None),
                              ("NBS", "#ServicoPrestado_CodigoNBS", s["codigo_nbs"]),
                              ("Descrição", "#ServicoPrestado_Descricao", n["descricao"]),
                              ("Informações complementares", "#Complemento_InformacoesComplementares", n.get("info_complementar") or None)]:
            if esp is not None:
                await self.conferir(rot, sel, esp)
        await self.avancar()

    async def passo3_valores(self, n):
        pg, trib = self.pg, n["servico"]["tributacao"]
        await self.digitar("#Valores_ValorServico", n["valor"].replace(".", ""))
        await pg.wait_for_function(
            "v => document.querySelector('#Valores_ValorServico').value === v", arg=n["valor_br"], timeout=T_PORTAL)
        await self.radio("ISSQN.HaRetencao", "1" if trib["iss_retido"] else "0")
        if trib.get("retencoes_federais"):
            raise RuntimeError("Retenções federais ainda não mapeadas — preencher manualmente.")
        if trib.get("pis_cofins_situacao") is not None:
            await self.setsel("TributacaoFederal_PISCofins_SituacaoTributaria", trib["pis_cofins_situacao"])
        if trib.get("pis_cofins_tipo_retencao") is not None:
            await self.setsel("TributacaoFederal_PISCofins_TipoRetencao", trib["pis_cofins_tipo_retencao"])
        aj = pg.locator("input[type=radio][name='ISSQN.HaAjusteValorBC']")  # portal 12/2026: pergunta nova, resposta "Não"
        if await aj.count() and not await pg.evaluate("!!document.querySelector(\"input[type=radio][name='ISSQN.HaAjusteValorBC']:checked\")"):
            await self.radio("ISSQN.HaAjusteValorBC", "0")
        if n.get("mei") and not n.get("aliquota_sn"):
            # MEI: sem alíquota do Simples; "Não informar nenhum valor estimado" (nas notas dele os tributos aproximados saem "-")
            await self.radio("ValorTributos.TipoValorTributos", "3")
        else:
            await self.radio("ValorTributos.TipoValorTributos", "4")
            await self.digitar("#ValorTributos_AliquotaSN", n["aliquota_sn"].replace(".", ","))
        await self.avancar()

    async def conferir_revisao(self, n):
        """Confere a tela de revisão (passo 4) contra a nota. Qualquer divergência impede a emissão."""
        import re
        txt = await self.pg.evaluate("document.body.innerText")
        if "/DPS/EmitirNFSe" not in self.pg.url:
            raise RuntimeError("não está na tela de revisão (Emitir NFS-e)")
        t, s = n["tomador"], n["servico"]
        trib = s["tributacao"]
        plano = re.sub(r"\s+", " ", txt)
        checar = {
            "valor": "Valor da operação/serviço prestado: R$ " + n["valor_br"],
            "valor líquido": "Valor líquido da NFS-e: R$ " + n["valor_br"],
            "prestador": n["prestador"]["cnpj"],
            "data de competência": "Data de Competência: " + n["data_competencia"],
            "IBS/CBS": "Preencher as informações IBS/CBS: " + ("SIM" if trib.get("preencher_ibs_cbs") else "NÃO"),
            "código do serviço": s["codigo_tributacao_nacional"] + ("." + s["codigo_complementar_municipal"] if s.get("codigo_complementar_municipal") else ""),
            "NBS": s["codigo_nbs"],
            "descrição": "Descrição do Serviço/Fornecimento: " + n["descricao"],
            "retenção ISSQN": "Há retenção do ISSQN pelo Tomador ou pelo Intermediário? " + ("Sim" if trib["iss_retido"] else "Não"),
        }
        if trib.get("pis_cofins_situacao") == "0":
            checar["PIS/COFINS 00"] = "Situação Tributária do PIS/COFINS/CSLL: 00 - Nenhum"
        elif str(trib.get("pis_cofins_situacao") or "").isdigit():  # outra situação escolhida para a nota: confere o código
            checar["PIS/COFINS " + str(trib["pis_cofins_situacao"]).zfill(2)] = (
                "Situação Tributária do PIS/COFINS/CSLL: " + str(trib["pis_cofins_situacao"]).zfill(2))
        if trib.get("pis_cofins_tipo_retencao") == "0":
            checar["retenção PIS/COFINS 0"] = "0 - PIS/COFINS/CSLL Não Retidos"
        if t.get("email"):
            checar["e-mail"] = t["email"].lower()
        if s.get("municipio_prestacao"):
            checar["local/incidência"] = "Local de Incidência do ISSQN: " + s["municipio_prestacao"].upper()
        baixo = _sem_acento(plano)  # sem acento: "SAO PAULO" do cadastro × "SÃO PAULO" do portal
        faltando = [k for k, v in checar.items() if (_sem_acento(v) not in baixo)]
        if "local/incidência" in faltando and incidencia_no_tomador(s["codigo_tributacao_nacional"]):
            # exceção do art. 3º da LC 116 (ex.: 17.05): o portal põe a incidência no município do tomador.
            # Aí confere só o local da prestação/fornecimento.
            if local_prestacao_confere(baixo, s["municipio_prestacao"]):
                faltando.remove("local/incidência")
            else:
                faltando[faltando.index("local/incidência")] = "local da prestação"
        doc_t = "" if t.get("nao_identificado") else "".join(ch for ch in (t.get("documento") or t.get("cnpj") or "") if ch.isdigit())
        if doc_t and doc_t not in "".join(ch for ch in plano if ch.isdigit()):
            faltando.append("tomador (CPF/CNPJ)")
        if faltando == ["data de competência"] and n.get("rascunho"):
            raise RuntimeError("o rascunho que já existia no portal é de outro dia (data de competência diferente de "
                               f"{n['data_competencia']}): exclua esse rascunho em 🗂 Cancelar nota e rode de novo")
        if faltando:
            raise RuntimeError(f"A revisão do portal não confere: {faltando}")
        m = re.search(r"Tomador/Adquirente do Serviço\s+(?:CPF|CNPJ):\s*\S+\s+Nome/Razão Social:\s*(.+)", txt)
        if m:
            self.nome_portal = m.group(1).strip()

    async def visualizar(self, chave):
        """Abre Visualizar NFS-e e devolve número da DPS, série e situação."""
        import re
        await self.pg.goto(PORTAL + "/Notas/Visualizar/Index/" + chave, wait_until="domcontentloaded")
        t = await self.pg.evaluate("document.body.innerText")
        g = lambda rot: (re.search(rot + r"\s*\n+\s*(.+)", t) or [None, ""])[1].strip()
        i = t.find("Identificação do DPS")
        dps = re.search(r"Número\s*\n+\s*(\d+)\s*\n+\s*Série\s*\n+\s*(\d+)", t[i:]) if i >= 0 else None
        return {"dps": dps.group(1) if dps else "", "serie": dps.group(2) if dps else "",
                "situacao": g("Situação da NFS-e")}

    async def emitir(self, n, base: Path):
        """Clica em Emitir e captura número/chave. Só chamar após conferir_revisao()."""
        pg = self.pg
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        url = pg.url
        await pg.locator("button:has-text('Emitir NFS-e'), a.btn:has-text('Emitir NFS-e')").last.click(timeout=T_PORTAL)
        await pg.wait_for_url(lambda u: u != url, timeout=120000, wait_until="domcontentloaded")
        texto = await pg.evaluate("document.body.innerText")
        Path(str(base) + "_emitida.txt").write_text(texto, encoding="utf-8")
        import re
        # a chave é lida ANTES do print: se o print falhar, a nota emitida não pode virar "erro" (nem sair do histórico)
        m = re.search(r"Chave de Acesso:\s*([0-9A-Za-z]{50})", texto)
        if not m:
            await self.print_tela(str(base) + "_emitida.png")
            if "gerada com sucesso" in texto.lower() or "/Notas/" in pg.url:
                # a nota SAIU: nunca marcar como erro (o "refazer" emitiria em duplicidade)
                return {"status": "emitida", "numero": "", "chave": "",
                        "alerta": "nota emitida, mas não li a chave na tela: confira em Notas Emitidas e não emita de novo"}
            raise RuntimeError("Emissão sem chave de acesso na tela — verificar no portal ANTES de tentar de novo.")
        chave = m.group(1).upper()
        res = {"status": "emitida", "numero": str(int(chave[23:36])), "chave": chave}
        await self.print_tela(str(base) + "_emitida.png")
        try:  # conferência pós-emissão (Visualizar NFS-e)
            v = await self.visualizar(chave)
            res.update(v)
            if v["situacao"] and not v["situacao"].startswith("100"):
                res["alerta"] = f"situação inesperada: {v['situacao']}"
        except Exception as e:
            res["alerta"] = f"não foi possível conferir em Visualizar: {e}"
        return res

    async def executar(self, n, pasta: Path, emitir=False):
        """Fluxo completo de uma nota. Se n['rascunho'] existir, NÃO cria outra DPS: abre o rascunho
        existente na revisão, confere contra a planilha e (se emitir) emite esse rascunho."""
        t0 = time.time()
        etapa = ""
        self.nome_portal = ""
        self.tentativas, self.avisos_portal = 0, []
        tempos = {}  # segundos de cada etapa (auditoria: onde o tempo vai)
        pasta.mkdir(parents=True, exist_ok=True)
        base = pasta / (n.get("arquivo") or f"{n.get('competencia', '').replace('/', '-')}_{n.get('recorrente', 'nota')}")
        try:
            if n.get("rascunho"):
                etapa = "4 Revisão (rascunho existente)"
                if self.on_etapa:
                    await self.on_etapa(etapa)
                te = time.time()
                await self.pg.goto(PORTAL + "/DPS/EmitirNFSe?idr=" + n["rascunho"]["idr"], wait_until="domcontentloaded")
                if "Login" in self.pg.url:
                    raise SessaoExpirada("Sessão do portal expirada — é preciso fazer login de novo.")
                await self.conferir_revisao(n)
                tempos["4 Revisão"] = round(time.time() - te, 1)
                res = {"status": "rascunho existente conferido (não emitido)"}
            else:
                for etapa, fn in [("1 Pessoas", self.passo1_pessoas), ("2 Serviço", self.passo2_servico),
                                  ("3 Valores", self.passo3_valores), ("4 Revisão", self.conferir_revisao)]:
                    te = time.time()
                    for tentativa in range(TENTATIVAS + 1):
                        if self.on_etapa:
                            await self.on_etapa(etapa + (f" (nova tentativa {tentativa})" if tentativa else ""))
                        try:
                            await fn(n)
                            break
                        except SessaoExpirada:
                            raise
                        except Exception as e:
                            msg = await self.mensagem_portal()
                            # só tenta de novo quando o PORTAL avisou um problema (instabilidade) e antes da revisão
                            if not msg or etapa.startswith("4") or tentativa == TENTATIVAS:
                                if msg:
                                    raise RuntimeError(f"o portal respondeu: {msg}") from e
                                raise
                            self.tentativas += 1
                            self.avisos_portal.append(msg)
                            await asyncio.sleep(2 + 3 * tentativa)
                            if not etapa.startswith("1"):  # mesma DPS (mesmo idr): recarrega a etapa, não cria outra
                                await self.pg.reload(wait_until="domcontentloaded")
                                if "Login" in self.pg.url:
                                    raise SessaoExpirada("Sessão do portal expirada — é preciso fazer login de novo.")
                    tempos[etapa] = round(time.time() - te, 1)
                res = {"status": "rascunho salvo (não emitido)"}
            if emitir:
                etapa = "5 Emitir"
                if self.on_etapa:
                    await self.on_etapa(etapa)
                te = time.time()
                res = await self.emitir(n, base)
                tempos["5 Emitir"] = round(time.time() - te, 1)
        except SessaoExpirada:
            raise
        except Exception as e:
            await self.print_tela(str(base) + "_erro.png")
            res = {"status": f"ERRO: {str(e)[:200]}"}
        if self.tentativas and not res["status"].startswith("ERRO"):
            res["status"] += f" · {self.tentativas} nova(s) tentativa(s) por instabilidade do portal"
        res.update({"etapa": etapa, "segundos": round(time.time() - t0, 1), "valor": n["valor_br"],
                    "nome_portal": self.nome_portal, "tentativas": self.tentativas, "avisos_portal": self.avisos_portal,
                    "tempos": tempos})
        return res



# =====================================================================================================================
# Modelos de emissão (1.4.13): o Espartano aprende, por empresa e por código de serviço, como as notas são preenchidas
# (código nacional, complementar municipal, NBS, local, ISS retido, PIS/COFINS, descrição padrão) e a alíquota do
# Simples do mês. Fontes: XML das notas (app Baixar NFS-e, pasta notas\ ou XML importado pela pessoa) e a tela
# Visualizar do portal. Fica só neste computador (dados\modelos.json). Nada vai para a nuvem.
# =====================================================================================================================
_MOD_TRAVA = threading.RLock()
UF_IBGE = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI",
           "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG", "32": "ES",
           "33": "RJ", "35": "SP", "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}
CAMPOS_MODELO = ("complementar", "nbs", "municipio", "iss_retido", "pis_cofins")  # os que, se mudarem, viram pergunta
REPLICAVEIS = ("municipio", "iss_retido", "pis_cofins")  # valem para todos os códigos da empresa
MESES_PT = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
            "novembro", "dezembro"]
APRENDER_ESTADO = {"rodando": False, "atual": "", "etapa": "", "feitas": 0, "total": 0, "resumo": {}, "mensagem": ""}


def _arq_modelos():
    return DADOS / "modelos.json"


def modelos_todos():
    return _ler(_arq_modelos(), {})


def modelo_empresa(cnpj):
    m = modelos_todos().get(so_digitos(cnpj)) or {}
    m.setdefault("codigos", {})
    return m


def _modelo_gravar(cnpj, m):
    with _MOD_TRAVA:
        t = modelos_todos()
        m["atualizado"] = time.strftime("%d/%m/%Y %H:%M")
        t[so_digitos(cnpj)] = m
        _gravar(_arq_modelos(), t)


def _cod6(v):
    d = so_digitos(v)[:6]
    return d if len(d) == 6 else ""


def _cod_fmt(d):
    return f"{d[:2]}.{d[2:4]}.{d[4:6]}" if len(d) == 6 else d


def _mes_iso(data):
    """'2026-12-19', '19/12/2026', '12/2026' -> '2026-12'."""
    s = str(data or "")
    m = re.match(r"^(\d{4})-(\d{2})", s) or None
    if m:
        return f"{m[1]}-{m[2]}"
    m = re.search(r"(\d{2})/(\d{4})", s)
    return f"{m[2]}-{m[1]}" if m else ""


def _desc_modelo(desc, mes):
    """Troca o mês/ano da nota por marcadores, para a descrição padrão servir em qualquer mês."""
    if not desc or not mes:
        return desc or ""
    a, m = mes.split("-")
    nome = MESES_PT[int(m) - 1]
    s = re.sub(rf"\b{m}/{a}\b", "{MM/AAAA}", desc)
    s = re.sub(rf"\b{m}/{a[2:]}\b", "{MM/AA}", s)
    s = re.sub(rf"(?i)\b{nome}\s*(de\s*|/\s*)?{a}\b", lambda x: "{mes}" + (x[1] or " ") + "{AAAA}", s)
    return s


def descricao_do_mes(modelo_desc, competencia):
    """Descrição padrão com o mês da competência (AAAA-MM-DD, DD/MM/AAAA ou MM/AAAA)."""
    mes = _mes_iso(competencia) or time.strftime("%Y-%m")
    a, m = mes.split("-")
    return (modelo_desc or "").replace("{MM/AAAA}", f"{m}/{a}").replace("{MM/AA}", f"{m}/{a[2:]}") \
        .replace("{mes}", MESES_PT[int(m) - 1]).replace("{AAAA}", a)


def _xml_seguro(conteudo):
    if isinstance(conteudo, bytes):
        conteudo = conteudo.decode("utf-8", errors="ignore")
    if len(conteudo) > 2_000_000 or re.search(r"<!(DOCTYPE|ENTITY)", conteudo, re.I):
        raise ValueError("XML recusado (grande demais ou com DOCTYPE/ENTITY).")
    import xml.etree.ElementTree as ET
    return ET.fromstring(conteudo.strip().lstrip("\ufeff"))


def nota_de_xml(conteudo):
    """Lê o XML de uma NFS-e do padrão nacional e devolve os campos de preenchimento (sem dados do tomador)."""
    raiz = _xml_seguro(conteudo)
    idx = {}
    for el in raiz.iter():
        idx.setdefault(el.tag.rsplit("}", 1)[-1], []).append(el)

    def t(nome, dentro=None):
        base = idx.get(dentro, [None])[0] if dentro else None
        if dentro and base is None:
            return ""
        for el in (base.iter() if base is not None else idx.get(nome, [])):
            if el.tag.rsplit("}", 1)[-1] == nome and (el.text or "").strip():
                return el.text.strip()
        return ""
    chave = ""
    for el in idx.get("infNFSe", []):
        chave = so_chave(el.get("Id") or "")
    emit = t("CNPJ", "emit") or t("CNPJ", "prest") or t("CPF", "emit") or (chave[9:23] if len(chave) == 50 else "")
    cod = _cod6(t("cTribNac"))
    if not cod:
        raise ValueError("Este XML não parece uma NFS-e do padrão nacional (sem código de tributação nacional).")
    cloc = so_digitos(t("cLocPrestacao"))
    xloc = t("xLocPrestacao")
    municipio = f"{xloc}/{UF_IBGE.get(cloc[:2], '')}".strip("/") if xloc else ""
    ret = t("tpRetISSQN")
    aliq = t("pTotTribSN")
    op = t("opSimpNac")
    regime = {"1": "Lucro Presumido / Real", "2": "MEI", "3": "Simples Nacional"}.get(op, "")
    return {"cnpj": so_digitos(emit), "chave": chave, "numero": t("nNFSe") or (str(int(chave[23:36])) if len(chave) == 50 else ""),
            "mes": _mes_iso(t("dCompet")), "servico": _cod_fmt(cod), "complementar": so_digitos(t("cTribMun"))[:3],
            "nbs": so_digitos(t("cNBS")), "municipio": municipio, "descricao": t("xDescServ"),
            "info_complementar": t("xInfComp"), "iss_retido": "sim" if ret in ("2", "3") else "não",
            "pis_cofins": so_digitos(t("CST", "piscofins")).zfill(2) if t("CST", "piscofins") else "00",
            "aliquota_sn": aliq.replace(".", ",") if aliq else "", "regime": regime, "fonte": "XML"}


def nota_de_tela(texto, chave=""):
    """Lê a tela Visualizar NFS-e do portal (rótulo e valor em linhas seguidas ou com dois-pontos)."""
    def g(*rotulos):
        for rot in rotulos:
            m = re.search(re.escape(rot) + r"\s*:?\s*\n?\s*([^\n]+)", texto, re.I)
            if m and m.group(1).strip():
                return m.group(1).strip()
        return ""
    cod = _cod6((re.search(r"Tributa\w+ Nacional[^\n]*\n?\s*[^\d]{0,40}(\d{2}\.\d{2}\.\d{2})", texto, re.I) or [None, ""])[1]
                or (re.search(r"\b(\d{2}\.\d{2}\.\d{2})\b", texto) or [None, ""])[1])
    if not cod:
        return None
    ret = g("Há retenção do ISSQN pelo Tomador ou pelo Intermediário?", "Retenção do ISSQN", "ISSQN Retido", "Tipo de Retenção do ISSQN")
    aliq = (g("Alíquota do Simples Nacional", "Alíquota SN", "Percentual Total de Tributos SN")
            or (re.search(r"Simples Nacional[^\n]{0,80}?(\d{1,2}[,.]\d{2})\s*%", texto) or [None, ""])[1])
    loc = g("Local da Prestação", "Município de Prestação", "Local de Prestação")
    loc = re.sub(r"\s*-\s*([A-Z]{2})$", r"/\1", re.sub(r"^\d{7}\s*-\s*", "", loc))
    mes = _mes_iso(g("Data de Competência", "Competência"))
    return {"cnpj": chave[9:23] if len(chave) == 50 else "", "chave": chave,
            "numero": str(int(chave[23:36])) if len(chave) == 50 else "", "mes": mes, "servico": _cod_fmt(cod),
            "complementar": so_digitos(g("Código Complementar Municipal", "Código de Tributação Municipal"))[:3],
            "nbs": so_digitos(g("Código NBS", "NBS"))[:9],
            "municipio": loc, "descricao": g("Descrição do Serviço/Fornecimento", "Descrição do Serviço"),
            "info_complementar": "", "iss_retido": "sim" if re.search(r"\b(sim|retido)\b", ret, re.I) and not re.search(r"\bnão\b", ret, re.I) else "não",
            "pis_cofins": (re.search(r"(\d{2})\s*-", g("Situação Tributária do PIS/COFINS/CSLL", "Situação Tributária do PIS/COFINS")) or [None, "00"])[1],
            "aliquota_sn": (re.search(r"\d{1,2}[,.]\d{2}", aliq) or [""])[0].replace(".", ","), "fonte": "portal",
            "regime": "MEI" if re.search(r"Microempreendedor Individual|\bMEI\b", texto) else
                      ("Simples Nacional" if re.search(r"Optante[^\n]{0,40}Simples Nacional", texto, re.I) else "")}


def _campos_da_nota(n):
    c = {k: n.get(k) or "" for k in ("servico",) + CAMPOS_MODELO}
    c["descricao"] = _desc_modelo(n.get("descricao") or "", n.get("mes") or "")
    c["info_complementar"] = n.get("info_complementar") or ""
    return c


def aprender_notas(cnpj, notas, fonte, continuo=False):
    """Junta as notas no modelo da empresa. Inicial: a nota mais recente de cada código vira o padrão.
    Contínuo (virada do mês, emissão, leitura nova): o que mudar em relação ao padrão vira pergunta (pendente)."""
    cnpj = so_digitos(cnpj)
    with _MOD_TRAVA:
        m = modelo_empresa(cnpj)
        lidas, ign = set(m.get("lidas", [])), set(m.get("ignoradas", []))
        pend = m.setdefault("pendentes", [])
        novos, atualizados, perguntas = [], [], 0
        for n in sorted((x for x in notas if x and (not x.get("cnpj") or x["cnpj"] == cnpj)), key=lambda x: x.get("mes") or ""):
            if n.get("chave") and (n["chave"] in lidas or n["chave"] in ign):
                continue
            cod = _cod6(n.get("servico"))
            if not cod:
                continue
            c = _campos_da_nota(n)
            atual = m["codigos"].get(cod)
            if n.get("aliquota_sn"):
                m.setdefault("aliquotas", {})[n.get("mes") or "?"] = n["aliquota_sn"]
            if n.get("regime"):
                m.setdefault("regimes", {})[n["regime"]] = int(m.get("regimes", {}).get(n["regime"]) or 0) + 1
            if not atual:
                m["codigos"][cod] = {**c, "n": 1, "ultimo_mes": n.get("mes") or "", "origem": fonte}
                novos.append(_cod_fmt(cod))
            else:
                mun_n = _sem_acento(c.get("municipio") or "")
                comps = atual.get("complementares") or {}
                ref = dict(atual)
                if mun_n and mun_n in comps and mun_n != _sem_acento(atual.get("municipio") or ""):
                    ref.update(complementar=comps[mun_n], municipio=c.get("municipio"))  # outro município: compara com o dele
                difs = {k: [ref.get(k) or "", c[k]] for k in CAMPOS_MODELO
                        if c.get(k) and so_digitos(c[k]) != so_digitos(ref.get(k) or "") and _sem_acento(c[k]) != _sem_acento(ref.get(k) or "")}
                if difs and (continuo or atual.get("origem") == "manual"):
                    if not any(p.get("chave") == n.get("chave") and p.get("codigo") == cod for p in pend):
                        pend.append({"id": secrets.token_hex(4), "codigo": cod, "chave": n.get("chave") or "",
                                     "numero": n.get("numero") or "", "mes": n.get("mes") or "", "difs": difs,
                                     "descricao": c["descricao"], "fonte": fonte})
                        perguntas += 1
                elif (n.get("mes") or "") >= (atual.get("ultimo_mes") or ""):
                    # a nota mais recente manda: local e complementar andam juntos (vazio também vale)
                    atual.update({k: v for k, v in c.items() if k in CAMPOS_MODELO and (v or k == "complementar")})
                if c["descricao"] and (n.get("mes") or "") >= (atual.get("ultimo_mes") or ""):
                    atual["descricao"] = c["descricao"]
                    atual["info_complementar"] = c["info_complementar"] or atual.get("info_complementar", "")
                atual["n"] = int(atual.get("n") or 0) + 1
                atual["ultimo_mes"] = max(atual.get("ultimo_mes") or "", n.get("mes") or "")
                atualizados.append(_cod_fmt(cod))
            mun = _sem_acento(c.get("municipio") or "")
            if mun:
                m["codigos"][cod].setdefault("complementares", {})[mun] = c.get("complementar") or ""
            if n.get("regime") and n.get("mes"):
                m.setdefault("regimes_mes", {})[n["mes"]] = n["regime"]
            if n.get("chave"):
                lidas.add(n["chave"])
        al = m.get("aliquotas") or {}
        if al:
            mes = max(k for k in al if k != "?") if any(k != "?" for k in al) else "?"
            if not (m.get("aliquota_sn") or {}).get("manual_mes", "") > mes:
                m["aliquota_sn"] = {"valor": al[mes], "mes": mes, "fonte": fonte}
        m["lidas"] = sorted(lidas)[-1500:]
        if not continuo:
            m["versao_modelo"] = MODELO_VERSAO
        m.setdefault("fontes", [])
        if fonte not in m["fontes"]:
            m["fontes"].append(fonte)
        _modelo_gravar(cnpj, m)
    return {"novos": sorted(set(novos)), "atualizados": sorted(set(atualizados) - set(novos)), "perguntas": perguntas,
            "notas": len(notas), "aliquota_sn": m.get("aliquota_sn")}


def xmls_locais(cnpj, desde_mtime=0, limite=400):
    """XMLs das notas EMITIDAS por esta empresa: app Baixar NFS-e (pelo CNPJ dentro da chave) e pasta notas\\."""
    cnpj = so_digitos(cnpj)
    achados = []
    raiz = BAIXAR_APP_DIR / "XML"
    if raiz.exists():
        achados += [p for p in raiz.glob(f"*/*/*/Emitidas/*{cnpj}*.xml") if so_chave(p.stem)[9:23] == cnpj]
    try:
        achados += list((pasta_empresa(empresa(cnpj)) / "notas").glob("*.xml"))
    except KeyError:
        pass
    achados = [p for p in achados if p.stat().st_mtime > desde_mtime]
    return sorted(achados, key=lambda p: p.stat().st_mtime)[-limite:]


def aprender_de_xmls(cnpj, continuo=False):
    cnpj = so_digitos(cnpj)
    m = modelo_empresa(cnpj)
    desde = float(m.get("xml_mtime") or 0) if continuo else 0
    arqs = xmls_locais(cnpj, desde)
    notas = []
    for p in arqs:
        try:
            n = nota_de_xml(p.read_bytes())
            if n["cnpj"] == cnpj:
                notas.append(n)
        except Exception:
            continue
    r = aprender_notas(cnpj, notas, "XML (app Baixar NFS-e / notas)", continuo=continuo)
    if arqs:
        m = modelo_empresa(cnpj)
        m["xml_mtime"] = max(p.stat().st_mtime for p in arqs)
        _modelo_gravar(cnpj, m)
    return r


async def _ler_portal_notas(e, maximo=12):
    """Só lendo: lista Notas Emitidas e abre Visualizar das mais recentes."""
    from playwright.async_api import async_playwright
    notas = []
    async with async_playwright() as p:
        pg = await _pagina_portal(p)
        linhas = []
        for k in (1, 2):
            await pg.goto(f"{PORTAL}/Notas/Emitidas" + (f"?pg={k}" if k > 1 else ""), wait_until="domcontentloaded")
            if "Login" in pg.url:
                raise SessaoExpirada("Sessão do portal expirada.")
            ls = await pg.evaluate(JS_EMITIDAS)
            linhas += ls
            if len(ls) < 15:
                break
        chaves = [x["chave"] for x in linhas if len(x.get("chave") or "") == 50 and x["chave"][9:23] == e["cnpj"]
                  and (x.get("situacao") or "P100_GERADA") == "P100_GERADA"][:maximo]
        for ch in chaves:
            APRENDER_ESTADO["etapa"] = f"lendo a nota nº {int(ch[23:36])} no portal"
            await pg.goto(PORTAL + "/Notas/Visualizar/Index/" + ch, wait_until="domcontentloaded")
            n = nota_de_tela(await pg.evaluate("document.body.innerText"), ch)
            if n:
                notas.append(n)
    return notas


def aprender_empresas(cnpjs, portal=True):
    """Aprendizado inicial: para cada empresa, primeiro os XMLs (sem portal); se não houver, o portal (login e leitura)."""
    if APRENDER_ESTADO["rodando"]:
        raise ValueError("O aprendizado já está rodando.")
    livre_para("aprender os modelos")
    cnpjs = [so_digitos(c) for c in cnpjs if so_digitos(c) in empresas()]
    APRENDER_ESTADO.update(rodando=True, feitas=0, total=len(cnpjs), resumo={}, mensagem="", atual="", etapa="")

    def rodar():
        try:
            for c in cnpjs:
                e = empresa(c)
                APRENDER_ESTADO.update(atual=e.get("fantasia") or e.get("razao") or doc_fmt(c), etapa="lendo os XMLs")
                r = aprender_de_xmls(c)
                fonte = "XML"
                if not r["notas"] and portal and e["via"] in ("certificado", "procuracao"):
                    fonte = "portal"
                    APRENDER_ESTADO["etapa"] = "entrando no portal"
                    lg = fazer_login(c, "espartano", origem="aprendizado")
                    if lg.get("ok"):
                        ESTADO["cnpj"] = c
                        try:
                            r = aprender_notas(c, asyncio.run(_ler_portal_notas(e)), "portal (tela Visualizar)")
                        except Exception as ex:
                            r = {"erro": str(ex)[:200], "notas": 0}
                    else:
                        r = {"erro": lg.get("erro") or "login não confirmado", "notas": 0}
                r["fonte"] = fonte
                APRENDER_ESTADO["resumo"][c] = r
                APRENDER_ESTADO["feitas"] += 1
                comunicar(e, NOME, f"Aprendi os modelos de emissão ({fonte}): {r.get('notas', 0)} nota(s) lida(s), "
                                   f"códigos {', '.join(r.get('novos', []) + r.get('atualizados', [])) or '—'}"
                                   + (f" · {r['erro']}" if r.get("erro") else ""))
        finally:
            APRENDER_ESTADO.update(rodando=False, atual="", etapa="",
                                   mensagem=f"Aprendizado concluído: {APRENDER_ESTADO['feitas']} empresa(s).")
            c = _ler(CONFIG, {})
            c["aprender_perguntado"] = VERSAO
            _gravar(CONFIG, c)
    threading.Thread(target=rodar, daemon=True).start()
    return {"ok": True, "total": len(cnpjs)}


def aprender_da_ficha(cnpj, ficha, res):
    """Depois de uma emissão de verdade pelo Espartano: o que fugir do padrão vira pergunta; código novo vira modelo."""
    n = {"cnpj": so_digitos(cnpj), "chave": res.get("chave") or "", "numero": str(res.get("numero") or ""),
         "mes": _mes_iso(ficha.get("competencia")), "servico": ficha.get("servico"), "complementar": ficha.get("complementar"),
         "nbs": ficha.get("nbs"), "municipio": ficha.get("municipio_prestacao"), "descricao": ficha.get("descricao"),
         "info_complementar": ficha.get("info_complementar"), "iss_retido": ficha.get("iss_retido") or "não",
         "pis_cofins": "00", "aliquota_sn": ficha.get("aliquota_iss") or ""}
    return aprender_notas(cnpj, [n], "emitida pelo Espartano", continuo=True)


def modelos_loop():
    """De hora em hora (e logo ao abrir): lê os XMLs novos do app Baixar NFS-e. Na virada do mês, o que vier fora do
    padrão aparece como pergunta na tela."""
    try:
        migrar_modelos()  # só lê XMLs do disco: rápido, sem portal
    except Exception as erro:
        print("Migração dos modelos:", erro)
    time.sleep(120)  # não disputa com o primeiro login
    while True:
        try:
            if (BAIXAR_APP_DIR / "XML").exists() and not APRENDER_ESTADO["rodando"] and not ocupado()["ocupado"]:
                for c in list(modelos_todos()):
                    if c in empresas():
                        aprender_de_xmls(c, continuo=True)
        except Exception as erro:
            print("Modelos:", erro)
        time.sleep(3600)


def modelos_pendentes():
    out = []
    for c, m in modelos_todos().items():
        try:
            nome = (lambda e: e.get("fantasia") or e.get("razao") or doc_fmt(c))(empresa(c))
        except KeyError:
            continue
        for p in m.get("pendentes", []):
            out.append({**p, "cnpj": c, "empresa": nome, "servico": _cod_fmt(p["codigo"])})
    return out


def modelo_decidir(cnpj, ident, acao):
    """acao = absorver (a nota vira o padrão do código) ou errada (ignora a nota)."""
    with _MOD_TRAVA:
        m = modelo_empresa(cnpj)
        p = next((x for x in m.get("pendentes", []) if x["id"] == ident), None)
        if not p:
            raise ValueError("Essa pergunta já foi respondida.")
        if acao == "absorver":
            alvo = m["codigos"].setdefault(p["codigo"], {"servico": _cod_fmt(p["codigo"]), "n": 0})
            alvo.update({k: v[1] for k, v in p["difs"].items()})
            if p.get("descricao"):
                alvo["descricao"] = p["descricao"]
            alvo["origem"] = "absorvido"
        elif acao == "errada":
            if p.get("chave"):
                m.setdefault("ignoradas", []).append(p["chave"])
        else:
            raise ValueError("Escolha: absorver o padrão novo ou foi emitida errada.")
        m["pendentes"] = [x for x in m["pendentes"] if x["id"] != ident]
        _modelo_gravar(cnpj, m)
    return {"ok": True}


def modelo_salvar(cnpj, aliquota="", codigos=None, remover=None):
    """Parâmetros pela pessoa: alíquota do Simples do mês e campos de cada código."""
    e = empresa(cnpj)
    with _MOD_TRAVA:
        m = modelo_empresa(e["cnpj"])
        if aliquota:
            if regime_de(e) != "Simples Nacional":
                raise ValueError(f"Esta empresa é {regime_de(e) or 'de regime não informado'}: não tem alíquota do Simples.")
            v = _valor_br(aliquota) if _num_br(aliquota) else ""
            if not v or not 0 < _num_br(aliquota) < 34:
                raise ValueError("Alíquota do Simples inválida (use, por exemplo, 6,00).")
            mes = time.strftime("%Y-%m")
            m["aliquota_sn"] = {"valor": v, "mes": mes, "fonte": "manual", "manual_mes": mes}
            m.setdefault("aliquotas", {})[mes] = v
        for cod, campos in (codigos or {}).items():
            d = _cod6(cod)
            if not d:
                raise ValueError(f"Código de serviço inválido: {cod}")
            alvo = m["codigos"].setdefault(d, {"servico": _cod_fmt(d), "n": 0, "ultimo_mes": ""})
            for k in CAMPOS_MODELO + ("descricao", "info_complementar"):
                if k in campos:
                    alvo[k] = str(campos[k] or "").strip()
            alvo["servico"] = _cod_fmt(d)
            alvo["origem"] = "manual"
        for cod in remover or []:
            m["codigos"].pop(_cod6(cod), None)
        _modelo_gravar(e["cnpj"], m)
    return {"ok": True, "modelo": modelo_empresa(e["cnpj"])}


def modelo_importar_xml(cnpj, conteudo):
    """A pessoa sobe o XML da última nota: o código dela vira o padrão. Devolve os outros códigos para perguntar se
    replica o que vale para todos (local, ISS retido, PIS/COFINS)."""
    e = empresa(cnpj)
    n = nota_de_xml(conteudo)
    if n["cnpj"] and n["cnpj"] != e["cnpj"]:
        raise ValueError(f"Este XML é de outra empresa ({doc_fmt(n['cnpj'])}).")
    cod = _cod6(n["servico"])
    with _MOD_TRAVA:
        m = modelo_empresa(e["cnpj"])
        c = _campos_da_nota(n)
        m["codigos"][cod] = {**m["codigos"].get(cod, {}), **{k: v for k, v in c.items() if v or k in CAMPOS_MODELO},
                             "n": int(m["codigos"].get(cod, {}).get("n") or 0) + 1, "ultimo_mes": n["mes"], "origem": "XML importado"}
        if n["aliquota_sn"]:
            m.setdefault("aliquotas", {})[n["mes"] or time.strftime("%Y-%m")] = n["aliquota_sn"]
            if (n["mes"] or "") >= (m.get("aliquota_sn") or {}).get("mes", ""):
                m["aliquota_sn"] = {"valor": n["aliquota_sn"], "mes": n["mes"], "fonte": "XML importado"}
        if n["chave"]:
            m["lidas"] = sorted(set(m.get("lidas", [])) | {n["chave"]})[-1500:]
        _modelo_gravar(e["cnpj"], m)
    outros = [{"codigo": _cod_fmt(k), "difs": {f: [v.get(f) or "", c.get(f) or ""] for f in REPLICAVEIS if (v.get(f) or "") != (c.get(f) or "")}}
              for k, v in m["codigos"].items() if k != cod]
    return {"ok": True, "codigo": _cod_fmt(cod), "nota": {k: n[k] for k in ("numero", "mes", "aliquota_sn")},
            "campos": {k: c.get(k) for k in ("complementar", "nbs", "municipio", "iss_retido", "pis_cofins", "descricao")},
            "outros": [o for o in outros if o["difs"]]}


def modelo_refazer(cnpj):
    """Apaga o que foi aprendido desta empresa (os outros ficam) para aprender de novo."""
    e = empresa(cnpj)
    with _MOD_TRAVA:
        t = modelos_todos()
        t.pop(e["cnpj"], None)
        _gravar(_arq_modelos(), t)
    return aprender_empresas([e["cnpj"]], portal=True)


def aliquotas_por_empresa():
    """Visão geral: a alíquota do Simples é de cada empresa (aprendida das notas dela, do mês dela)."""
    out, mods = [], modelos_todos()
    for c, e in empresas().items():
        reg = regime_de(e) or "não informado"
        al = (mods.get(c) or {}).get("aliquota_sn") or {}
        out.append({"cnpj": c, "empresa": e.get("fantasia") or e.get("razao") or doc_fmt(c), "regime": reg,
                    "confirmado": bool(e.get("regime_confirmado")),
                    "aliquota": al.get("valor", "") if reg == "Simples Nacional" else "",
                    "mes": al.get("mes", "") if reg == "Simples Nacional" else "", "fonte": al.get("fonte", "") if reg == "Simples Nacional" else "",
                    "nota": "" if reg == "Simples Nacional" else ("MEI: sem alíquota (ISS fixo no DAS)" if reg == "MEI" else
                            "Fora do Simples: outro tipo de emissão (sem alíquota do Simples)")})
    return sorted(out, key=lambda x: _sem_acento(x["empresa"]))


def modelo_replicar(cnpj, de, para):
    e = empresa(cnpj)
    with _MOD_TRAVA:
        m = modelo_empresa(e["cnpj"])
        orig = m["codigos"].get(_cod6(de))
        if not orig:
            raise ValueError("Código de origem sem modelo.")
        for cod in para or []:
            alvo = m["codigos"].get(_cod6(cod))
            if alvo:
                alvo.update({k: orig.get(k) or "" for k in REPLICAVEIS})
        _modelo_gravar(e["cnpj"], m)
    return {"ok": True}


def _meses_entre(a, b):
    try:
        return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])
    except Exception:
        return 0


def opcoes_modelos(e):
    """Opções clicáveis da ficha: os códigos aprendidos (com todos os campos) e os permitidos pelo CNAE que a empresa
    nunca emitiu (só código e NBS sugerido)."""
    m = modelo_empresa(e["cnpj"])
    lista = []
    rn = regime_pelas_notas(m) or {}
    mais_novo = max([v.get("ultimo_mes") or "" for v in m["codigos"].values()] or [""])

    def antigo(v):
        um = v.get("ultimo_mes") or ""
        if rn.get("antes") and um and um <= rn.get("ate", ""):
            return f"da época de {rn['antes']} (até {um})"
        if um and mais_novo and _meses_entre(um, mais_novo) > 6:
            return f"sem uso desde {um}"
        return ""
    for d, v in sorted(m["codigos"].items(), key=lambda kv: (kv[1].get("ultimo_mes") or "", int(kv[1].get("n") or 0)), reverse=True):
        lista.append({"codigo": _cod_fmt(d), "nome": LC116.get(d[:2], ""), "tipo": "aprendido", "n": v.get("n", 0),
                      "ultimo_mes": v.get("ultimo_mes", ""), "origem": v.get("origem", ""), "antigo": antigo(v),
                      "campos": {"servico": _cod_fmt(d), "complementar": v.get("complementar", ""), "nbs": v.get("nbs", ""),
                                 "municipio_prestacao": v.get("municipio", ""), "iss_retido": v.get("iss_retido") or "não",
                                 "descricao": v.get("descricao", ""), "info_complementar": v.get("info_complementar", "")}})
    ja = {so_digitos(x["codigo"])[:4] for x in lista}
    for c in [so_digitos(x.split(" ")[0]).zfill(7) for x in cnaes_de(e)]:
        subs, nbs = REF_CNAE.get(c, ([], ""))
        for s in subs:
            if s not in ja:
                ja.add(s)
                lista.append({"codigo": f"{s[:2]}.{s[2:]}.01", "nome": LC116.get(s[:2], ""), "tipo": "permitido", "n": 0,
                              "campos": {"servico": f"{s[:2]}.{s[2:]}.01", "nbs": nbs if nbs and s == subs[0] else ""}})
    al = (m.get("aliquota_sn") or {}) if regime_de(e) == "Simples Nacional" else {}
    return {"modelos": lista, "aliquota_sn": al.get("valor", ""), "aliquota_mes": al.get("mes", ""),
            "aliquota_fonte": al.get("fonte", ""), "aliquotas": (m.get("aliquotas") or {}) if al else {},
            "pendentes": len(m.get("pendentes", [])), "aprendido": bool(m["codigos"])}


def completar_ficha(e, ficha):
    """Preenche o que ficou em branco com o modelo do código (e a alíquota do mês). Devolve os campos preenchidos."""
    m = modelo_empresa(e["cnpj"])
    usados = []
    v = m["codigos"].get(_cod6(ficha.get("servico")))
    if v:
        mun = _sem_acento(ficha.get("municipio_prestacao") or "")
        if mun and mun != _sem_acento(v.get("municipio") or "") and not ficha.get("complementar"):
            comp = (v.get("complementares") or {}).get(mun, "")  # complementar é de cada município
            if comp:
                ficha["complementar"] = comp
                usados.append("complementar")
            v = {**v, "complementar": ""}
        for k_f, k_m in (("complementar", "complementar"), ("nbs", "nbs"), ("municipio_prestacao", "municipio")):
            if not ficha.get(k_f) and v.get(k_m):
                ficha[k_f] = v[k_m]
                usados.append({"complementar": "complementar", "nbs": "NBS", "municipio_prestacao": "local"}[k_f])
        if not ficha.get("descricao") and v.get("descricao"):
            ficha["descricao"] = descricao_do_mes(v["descricao"], ficha.get("competencia"))
            usados.append("descrição")
    al = (m.get("aliquota_sn") or {}).get("valor")
    if not ficha.get("aliquota_iss") and al and regime_de(e) == "Simples Nacional":
        ficha["aliquota_iss"] = al
        usados.append("alíquota do Simples")
    return usados


# ---------- base do que cada CNAE recomenda (não bloqueia: só recomenda e avisa) ----------
def recomendacao_servico(e, codigo):
    """'recomendado' (histórico/modelo ou combina com o CNAE) ou 'fora' (com o motivo). Nunca bloqueia: a pessoa decide."""
    d = _cod6(codigo)
    if not d:
        return {"status": "?", "motivo": ""}
    m = modelo_empresa(e["cnpj"])
    hist = _historico(e)
    if d in m["codigos"] or _cod_fmt(d) in hist:
        return {"status": "recomendado", "motivo": "já emitido por esta empresa"}
    cn7 = [so_digitos(x.split(" ")[0]).zfill(7) for x in cnaes_de(e)]
    if not cn7:
        return {"status": "?", "motivo": "CNAE da empresa ainda não lido"}
    reg = REGULAMENTADOS.get(d[:4]) or REGULAMENTADOS.get(d[:2])
    if reg and not any(c.startswith(pre) for c in cn7 for pre in reg[1]):
        return {"status": "fora", "motivo": f"atividade regulamentada ({reg[0]}) e a empresa não tem CNAE desse ramo"}
    if compatibilidade(e, d) != "compatível":
        return {"status": "fora", "motivo": f"o item {d[:2]} ({LC116.get(d[:2], '?')}) não combina com o CNAE da empresa"}
    return {"status": "recomendado", "motivo": "combina com o CNAE"}


def base_cnae(e):
    """O que o CNAE da empresa recomenda emitir, com as barreiras do regime (fica em dados\\cnae_servicos.json)."""
    regime = regime_de(e) or "não informado"
    out = {}
    for x in cnaes_de(e):
        c = so_digitos(x.split(" ")[0]).zfill(7)
        itens = [{"item": it, "nome": LC116[it]} for it, divs in ITEM_CNAE.items() if c[:2] in divs and it in LC116]
        subs, nbs = REF_CNAE.get(c, ([], ""))
        barreiras = [f"{v[0]}: só com CNAE do ramo" for k, v in REGULAMENTADOS.items() if not any(c.startswith(p) for p in v[1])]
        if regime == "MEI":
            barreiras.append("MEI: só as ocupações permitidas ao MEI; ISS fixo no DAS (sem alíquota e sem retenção)")
        elif regime == "Simples Nacional":
            barreiras.append("Simples: informar a alíquota do mês; IBS/CBS = Não em 2026")
        out[c] = {"descricao": x, "itens": itens, "subitens": [f"{s[:2]}.{s[2:]}" for s in subs], "nbs_sugerido": nbs,
                  "barreiras": barreiras}
    return {"regime": regime, "cnaes": out}


def gerar_base_cnae():
    base = {}
    for c, e in empresas().items():
        try:
            base[c] = base_cnae(e)
        except Exception:
            continue
    _gravar(DADOS / "cnae_servicos.json", base)
    return base


AVISO_FORA = ("⚠️ Serviço NÃO recomendado: está fora do que o CNAE da empresa permite (e não aparece no histórico). "
              "O portal deixa emitir e você pode seguir, mas o Espartano não se responsabiliza por essa emissão. "
              "Só siga se tiver certeza.")
AVISO_RESPONSABILIDADE = ("O Espartano só executa o que foi preenchido. A conferência dos dados (tomador, serviço, valor, "
                          "tributos) e a decisão de emitir são de quem dá o comando. O Espartano não se responsabiliza "
                          "pela emissão.")


# =====================================================================================================================
# Fila de notas: o Claude, o Muse ou você preenchem as fichas; o Espartano emite UMA DE CADA VEZ, na ordem
# =====================================================================================================================
FILA_ESTADO = {"rodando": False, "cnpj": "", "atual": "", "etapa": "", "parar": False, "mensagem": "", "teste": False}
_FILA_TRAVA = threading.Lock()
CAMPOS_FICHA = ("competencia", "tomador", "email", "telefone", "municipio_prestacao", "servico", "complementar",
                "nbs", "descricao", "info_complementar", "valor", "iss_retido", "aliquota_iss", "ciente_fora", "sem_tomador")
SEM_TOMADOR_TXT = ("nao identificado", "nao informado", "sem tomador", "sem identificacao")


def sem_tomador(f):
    """Nota sem identificação do tomador (o portal aceita "Não informado"): marcado na ficha ou escrito no lugar do CPF/CNPJ."""
    if str(f.get("sem_tomador") or "").lower() in ("sim", "1", "true"):
        return True
    return not so_digitos(f.get("tomador")) and any(x in _sem_acento(str(f.get("tomador") or "")).lower() for x in SEM_TOMADOR_TXT)


def _arq_fila(e):
    return pasta_empresa(e) / "fila.json"


def fila_ler(cnpj):
    e = empresa(cnpj)
    return _ler(_arq_fila(e), [])


def _fila_gravar(cnpj, itens):
    e = empresa(cnpj)
    pasta_empresa(e).mkdir(parents=True, exist_ok=True)
    _gravar(_arq_fila(e), itens)


def opcoes_nota(cnpj):
    """O que a tela de ficha pode oferecer para esta empresa (afunila pelo CNPJ): regime, local, códigos do
    histórico e grupos de serviço que combinam com o CNAE."""
    e = empresa(cnpj)
    hist = _historico(e)
    codigos = sorted(set(re.findall(r"\b(\d{2}\.\d{2}\.\d{2})\b", hist)))
    regime = regime_de(e)
    return {"regime": regime or "não informado", "municipio": f"{e.get('municipio', '')}/{e.get('uf', '')}".strip("/"),
            "codigos_historico": codigos,
            "grupos_permitidos": [{"item": it, "nome": nome} for it, nome in servicos_compativeis(e)],
            **opcoes_modelos(e), "regime_confirmado": bool(e.get("regime_confirmado")),
            "ibs_cbs": regime not in ("MEI", "Simples Nacional"), "pede_aliquota": regime == "Simples Nacional",
            "automatico": regime in ("MEI", "Simples Nacional"),
            "aviso": "" if regime in ("MEI", "Simples Nacional") else
            "Emissão automática pela fila só para MEI e Simples Nacional nesta versão. Para outros regimes, o Claude ou o Muse emitem pelo portal."}


def fila_salvar(cnpj, item):
    """Cria ou atualiza uma ficha. status: rascunho (incompleta) ou pronta (validada sem erro)."""
    with _FILA_TRAVA:
        itens = fila_ler(cnpj)
        ficha = {k: (str(item.get("ficha", {}).get(k) or "").strip()) for k in CAMPOS_FICHA}
        if sem_tomador(ficha):
            ficha.update(sem_tomador="sim", tomador="", email="", telefone="")
        usados = completar_ficha(empresa(cnpj), ficha)
        r = validar_nota(cnpj, {"tomador": ficha["tomador"], "sem_tomador": ficha["sem_tomador"], "servico": ficha["servico"], "valor": ficha["valor"],
                                "descricao": ficha["descricao"], "competencia": _comp_mes(ficha["competencia"]),
                                "aliquota_iss": ficha["aliquota_iss"], "iss_retido": ficha["iss_retido"]})
        if _comp_mes(ficha["competencia"])[3:] >= "2027":
            r["erros"].append("Competência a partir de 2027 pede IBS/CBS = Sim, que a fila ainda não preenche. Emita pelo Claude/Muse.")
            r["ok"] = False
        if not ficha["nbs"]:
            r["erros"].append("Falta o NBS: o portal exige no passo Serviço. Clique no modelo do serviço ou importe o XML da última nota.")
        if regime_de(empresa(cnpj)) == "Simples Nacional" and not _num_br(ficha["aliquota_iss"]):
            r["erros"].append("Falta a alíquota do Simples: o portal exige no passo Valores. Ajuste em Modelos de emissão.")
        if r.get("fora_recomendado") and ficha.get("ciente_fora") != "sim":
            r["erros"].append("Serviço fora do recomendado: clique em OK no aviso de responsabilidade para seguir.")
        if usados:
            r["avisos"].append("Preenchido pelo modelo aprendido: " + ", ".join(usados) + ". Confira.")
        r["ok"] = not r["erros"]
        alvo = next((x for x in itens if x["id"] == item.get("id")), None)
        if alvo and alvo["status"] in ("emitindo", "emitida"):
            raise ValueError("Esta nota já foi para o portal: não dá para mudar.")
        if not alvo:
            alvo = {"id": secrets.token_hex(4), "criada": time.strftime("%d/%m/%Y %H:%M")}
            itens.append(alvo)
        quer_pronta = bool(item.get("pronta"))
        alvo.update(ficha=ficha, validacao=r, status="pronta" if (quer_pronta and r["ok"]) else "rascunho",
                    quem=item.get("quem") or alvo.get("quem") or "Você", resultado=alvo.get("resultado"))
        _fila_gravar(cnpj, itens)
        return alvo


def fila_remover(cnpj, ident):
    with _FILA_TRAVA:
        itens = fila_ler(cnpj)
        if any(x["id"] == ident and x["status"] == "emitindo" for x in itens):
            raise ValueError("Esta nota está sendo emitida agora.")
        _fila_gravar(cnpj, [x for x in itens if x["id"] != ident or x["status"] == "emitida"])
    return {"ok": True}


def _comp_mes(data):
    """'2026-12-19' ou '19/12/2026' -> '12/2026'."""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", data or "") or None
    if m:
        return f"{m[2]}/{m[1]}"
    m = re.match(r"^(\d{2})/(\d{2})/(\d{4})$", data or "")
    return f"{m[2]}/{m[3]}" if m else ""


def _data_br(data):
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", data or "")
    return f"{m[3]}/{m[2]}/{m[1]}" if m else (data or time.strftime("%d/%m/%Y"))


def _valor_br(v):
    n = _num_br(v)
    s = f"{n:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _nbs(v):
    d = so_digitos(v)
    return ("0" + d) if len(d) == 8 else d


def _complementar(v):
    d = so_digitos(v)
    return d.zfill(3) if d else ""


def _local(v, e):
    """'Campo Grande/MS' (Cidade/UF), como o portal mostra."""
    s = " ".join(str(v or "").split()) or f"{e.get('municipio', '')}/{e.get('uf', '')}"
    s = re.sub(r"\s*[-/]\s*([A-Za-z]{2})$", lambda m: "/" + m.group(1).upper(), s)
    cidade, _, uf = s.rpartition("/")
    return f"{cidade.strip().title().replace(' De ', ' de ').replace(' Do ', ' do ').replace(' Da ', ' da ').replace(' Dos ', ' dos ').replace(' Das ', ' das ')}/{uf}"


def _sem_acento(t):
    import unicodedata
    return " ".join("".join(c for c in unicodedata.normalize("NFD", str(t)) if unicodedata.category(c) != "Mn").lower().split())


def _nota_robo(e, f):
    regime = regime_de(e)
    vb = _valor_br(f["valor"])
    serv = so_digitos(f["servico"])[:6]
    return {
        "data_competencia": _data_br(f["competencia"]), "competencia": _comp_mes(f["competencia"]),
        "prestador": {"cnpj": doc_fmt(e["cnpj"]), "regime_apuracao_sn": "1"},
        "recorrente": "nota",
        "tomador": ({"nao_identificado": True, "documento": "", "tipo": "avulso"} if sem_tomador(f) else
                    {"documento": doc_fmt(so_digitos(f["tomador"])), "tipo": "avulso", "email": f.get("email", ""),
                     "telefone": f.get("telefone", "")}),
        "servico": {"municipio_prestacao": _local(f.get("municipio_prestacao"), e),
                    "codigo_tributacao_nacional": f"{serv[:2]}.{serv[2:4]}.{serv[4:6]}",
                    "codigo_complementar_municipal": _complementar(f.get("complementar")), "codigo_nbs": _nbs(f.get("nbs")),
                    "tributacao": {"preencher_ibs_cbs": False, "iss_retido": str(f.get("iss_retido")).lower() in ("sim", "1", "true"),
                                   "retencoes_federais": False, "pis_cofins_situacao": "0", "pis_cofins_tipo_retencao": "0"}},
        "descricao": f["descricao"], "info_complementar": f.get("info_complementar", ""),
        "valor": vb.replace(".", ""), "valor_br": vb, "mei": regime == "MEI",
        "aliquota_sn": (f.get("aliquota_iss") or "").replace(".", ","),
        "arquivo": f"nota_{time.strftime('%Y%m%d_%H%M%S')}",
    }


def _registrar_emissao(e, f, res, quem):
    arq = pasta_empresa(e) / "emissoes.md"
    novo = not arq.exists()
    with arq.open("a", encoding="utf-8") as h:
        if novo:
            h.write(f"# Emissões · {e.get('razao') or doc_fmt(e['cnpj'])}\n\n| Data | Nº | Chave | Tomador | Valor | Pedido por | PDF/XML |\n|---|---|---|---|---|---|---|\n")
        h.write(f"| {time.strftime('%d/%m/%Y %H:%M')} | {res.get('numero', '')} | {res.get('chave', '')} | "
                f"{'não identificado' if sem_tomador(f) else doc_fmt(so_digitos(f['tomador']))} | R$ {_valor_br(f['valor'])} | {quem} | a baixar |\n")


async def _emitir_uma(e, item, teste=False):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA_NAV}")
        pgs = [pg for c in b.contexts for pg in c.pages if "nfse.gov.br" in pg.url]
        if not pgs:
            return {"status": "ERRO: o portal não está aberto. Clique em Entrar no Espartano e tente de novo."}
        pg = pgs[0]

        async def etapa(t):
            FILA_ESTADO["etapa"] = t
            publicar_fila()
        robo = Robo(pg, log=print, on_etapa=etapa)
        res = await robo.executar(_nota_robo(e, item["ficha"]), pasta_empresa(e) / "capturas", emitir=not teste)
        if teste and not res.get("status", "").startswith("ERRO"):
            res["status"] = "testada"  # parou na revisão: a DPS ficou em Rascunhos no portal
            res["rascunho_url"] = pg.url if "/DPS/" in pg.url else PORTAL + "/DPS/Rascunhos"
        return res


# Autorização da pessoa para o Claude/terminal emitir de verdade: dada SÓ pela tela (clique + digitar AUTORIZO),
# POR EMPRESA. A pessoa escolhe o prazo (minutos, horas, dias ou para sempre, até revogar) e a quantidade (ou sem
# limite). Fica salva em dados\autorizacao.json até acabar o prazo/notas ou a pessoa revogar.
UNIDADES_PRAZO = {"minutos": 60, "horas": 3600, "dias": 86400, "semanas": 604800, "meses": 2592000}
TODAS = "*"


def _arq_autorizacao():
    return DADOS / "autorizacao.json"


def _autorizacoes():
    t = _ler(_arq_autorizacao(), {})
    if t.get("cnpj"):  # formato da 1.5.1 (uma só)
        t = {t["cnpj"]: t}
    return {c: a for c, a in t.items() if isinstance(a, dict)}


def _aut_valida(a):
    if not a:
        return False
    if a.get("ate") is not None and time.time() > float(a["ate"]):
        return False
    if a.get("restantes") is not None and int(a["restantes"]) <= 0:
        return False
    return True


def _nome_aut(c):
    if c == TODAS:
        return "todas as empresas"
    try:
        return (lambda e: e.get("fantasia") or e.get("razao") or doc_fmt(c))(empresa(c))
    except KeyError:
        return doc_fmt(c)


def autorizacao_avisos():
    """Autorizações que acabaram (prazo ou notas): saem do arquivo e viram aviso na tela, uma vez."""
    t = _autorizacoes()
    avisos = list(_ler(DADOS / "autorizacao_avisos.json", []))
    mudou = False
    for c, a in list(t.items()):
        if not _aut_valida(a):
            por = "por tempo" if a.get("ate") is not None and time.time() > float(a["ate"]) else "porque as notas autorizadas acabaram"
            avisos.append(f"Sua autorização para emissão de nota pelo Claude ({_nome_aut(c)}) foi encerrada {por}. "
                          "Para liberar de novo: Cadastros → Autorizações para IAs.")
            t.pop(c)
            mudou = True
    if mudou:
        _gravar(_arq_autorizacao(), t) if t else _arq_autorizacao().unlink(missing_ok=True)
    (DADOS / "autorizacao_avisos.json").unlink(missing_ok=True)
    return {"ok": True, "avisos": avisos}


def autorizacao_ler(cnpj=""):
    t = _autorizacoes()
    if cnpj:
        a = t.get(so_digitos(cnpj))
        if _aut_valida(a):
            return a
        g = t.get(TODAS)  # autorização geral: vale para todas as empresas cadastradas
        return g if _aut_valida(g) else None
    return {c: a for c, a in t.items() if _aut_valida(a)}


def autorizacoes_listar():
    out = []
    for c, a in autorizacao_ler().items():
        try:
            nome = "TODAS as empresas" if c == TODAS else (lambda e: e.get("fantasia") or e.get("razao") or doc_fmt(c))(empresa(c))
        except KeyError:
            nome = doc_fmt(c)
        out.append({**a, "empresa": nome, "geral": c == TODAS})
    return out


def autorizacao_conceder(cnpj, quantidade, prazo, confirmacao, unidade="minutos"):
    """quantidade: número (1 a 500) ou "" / "sem limite". prazo + unidade (minutos, horas, dias) ou unidade "sempre"."""
    if str(confirmacao or "").strip().upper() != "AUTORIZO":
        raise ValueError("Digite AUTORIZO para confirmar.")
    geral = cnpj == TODAS
    e = {"cnpj": TODAS} if geral else empresa(cnpj)
    if not geral and not e.get("regime_confirmado"):
        raise ValueError("Confirme o regime tributário da empresa antes.")
    q = str(quantidade or "").strip().lower()
    restantes = None if q in ("", "0", "sem limite", "ilimitado") else int(q)
    if restantes is not None and not 1 <= restantes <= 500:
        raise ValueError("Quantidade de 1 a 500 notas, ou deixe em branco para sem limite.")
    if unidade == "sempre":
        ate = None
    else:
        if unidade not in UNIDADES_PRAZO:
            raise ValueError("Escolha minutos, horas, dias, semanas, meses ou para sempre.")
        p = int(prazo or 0)
        if p <= 0 or p * UNIDADES_PRAZO[unidade] > 366 * 86400:
            raise ValueError("Prazo de pelo menos 1 e no máximo 1 ano (ou escolha para sempre).")
        ate = time.time() + p * UNIDADES_PRAZO[unidade]
    a = {"cnpj": e["cnpj"], "restantes": restantes, "total": restantes, "ate": ate,
         "ate_txt": time.strftime("%d/%m/%Y %H:%M", time.localtime(ate)) if ate else "para sempre (até revogar)",
         "quando": time.strftime("%d/%m/%Y %H:%M"), "emitidas": 0}
    t = _autorizacoes()
    t[e["cnpj"]] = a
    _gravar(_arq_autorizacao(), t)
    txt = (f"Você autorizou o Claude a emitir de verdade pela fila{' em TODAS as empresas' if geral else ''}: "
           f"{'sem limite de notas' if restantes is None else f'até {restantes} nota(s)'}, {a['ate_txt']}. "
           "Revogue em Cadastros → Autorizações para IAs quando quiser. A responsabilidade continua de quem autorizou.")
    for emp in (empresas().values() if geral else [e]):
        comunicar(emp, NOME, txt)
    return {"ok": True, **a}


def texto_autorizacao(cnpj, executor="claude"):
    """Linha do prompt: se há autorização da pessoa para emitir de verdade, e até quando (conferida na hora)."""
    a = autorizacao_ler(cnpj)
    if executor == "muse":
        return ("## Autorização para emitir\nO Muse só preenche a ficha; quem emite é o Espartano, com o clique da pessoa.")
    if not a:
        return ("## Autorização para emitir\n**Sem autorização ativa.** Prepare as fichas e peça para a pessoa clicar em Emitir "
                "(ou dar a autorização em Cadastros → 🔐 Autorizações para IAs). Nunca dê a autorização você mesmo.")
    qtd = "sem limite de notas" if a.get("restantes") is None else f"até mais {a['restantes']} nota(s)"
    return (f"## Autorização para emitir\n**Autorizado pela pessoa** ({'todas as empresas' if a.get('cnpj') == TODAS else 'esta empresa'}): "
            f"{qtd}, {'até ' if a.get('ate') else ''}{a['ate_txt']}. Com as fichas prontas, rode "
            f"`python espartano.py fila {cnpj} emitir`. Confira antes com `python espartano.py autorizacao` (vale na hora da emissão).")


def autorizacao_revogar(cnpj=""):
    t = _autorizacoes()
    if cnpj:
        t.pop(TODAS if cnpj == TODAS else so_digitos(cnpj), None)
    else:
        t = {}
    _gravar(_arq_autorizacao(), t) if t else _arq_autorizacao().unlink(missing_ok=True)
    if cnpj and cnpj != TODAS:
        try:
            comunicar(empresa(cnpj), NOME, "Autorização do Claude para emitir revogada.")
        except KeyError:
            pass
    return {"ok": True}


def _autorizacao_usar(n, cnpj=""):
    t = _autorizacoes()
    c = so_digitos(cnpj) or next(iter(t), "")
    if not _aut_valida(t.get(c)) and _aut_valida(t.get(TODAS)):
        c = TODAS  # a nota saiu pela autorização geral
    a = t.get(c)
    if not a:
        return
    a["emitidas"] = int(a.get("emitidas") or 0) + n
    if a.get("restantes") is not None:
        a["restantes"] = max(0, int(a["restantes"]) - n)
        if not a["restantes"]:
            t.pop(c)
            av = list(_ler(DADOS / "autorizacao_avisos.json", []))
            av.append(f"Sua autorização para emissão de nota pelo Claude ({_nome_aut(c)}) foi encerrada: as "
                      f"{a.get('total')} nota(s) autorizadas já saíram. Para liberar de novo: Cadastros → Autorizações para IAs.")
            _gravar(DADOS / "autorizacao_avisos.json", av)
    _gravar(_arq_autorizacao(), t) if t else _arq_autorizacao().unlink(missing_ok=True)


def fila_marcar_emitida(cnpj, ident, chave="", numero=""):
    """Ficha que ficou como erro mas a nota SAIU no portal: marca como emitida (sem emitir de novo)."""
    e = empresa(cnpj)
    chave = so_chave(chave)
    if chave and (len(chave) != 50 or chave[9:23] != e["cnpj"]):
        raise ValueError("Essa chave não é desta empresa (ou não tem 50 caracteres).")
    numero = so_digitos(numero) or (str(int(chave[23:36])) if chave else "")
    if not numero:
        raise ValueError("Informe a chave de acesso ou o número da nota.")
    with _FILA_TRAVA:
        itens = fila_ler(cnpj)
        x = next((i for i in itens if i["id"] == ident), None)
        if not x:
            raise ValueError("Ficha não encontrada.")
        if x["status"] == "emitida":
            return {"ok": True, "ja": True, "item": x}
        res = {"status": "emitida", "numero": numero, "chave": chave, "alerta": "marcada como emitida depois (conferida no portal)"}
        x["resultado"] = {**(x.get("resultado") or {}), **res}
        x["status"] = "emitida"
        _fila_gravar(cnpj, itens)
    _registrar_emissao(e, x["ficha"], res, x.get("quem", "Você"))
    download_registrar(e["cnpj"], numero, chave, "espartano")
    _autorizacao_usar(1, e["cnpj"])
    comunicar(e, NOME, f"Ficha marcada como emitida: NFS-e nº {numero} (a nota já tinha saído no portal).")
    return {"ok": True, "item": x}


def fila_emitir(cnpj, ids=None, teste=False, ciente=False, quem=""):
    """Emite as fichas prontas, uma de cada vez, na ordem. ids = só estas (ex.: "emitir só esta nota").
    teste=True: modo teste, preenche tudo e PARA NA REVISÃO (a nota fica em Rascunhos no portal, nada é emitido)."""
    e = empresa(cnpj)
    if not opcoes_nota(cnpj)["automatico"]:
        raise ValueError(opcoes_nota(cnpj)["aviso"])
    if FILA_ESTADO["rodando"] or ESTADO["rodando"]:
        raise ValueError("Já há uma emissão ou um login em andamento: espere terminar.")
    livre_para("emitir")
    if not teste and not e.get("regime_confirmado"):
        raise ValueError("Confirme o regime tributário da empresa antes de emitir de verdade (o Espartano pergunta ao abrir a ficha).")
    if not teste and not ciente:
        raise ValueError("Antes de emitir, confirme o aviso de responsabilidade (quem dá o comando responde pela emissão).")
    comunicar(e, NOME, f"{quem or 'Alguém'} confirmou o aviso de responsabilidade e mandou {'testar' if teste else 'EMITIR'} a fila.")
    FILA_ESTADO.update(rodando=True, cnpj=e["cnpj"], atual="", etapa="", parar=False, mensagem="", teste=bool(teste))
    publicar_fila()

    lote = time.strftime("%Y%m%d%H%M%S")

    def rodar():
        feitas, numeros, erro = 0, [], ""
        try:
            if so_digitos(ESTADO.get("cnpj") or "") != e["cnpj"] or not (ESTADO.get("ultimo") or {}).get("ok"):
                FILA_ESTADO["etapa"] = "Fazendo o login no portal"
                publicar_fila()
                lg = fazer_login(e["cnpj"], "espartano", origem="fila")
                if lg.get("ok"):
                    ESTADO["cnpj"] = e["cnpj"]
                else:
                    erro = "login não confirmado: " + str(lg.get("erro") or "")[:150]
                    FILA_ESTADO["parar"] = True
            while not FILA_ESTADO["parar"]:
                with _FILA_TRAVA:
                    itens = fila_ler(cnpj)
                    item = next((x for x in itens if x["status"] == "pronta" and (not ids or x["id"] in ids)), None)
                    if not item:
                        break
                    item["status"] = "emitindo"
                    _fila_gravar(cnpj, itens)
                FILA_ESTADO["atual"] = item["id"]
                r = validar_nota(cnpj, {**item["ficha"], "competencia": _comp_mes(item["ficha"]["competencia"])})
                if not r["ok"]:
                    res = {"status": "ERRO: validador: " + "; ".join(r["erros"])}
                else:
                    try:
                        res = asyncio.run(_emitir_uma(e, item, teste))
                    except SessaoExpirada as ex:
                        res = {"status": f"ERRO: {ex}"}
                        FILA_ESTADO["parar"] = True
                    except Exception as ex:
                        res = {"status": f"ERRO: {str(ex)[:200]}"}
                with _FILA_TRAVA:
                    itens = fila_ler(cnpj)
                    for x in itens:
                        if x["id"] == item["id"]:
                            x["resultado"] = {k: res.get(k) for k in ("status", "numero", "chave", "situacao", "alerta", "etapa",
                                                                     "segundos", "tempos", "rascunho_url")}
                            x["status"] = res.get("status") if res.get("status") in ("emitida", "testada") else "erro"
                    _fila_gravar(cnpj, itens)
                if res.get("status") == "testada":
                    feitas += 1
                    numeros.append("rascunho")
                    download_registrar(e["cnpj"], "", "", "espartano", lote=lote, simulada=True)
                    comunicar(e, NOME, f"Teste da fila: a nota foi preenchida até a revisão e ficou em Rascunhos no portal "
                                       f"(nada foi emitido). Tempos: {res.get('tempos') or ''}")
                elif res.get("status") == "emitida":
                    feitas += 1
                    numeros.append(str(res.get("numero") or ""))
                    _registrar_emissao(e, item["ficha"], res, item.get("quem", "Você"))
                    try:
                        aprender_da_ficha(e["cnpj"], item["ficha"], res)
                    except Exception as ex:
                        print("Modelos:", ex)
                    download_registrar(e["cnpj"], res.get("numero"), res.get("chave"), "espartano", lote=lote)
                    comunicar(e, NOME, f"Emiti pela fila a NFS-e nº {res.get('numero')} (pedido por {item.get('quem', 'Você')}). "
                                       "Falta baixar o PDF e o XML (app Baixar NFS-e).")
                else:
                    erro = res.get("status", "")[:200]
                    comunicar(e, NOME, f"A nota da fila não foi emitida: {erro}. A fila parou para conferência.")
                    break  # erro: para tudo e espera a pessoa conferir (nunca pula para a próxima sozinho)
        finally:
            if teste:
                msg = (f"Teste concluído: {feitas} nota(s) preenchida(s) até a revisão e deixada(s) em Rascunhos no portal. "
                       "Nada foi emitido. Confira em Rascunhos e apague os rascunhos de teste lá.")
                if erro:
                    msg += f" A fila parou numa nota com erro: {erro}"
                FILA_ESTADO.update(rodando=False, atual="", etapa="", mensagem=msg)
                publicar_fila()
                if feitas:
                    trazer_espartano()  # mostra as mesmas mensagens do fim, marcadas como simulação
                return
            if feitas == 1 and ids:
                msg = (f"A nota nº {numeros[0]} foi emitida. Escolha como baixar o PDF e o XML: pelo portal agora "
                       "(o 'não sou robô' do download é com você) ou pelo app Baixar NFS-e, em mais ou menos 1 minuto.")
            elif feitas:
                msg = (f"Fila concluída: {feitas} nota(s) emitida(s) (nº {', '.join(numeros)}). Marque as notas e escolha "
                       "como baixar: pelo portal agora (Notas Emitidas, em lote) ou pelo app Baixar NFS-e, em mais ou menos 1 minuto.")
            else:
                msg = "Nenhuma nota foi emitida."
            if erro:
                msg += f" A fila parou numa nota com erro: {erro}"
            FILA_ESTADO.update(rodando=False, atual="", etapa="", mensagem=msg)
            publicar_fila()
            print(f"Fila: {feitas} nota(s) emitida(s).")
            if feitas:
                trazer_espartano()  # a tela do Espartano volta para a frente e pergunta como baixar
    t = threading.Thread(target=rodar, daemon=True)
    t.start()
    FILA_ESTADO["_thread"] = t
    return {"ok": True}


# =====================================================================================================================
# Aviso "Espartano trabalhando": borda azul na tela + faixa no topo, só enquanto há login ou emissão em andamento.
# É um processo à parte e leve (pythonw + tkinter, sem navegador), que não recebe cliques (o mouse atravessa) e
# some sozinho quando o trabalho acaba ou se o Espartano fechar (o arquivo de sinal deixa de ser renovado).
# =====================================================================================================================
SINAL_AVISO = DADOS / "trabalhando.sinal"
AVISO_PROC = {"p": None}


def trabalhando():
    return bool(ESTADO.get("rodando") or FILA_ESTADO.get("rodando") or CANCEL_ESTADO.get("rodando") or ia_trabalhando()
                or fila_externa())


def texto_aviso():
    """1ª linha: quem está trabalhando (vai na faixa azul); 2ª: a etapa."""
    fx = fila_externa()
    if FILA_ESTADO.get("rodando") or fx:
        f = FILA_ESTADO if FILA_ESTADO.get("rodando") else fx
        return f"O {NOME} está trabalhando agora. Não mexa no mouse nem no teclado.\n" + (f.get("etapa") or "")
    if CANCEL_ESTADO.get("rodando"):
        return f"O {NOME} está cancelando notas. Não mexa no mouse nem no teclado.\n" + (CANCEL_ESTADO.get("etapa") or "")
    ia = ia_trabalhando()
    if ESTADO.get("rodando"):
        para = EXECUTORES.get(ESTADO.get("executor") or "", {}).get("nome", "")
        return (f"O {NOME} está fazendo o login" + (f" para o {para}" if para and para != "Você" else "")
                + ". Não toque em nada.\nFazendo o login")
    if ia:
        return (f"O {EXECUTORES[ia['quem']]['nome']} está trabalhando agora. Não toque em nada.\n"
                f"Quando ele terminar, o aviso some sozinho (ou clique em \"Ele já terminou\" na tela do {NOME})")
    return ""


def aviso_loop():
    while True:
        try:
            if trabalhando():
                SINAL_AVISO.write_text(texto_aviso(), encoding="utf-8")
                p = AVISO_PROC["p"]
                if p is None or p.poll() is not None:
                    exe = Path(sys.executable)
                    w = exe.with_name("pythonw.exe")
                    AVISO_PROC["p"] = subprocess.Popen([str(w if w.exists() else exe), str(BASE / "espartano.py"), "aviso"],
                                                       cwd=str(BASE), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            elif SINAL_AVISO.exists():
                SINAL_AVISO.unlink(missing_ok=True)
        except Exception as erro:
            print("Aviso:", erro)
        time.sleep(1)


def mostrar_aviso():
    """Roda no processo do aviso (python espartano.py aviso)."""
    import tkinter as tk
    raiz = tk.Tk()
    raiz.withdraw()
    L, A = raiz.winfo_screenwidth(), raiz.winfo_screenheight()
    AZUL, B = "#2F80FF", 6
    janelas = []

    def janela(x, y, w, h, cor):
        t = tk.Toplevel(raiz)
        t.overrideredirect(True)
        t.attributes("-topmost", True)
        t.attributes("-alpha", 0.85)
        t.configure(bg=cor)
        t.geometry(f"{w}x{h}+{x}+{y}")
        t.update_idletasks()
        try:  # o mouse atravessa (não atrapalha o "não sou robô") e não aparece na barra de tarefas
            hwnd = ctypes.windll.user32.GetParent(t.winfo_id())
            ex = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, ex | 0x80000 | 0x20 | 0x80 | 0x8000000)
        except Exception:
            pass
        janelas.append(t)
        return t
    for g in ((0, 0, L, B), (0, A - B, L, B), (0, 0, B, A), (L - B, 0, B, A)):
        janela(*g, AZUL)
    faixa = janela(L // 2 - 330, B + 8, 660, 54, "#0F1B2D")
    titulo = tk.Label(faixa, text="🛡️  O Espartano está trabalhando. Não mexa no mouse nem no teclado.",
                      fg="white", bg="#0F1B2D", font=("Segoe UI", 12, "bold"))
    titulo.pack(fill="x", pady=(6, 0))
    etapa = tk.Label(faixa, text="", fg="#9CC3FF", bg="#0F1B2D", font=("Segoe UI", 9))
    etapa.pack(fill="x")
    inicio, fase = time.time(), [0]

    def tique():
        fase[0] = (fase[0] + 1) % 8  # pulso leve (menos trabalho para o Windows redesenhar a tela)
        alfa = 0.55 + 0.35 * abs(4 - fase[0]) / 4
        try:
            vivo = SINAL_AVISO.exists() and time.time() - SINAL_AVISO.stat().st_mtime < 6 and time.time() - inicio < 3 * 3600
            if vivo:
                quem, _, txt = SINAL_AVISO.read_text(encoding="utf-8").partition("\n")
                if quem.strip():
                    titulo.config(text="🛡️  " + quem.strip()[:80])
                etapa.config(text=(txt.strip()[:110] or "") + "   ·   'Não sou robô'? Resolva normalmente.")
        except OSError:
            vivo = False
        if not vivo:
            raiz.destroy()
            return
        for t in janelas[:4]:
            t.attributes("-alpha", alfa)
        raiz.after(400, tique)
    tique()
    raiz.mainloop()


# =====================================================================================================================
# Claude/Muse trabalhando + notas a baixar (1.4.3)
# - Do login até o "terminei", o aviso azul diz quem está mexendo: "O Muse está trabalhando agora, não toque em nada".
# - Depois de emitir (pelo Espartano, Claude ou Muse) a tela do Espartano volta para a frente e pergunta como baixar:
#   pelo portal agora (o "não sou robô" é da pessoa) ou pelo app Baixar NFS-e (espera ~1 min até a nota chegar).
# - O Espartano só LÊ a pasta do app Baixar NFS-e (C:\Baixar NFSe\XML) e copia o XML para notas\ da empresa.
# =====================================================================================================================
ARQ_IA = DADOS / "ia_trabalhando.json"
ARQ_DOWNLOADS = DADOS / "downloads.json"
MINUTOS_IA_PADRAO = 30
BAIXAR_APP_DIR = Path(r"C:\Baixar NFSe")
BAIXAR_APP_ID = r"shell:AppsFolder\CECHINEL.BaixarNFS-e_r6k1qpfsymxsc!App110"
_DOWN_TRAVA = threading.Lock()


def minutos_ia():
    try:
        return max(5, min(240, int(config().get("minutos_ia") or MINUTOS_IA_PADRAO)))
    except (TypeError, ValueError):
        return MINUTOS_IA_PADRAO


def ia_trabalhando():
    """{"quem","cnpj","desde","ate"} enquanto o Claude/Muse está mexendo; None quando não."""
    ia = _ler(ARQ_IA, None)
    if not ia or ia.get("quem") not in ("claude", "muse"):
        return None
    if time.time() > float(ia.get("ate") or 0):
        ARQ_IA.unlink(missing_ok=True)
        return None
    return ia


def ia_comecar(quem, cnpj=""):
    if quem not in ("claude", "muse"):
        raise ValueError("Só o Claude ou o Muse.")
    agora = time.time()
    ia = {"quem": quem, "cnpj": so_digitos(cnpj), "desde": agora, "ate": agora + minutos_ia() * 60}
    DADOS.mkdir(exist_ok=True)
    _gravar(ARQ_IA, ia)
    return ia


def ia_terminar():
    ARQ_IA.unlink(missing_ok=True)


def trazer_espartano():
    """Traz a janela do Espartano para a frente (ou abre de novo, se foi fechada)."""
    try:
        hs = janelas_espartano()
        if not hs:
            abrir_app(f"http://127.0.0.1:{PORTA_TELA}/")
            return
        u = ctypes.windll.user32
        for h in hs:
            u.ShowWindow(h, 9)  # SW_RESTORE
            u.keybd_event(0x12, 0, 0, 0)  # um "Alt" solto: o Windows deixa trocar a janela da frente
            u.keybd_event(0x12, 0, 2, 0)
            u.SetForegroundWindow(h)
    except Exception as erro:
        print("Trazer a tela:", erro)


def _downloads():
    return _ler(ARQ_DOWNLOADS, [])


def _downloads_gravar(itens):
    DADOS.mkdir(exist_ok=True)
    _gravar(ARQ_DOWNLOADS, itens)


def download_registrar(cnpj, numero, chave, quem, lote="", simulada=False):
    cnpj, numero, chave = so_digitos(cnpj), so_digitos(str(numero or "")), so_chave(chave or "")
    with _DOWN_TRAVA:
        itens = _downloads()
        if simulada:  # teste em rascunho: as mesmas mensagens do fim, marcadas como simulação (nada é baixado)
            x = {"id": secrets.token_hex(4), "cnpj": cnpj, "numero": "", "chave": "", "quem": quem, "simulada": True,
                 "lote": lote or secrets.token_hex(3), "quando": time.time(), "estado": "nova", "visto": False, "xml": ""}
            itens.append(x)
            _downloads_gravar(itens)
            return x
        for x in itens:
            if x["cnpj"] == cnpj and ((numero and x["numero"] == numero) or (chave and x["chave"] == chave)):
                x.update(chave=x["chave"] or chave, numero=x["numero"] or numero)
                _downloads_gravar(itens)
                return x
        x = {"id": secrets.token_hex(4), "cnpj": cnpj, "numero": numero, "chave": chave, "quem": quem,
             "lote": lote or secrets.token_hex(3), "quando": time.time(), "estado": "nova", "visto": False, "xml": ""}
        itens.append(x)
        _downloads_gravar(itens)
        return x


def _achar_xml(x):
    """Procura, só lendo, o XML da nota na pasta do app Baixar NFS-e: XML\\<EMPRESA>\\<AAAA>\\<MM>\\Emitidas\\<chave>.xml."""
    raiz = BAIXAR_APP_DIR / "XML"
    if not raiz.exists():
        return ""
    if x.get("chave"):
        for p in raiz.glob(f"*/*/*/Emitidas/{x['chave']}.xml"):
            return str(p)
        return ""
    if not x.get("numero"):
        return ""
    # sem a chave: a chave tem o CNPJ do emissor e o número da nota (13 dígitos) dentro dela
    num = x["numero"].zfill(13)
    anos = {time.strftime("%Y"), time.strftime("%Y", time.localtime(time.time() - 40 * 86400))}
    for ano in anos:
        for p in raiz.glob(f"*/{ano}/*/Emitidas/*{x['cnpj']}*.xml"):
            ch = p.stem
            if len(ch) == 50 and ch[9:23] == x["cnpj"] and ch[23:36] == num:
                x["chave"] = ch
                return str(p)
    return ""


def downloads_listar():
    with _DOWN_TRAVA:
        itens, mudou = _downloads(), False
        for x in itens:
            if x["estado"] == "aguardando_app" and x.get("simulada"):
                if time.time() - float(x.get("desde_app") or 0) > 15:
                    x.update(estado="atualizada")
                    mudou = True
            elif x["estado"] == "aguardando_app":
                xml = _achar_xml(x)
                if xml:
                    x.update(estado="atualizada", xml=xml)
                    mudou = True
        if mudou:
            _downloads_gravar(itens)
    for x in itens:
        try:
            e = empresa(x["cnpj"])
            x["empresa"] = e.get("fantasia") or e.get("razao") or doc_fmt(x["cnpj"])
        except KeyError:
            x["empresa"] = doc_fmt(x["cnpj"])
        x["espera_s"] = int(time.time() - x["desde_app"]) if x.get("desde_app") else 0
    return itens


def downloads_mudar(ids, **campos):
    with _DOWN_TRAVA:
        itens = _downloads()
        for x in itens:
            if x["id"] in ids:
                x.update(campos)
        _downloads_gravar(itens)
    return {"ok": True}


def abrir_baixar_app():
    try:
        subprocess.Popen(["explorer.exe", BAIXAR_APP_ID])
        return True
    except Exception:
        return False


def downloads_esperar_app(ids):
    simuladas = [x for x in _downloads() if x["id"] in ids and x.get("simulada")]
    if simuladas and len(simuladas) == len(ids):
        downloads_mudar(ids, estado="aguardando_app", visto=True, desde_app=time.time())
        return {"ok": True, "msg": "Simulação: numa nota de verdade, eu esperaria o app Baixar NFS-e receber a nota "
                                   "(~1 minuto) e avisaria \"Nota atualizada, clique para baixar\"."}
    if not BAIXAR_APP_DIR.exists():
        return {"ok": False, "erro": "Não achei o app Baixar NFS-e neste computador (pasta C:\\Baixar NFSe). Baixe pelo portal."}
    with _DOWN_TRAVA:
        itens = _downloads()
        for x in itens:
            if x["id"] in ids and x["estado"] != "baixada":
                x.update(estado="aguardando_app", visto=True, desde_app=time.time())
        _downloads_gravar(itens)
    abrir_baixar_app()  # aberto, ele sincroniza; o botão Sincronizar adianta
    return {"ok": True, "msg": "Aguarde: a nota ainda não chegou no app Baixar NFS-e (no teste real chegou na 1ª sincronização, "
                               "em até ~6 minutos). Se o app já estava aberto, clique em Sincronizar nele. Eu aviso quando chegar."}


async def _baixar_danfse(chaves_destinos):
    """Baixa o PDF (DANFSe) pelo portal já logado: /Notas/Download/DANFSe/<chave>. Só aceita resposta em PDF
    (se o portal pedir o "não sou robô", não contorna: devolve vazio e o PDF fica para o app ou para a pessoa)."""
    from playwright.async_api import async_playwright
    ok = []
    async with async_playwright() as p:
        pg = await _pagina_portal(p)
        for chave, arq in chaves_destinos:
            try:
                r = await pg.context.request.get(f"{PORTAL}/Notas/Download/DANFSe/{chave}", timeout=30000)
                corpo = await r.body()
                if r.ok and corpo[:5] == b"%PDF-":
                    arq.write_bytes(corpo)
                    ok.append(chave)
            except Exception as erro:
                print("DANFSe:", type(erro).__name__)
    return ok


def downloads_baixar(ids):
    """Copia o XML das notas atualizadas para notas\\ da empresa e baixa o PDF (DANFSe) pelo portal logado; o que o
    portal não entregar fica para o app Baixar NFS-e (Zip > PDF/DANFSe)."""
    feitos, pastas, pdfs = [], set(), []
    with _DOWN_TRAVA:
        itens = _downloads()
        for x in itens:
            if x["id"] in ids and x.get("simulada") and x["estado"] == "atualizada":
                x.update(estado="baixada")
                feitos.append("simulação")
                continue
            if x["id"] not in ids or not x.get("xml") or not Path(x["xml"]).exists():
                continue
            try:
                destino = pasta_empresa(empresa(x["cnpj"])) / "notas"
            except KeyError:
                continue
            destino.mkdir(parents=True, exist_ok=True)
            arq = destino / f"NFSe {x['numero'] or x['chave'][23:36].lstrip('0')}.xml"
            shutil.copy2(x["xml"], arq)
            x.update(estado="baixada", arquivo=str(arq))
            if x.get("chave"):
                pdfs.append((x["chave"], arq.with_suffix(".pdf")))
            feitos.append(x["numero"])
            pastas.add(destino)
            em = destino.parent / "emissoes.md"
            if em.exists() and x.get("chave"):
                t = em.read_text(encoding="utf-8")
                em.write_text("\n".join(l.replace("| a baixar |", "| XML em notas\\ |") if (x.get("chave") and x["chave"] in l) or (x["numero"] and f"| {x['numero']} |" in l) else l
                                        for l in t.split("\n")), encoding="utf-8")
        _downloads_gravar(itens)
    for p in pastas:
        try:
            os.startfile(str(p))
        except Exception:
            pass
    if feitos and feitos == ["simulação"] * len(feitos):
        return {"ok": True, "baixadas": feitos, "msg": "Simulação concluída: numa nota de verdade, o XML iria para notas\\ da "
                                                        "empresa e o app Baixar NFS-e abriria para o PDF. Nada foi baixado."}
    feitos = [f for f in feitos if f != "simulação"]
    pdf_ok = []  # o PDF (DANFSe) do portal pede o "não sou robô": fica com o app ou com a pessoa
    if feitos and len(pdf_ok) == len(pdfs):
        return {"ok": True, "baixadas": feitos, "pdfs": len(pdf_ok),
                "msg": f"XML e PDF (DANFSe) de {len(feitos)} nota(s) salvos em notas\\ da empresa."}
    if feitos:
        abrir_baixar_app()
    return {"ok": True, "baixadas": feitos,
            "msg": (f"XML de {len(feitos)} nota(s) salvo em notas\\" + (f" (PDF de {len(pdf_ok)} baixado pelo portal)" if pdf_ok else "")
                    + ". Para o PDF que faltou, no app Baixar NFS-e marque a(s) nota(s) e clique em Zip > PDF/DANFSe.")
                   if feitos else "Nenhuma nota atualizada para baixar ainda."}


def downloads_remover(ids):
    with _DOWN_TRAVA:
        _downloads_gravar([x for x in _downloads() if x["id"] not in ids])
    return {"ok": True}


def downloads_limpar(limite):
    """Privacidade: a lista de notas a baixar some depois do prazo (retencao_horas)."""
    with _DOWN_TRAVA:
        itens = _downloads()
        fica = [x for x in itens if float(x.get("quando") or 0) >= limite]
        if len(fica) != len(itens):
            _downloads_gravar(fica)


def avisar(quem, cnpj, numero="", chave="", fim=False, teste=False, baixar=""):
    """O Claude/Muse avisa o Espartano: terminou (fim) ou emitiu a nota nº X. Tira o aviso azul e traz a tela."""
    if quem not in EXECUTORES:
        return {"ok": False, "erro": "quem = claude, muse ou voce"}
    numero, chave = so_digitos(str(numero or ""))[:15], so_chave(chave or "")
    if chave and len(chave) != 50:
        return {"ok": False, "erro": "A chave de acesso tem 50 dígitos."}
    item = None
    if numero or chave:
        cnpj = so_digitos(cnpj) or so_digitos((ia_trabalhando() or {}).get("cnpj") or ESTADO.get("cnpj") or "")
        try:
            e = empresa(cnpj)
        except KeyError:
            return {"ok": False, "erro": "Empresa não cadastrada no Espartano."}
        if chave and chave[9:23] != e["cnpj"]:
            return {"ok": False, "erro": "Esta chave de acesso não é desta empresa."}
        item = download_registrar(e["cnpj"], numero, chave, quem)
        comunicar(e, EXECUTORES[quem]["nome"], f"Emiti a NFS-e nº {numero or chave[23:36].lstrip('0')} e avisei o {NOME}. "
                                               "Falta baixar o PDF e o XML.")
    elif teste:
        cnpj = so_digitos(cnpj) or so_digitos((ia_trabalhando() or {}).get("cnpj") or ESTADO.get("cnpj") or "")
        try:
            e = empresa(cnpj)
        except KeyError:
            return {"ok": False, "erro": "Empresa não cadastrada no Espartano."}
        item = download_registrar(e["cnpj"], "", "", quem, simulada=True)
        comunicar(e, EXECUTORES[quem]["nome"], f"Teste em rascunho concluído e avisado ao {NOME} (nada foi emitido).")
    elif not fim:
        return {"ok": False, "erro": "Informe o número ou a chave da nota, ou fim=1 se terminou sem emitir."}
    ia_terminar()
    if item and baixar == "app":
        r = downloads_esperar_app([item["id"]])
        if r.get("ok"):
            item["estado"] = "aguardando_app"
    elif item and baixar == "portal":
        downloads_mudar([item["id"]], visto=True, escolha="portal")
        portal_ir("/Notas/Rascunhos" if item.get("simulada") else "/Notas/Emitidas")
    trazer_espartano()
    return {"ok": True, "item": item}


def pagina_avisar(q):
    import html as _h
    quem = q.get("quem") if q.get("quem") in EXECUTORES else "claude"
    nome = EXECUTORES[quem]["nome"]
    dados = {"quem": quem, "cnpj": so_digitos(q.get("cnpj", "")), "numero": so_digitos(q.get("numero", "")),
             "chave": so_digitos(q.get("chave", "")), "fim": bool(q.get("fim")), "teste": bool(q.get("teste")),
             "baixar": q.get("baixar") if q.get("baixar") in ("app", "portal") else ""}
    if dados["numero"] or dados["chave"]:
        try:
            e = empresa(dados["cnpj"] or ESTADO.get("cnpj") or "")
            emp = e.get("fantasia") or e.get("razao") or doc_fmt(e["cnpj"])
        except KeyError:
            emp = doc_fmt(dados["cnpj"])
        texto = f"O {nome} emitiu a nota nº {dados['numero'] or '?'} de {emp} e terminou."
    elif dados["teste"]:
        texto = f"O {nome} terminou o TESTE em rascunho (nada foi emitido). O {NOME} vai mostrar as mensagens do fim como simulação."
    else:
        texto = f"O {nome} terminou o trabalho."
    return ("<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><title>Avisar o " + NOME + "</title>"
            f"<meta name='espartano-token' content='{TOKEN}'>"
            "<style>body{background:#0f1720;color:#e6edf3;font:16px/1.5 system-ui;display:grid;place-items:center;min-height:90vh}"
            "div{max-width:560px;text-align:center}button{font:600 18px system-ui;padding:12px 26px;border-radius:12px;border:0;"
            "background:#2F80FF;color:#fff;cursor:pointer}</style></head><body><div>"
            f"<h2>🛡️ Avisar o {NOME}</h2><p id='t'>{_h.escape(texto)}</p>"
            "<button id='ok'>Confirmar</button><p id='r'></p></div><script>"
            f"const D={json.dumps(dados)};"
            "document.getElementById('ok').onclick=async()=>{const tk=document.querySelector('meta[name=espartano-token]').content;"
            "const r=await (await fetch('/api/avisar',{method:'POST',headers:{'Content-Type':'application/json','X-Espartano-Token':tk},"
            "body:JSON.stringify(D)})).json();document.getElementById('r').textContent=r.ok?"
            f"'Pronto! O {NOME} já está na frente e vai perguntar como baixar. Pode fechar esta aba.':('Erro: '+(r.erro||''));"
            "if(r.ok)document.getElementById('ok').disabled=true;};</script></body></html>")


# =====================================================================================================================
# Ocupado / status, trava de login e cancelamento de notas (1.4.4)
# =====================================================================================================================
ARQ_LOGIN_LOCK = DADOS / "login.lock"
CANCEL_ESTADO = {"rodando": False, "cnpj": "", "etapa": "", "mensagem": "", "resultados": {}}


def _lock_login_ler():
    lk = _ler(ARQ_LOGIN_LOCK, None)
    if lk and time.time() - float(lk.get("desde") or 0) < 6 * 60:
        return lk
    return None


def lock_login_pegar(quem, cnpj="", executor=""):
    """Um login por vez, entre a tela e a linha de comando. Devolve None se pegou; senão, a mensagem de quem está."""
    with _TRAVA_LOCK:
        lk = _lock_login_ler()
        if lk and lk.get("pid") != os.getpid():
            return f"Login em andamento por {lk.get('quem', '?')} (desde {time.strftime('%H:%M:%S', time.localtime(lk['desde']))}). Espere terminar."
        if lk and lk.get("pid") == os.getpid() and ESTADO.get("_login_ativo"):
            return f"Login em andamento por {lk.get('quem', '?')}. Espere terminar."
        DADOS.mkdir(exist_ok=True)
        _gravar(ARQ_LOGIN_LOCK, {"quem": quem, "pid": os.getpid(), "desde": time.time(), "cnpj": so_digitos(cnpj), "executor": executor})
        ESTADO["_login_ativo"] = True
        return None


def lock_login_soltar():
    with _TRAVA_LOCK:
        lk = _ler(ARQ_LOGIN_LOCK, None)
        if lk and lk.get("pid") == os.getpid():
            ARQ_LOGIN_LOCK.unlink(missing_ok=True)
        ESTADO["_login_ativo"] = False


_TRAVA_LOCK = threading.Lock()


ARQ_FILA_ESTADO = DADOS / "fila_estado.json"


def publicar_fila():
    """Deixa o andamento da fila num arquivo: a tela acompanha mesmo quando a emissão começou pelo terminal."""
    try:
        DADOS.mkdir(exist_ok=True)
        _gravar(ARQ_FILA_ESTADO, {**{k: FILA_ESTADO[k] for k in ("rodando", "cnpj", "etapa", "teste", "mensagem")},
                                  "pid": os.getpid(), "em": time.time()})
    except Exception:
        pass


def tela_aberta():
    import socket
    try:
        with socket.create_connection(("127.0.0.1", PORTA_TELA), timeout=0.5):
            return True
    except OSError:
        return False


def _arq_trabalho():
    return DADOS / "trabalho.json"


def trabalho_loop():
    """Avisa os outros processos (terminal, Claude) quando esta tela está cancelando, conferindo/baixando ou aprendendo."""
    meu = False
    while True:
        try:
            o = None
            if CANCEL_ESTADO.get("rodando"):
                o = {"o_que": "cancelando notas", "etapa": CANCEL_ESTADO.get("etapa") or ""}
            elif BAIXAR_ESTADO.get("rodando"):
                o = {"o_que": "conferindo/baixando notas", "etapa": BAIXAR_ESTADO.get("etapa") or ""}
            elif APRENDER_ESTADO.get("rodando"):
                o = {"o_que": "aprendendo os modelos de emissão", "etapa": APRENDER_ESTADO.get("etapa") or ""}
            if o:
                _gravar(_arq_trabalho(), {**o, "pid": os.getpid(), "em": time.time()})
                meu = True
            elif meu:
                _arq_trabalho().unlink(missing_ok=True)
                meu = False
        except Exception:
            pass
        time.sleep(2)


def trabalho_externo():
    t = _ler(_arq_trabalho(), None)
    if t and t.get("pid") != os.getpid() and time.time() - float(t.get("em") or 0) < 15:
        return t
    return None


def fila_externa():
    """Fila rodando em OUTRO processo (linha de comando), se houver."""
    f = _ler(ARQ_FILA_ESTADO, None)
    if f and f.get("rodando") and f.get("pid") != os.getpid() and time.time() - float(f.get("em") or 0) < 90:
        return f
    return None


def em_andamento():
    """Qual empresa e quem está trabalhando agora (para a tela trocar sozinha). None se nada."""
    fx = fila_externa()
    if FILA_ESTADO.get("rodando") or fx:
        f = FILA_ESTADO if FILA_ESTADO.get("rodando") else fx
        return {"cnpj": f["cnpj"], "executor": "espartano", "o_que": "fila", "teste": bool(f.get("teste")), "etapa": f.get("etapa") or ""}
    if CANCEL_ESTADO.get("rodando"):
        return {"cnpj": CANCEL_ESTADO["cnpj"], "executor": "espartano", "o_que": "cancelar"}
    lk = _lock_login_ler()
    if lk and lk.get("cnpj"):
        return {"cnpj": lk["cnpj"], "executor": lk.get("executor") or "", "o_que": "login"}
    ia = ia_trabalhando()
    if ia and ia.get("cnpj"):
        return {"cnpj": ia["cnpj"], "executor": ia["quem"], "o_que": "ia"}
    return None


def ocupado():
    """O que o Espartano está fazendo agora (sem dados de cliente). O Claude e o Muse consultam antes de mexer."""
    lk = _lock_login_ler()
    ia = ia_trabalhando()
    fx = fila_externa()
    if FILA_ESTADO.get("rodando") or fx:
        f = FILA_ESTADO if FILA_ESTADO.get("rodando") else fx
        o = {"o_que": "emitindo pela fila" + (" (teste)" if f.get("teste") else ""), "quem": "Espartano",
             "etapa": f.get("etapa") or ""}
    elif APRENDER_ESTADO.get("rodando"):
        o = {"o_que": "aprendendo os modelos de emissão", "quem": "Espartano",
             "etapa": f"{APRENDER_ESTADO.get('atual', '')} · {APRENDER_ESTADO.get('etapa', '')}".strip(" ·")}
    elif CANCEL_ESTADO.get("rodando"):
        o = {"o_que": "cancelando notas", "quem": "Espartano", "etapa": CANCEL_ESTADO.get("etapa") or ""}
    elif BAIXAR_ESTADO.get("rodando"):
        o = {"o_que": "conferindo/baixando notas", "quem": "Espartano", "etapa": BAIXAR_ESTADO.get("etapa") or ""}
    elif ESTADO.get("rodando") or lk:
        o = {"o_que": "fazendo o login", "quem": (lk or {}).get("quem") or "Espartano", "etapa": ""}
    elif ia:
        o = {"o_que": "trabalhando no portal", "quem": EXECUTORES[ia["quem"]]["nome"], "etapa": "",
             "ate": time.strftime("%H:%M", time.localtime(ia["ate"]))}
    elif trabalho_externo():
        t = trabalho_externo()
        o = {"o_que": t["o_que"], "quem": "Espartano (tela)", "etapa": t.get("etapa") or ""}
    else:
        return {"ocupado": False, "mensagem": f"O {NOME} está livre. Pode começar."}
    o.update(ocupado=True, mensagem=f"Espere: {o['quem']} está {o['o_que']}. Não mexa na tela até terminar.")
    return o


def livre_para(acao):
    """Erro se outra coisa estiver usando o portal (para a fila e o cancelamento não atropelarem ninguém)."""
    o = ocupado()
    if o["ocupado"]:
        raise ValueError(f"Não dá para {acao} agora: {o['quem']} está {o['o_que']}. "
                         + ("Se ele já terminou, clique em \"Ele já terminou\" no topo." if o["o_que"] == "trabalhando no portal" else "Espere terminar."))


JS_EMITIDAS = r"""() => [...document.querySelectorAll('table tbody tr')].filter(tr => tr.querySelector('a[href*="/Notas/Visualizar/Index/"]')).map(tr => {
  const tds = [...tr.querySelectorAll('td')].map(td => td.innerText.replace(/\s+/g, ' ').trim());
  const a = tr.querySelector('a[href*="/Notas/Visualizar/Index/"]');
  // a chave vem do link Visualizar; data-chave do portal é um código cifrado, não a chave da nota
  const ch = a.getAttribute('href').split('?')[0].split('/').pop().replace(/[^0-9A-Za-z]/g, '').toUpperCase();
  return {chave: ch, situacao: tr.dataset.situacao || '', cancelar: !!tr.querySelector('.btnCancelar'), colunas: tds};
})"""


async def _pagina_portal(p):
    b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA_NAV}")
    pgs = [pg for c in b.contexts for pg in c.pages if "nfse.gov.br" in pg.url]
    if not pgs:
        raise ValueError("O portal não está aberto. Clique em Acessar portal e tente de novo.")
    return pgs[0]


def _linha_emitida(x, cnpj):
    ch = x["chave"]
    if len(ch) != 50 or ch[9:23] != cnpj:
        return None
    cols = " | ".join(x["colunas"])
    datas = re.findall(r"\d{2}/\d{2}/\d{4}", cols)
    valores = re.findall(r"R?\$?\s?\d{1,3}(?:\.\d{3})*,\d{2}", cols)
    aamm = ch[36:40]
    hoje = time.strftime("%y%m")
    if x["situacao"] and x["situacao"] != "P100_GERADA":
        prazo, pode = "já cancelada ou substituída", False
    elif not x["cancelar"]:
        prazo, pode = "fora do prazo: o portal não oferece cancelar (só com análise fiscal do município)", False
    elif aamm < hoje:
        prazo, pode = "⚠ emitida em mês anterior: a contabilidade pode já ter fechado o período. Fale com o contador.", True
    else:
        prazo, pode = "pode cancelar", True
    tomador = next((c for c in x["colunas"] if re.search(r"[A-Za-zÀ-ú]{3}", c) and not re.search(r"Gerada|Cancelad|Visualizar", c, re.I)), "")
    return {"chave": ch, "numero": ch[23:36].lstrip("0"), "emissao": datas[0] if datas else f"{ch[38:40]}/20{ch[36:38]}",
            "valor": valores[-1].replace("R$", "").strip() if valores else "", "tomador": tomador[:60],
            "situacao": x["situacao"], "pode": pode, "prazo": prazo}


# =====================================================================================================================
# Baixar notas: índice das notas do app Baixar NFS-e, conferência com o portal, download em lote (XML + PDF)
# =====================================================================================================================
BAIXAR_ESTADO = {"rodando": False, "cnpj": "", "etapa": "", "mensagem": "", "resultado": None}
TIPOS_NOTA = {"emitidas": "Emitidas", "recebidas": "Recebidas", "intermediadas": "Intermediadas"}


def _tipo_pasta(nome):
    n = _sem_acento(nome).lower()
    for k in TIPOS_NOTA:
        if n.startswith(k[:6]):
            return k
    return n


def _arq_indice():
    return DADOS / "indice_notas.json"


def _resumo_xml(conteudo, tipo=""):
    """Resumo de uma NFS-e (para listar e conferir): chave, número, datas, valor, quem emitiu e quem tomou."""
    raiz = _xml_seguro(conteudo)
    idx = {}
    for el in raiz.iter():
        idx.setdefault(el.tag.rsplit("}", 1)[-1], []).append(el)

    def t(nome, dentro=None):
        base = idx.get(dentro, [None])[0] if dentro else None
        if dentro and base is None:
            return ""
        for el in (base.iter() if base is not None else idx.get(nome, [])):
            if el.tag.rsplit("}", 1)[-1] == nome and (el.text or "").strip():
                return el.text.strip()
        return ""
    chave = next((so_chave(el.get("Id") or "") for el in idx.get("infNFSe", [])), "")
    if len(chave) != 50:
        evento = next((el for k in ("infEvento", "infPedReg", "evento") for el in idx.get(k, [])), None)
        if evento is not None or idx.get("chNFSe"):
            ch = so_chave(t("chNFSe"))
            cod = t("tpEvento") or ""
            return {"evento": True, "chave": ch, "cancela": cod.startswith("1011") or "cancel" in _sem_acento(raiz.tag).lower()
                    or bool(idx.get("e101101")) or bool(idx.get("e105102"))}
        raise ValueError("não é NFS-e")
    data = (t("dhProc") or t("dhEmi") or "")[:10]
    return {"chave": chave, "numero": t("nNFSe") or str(int(chave[23:36])), "data": data,
            "competencia": t("dCompet")[:10], "valor": t("vServ") or t("vLiq"),
            "emitente": so_digitos(t("CNPJ", "emit") or t("CPF", "emit") or chave[9:23]),
            "tomador": so_digitos(t("CNPJ", "toma") or t("CPF", "toma")), "intermediario": so_digitos(t("CNPJ", "interm") or t("CPF", "interm")),
            "servico": _cod_fmt(_cod6(t("cTribNac"))), "tipo": tipo}


def indice_notas(cnpj):
    """Lê (com cache por data do arquivo) os XMLs do app Baixar NFS-e da empresa: emitidas, recebidas,
    intermediadas e eventos de cancelamento. Tudo fica só neste computador (dados\\indice_notas.json)."""
    cnpj = so_digitos(cnpj)
    raiz = BAIXAR_APP_DIR / "XML"
    cache = _ler(_arq_indice(), {})
    meu = cache.get(cnpj) or {}
    vistos, notas, canceladas, ev_arq = set(), {}, set(), {}
    if raiz.exists():
        for p in raiz.glob("*/*/*/*/*.xml"):
            tipo = _tipo_pasta(p.parent.name)
            chave_nome = so_chave(p.stem)
            nome_ev = re.sub(r"[^0-9A-Za-z]", "", p.stem).upper()
            if tipo.startswith("evento") and len(nome_ev) >= 56:
                vistos.add(str(p))
                if nome_ev[50:56] in ("101101", "105102"):  # cancelamento / cancelamento por substituição
                    canceladas.add(nome_ev[:50])
                    ev_arq[nome_ev[:50]] = str(p)
                continue
            if tipo == "emitidas" and len(chave_nome) == 50 and chave_nome[9:23] != cnpj:
                continue  # emitida por outra empresa: nem abre
            k = str(p)
            vistos.add(k)
            mt = p.stat().st_mtime
            r = meu.get(k)
            if not r or r.get("mt") != mt:
                try:
                    r = {**_resumo_xml(p.read_bytes(), tipo), "mt": mt}
                except Exception:
                    r = {"erro": True, "mt": mt}
                meu[k] = r
            if r.get("erro"):
                continue
            if r.get("evento"):
                if r.get("cancela") and r.get("chave"):
                    canceladas.add(r["chave"])
                    ev_arq.setdefault(r["chave"], k)
                continue
            if cnpj not in (r.get("emitente"), r.get("tomador"), r.get("intermediario")):
                continue
            if r["emitente"] == cnpj:
                r["tipo"] = "emitidas"
            elif r.get("intermediario") == cnpj:
                r["tipo"] = "intermediadas"
            else:
                r["tipo"] = "recebidas"
            notas[r["chave"]] = {**r, "xml": k}
    meu = {k: v for k, v in meu.items() if k in vistos}
    cache[cnpj] = meu
    try:
        _gravar(_arq_indice(), cache)
    except Exception:
        pass
    conf = _ler(DADOS / f"conferencia_{cnpj}.json", {})
    sit_portal = conf.get("situacoes") or {}
    for ch, n in notas.items():
        sp = sit_portal.get(ch, "")
        if ch in canceladas or (sp and sp != "P100_GERADA"):
            n["situacao"] = "cancelada/substituída"
            n["evento_xml"] = ev_arq.get(ch, "")
        else:
            n["situacao"] = "regular"
    return notas


def _periodo(f):
    """f: periodo = 7 | 60 | mes | personalizado; mes = AAAA-MM; de/ate = AAAA-MM-DD."""
    hoje = time.strftime("%Y-%m-%d")
    p = str(f.get("periodo") or "7")
    if p.isdigit():
        return time.strftime("%Y-%m-%d", time.localtime(time.time() - int(p) * 86400)), hoje
    if p == "mes":
        mes = f.get("mes") or time.strftime("%Y-%m")
        a, m = int(mes[:4]), int(mes[5:7])
        fim = f"{a + (m == 12)}-{1 if m == 12 else m + 1:02d}-01"
        ultimo = time.strftime("%Y-%m-%d", time.localtime(time.mktime(time.strptime(fim, "%Y-%m-%d")) - 86400))
        return f"{mes}-01", ultimo
    if p == "ano":
        a = str(f.get("ano") or time.strftime("%Y"))
        return f"{a}-01-01", f"{a}-12-31"
    de, ate = f.get("de") or hoje, f.get("ate") or hoje
    return (de, ate) if de <= ate else (ate, de)


def notas_buscar(cnpj, filtro):
    """Lista as notas do app no período, com os filtros da tela (tipo, situação)."""
    e = empresa(cnpj)
    de, ate = _periodo(filtro)
    tipo = filtro.get("tipo") or "emitidas"
    sit = filtro.get("situacao") or "todas"
    out = []
    for n in indice_notas(e["cnpj"]).values():
        d = n.get("data") or n.get("competencia") or ""
        if not (de <= d[:10] <= ate):
            continue
        if tipo != "todas" and n["tipo"] != tipo:
            continue
        if sit == "regulares" and n["situacao"] != "regular":
            continue
        if sit == "canceladas" and n["situacao"] == "regular":
            continue
        pdf = Path(n["xml"]).with_suffix(".pdf")
        out.append({k: n.get(k, "") for k in ("chave", "numero", "data", "competencia", "valor", "tipo", "situacao", "servico",
                                                "tomador", "emitente")} | {"pdf_app": pdf.exists()})
    out.sort(key=lambda x: (x["data"], x["numero"].zfill(13)), reverse=True)
    conf = _ler(DADOS / f"conferencia_{e['cnpj']}.json", {})
    return {"ok": True, "de": de, "ate": ate, "notas": out, "app": BAIXAR_APP_DIR.exists(),
            "conferencia": {k: v for k, v in conf.items() if k != "situacoes"} or None}


def _br(d):
    return f"{d[8:10]}/{d[5:7]}/{d[:4]}"


async def _ler_portal_periodo(pg, cnpj, de, caminho="/Notas/Emitidas", maximo_paginas=60, ate=""):
    """Só lendo: usa o filtro de período do portal (FiltrarNotas). Se o filtro não responder, percorre a lista
    padrão (últimos 30 dias). Devolve {chave: (situacao, data)}."""
    achadas = {}
    ate = ate or time.strftime("%Y-%m-%d")
    await pg.goto(f"{PORTAL}{caminho}", wait_until="domcontentloaded")
    if "Login" in pg.url:
        raise SessaoExpirada("Sessão do portal expirada: clique em Acessar portal e tente de novo.")
    filtro_ok = True
    for k in range(1, maximo_paginas + 1):
        BAIXAR_ESTADO["etapa"] = f"Lendo {caminho.split('/')[-1]} no portal ({_br(de)} a {_br(ate)}, página {k})"
        try:  # o filtro do portal é um GET com as datas (o POST FiltrarNotas só devolve o endereço deste GET)
            from urllib.parse import quote
            await pg.goto(f"{PORTAL}{caminho}?pg={k}&col=data_desc&datainicio={quote(_br(de), safe='')}&datafim={quote(_br(ate), safe='')}",
                          wait_until="domcontentloaded")
            if "Login" in pg.url:
                raise SessaoExpirada("Sessão do portal expirada: clique em Acessar portal e tente de novo.")
            r = {"linhas": await pg.evaluate(JS_EMITIDAS),
                 "total": await pg.evaluate("() => +((document.body.innerText.match(/Total de (\\d+) registros/) || [])[1] || 0)")}
        except SessaoExpirada:
            raise
        except Exception:
            r = {"erro": "js"}
        if r.get("erro") or (k == 1 and "datainicio=" not in pg.url):
            filtro_ok = k > 1  # o portal não aceitou o filtro: confere pela lista padrão (últimos 30 dias)
            break
        for x in r["linhas"]:
            if len(x["chave"]) != 50:
                continue
            datas = re.findall(r"(\d{2})/(\d{2})/(\d{4})", " | ".join(x["colunas"]))
            d = f"{datas[0][2]}-{datas[0][1]}-{datas[0][0]}" if datas else f"20{x['chave'][36:38]}-{x['chave'][38:40]}-01"
            achadas[x["chave"]] = (x["situacao"] or "P100_GERADA", d)
        if len(r["linhas"]) < 15 or (r.get("total") and k * 15 >= r["total"]):
            break
    if filtro_ok:
        return achadas
    BAIXAR_ESTADO["_sem_filtro"] = True
    achadas = {}
    for k in range(1, maximo_paginas + 1):
        BAIXAR_ESTADO["etapa"] = f"Lendo {caminho.split('/')[-1]} no portal (página {k})"
        await pg.goto(f"{PORTAL}{caminho}" + (f"?pg={k}" if k > 1 else ""), wait_until="domcontentloaded")
        if "Login" in pg.url:
            raise SessaoExpirada("Sessão do portal expirada: clique em Acessar portal e tente de novo.")
        linhas = await pg.evaluate(JS_EMITIDAS)
        mais_antiga = "9999"
        for x in linhas:
            if len(x["chave"]) != 50:
                continue
            datas = re.findall(r"(\d{2})/(\d{2})/(\d{4})", " | ".join(x["colunas"]))
            d = f"{datas[0][2]}-{datas[0][1]}-{datas[0][0]}" if datas else f"20{x['chave'][36:38]}-{x['chave'][38:40]}-01"
            achadas[x["chave"]] = (x["situacao"] or "P100_GERADA", d)
            mais_antiga = min(mais_antiga, d)
        if len(linhas) < 15 or mais_antiga < de:
            break
    return achadas



async def _ler_portal_janelas(pg, cnpj, de, ate, caminho):
    """O filtro do portal aceita no máximo 30 dias: divide o período em janelas e junta o resultado."""
    import datetime as _dt
    ate = ate or time.strftime("%Y-%m-%d")
    ini, fim, achadas = _dt.date.fromisoformat(de), _dt.date.fromisoformat(ate), {}
    while ini <= fim:
        j_fim = min(fim, ini + _dt.timedelta(days=29))
        achadas.update(await _ler_portal_periodo(pg, cnpj, ini.isoformat(), caminho, ate=j_fim.isoformat()))
        ini = j_fim + _dt.timedelta(days=1)
    return achadas

def conferir_portal(cnpj, filtro, quem="Você"):
    """Confere, só lendo, o que está no portal × o que está no app Baixar NFS-e, no período. Roda em segundo plano."""
    e = empresa(cnpj)
    if BAIXAR_ESTADO["rodando"]:
        raise ValueError("Já há uma conferência ou um download em andamento.")
    livre_para("conferir as notas no portal")
    de, ate = _periodo(filtro)
    BAIXAR_ESTADO.update(rodando=True, cnpj=e["cnpj"], etapa="Começando", mensagem="", resultado=None, _sem_filtro=False)

    def rodar():
        try:
            if so_digitos(ESTADO.get("cnpj") or "") != e["cnpj"] or not (ESTADO.get("ultimo") or {}).get("ok"):
                BAIXAR_ESTADO["etapa"] = "Fazendo o login no portal"
                lg = fazer_login(e["cnpj"], "espartano", origem="baixar")
                if not lg.get("ok"):
                    raise RuntimeError("login não confirmado: " + str(lg.get("erro") or "")[:150])
                ESTADO["cnpj"] = e["cnpj"]

            async def ler():
                from playwright.async_api import async_playwright
                async with async_playwright() as p:
                    pg = await _pagina_portal(p)
                    emit = await _ler_portal_janelas(pg, e["cnpj"], de, ate, "/Notas/Emitidas")
                    try:
                        rec = await _ler_portal_janelas(pg, e["cnpj"], de, ate, "/Notas/Recebidas")
                    except SessaoExpirada:
                        raise
                    except Exception:
                        rec = None
                    return emit, rec
            emit, rec = asyncio.run(ler())
            no_periodo = lambda d: {ch: v for ch, v in d.items() if de <= v[1] <= ate}
            emit = no_periodo(emit)
            rec = no_periodo(rec) if rec is not None else None
            if rec == {} and any(n["tipo"] == "recebidas" and de <= (n.get("data") or "")[:10] <= ate for n in indice_notas(e["cnpj"]).values()):
                rec = None  # portal vazio mas o app tem recebidas: pode ser leitura falha; não acusa sem ter certeza
            app = {ch: n for ch, n in indice_notas(e["cnpj"]).items() if de <= (n.get("data") or n.get("competencia") or "")[:10] <= ate}
            app_emit = {ch for ch, n in app.items() if n["tipo"] == "emitidas"}
            app_rec = {ch for ch, n in app.items() if n["tipo"] == "recebidas"}
            conta = lambda d, s: sum(1 for v in d.values() if (v[0] == "P100_GERADA") == s)
            r = {"quando": time.strftime("%d/%m/%Y %H:%M"), "de": de, "ate": ate,
                 "portal_emitidas": len(emit), "portal_autorizadas": conta(emit, True), "portal_canceladas": conta(emit, False),
                 "app_emitidas": len(app_emit),
                 "faltam_no_app": sorted(set(emit) - app_emit), "so_no_app": sorted(app_emit - set(emit)),
                 "portal_recebidas": len(rec) if rec is not None else None, "app_recebidas": len(app_rec),
                 "recebidas_faltam_no_app": sorted(set(rec or {}) - app_rec) if rec is not None else []}
            limite30 = time.strftime("%Y-%m-%d", time.localtime(time.time() - 30 * 86400))
            if de < limite30 and BAIXAR_ESTADO.get("_sem_filtro"):  # sem o filtro, a lista do portal só mostra os últimos 30 dias
                r["parcial"] = f"o portal mostra só os últimos 30 dias: conferido de {limite30} em diante"
                r["so_no_app"] = [ch for ch in r["so_no_app"] if (app[ch].get("data") or "")[:10] >= limite30]
            r["bate"] = not r["faltam_no_app"] and not r["so_no_app"] and not r["recebidas_faltam_no_app"]
            sit = (_ler(DADOS / f"conferencia_{e['cnpj']}.json", {}).get("situacoes") or {})
            sit.update({ch: v[0] for ch, v in {**emit, **(rec or {})}.items()})
            _gravar(DADOS / f"conferencia_{e['cnpj']}.json", {**r, "situacoes": sit})
            r["relatorio"] = str(relatorio_conferencia(e, r))
            BAIXAR_ESTADO["resultado"] = r
            BAIXAR_ESTADO["mensagem"] = ("✅ O app bate com o portal." if r["bate"] else
                                         f"⚠ Diferença: faltam {len(r['faltam_no_app'])} emitida(s) no app"
                                         + (f", {len(r['so_no_app'])} só no app" if r["so_no_app"] else "")
                                         + (f", {len(r['recebidas_faltam_no_app'])} recebida(s) faltando no app" if r["recebidas_faltam_no_app"] else "")
                                         + ". Sincronize o app Baixar NFS-e e confira de novo.")
            comunicar(e, NOME, f"Conferência portal × app Baixar NFS-e ({de} a {ate}), pedida por {quem}: {BAIXAR_ESTADO['mensagem']}")
        except Exception as erro:
            BAIXAR_ESTADO["mensagem"] = f"⚠ Não consegui conferir: {str(erro)[:200]}"
        finally:
            BAIXAR_ESTADO.update(rodando=False, etapa="")
    threading.Thread(target=rodar, daemon=True).start()
    return {"ok": True}


def relatorio_conferencia(e, r):
    pasta = pasta_empresa(e) / "relatorios"
    pasta.mkdir(parents=True, exist_ok=True)
    arq = pasta / f"conferencia {r['de']} a {r['ate']}.md"
    linhas = [f"# Conferência de notas: portal × app Baixar NFS-e", "",
              f"- Período: {r['de']} a {r['ate']} · conferido em {r['quando']}", "",
              "| | Portal | App Baixar NFS-e |", "|---|---|---|",
              f"| Emitidas | {r['portal_emitidas']} ({r['portal_autorizadas']} autorizadas, {r['portal_canceladas']} canceladas/substituídas) | {r['app_emitidas']} |",
              f"| Recebidas | {r['portal_recebidas'] if r['portal_recebidas'] is not None else 'não conferido'} | {r['app_recebidas']} |", "",
              "**Resultado:** " + ("o app bate com o portal." if r["bate"] else "há diferença (abaixo).")]
    for titulo, lista in (("Emitidas no portal que faltam no app", r["faltam_no_app"]), ("Emitidas só no app", r["so_no_app"]),
                          ("Recebidas no portal que faltam no app", r["recebidas_faltam_no_app"])):
        if lista:
            linhas += ["", f"## {titulo} ({len(lista)})"] + [f"- nº {int(ch[23:36])} · chave {ch}" for ch in lista]
    arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return arq


def pasta_downloads():
    p = Path(os.environ.get("USERPROFILE") or Path.home()) / "Downloads"
    return p if p.exists() else Path.home()


def escolher_pasta():
    """Abre a janela do Windows para escolher uma pasta (no computador da pessoa)."""
    cod = ("import tkinter as t, tkinter.filedialog as f; r=t.Tk(); r.withdraw(); r.attributes('-topmost', True); "
           "print(f.askdirectory(title='Onde salvar as notas?') or '')")
    exe = sys.executable.replace("python.exe", "pythonw.exe") if sys.executable.lower().endswith("python.exe") else sys.executable
    r = subprocess.run([exe, "-c", cod], capture_output=True, text=True, timeout=600, creationflags=0x08000000 if os.name == "nt" else 0)
    p = (r.stdout or "").strip()
    return {"ok": bool(p), "pasta": p}


def notas_baixar(cnpj, chaves, destino="", lembrar=False):
    """Copia o XML das notas marcadas (do app Baixar NFS-e) e baixa o PDF (DANFSe) pelo portal logado.
    destino vazio = pasta Downloads (ou a pasta padrão salva). Roda em segundo plano."""
    e = empresa(cnpj)
    if BAIXAR_ESTADO["rodando"]:
        raise ValueError("Já há uma conferência ou um download em andamento.")
    cfg = config()
    pasta = Path(destino or cfg.get("pasta_baixar") or pasta_downloads())
    if not pasta.is_dir():
        raise ValueError("Essa pasta não existe neste computador.")
    if lembrar:
        salvar_config({"pasta_baixar": str(pasta)})
    idx = indice_notas(e["cnpj"])
    alvo = [idx[so_chave(c)] for c in chaves if so_chave(c) in idx]
    if not alvo:
        raise ValueError("Marque pelo menos uma nota.")
    nome = re.sub(r'[\\/:*?"<>|]', "", e.get("fantasia") or e.get("razao") or e["cnpj"])[:60].strip()
    final = pasta / f"NFS-e {nome}"
    final.mkdir(parents=True, exist_ok=True)
    portal_livre = not ocupado()["ocupado"]  # emissão/login de outro: não mexe no portal, os PDF ficam para o app
    BAIXAR_ESTADO.update(rodando=True, cnpj=e["cnpj"], etapa="Copiando os XML", mensagem="", resultado=None)

    def rodar():
        xmls, pdfs_app, faltam_pdf = 0, 0, []
        try:
            for n in alvo:
                canc = n.get("situacao") != "regular"
                base = final / f"NFSe {n['numero']} - {n['tipo']}{' - CANCELADA' if canc else ''} - {n['chave']}"
                shutil.copy2(n["xml"], base.with_suffix(".xml"))
                xmls += 1
                if canc and n.get("evento_xml") and Path(n["evento_xml"]).exists():  # junto, o XML do evento de cancelamento
                    shutil.copy2(n["evento_xml"], final / f"NFSe {n['numero']} - evento de cancelamento - {n['chave']}.xml")
                pdf_app = Path(n["xml"]).with_suffix(".pdf")
                if pdf_app.exists():
                    shutil.copy2(pdf_app, base.with_suffix(".pdf"))
                    pdfs_app += 1
                else:
                    faltam_pdf.append((n["chave"], base.with_suffix(".pdf")))
            pdf_portal = []  # o portal só entrega o PDF depois do "não sou robô" (é da pessoa)
            sem = len(faltam_pdf) - len(pdf_portal)
            BAIXAR_ESTADO["resultado"] = {"pasta": str(final), "xml": xmls, "pdf": pdfs_app + len(pdf_portal), "sem_pdf": sem}
            BAIXAR_ESTADO["mensagem"] = (f"✅ {xmls} XML e {pdfs_app + len(pdf_portal)} PDF salvos em {final}."
                                         + (f" PDF (DANFSe) de {sem} nota(s): gere no app Baixar NFS-e (marque as notas → Zip > PDF/DANFSe) "
                                            "ou baixe no portal (o \"não sou robô\" é seu)." if sem else ""))
            comunicar(e, NOME, f"Baixei {xmls} nota(s) (XML) e {pdfs_app + len(pdf_portal)} PDF para a pasta escolhida.")
            try:
                os.startfile(str(final))
            except Exception:
                pass
        except Exception as erro:
            BAIXAR_ESTADO["mensagem"] = f"⚠ Não consegui baixar: {str(erro)[:200]}"
        finally:
            BAIXAR_ESTADO.update(rodando=False, etapa="")
    threading.Thread(target=rodar, daemon=True).start()
    return {"ok": True, "pasta": str(final)}


PERIODOS_PAINEL = {"mes": "este mês", "30": "últimos 30 dias", "60": "últimos 60 dias", "ano": "este ano", "tudo": "todo o período"}


def resumo_notas(cnpj, periodo=None):
    """Painel da tela inicial: o que está no app Baixar NFS-e no período escolhido e a última conferência com o portal.
    periodo: mes | 30 | 60 | ano | tudo (fica guardado em config periodo_painel)."""
    e = empresa(cnpj)
    if periodo is not None:
        periodo = str(periodo)
        if periodo not in PERIODOS_PAINEL:
            raise ValueError("Período inválido.")
        salvar_config({"periodo_painel": periodo})
    periodo = str(periodo or config().get("periodo_painel") or "mes")
    if periodo not in PERIODOS_PAINEL:
        periodo = "mes"
    idx = indice_notas(e["cnpj"]) if BAIXAR_APP_DIR.exists() else {}
    de, ate = ("0000-00-00", "9999-99-99") if periodo == "tudo" else _periodo({"periodo": periodo})
    no = [n for n in idx.values() if de <= (n.get("data") or n.get("competencia") or "")[:10] <= ate]
    mes, ano = time.strftime("%Y-%m"), time.strftime("%Y")
    c = lambda lst, f: sum(1 for n in lst if f(n))
    conf = _ler(DADOS / f"conferencia_{e['cnpj']}.json", {})
    valor = round(sum(float((n.get("valor") or "0").replace(",", ".")) for n in no
                      if n["tipo"] == "emitidas" and n["situacao"] == "regular"), 2)
    return {"ok": True, "app": BAIXAR_APP_DIR.exists(), "periodo": periodo, "periodo_nome": PERIODOS_PAINEL[periodo],
            "periodos": PERIODOS_PAINEL, "de": "" if periodo == "tudo" else de, "ate": "" if periodo == "tudo" else ate,
            "emitidas": c(no, lambda n: n["tipo"] == "emitidas"),
            "emitidas_mes": c(idx.values(), lambda n: n["tipo"] == "emitidas" and (n.get("data") or "")[:7] == mes),
            "emitidas_ano": c(idx.values(), lambda n: n["tipo"] == "emitidas" and (n.get("data") or "")[:4] == ano),
            "canceladas": c(no, lambda n: n["tipo"] == "emitidas" and n["situacao"] != "regular"),
            "recebidas": c(no, lambda n: n["tipo"] == "recebidas"),
            "intermediadas": c(no, lambda n: n["tipo"] == "intermediadas"),
            "valor": valor, "valor_mes": valor if periodo == "mes" else None,
            "conferencia": {k: v for k, v in conf.items() if k not in ("situacoes",)} or None}

def filtros_salvos(acao="listar", nome="", filtro=None):
    cfg = config()
    fs = dict(cfg.get("filtros_baixar") or {})
    if acao == "salvar":
        nome = " ".join((nome or "").split())[:40]
        if not nome:
            raise ValueError("Dê um nome ao filtro.")
        fs[nome] = {k: (filtro or {}).get(k, "") for k in ("tipo", "situacao", "periodo", "mes", "ano", "de", "ate")}
        salvar_config({"filtros_baixar": fs})
    elif acao == "apagar":
        fs.pop(nome, None)
        salvar_config({"filtros_baixar": fs})
    return {"ok": True, "filtros": fs}


def cancelar_listar(cnpj, paginas=4):
    """Lê as notas emitidas (até 60) direto do portal, só lendo, e diz quais ainda podem ser canceladas."""
    e = empresa(cnpj)
    if ESTADO.get("cnpj") and so_digitos(ESTADO["cnpj"]) != e["cnpj"]:
        raise ValueError("O portal está logado em outra empresa. Entre nesta empresa primeiro.")
    livre_para("ler as notas")

    async def ler():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            pg = await _pagina_portal(p)
            notas = []
            for k in range(1, paginas + 1):
                await pg.goto(f"{PORTAL}/Notas/Emitidas" + (f"?pg={k}" if k > 1 else ""), wait_until="domcontentloaded")
                if "Login" in pg.url:
                    raise SessaoExpirada("Sessão do portal expirada: clique em Acessar portal e tente de novo.")
                linhas = await pg.evaluate(JS_EMITIDAS)
                notas += [n for n in (_linha_emitida(x, e["cnpj"]) for x in linhas) if n]
                if len(linhas) < 15:
                    break
            return notas
    CANCEL_ESTADO.update(rodando=True, cnpj=e["cnpj"], etapa="Lendo as notas emitidas no portal", mensagem="")
    try:
        notas = asyncio.run(ler())
    finally:
        CANCEL_ESTADO.update(rodando=False, etapa="")
    return {"ok": True, "notas": notas}


def cancelar_notas(cnpj, chaves, motivo, justificativa, confirmacao, conferido=False):
    """Cancela as notas marcadas, uma de cada vez, na aba do portal. Só pela tela, com a pessoa digitando CANCELAR."""
    if (confirmacao or "").strip().upper() != "CANCELAR":
        raise ValueError("Para cancelar, digite CANCELAR na caixa de confirmação.")
    e = empresa(cnpj)
    chaves = [so_chave(c) for c in chaves if len(so_chave(c)) == 50 and so_chave(c)[9:23] == e["cnpj"]]
    if not chaves:
        raise ValueError("Marque pelo menos uma nota desta empresa.")
    if str(motivo) not in ("1", "2", "9"):
        raise ValueError("Escolha o motivo: 1 Erro na emissão, 2 Serviço não prestado ou 9 Outros.")
    justificativa = " ".join((justificativa or "").split())
    if not 15 <= len(justificativa) <= 255:
        raise ValueError("A justificativa precisa ter de 15 a 255 letras (regra do portal).")
    if ESTADO.get("cnpj") and so_digitos(ESTADO["cnpj"]) != e["cnpj"]:
        raise ValueError("O portal está logado em outra empresa. Entre nesta empresa primeiro.")
    livre_para("cancelar")
    CANCEL_ESTADO.update(rodando=True, cnpj=e["cnpj"], etapa="", mensagem="", resultados={})

    def rodar():
        ok = 0
        try:
            async def tudo():
                from playwright.async_api import async_playwright
                async with async_playwright() as p:
                    pg = await _pagina_portal(p)
                    for k, ch in enumerate(chaves, 1):
                        CANCEL_ESTADO["etapa"] = f"Cancelando a nota nº {ch[23:36].lstrip('0')} ({k} de {len(chaves)})"
                        try:
                            r = await cancelar_nota_portal(pg, ch, motivo, justificativa, conferido)
                        except Exception as ex:
                            r = {"resultado": f"erro: {str(ex)[:150]}", "ok": False}
                        if r["ok"]:
                            v = await _achar_linha(pg, ch)
                            if v.get("situacao") and "CANCELADA" not in v["situacao"].upper():
                                r = {"resultado": f"o portal disse cancelada, mas a lista mostra {v['situacao']}: conferir", "ok": False}
                        CANCEL_ESTADO["resultados"][ch] = r
                        comunicar(e, NOME, f"Cancelamento da NFS-e nº {ch[23:36].lstrip('0')}: {r['resultado']}.")
            asyncio.run(tudo())
        except Exception as ex:
            CANCEL_ESTADO["mensagem"] = f"Parou com erro: {str(ex)[:200]}"
        finally:
            ok = sum(1 for r in CANCEL_ESTADO["resultados"].values() if r["ok"])
            CANCEL_ESTADO.update(rodando=False, etapa="",
                                 mensagem=(CANCEL_ESTADO["mensagem"] + " " if CANCEL_ESTADO["mensagem"] else "")
                                 + f"{ok} de {len(chaves)} nota(s) cancelada(s). Confira em Notas Emitidas no portal.")
            trazer_espartano()
    t = threading.Thread(target=rodar, daemon=True)
    t.start()
    CANCEL_ESTADO["_thread"] = t
    return {"ok": True}


# ---- portado do Dragon (portal_acoes.py), mapeado lendo o portal: Notas/Emitidas → .btnCancelar → #modalCancelamento
JS_CANCEL_ESTADO = r"""() => {
  const vis = e => e && (e.offsetWidth || e.offsetHeight || e.getClientRects().length);
  const txt = document.body.innerText.replace(/\s+/g, ' ');
  const erroAss = document.getElementById('erroAssinatura');
  const jc = [...document.querySelectorAll('.jconfirm-box')].filter(vis).map(e => e.innerText.replace(/\s+/g, ' ').trim());
  const modal = document.getElementById('modalCancelamento');
  return {sucesso: /A NFS-e foi cancelada com sucesso/i.test(txt),
          analise_registrada: /pedido de análise fiscal para cancelamento foi registrado/i.test(txt),
          analise_pergunta: jc.find(t => /análise fiscal/i.test(t) && /Deseja/i.test(t)) || '',
          erro_assinatura: vis(erroAss) ? erroAss.innerText.trim() : '',
          nao_possivel: (txt.match(/Não foi possível realizar esta operação\.?\s*([^.]{0,200})/i) || [])[0] || '',
          validacao: modal ? [...modal.querySelectorAll('.field-validation-error, .text-danger')].map(e => e.innerText.trim()).filter(Boolean).join(' · ') : '',
          modal_aberto: vis(modal) && !!(document.getElementById('MotivoCancelamento') || modal.querySelector('select, .chosen-container')),
          alertas: jc};
}"""


async def _achar_linha(pg, chave):
    for pagina in range(1, 40):
        await pg.goto(f"{PORTAL}/Notas/Emitidas" + (f"?pg={pagina}" if pagina > 1 else ""), wait_until="domcontentloaded")
        if "Login" in pg.url:
            raise SessaoExpirada("Sessão do portal expirada: clique em Acessar portal e tente de novo.")
        info = await pg.evaluate("""ch => { const a = document.querySelector(`a[href$="/Notas/Visualizar/Index/${ch}"]`);
            const tr = a && a.closest('tr'); return {achou: !!tr, situacao: tr ? (tr.dataset.situacao || '') : '',
            tem_botao: !!(tr && tr.querySelector('.btnCancelar')), linhas: document.querySelectorAll('table tbody a[href*="/Notas/Visualizar/Index/"]').length,
            total: +(document.body.innerText.match(/Total de (\\d+) registros/)?.[1] || 0)}; }""", chave)
        if info["achou"] or not info["linhas"] or pagina * 15 >= info["total"]:
            return info
    return {"achou": False}


async def cancelar_nota_portal(pg, chave, motivo, justificativa, conferido=False, espera_conferido=600):
    linha = await _achar_linha(pg, chave)
    if not linha.get("achou"):
        return {"resultado": "não encontrada na lista do portal", "ok": False}
    if linha.get("situacao") and linha["situacao"] != "P100_GERADA":
        return {"resultado": f"não está ativa no portal ({linha['situacao']})", "ok": False}
    if not linha.get("tem_botao"):
        return {"resultado": "o portal não oferece 'Cancelar' para esta nota (fora do prazo)", "ok": False}
    await pg.evaluate("""ch => { const a = document.querySelector(`a[href$="/Notas/Visualizar/Index/${ch}"]`);
        jQuery(a.closest('tr')).find('.btnCancelar').first().trigger('click'); }""", chave)
    fim, est = time.time() + 40, {}
    while time.time() < fim:
        est = await pg.evaluate(JS_CANCEL_ESTADO)
        if est["modal_aberto"] or est["analise_pergunta"] or est["alertas"]:
            break
        await asyncio.sleep(0.3)
    if est.get("analise_pergunta"):  # fora do prazo: NUNCA pedir análise fiscal sozinho
        try:
            await pg.locator(".jconfirm button:has-text('Não')").first.click(timeout=5000)
        except Exception:
            pass
        return {"resultado": "fora do prazo de cancelamento: só com análise fiscal do município (NÃO foi pedida)", "ok": False}
    if not est.get("modal_aberto"):
        return {"resultado": "a janela de cancelamento não abriu: " + " · ".join(est.get("alertas") or [])[:200], "ok": False}
    await pg.evaluate("""([m, j]) => { const s = document.getElementById('MotivoCancelamento');
        jQuery(s).val(m).trigger('change').trigger('chosen:updated');
        const t = document.getElementById('Justificativa'); t.value = j; jQuery(t).trigger('input').trigger('change'); }""",
                      [str(motivo), justificativa])
    if conferido:
        await pg.bring_to_front()
        CANCEL_ESTADO["etapa"] = "Confira no portal e clique em 'Cancelar NFS-e' (ou Fechar para desistir)"
        limite = time.time() + espera_conferido
    else:
        await pg.locator("#modalCancelamento #btnSubmit").click(timeout=15000)
        limite = time.time() + 120
    while time.time() < limite:
        await asyncio.sleep(0.7)
        try:
            est = await pg.evaluate(JS_CANCEL_ESTADO)
        except Exception:
            continue
        if est["sucesso"]:
            return {"resultado": "cancelada", "ok": True}
        if est["analise_registrada"]:
            return {"resultado": "pedido de análise fiscal registrado (não é cancelamento imediato)", "ok": False}
        if est["erro_assinatura"]:
            return {"resultado": "o portal pediu o Assinador SERPRO: " + est["erro_assinatura"][:180], "ok": False}
        if est["nao_possivel"]:
            return {"resultado": est["nao_possivel"][:200], "ok": False}
        if est["validacao"]:
            return {"resultado": "o portal recusou: " + est["validacao"][:200], "ok": False}
        if conferido and not est["modal_aberto"]:
            return {"resultado": "janela fechada sem cancelar (desistência)", "ok": False}
    return {"resultado": "sem resposta do portal no tempo esperado: conferir em Notas Emitidas", "ok": False}


def portal_ir(caminho):
    """Leva a aba do portal (a única) para uma página, sem abrir aba nova."""
    url = PORTAL + caminho

    async def ir():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA_NAV}")
            pgs = [pg for c in b.contexts for pg in c.pages if "nfse.gov.br" in pg.url]
            if not pgs:
                return False
            await pgs[0].goto(url, wait_until="domcontentloaded")
            await pgs[0].bring_to_front()
            return True
    try:
        if asyncio.run(ir()):
            return {"ok": True}
    except Exception:
        pass
    mostrar_url(url)
    return {"ok": True}


# =====================================================================================================================
# Planilha da fila: modelo para baixar, preencher no Excel e importar
# =====================================================================================================================
COLUNAS_PLANILHA = [("competencia", "Data de competência (dd/mm/aaaa)"), ("tomador", "CPF/CNPJ do tomador"),
                    ("email", "E-mail do tomador"), ("telefone", "Telefone"), ("servico", "Código do serviço (ex.: 17.19.01)"),
                    ("complementar", "Código complementar municipal"), ("nbs", "NBS"), ("descricao", "Descrição do serviço"),
                    ("valor", "Valor (R$)"), ("iss_retido", "ISS retido (sim/não)"), ("aliquota_iss", "Alíquota do Simples (%)"),
                    ("municipio_prestacao", "Local da prestação (Município/UF)"), ("info_complementar", "Informações complementares")]


def planilha_modelo():
    import csv
    import io
    s = io.StringIO()
    w = csv.writer(s, delimiter=";")
    w.writerow([t for _, t in COLUNAS_PLANILHA])
    return "\ufeff" + s.getvalue()


def _linhas_planilha(nome, conteudo_b64):
    import csv
    import io
    dados = base64.b64decode(conteudo_b64)
    if nome.lower().endswith(".xlsx"):
        try:
            import openpyxl
        except ImportError:
            raise ValueError("Para ler .xlsx rode o INSTALAR.bat de novo, ou salve a planilha como CSV.")
        ws = openpyxl.load_workbook(io.BytesIO(dados), read_only=True, data_only=True).active
        linhas = [["" if c is None else (c.strftime("%d/%m/%Y") if hasattr(c, "strftime") else str(c)) for c in r]
                  for r in ws.iter_rows(values_only=True)]
    else:
        texto = dados.decode("utf-8-sig", errors="replace")
        sep = ";" if texto.count(";") >= texto.count(",") else ","
        linhas = list(csv.reader(io.StringIO(texto), delimiter=sep))
    return [l for l in linhas if any(str(x).strip() for x in l)]


def fila_importar(cnpj, nome, conteudo_b64, quem="Você"):
    linhas = _linhas_planilha(nome, conteudo_b64)
    if len(linhas) < 2:
        raise ValueError("A planilha está vazia: preencha uma nota por linha, abaixo do cabeçalho.")
    cab = [re.sub(r"\s+", " ", str(c)).strip().lower() for c in linhas[0]]
    idx = {}
    for chave, titulo in COLUNAS_PLANILHA:
        t = titulo.lower()
        idx[chave] = next((i for i, c in enumerate(cab) if c == t or c == chave or c.startswith(t.split(" (")[0])), None)
    idx["sem_tomador"] = None  # na planilha: escreva "não identificado" na coluna do tomador
    if idx["tomador"] is None or idx["valor"] is None:
        raise ValueError("Use a planilha modelo: não achei as colunas do tomador e do valor.")
    if len(linhas) > 201:
        raise ValueError("No máximo 200 notas por planilha.")
    res = {"prontas": 0, "com_erro": 0, "linhas": []}
    for n, l in enumerate(linhas[1:], start=2):
        f = {k: (str(l[i]).strip() if i is not None and i < len(l) else "") for k, i in idx.items()}
        m = re.match(r"^(\d{2})/(\d{2})/(\d{4})$", f["competencia"])
        if m:
            f["competencia"] = f"{m[3]}-{m[2]}-{m[1]}"
        item = fila_salvar(cnpj, {"ficha": f, "pronta": True, "quem": quem})
        ok = item["status"] == "pronta"
        res["prontas" if ok else "com_erro"] += 1
        res["linhas"].append({"linha": n, "status": item["status"], "erros": item["validacao"]["erros"]})
    comunicar(empresa(cnpj), NOME, f"Importei uma planilha na fila: {res['prontas']} nota(s) pronta(s), {res['com_erro']} com erro (ficaram como rascunho).")
    return res


class _Padrao(dict):
    def __missing__(self, k):
        return ""


def executor_detectado():
    """Quem chamou o Espartano: o Claude Code define CLAUDECODE; o Muse pode definir MUSE=1 ou ESPARTANO_EXECUTOR."""
    if os.environ.get("ESPARTANO_EXECUTOR") in EXECUTORES:
        return os.environ["ESPARTANO_EXECUTOR"]
    if os.environ.get("CLAUDECODE") or os.environ.get("CLAUDE_CODE_ENTRYPOINT"):
        return "claude"
    if os.environ.get("MUSE"):
        return "muse"
    return ""


def executor_auto():
    return executor_detectado() or config().get("executor_padrao", "claude")


def gerar_prompt(cnpj, tipo, executor=None, pedido="", contato="", desde="", modo=""):
    if tipo not in MODELOS:
        raise ValueError(f"Tipo de prompt inválido: use {', '.join(MODELOS)}.")
    e = empresa(cnpj)
    executor = executor or executor_auto()
    if executor in ("voce", "espartano"):
        executor = "claude"
    pasta = pasta_empresa(e)
    pasta.mkdir(parents=True, exist_ok=True)
    via = VIAS[e["via"]] + (f" de {e.get('procurador_nome') or doc_fmt(e['procurador_cpf'])}" if e.get("procurador_cpf") else "")
    v = _Padrao(nome=NOME, razao=e.get("razao") or e.get("fantasia") or doc_fmt(e["cnpj"]), cnpj_fmt=doc_fmt(e["cnpj"]),
                pasta=str(pasta), executor_nome=EXECUTORES[executor]["nome"], perfil=PERFIL_NAV,
                comando_login=f'python "{BASE / "espartano.py"}" login {e["cnpj"]} --executor {executor}',
                pedido=pedido.strip() or "_(sem pedido escrito: pergunte à pessoa o que emitir)_",
                contato=contato.strip() or "(não indicado)", desde=desde.strip() or "hoje")
    v["porta"], v["cnpj"], v["executor"], v["horas"] = PORTA_TELA, e["cnpj"], executor, retencao_horas()
    v["ultima_atualizacao"] = e.get("ultima_atualizacao") or "nunca"
    modo = (modo or "").upper()
    if modo not in ("TESTE", "EMITIR"):
        modo = "EMITIR" if re.search(r"MODO:?\s*EMITIR|pra valer|para valer|de verdade", pedido or "", re.I) else "TESTE"
    v["modo"] = modo
    for k, t in COMO["muse" if executor == "muse" else "claude"].items():
        v["como_" + k] = t.format(porta=PORTA_TELA, cnpj=e["cnpj"], nome=NOME, pasta=str(pasta))
    if tipo == "atualizacao":
        todas = empresas()
        todas[e["cnpj"]]["ultima_atualizacao"] = time.strftime("%d/%m/%Y")
        _gravar(EMPRESAS, todas)
    if tipo == "leia":
        e = atualizar_cnaes(e["cnpj"]) or e
        v["perfil"] = perfil_md(e, executor)
        escrever_leia(e)
    v["cabecalho"] = (f"Prompt gerado em {time.strftime('%d/%m/%Y %H:%M')} pelo {NOME} {VERSAO} para o **{v['executor_nome']}**. "
                      f"Empresa **{v['razao']}**, CNPJ **{v['cnpj_fmt']}**, login por {via}.\n"
                      f"> Pasta da empresa: `{pasta}`")
    if e.get("observacoes"):
        v["cabecalho"] += f"\n> Observações do cadastro: {e['observacoes']}"
    corpo = MODELO_MUSE if executor == "muse" and tipo in ("nota", "varias") else MODELOS[tipo][2]
    texto = (corpo.strip() + "\n" + REGRAS + RODAPE[executor] + PRIVACIDADE[executor]).format_map(v)
    if executor in ("claude", "muse") and tipo in ("nota", "varias", "fila"):
        texto += "\n\n" + texto_autorizacao(e["cnpj"], executor)
    arq = pasta / f"prompt_{tipo}.md"
    arq.write_text(texto, encoding="utf-8")
    # o texto do pedido (dados do cliente) não vai para a comunicação: fica só no prompt, que é apagado no prazo
    comunicar(e, NOME, f"Gerei o prompt **{MODELOS[tipo][0]}** para o {v['executor_nome']}: `{arq.name}`.")
    return arq, texto


# =====================================================================================================================
# Login com registro (tela e linha de comando)
# =====================================================================================================================
LOG = []
ESTADO = {"rodando": False, "ultimo": None}


def log(msg):
    tipo, _, texto = msg.partition("|") if "|" in msg[:8] else ("info", "", msg)
    LOG.append({"h": time.strftime("%H:%M:%S"), "t": tipo, "m": texto})
    del LOG[:-300]
    print(f"{time.strftime('%H:%M:%S')}  {texto}", flush=True)


ULTIMO_CERT_PERFIL = {}


def login_no_perfil(e, perfil, cn):
    """Login no Chrome normal da pessoa. O Chrome não deixa programa nenhum controlar esse perfil, então:
    certificado = escolhido sozinho (política do Chrome); gov.br/senha = a pessoa digita (ou usa a senha salva no
    Chrome); procuração = a escolha da empresa representada fica com a pessoa ou com o Claude (prompt)."""
    via = e["via"]
    if via in ("certificado", "procuracao"):
        if cn and cert_auto_liberado():
            cert_auto_ligar(cn)
            log(f"passo|Certificado {cn.split(':')[0]} vai ser escolhido sozinho.")
            if reiniciar_chrome_normal():  # o Chrome aberto não relê a regra: precisa reabrir
                log("passo|Reabri o seu Chrome para ele ler a escolha do certificado (as abas que estavam abertas voltam).")
                subprocess.Popen([achar_navegador(), f"--profile-directory={perfil}", "--restore-last-session", "--new-window", URL_CERT],
                                 creationflags=0x00000008 | 0x00000200, close_fds=True)
                time.sleep(4)
                abrir_app()
            else:
                chrome_perfil(URL_CERT, perfil)
        else:
            log("aviso|Escolha o certificado na janelinha do Chrome.")
            chrome_perfil(URL_CERT, perfil)
        time.sleep(25)  # tempo do Chrome fazer a escolha; depois a regra é apagada
        cert_auto_desligar()
        ULTIMO_CERT_PERFIL[perfil] = cn
        if via == "procuracao":
            log(f"aviso|Depois de entrar, escolha a empresa representada: seta ao lado do nome → Procuração/Representação → "
                f"CNPJ {doc_fmt(e['cnpj'])} → Representar (o prompt do Claude já explica).")
    elif via == "govbr":
        chrome_perfil(URL_GOVBR, perfil)
        log(f"aviso|Abri o gov.br no seu Chrome. Digite o CPF {doc_fmt(e['procurador_cpf'])} e a senha (ou use a senha salva "
            f"no Chrome). Depois escolha a empresa representada {doc_fmt(e['cnpj'])}.")
    else:
        chrome_perfil(PORTAL + "/Login", perfil)
        log(f"aviso|Abri o login do portal no seu Chrome: entre com {doc_fmt(e['cnpj'])} e a senha (ou a senha salva no Chrome).")
    return {"ok": True, "conferir": True, "perfil": perfil,
            "erro": "Confira na aba do portal se entrou com a empresa certa (no seu Chrome o Espartano não consegue ler a página)."}


URL_CLAUDE = "https://claude.ai/new"


def enviar_claude(texto, enviar=True):
    """Botão "Enviar para o Claude": abre o Claude numa aba e manda o prompt. No navegador do Espartano o texto é
    escrito e enviado sozinho; no Chrome da pessoa (que programa nenhum controla) a tela copia o prompt e a pessoa cola."""
    if perfil_escolhido():
        chrome_perfil(URL_CLAUDE, perfil_escolhido())
        return {"ok": True, "colar": True, "msg": "Abri o Claude no seu Chrome. Cole o prompt (Ctrl+V) e envie."}
    nav_abrir()

    async def _env():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA_NAV}")
            pg = await b.contexts[0].new_page()
            await pg.goto(URL_CLAUDE, wait_until="domcontentloaded")
            caixa = pg.locator('div[contenteditable="true"]').first
            try:
                await caixa.wait_for(state="visible", timeout=25000)
            except Exception:
                return {"ok": True, "colar": True, "msg": "O Claude pediu para entrar na conta: entre na aba que abriu "
                                                          "(uma vez só), depois cole o prompt (Ctrl+V) e envie."}
            await pg.bring_to_front()
            await caixa.click()
            await pg.evaluate("t => document.execCommand('insertText', false, t)", texto)
            if not enviar:
                return {"ok": True, "colar": False, "msg": "Prompt escrito no Claude (sem enviar)."}
            await pg.wait_for_timeout(600)
            botao = pg.locator('button[aria-label*="Send" i], button[aria-label*="Enviar" i]').first
            try:
                await botao.click(timeout=4000)
            except Exception:
                await caixa.press("Enter")
            return {"ok": True, "colar": False, "msg": "Prompt enviado para o Claude na aba ao lado."}
    try:
        return asyncio.run(_env())
    except Exception as ex:
        mostrar_url(URL_CLAUDE)
        return {"ok": True, "colar": True, "msg": f"Abri o Claude: cole o prompt (Ctrl+V) e envie. ({str(ex)[:120]})"}


def trocar_empresa():
    """Botão Trocar de empresa: fecha o navegador do Espartano (o Chrome esquece o certificado escolhido), apaga o
    login do portal e do gov.br e abre de novo, limpo, com a tela do Espartano."""
    if False:  # (antigo) reiniciava o Chrome da pessoa
        cert_auto_desligar()
        if reiniciar_chrome_normal():
            subprocess.Popen([achar_navegador(), f"--profile-directory={perfil_escolhido()}", "--restore-last-session"],
                             creationflags=0x00000008 | 0x00000200, close_fds=True)
            time.sleep(4)
        abrir_app()
        ESTADO["ultimo"] = None
        return {"ok": True}
    if nav_ativo():
        async def _limpar():
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA_NAV}")
                ctx = b.contexts[0]
                pg = ctx.pages[0] if ctx.pages else await ctx.new_page()
                cdp = await ctx.new_cdp_session(pg)
                for ck in (await cdp.send("Network.getAllCookies"))["cookies"]:
                    if re.search(r"(^|\.)(nfse\.gov\.br|acesso\.gov\.br)$", ck["domain"].lstrip(".")):
                        await cdp.send("Network.deleteCookies", {"name": ck["name"], "domain": ck["domain"], "path": ck["path"]})
        try:
            asyncio.run(_limpar())
        except Exception:
            pass
        nav_fechar()
    cert_auto_desligar()
    if not perfil_escolhido():
        nav_abrir()  # a tela do Espartano mora nesse navegador: volta
    ESTADO["ultimo"] = None
    return {"ok": True}


def fazer_login(cnpj, executor=None, minutos=5, origem="terminal", ja_travado=False):
    """Login com trava única (tela e linha de comando): um segundo login recebe "login em andamento por <quem>"."""
    if not ja_travado:
        quem = f"{EXECUTORES.get(executor or '', {}).get('nome', 'alguém')} ({origem})"
        msg = lock_login_pegar(quem, cnpj, executor or "")
        if msg:
            return {"ok": False, "erro": msg}
    try:
        return _fazer_login(cnpj, executor, minutos)
    finally:
        lock_login_soltar()


def _fazer_login(cnpj, executor=None, minutos=5):
    e = empresa(cnpj)
    executor = executor or executor_auto()
    log(f"inicio|{e.get('razao') or doc_fmt(e['cnpj'])} · {VIAS[e['via']]} · para {EXECUTORES[executor]['nome']}")
    por_cert = e["via"] in ("certificado", "procuracao")
    cn = cn_do_documento(e.get("procurador_cpf") if e["via"] == "procuracao" else e["cnpj"]) if por_cert else ""
    perfil = ""  # o portal sempre abre no navegador do Espartano: entra sozinho, uma aba só, sem reiniciar o seu Chrome
    if perfil:
        log(f"passo|Abrindo o portal no seu Chrome (perfil {perfil})…")
        try:
            r = login_no_perfil(e, perfil, cn)
        except Exception as ex:
            r = {"ok": False, "erro": str(ex)[:300]}
        r.update(cnpj=e["cnpj"], executor=executor, quando=time.strftime("%d/%m/%Y %H:%M"))
        comunicar(e, NOME, f"Portal aberto no Chrome da pessoa (perfil {perfil}) para o {EXECUTORES[executor]['nome']}: "
                           f"login por {VIAS[e['via']]}, a conferir na aba do portal.")
        log("fim|Portal aberto no seu Chrome. Confira a empresa na aba do portal.")
        ESTADO["ultimo"] = r
        return r
    try:
        info = nav_info()
        if not NAV["id"]:  # outro processo (tela × terminal) pode ter feito o último login: lembra pelo arquivo
            NAV.update(_ler(DADOS / "nav_cert.json", {}) or {})
        if por_cert and info and NAV["id"] == info.get("webSocketDebuggerUrl") and NAV["cert"] and NAV["cert"] != cn:
            # o Chrome guarda o certificado escolhido até ser reiniciado: com outro certificado, reinicia (a tela volta)
            log("passo|Este navegador já entrou com outro certificado: reiniciando o navegador (a tela do Espartano volta sozinha)…")
            nav_fechar()
        log("passo|Abrindo o portal na janela do navegador do Espartano (uma aba só)…")
        nav_abrir(url="about:blank") if not nav_ativo() else None
        r = asyncio.run(_login(e, executor, log, minutos))
        if por_cert and not r.get("ok") and "O portal mostra" in (r.get("erro") or ""):
            log("aviso|O navegador reaproveitou outro certificado: reiniciando e entrando de novo…")
            nav_fechar()
            nav_abrir(url="about:blank")
            r = asyncio.run(_login(e, executor, log, minutos))
        if por_cert and r.get("ok"):
            NAV.update(id=(nav_info() or {}).get("webSocketDebuggerUrl", ""), cert=cn)
            _gravar(DADOS / "nav_cert.json", {"id": NAV["id"], "cert": cn})
    except Exception as ex:
        r = {"ok": False, "erro": str(ex)[:300]}
    r.update(cnpj=e["cnpj"], executor=executor, quando=time.strftime("%d/%m/%Y %H:%M"))
    comunicar(e, NOME, f"Login para o {EXECUTORES[executor]['nome']} ({VIAS[e['via']]}): "
                       f"{'**LOGADO**' if r.get('ok') else '**NÃO CONFIRMADO**'}"
                       f"{' · logado como ' + r['logado_como'] if r.get('logado_como') else ''}"
                       f"{' · representando ' + r['representando'] if r.get('representando') else ''}"
                       f"{' · ' + r['erro'] if r.get('erro') else ''}")
    log("fim|Portal pronto. Pode trabalhar." if r.get("ok") else f"erro|{r.get('erro')}")
    if r.get("ok") and executor == "claude":  # o Muse (fase de teste) só preenche a ficha: quem usa o portal é o robô
        ia_comecar(executor, e["cnpj"])  # o aviso azul segue, agora dizendo que o Claude/Muse está trabalhando
    ESTADO["ultimo"] = r
    return r


# =====================================================================================================================
# Atualização (GitHub) e pacote limpo
# =====================================================================================================================
def _versao_de(texto):
    m = re.search(r'^VERSAO\s*=\s*"([\d.]+)"', texto, re.M)
    return tuple(int(x) for x in m.group(1).split(".")) if m else (0,)


def repositorio():
    """De onde vêm as atualizações: o 'origin' do git (se foi baixado com git clone) ou o endereço na configuração."""
    try:
        r = subprocess.run(["git", "-C", str(BASE), "remote", "get-url", "origin"], capture_output=True, text=True,
                           creationflags=0x08000000, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return config().get("repositorio", "")


def _dono_repo(url):
    m = re.search(r"github\.com[/:]([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", url or "")
    return (m.group(1), m.group(2)) if m else None


def procurar_atualizacao():
    url = repositorio()
    dr = _dono_repo(url)
    if not dr:
        return {"ok": False, "atual": VERSAO, "erro": "Informe o endereço do GitHub do Espartano (ex.: https://github.com/<dono>/<repositorio>)."}
    raw = f"https://raw.githubusercontent.com/{dr[0]}/{dr[1]}/HEAD/espartano.py"
    with urllib.request.urlopen(urllib.request.Request(raw, headers={"User-Agent": f"{NOME}/{VERSAO}"}), timeout=20) as r:
        nova = _versao_de(r.read().decode("utf-8", "replace"))
    return {"ok": True, "atual": VERSAO, "nova": ".".join(map(str, nova)), "tem": nova > _versao_de(f'VERSAO = "{VERSAO}"'),
            "repositorio": url}


def atualizar():
    """Baixa a versão nova do GitHub e troca só os arquivos do programa (cadastros, prompts e perfis ficam)."""
    if (BASE / ".git").exists():
        r = subprocess.run(["git", "-C", str(BASE), "pull", "--ff-only"], capture_output=True, text=True, creationflags=0x08000000)
        if r.returncode != 0:
            raise RuntimeError("git pull falhou: " + (r.stderr or r.stdout)[:200])
        return {"ok": True, "como": "git pull", "saida": r.stdout.strip()[:300]}
    info = procurar_atualizacao()
    if not info.get("ok"):
        raise RuntimeError(info.get("erro"))
    if not info["tem"]:
        return {"ok": True, "como": "nada a fazer", "saida": f"Já está na versão mais nova ({VERSAO})."}
    dono, repo = _dono_repo(info["repositorio"])
    exportado = ""
    try:
        if evolucoes_alteradas()["alterados"]:  # mudanças feitas aqui: guarda e exporta antes de trocar os arquivos
            exportado = evolucoes_exportar()["arquivo"]
    except Exception as erro:
        print("Evoluções:", erro)
    tmp = Path(tempfile.mkdtemp())
    try:
        zipb = tmp / "nova.zip"
        req = urllib.request.Request(f"https://codeload.github.com/{dono}/{repo}/zip/HEAD", headers={"User-Agent": f"{NOME}/{VERSAO}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            zipb.write_bytes(r.read())
        with zipfile.ZipFile(zipb) as z:
            z.extractall(tmp / "x")
        raiz = next((p.parent for p in (tmp / "x").rglob("espartano.py")), None)
        if not raiz:
            raise RuntimeError("O pacote baixado não tem o espartano.py.")
        copia = DADOS / f"copia_versao_{VERSAO}"
        copia.mkdir(parents=True, exist_ok=True)
        for nome in ARQUIVOS_DO_PROGRAMA:
            if (BASE / nome).exists():
                (copia / nome).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(BASE / nome, copia / nome)
            if (raiz / nome).exists():
                (BASE / nome).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(raiz / nome, BASE / nome)
        for nome in ARQUIVOS_ANTIGOS:  # organização nova: o que era da raiz vai para a cópia da versão anterior
            if (BASE / nome).exists() and (raiz / nome).exists() is False:
                (copia / nome).parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(BASE / nome), str(copia / nome))
        shutil.rmtree(BASE / "skill", ignore_errors=True) if not any((BASE / "skill").rglob("*.*")) else None
        return {"ok": True, "como": "download", "saida": f"Atualizado para {info['nova']}. Feche e abra o {NOME} de novo. "
                                                        f"Cópia da versão anterior em {copia}."
                                                        + (f" Suas evoluções foram exportadas antes em {exportado}." if exportado else "")}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# =====================================================================================================================
# Evoluções: quem recebeu o Espartano pode mudar o programa com o próprio Claude e exportar o que fez (sem dados)
# =====================================================================================================================
PASTA_EVOLUCOES = "Evoluções para enviar"


def _arq_evolucoes():
    return DADOS / "evolucoes.md"


def manifesto_oficial():
    """Hash de cada arquivo do programa como veio na versão oficial (MANIFESTO.json do pacote)."""
    return _ler(BASE / "MANIFESTO.json", {})


def _hash(p):
    import hashlib
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def gerar_manifesto(base=None):
    base = Path(base or BASE)
    arqs = {n: _hash(base / n) for n in ARQUIVOS_DO_PROGRAMA if n != "MANIFESTO.json" and (base / n).exists()}
    m = {"versao": VERSAO, "gerado": time.strftime("%d/%m/%Y"), "arquivos": arqs}
    (base / "MANIFESTO.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return m


def evolucoes_alteradas():
    """O que mudou em relação à versão oficial: arquivos alterados, novos e apagados (só arquivos do programa)."""
    man = manifesto_oficial().get("arquivos") or {}
    alterados, apagados = [], []
    for n, h0 in man.items():
        p = BASE / n
        if not p.exists():
            apagados.append(n)
        elif _hash(p) != h0:
            alterados.append(n)
    # só onde fica o programa: arquivos da raiz e as pastas 1 a 4 (cópias, pacotes antigos, dados e perfis ficam fora)
    novos = []
    candidatos = [p for p in BASE.iterdir() if p.is_file()]
    for pasta in (P_LEIA, P_INSTR, P_PARAM, P_SKILLS):
        if (BASE / pasta).is_dir():
            candidatos += [p for p in (BASE / pasta).rglob("*") if p.is_file()]
    for p in candidatos:
        rel = str(p.relative_to(BASE)).replace("\\", "/")
        if (rel not in man and rel != "MANIFESTO.json" and "__pycache__" not in rel
                and p.suffix.lower() in (".py", ".html", ".md", ".bat", ".json", ".csv", ".txt", ".js", ".css")):
            novos.append(rel)
    return {"base": manifesto_oficial().get("versao", ""), "alterados": sorted(alterados), "novos": sorted(novos)[:50],
            "apagados": sorted(apagados)}


def guardar_oficial():
    """Guarda (uma vez) a cópia dos arquivos como vieram na versão oficial: é a base do diff das evoluções."""
    man = manifesto_oficial()
    if not man.get("arquivos"):
        return None
    pasta = DADOS / f"oficial_{man.get('versao', '')}"
    for n, h0 in man["arquivos"].items():
        if not (pasta / n).exists() and (BASE / n).exists() and _hash(BASE / n) == h0:
            (pasta / n).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(BASE / n, pasta / n)
    return pasta


def evolucao_backup():
    guardar_oficial()
    destino = DADOS / f"copia_antes_evolucao_{time.strftime('%Y%m%d_%H%M%S')}"
    for n in ARQUIVOS_DO_PROGRAMA:
        if (BASE / n).exists():
            (destino / n).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(BASE / n, destino / n)
    return {"ok": True, "pasta": str(destino)}


def _limpar_lgpd(texto, termos=None):
    """Tira do texto o que pode identificar pessoa ou cliente: CPF/CNPJ, chave de nota, e-mail, telefone e os
    nomes/documentos cadastrados neste computador. Devolve (texto, quantos trechos saíram)."""
    n = 0

    def sub(padrao, troca, t, flags=0):
        nonlocal n
        t2, k = re.subn(padrao, troca, t, flags=flags)
        n += k
        return t2
    contatos = set(CONTATOS.values())
    guard = {f"@@C{i}@@": c for i, c in enumerate(contatos) if c}
    for k, c in guard.items():
        texto = texto.replace(c, k)
    texto = sub(r"\b\d{36}[0-9A-Za-z]{14}\b|\b\d{44,50}\b", "[chave removida]", texto)
    texto = sub(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b", "[CNPJ removido]", texto)
    texto = sub(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "[CPF removido]", texto)
    texto = sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[e-mail removido]", texto)
    texto = sub(r"(?<!\d)(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}(?!\d)", "[telefone removido]", texto)
    for t in sorted(termos if termos is not None else termos_pessoais(), key=len, reverse=True):
        if t.isdigit():
            continue
        texto = sub(r"(?i)(?<![\w])" + re.escape(t) + r"(?![\w])", "[removido]", texto)
    for k, c in guard.items():
        texto = texto.replace(k, c)
    return texto, n


def evolucao_registrar(texto, quem=""):
    texto = (texto or "").strip()
    if not texto:
        raise ValueError("Escreva o que mudou e por quê.")
    limpo, n = _limpar_lgpd(texto)
    DADOS.mkdir(exist_ok=True)
    novo = not _arq_evolucoes().exists()
    with _arq_evolucoes().open("a", encoding="utf-8") as f:
        if novo:
            f.write("# Evoluções feitas neste Espartano\n\n")
        f.write(f"## {time.strftime('%d/%m/%Y %H:%M')} · versão {VERSAO}" + (f" · {quem}" if quem else "") + "\n" + limpo + "\n\n")
    return {"ok": True, "removidos": n}


def evolucoes_exportar(com_codigo=True):
    """Gera o .md para mandar a quem mantém o Espartano: o que mudou, por quê e o código das mudanças.
    Nada de cadastro, nota, cliente, certificado ou senha: só arquivos do programa, e o texto passa pela limpeza LGPD."""
    import difflib
    alt = evolucoes_alteradas()
    termos = termos_pessoais()
    log = _arq_evolucoes().read_text(encoding="utf-8") if _arq_evolucoes().exists() else ""
    partes = [f"# Evoluções do Espartano\n",
              f"- Versão oficial de base: **{alt['base'] or 'desconhecida'}** · versão no programa: **{VERSAO}**",
              f"- Exportado em {time.strftime('%d/%m/%Y %H:%M')}",
              "- Este arquivo **não tem** cadastro, nota, cliente, certificado ou senha: só o que mudou no programa. "
              "CPF, CNPJ, chave de nota, e-mail, telefone e nomes cadastrados neste computador foram trocados por [removido].\n",
              "## O que mudou e por quê\n", (log.split("\n", 2)[2] if log.startswith("# ") else log).strip() or "_(nada registrado com `evolucao registrar`)_",
              "\n## Arquivos\n",
              "- Alterados: " + (", ".join(f"`{x}`" for x in alt["alterados"]) or "nenhum"),
              "- Novos: " + (", ".join(f"`{x}`" for x in alt["novos"]) or "nenhum"),
              "- Apagados: " + (", ".join(f"`{x}`" for x in alt["apagados"]) or "nenhum")]
    original = DADOS / f"copia_versao_{alt['base']}"
    if com_codigo and alt["alterados"]:
        partes.append("\n## Mudanças no código (diff)\n")
        backups = [DADOS / f"oficial_{alt['base']}"] + sorted(DADOS.glob("copia_antes_evolucao_*"))
        for nome in alt["alterados"]:
            antes = next((b / nome for b in backups if (b / nome).exists() and _hash(b / nome) == manifesto_oficial()["arquivos"].get(nome)), None)
            if not antes and (original / nome).exists():
                antes = original / nome
            depois = (BASE / nome).read_text(encoding="utf-8", errors="ignore").splitlines()
            if antes:
                d = list(difflib.unified_diff(antes.read_text(encoding="utf-8", errors="ignore").splitlines(), depois,
                                              f"oficial/{nome}", f"evoluido/{nome}", lineterm="", n=2))
                corpo = "\n".join(d[:1500]) + ("\n… (diff cortado em 1500 linhas)" if len(d) > 1500 else "")
            else:
                corpo = f"(sem a cópia oficial para comparar: rode `evolucao backup` ANTES de mudar. Arquivo inteiro abaixo)\n" + "\n".join(depois[:1500])
            partes.append(f"### {nome}\n```diff\n{corpo}\n```")
        for nome in alt["novos"][:20]:
            corpo = (BASE / nome).read_text(encoding="utf-8", errors="ignore")[:60000]
            partes.append(f"### (novo) {nome}\n```\n{corpo}\n```")
    texto, n = _limpar_lgpd("\n".join(partes), termos)
    pasta = BASE / PASTA_EVOLUCOES
    pasta.mkdir(exist_ok=True)
    arq = pasta / f"Evolucoes do Espartano - {VERSAO} - {time.strftime('%Y%m%d-%H%M')}.md"
    arq.write_text(texto, encoding="utf-8")
    return {"ok": True, "arquivo": str(arq), "pasta": str(pasta), "removidos": n, **alt}


def termos_pessoais():
    """Dados DESTE computador que nunca podem ir para o pacote publicado."""
    termos = {getpass.getuser()}
    for c in certificados(novo=True):
        termos.add(c["doc"])
        termos.update(re.findall(r"[A-Za-zÀ-ú]{5,}", c["nome"]))
    for c, e in empresas().items():
        termos.update(x for x in (c, e.get("procurador_cpf"), e.get("email"), e.get("telefone")) if x)
        for k in ("razao", "fantasia", "procurador_nome"):
            termos.update(re.findall(r"[A-Za-zÀ-ú]{5,}", e.get(k) or ""))
    for c, p in pessoas().items():
        termos.add(c)
        termos.update(re.findall(r"[A-Za-zÀ-ú]{5,}", p.get("nome") or ""))
    comuns = {"LTDA", "COMERCIO", "SERVICOS", "SERVICO", "EMPRESA", "BRASIL", "SOCIEDADE", "INDIVIDUAL", "ENGENHARIA",
              "PRODUCAO", "ACESSORIOS", "MANUTENCAO", "REVENDA", "COMPRA", "CONSULTORIA", "ADVOCACIA", "COMERCIAL"}
    termos = {t for t in termos if t and len(t) >= 4 and t.upper() not in comuns}
    lista = Path(os.environ.get("ESPARTANO_REVISAO", "")) if os.environ.get("ESPARTANO_REVISAO") else None
    if lista and lista.is_file():  # lista extra de quem mantém o programa, guardada fora da pasta
        termos.update(x.strip() for x in lista.read_text(encoding="utf-8").splitlines() if x.strip())
    return termos


def empacotar():
    """Gera publicar/ (para o GitHub) e Espartano.zip só com os arquivos do programa, depois de conferir que
    nenhum dado deste computador está neles."""
    termos = termos_pessoais()
    achados = []
    gerar_manifesto()
    for nome in ARQUIVOS_DO_PROGRAMA:
        p = BASE / nome
        if not p.exists():
            raise FileNotFoundError(f"Falta {nome}.")
        texto = p.read_text(encoding="utf-8", errors="ignore")
        texto = re.sub(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]+", "", texto)  # imagem do ícone (bytes, não texto)
        if nome == "espartano.py":  # os contatos de quem mantém o Espartano vão de propósito
            texto = re.sub(r"^CONTATOS = .*$", "", texto, flags=re.M)
        numeros = re.sub(r"\D", "", texto)
        for t in termos:
            if (t in numeros) if t.isdigit() else re.search(r"(?i)(?<![\w])" + re.escape(t) + r"(?![\w])", texto):
                achados.append(f"{nome}: contém '{t}'")
    if achados:
        return {"ok": False, "erro": "Achei dados deste computador nos arquivos do programa: pacote NÃO gerado.", "achados": achados}
    # limpa sobras de versões antigas (pacotes, testes, cache) para não confundir a instalação
    for velho in ("publicar", "__pycache__", f"{NOME}.zip"):
        alvo = BASE / velho
        shutil.rmtree(alvo, ignore_errors=True) if alvo.is_dir() else alvo.unlink(missing_ok=True)
    for sobra in list(BASE.glob("*.png")) + list(BASE.glob("RELATORIO*.md")):
        sobra.unlink(missing_ok=True)
    pub = BASE / "Instalador"
    shutil.rmtree(pub, ignore_errors=True)
    pub.mkdir()
    zp = pub / f"{NOME}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in ARQUIVOS_DO_PROGRAMA:
            (pub / nome).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(BASE / nome, pub / nome)
            z.write(BASE / nome, f"{NOME}/{nome}")
    return {"ok": True, "termos": len(termos), "pasta": str(pub), "zip": str(zp), "arquivos": ARQUIVOS_DO_PROGRAMA}


# =====================================================================================================================
# Instalação: ícone do capacete, atalho
# =====================================================================================================================
def criar_icone():
    """O ícone (capacete) vem dentro da tela, em PNG: vira o .ico do atalho."""
    ico = DADOS / "espartano.ico"
    DADOS.mkdir(exist_ok=True)
    try:
        import base64
        from io import BytesIO

        from PIL import Image
        m = re.search(r'id="icone-png" src="data:image/png;base64,([A-Za-z0-9+/=]+)"', TELA.read_text(encoding="utf-8"))
        Image.open(BytesIO(base64.b64decode(m.group(1)))).save(
            ico, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
        return ico
    except Exception as ex:
        print("Ícone não gerado (o atalho fica com o ícone padrão):", ex)
        return None


# Tecla do atalho da Área de Trabalho (do próprio Windows, sem programa escutando o teclado): abre o Espartano ou
# traz a janela dele para a frente.
ATALHO_TECLA = "CTRL+SHIFT+H"


def criar_atalho(pasta, ico, tecla=""):
    pyw = Path(sys.executable).with_name("pythonw.exe")
    alvo = pyw if pyw.exists() else Path(sys.executable)
    lnk = Path(pasta) / f"{NOME}.lnk"
    ps = (f"$s=(New-Object -ComObject WScript.Shell).CreateShortcut('{lnk}');$s.TargetPath='{alvo}';"
          f"$s.Arguments='\"{BASE / 'espartano.py'}\"';$s.WorkingDirectory='{BASE}';"
          + (f"$s.IconLocation='{ico},0';" if ico else "") + (f"$s.Hotkey='{tecla}';" if tecla else "") +
          f"$s.Description='{NOME}: login no Emissor Nacional de NFS-e';$s.Save()")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, creationflags=0x08000000)
    return lnk


def instalar(area_de_trabalho=True):
    print(f"{NOME} {VERSAO}: instalando em {BASE}")
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--upgrade", "playwright>=1.40,<2", "pillow>=10,<13", "openpyxl>=3.1,<4"])
    for p in (DADOS, PASTA_MD):
        p.mkdir(exist_ok=True)
    ico = criar_icone()
    print("Atalho:", criar_atalho(BASE, ico))
    if area_de_trabalho:
        # Sempre cria, mesmo com a pasta do Espartano na própria Área de Trabalho (pedido do usuário, 1.4.11).
        # A Área de Trabalho real vem do Windows (pode estar no OneDrive).
        desk = None
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Environment]::GetFolderPath('Desktop')"],
                               capture_output=True, text=True, creationflags=0x08000000, timeout=20)
            if r.stdout.strip() and Path(r.stdout.strip()).is_dir():
                desk = Path(r.stdout.strip())
        except Exception:
            pass
        if desk is None:
            for c in (Path.home() / "OneDrive" / "Desktop", Path.home() / "Desktop", Path.home() / "Área de Trabalho"):
                if c.is_dir():
                    desk = c
                    break
        if desk:
            try:
                print("Atalho na Área de Trabalho (Ctrl+Shift+H):", criar_atalho(desk, ico, ATALHO_TECLA))
            except Exception as ex:
                print("ATENÇÃO: não consegui criar o atalho na Área de Trabalho:", ex)
        else:
            print("ATENÇÃO: não achei a Área de Trabalho; use o atalho de dentro da pasta do Espartano.")
    try:
        print("Chrome:", achar_navegador("claude"))
    except Exception as ex:
        print("ATENÇÃO:", ex)
    c = certificados()
    print(f"Certificados neste computador: {sum(1 for x in c if x['tipo'] == 'empresa')} de empresa, "
          f"{sum(1 for x in c if x['tipo'] == 'pessoa')} de pessoa.")
    print("Escolha automática do certificado:", "liberada" if cert_auto_liberado() else
          "ainda não (na tela: Certificados → Liberar escolha automática)")
    sk = BASE / SKILL_CLAUDE
    claude_dir = Path.home() / ".claude"
    if sk.exists() and claude_dir.is_dir():
        destino = claude_dir / "skills" / "espartano"
        destino.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sk, destino / "SKILL.md")
        print(f"Skill do Claude instalada em {destino}")
        for arq, nome in ((SKILL_EVOLUCAO, "espartano-evolucao"), (SKILL_VALIDADOR, "emissao-nfse-whatsapp")):
            if (BASE / arq).exists():
                d3 = claude_dir / "skills" / nome
                d3.mkdir(parents=True, exist_ok=True)
                shutil.copy2(BASE / arq, d3 / "SKILL.md")
                print(f"Skill {nome} instalada em {d3}")
    elif sk.exists():
        print("A pasta do Claude (~/.claude) ainda não existe: as skills ficam em '4 - Skills' (cole o Treinamento do Claude no projeto).")
    if not BAIXAR_APP_DIR.exists():
        print("Sugestão: instale o app Baixar NFS-e (Microsoft Store, CECHINEL). Com ele o Espartano baixa o XML e o "
              "PDF das notas sem o \"não sou robô\" do portal.")
    print(f"Treinamentos e prompts para o Claude e o Muse: pasta \"{P_INSTR}\". Parametrização: pasta \"{P_PARAM}\".")
    sk2 = BASE / SKILL_VALIDADOR
    if sk2.exists() and claude_dir.is_dir():
        destino = claude_dir / "skills" / "emissao-nfse-whatsapp"
        atual = destino / "SKILL.md"
        ver = lambda t: (re.search(r"Versão da skill: \*\*([\d.\-]+)", t) or [None, ""])[1]
        if not atual.exists():
            destino.mkdir(parents=True, exist_ok=True)
            shutil.copy2(sk2, atual)
            print(f"Skill do validador (emissao-nfse-whatsapp) instalada em {destino}")
        elif ver(atual.read_text(encoding="utf-8")) < ver(sk2.read_text(encoding="utf-8")):
            print("A skill emissao-nfse-whatsapp instalada é mais antiga: peça ao Claude para atualizá-la com "
                  f"{sk2} (ele guarda os aprendizados da seção 12).")
    print(f"Para o Muse: cole o texto de \"{P_INSTR}\\Treinamento do Muse.md\" (o mesmo de {P_SKILLS}\\Muse\\MUSE.md) "
          "no começo da conversa.")
    print("Pronto. Abra pelo atalho Espartano.")


# =====================================================================================================================
# Tela (servidor local só neste computador)
# =====================================================================================================================
# Segurança do servidor local: só 127.0.0.1, Host conferido (contra DNS rebinding), token por sessão em toda rota
# /api (contra outras páginas e programas do computador), Origin conferido no POST, corpo limitado e cabeçalhos que
# impedem a tela de ser embutida ou de carregar código de fora.
TOKEN = secrets.token_urlsafe(32)
HOSTS_OK = {f"127.0.0.1:{PORTA_TELA}", f"localhost:{PORTA_TELA}"}
ORIGENS_OK = {f"http://{x}" for x in HOSTS_OK}
SEM_TOKEN = {"/", "/index.html", "/api/foto_perfil"}  # a tela (que entrega o token) e as fotos (tag <img>)
MAX_CORPO = 25 * 1024 * 1024
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; object-src 'none'; "
       "base-uri 'none'; form-action 'self'; frame-ancestors 'none'")


class Tela(BaseHTTPRequestHandler):
    server_version = NOME
    sys_version = ""

    def log_message(self, *a):
        pass

    def _barrar(self):
        """Devolve o motivo se o pedido não puder passar; None se estiver tudo certo."""
        if self.client_address[0] not in ("127.0.0.1", "::1"):
            return "só aceito pedidos deste computador"
        if (self.headers.get("Host") or "") not in HOSTS_OK:
            return "endereço não permitido"
        rota = self.path.split("?")[0]
        if rota.startswith("/api/") and rota not in SEM_TOKEN:
            if not hmac.compare_digest(self.headers.get("X-Espartano-Token") or "", TOKEN):
                return "sessão inválida: feche e abra o Espartano de novo"
        return None

    def _enviar(self, b, tipo, code=200, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy", CSP)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def _json(self, obj, code=200):
        self._enviar(json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", code)

    def do_GET(self):
        motivo = self._barrar()
        if motivo:
            return self._json({"erro": motivo}, 403)
        rota = self.path.split("?")[0]
        if rota in ("/", "/index.html"):
            pag = TELA.read_bytes().replace(b"</head>", f'<meta name="espartano-token" content="{TOKEN}">\n</head>'.encode(), 1)
            return self._enviar(pag, "text/html; charset=utf-8")
        if rota == "/api/fila":
            from urllib.parse import parse_qs, urlparse
            cnpj = parse_qs(urlparse(self.path).query).get("cnpj", [""])[0]
            fx = fila_externa()
            est = {k: v for k, v in FILA_ESTADO.items() if not k.startswith("_")}
            est["autorizacao"] = autorizacao_ler(cnpj)
            est["autorizacoes"] = autorizacoes_listar()
            if fx and not FILA_ESTADO["rodando"]:
                est.update({k: fx.get(k) for k in ("rodando", "cnpj", "etapa", "teste")})
            return self._json({"ok": True, "itens": fila_ler(cnpj), "opcoes": opcoes_nota(cnpj),
                               "estado": est,
                               "logado": so_digitos(ESTADO.get("cnpj") or "")})
        if rota == "/api/downloads":
            return self._json({"ok": True, "itens": downloads_listar(), "ia": ia_trabalhando(), "andamento": em_andamento(),
                               "ocupado": ocupado(),
                               "app": BAIXAR_APP_DIR.exists()})
        if rota == "/status":  # só leitura, sem dados de cliente: o Claude e o Muse consultam antes de mexer
            return self._json(ocupado())
        if rota == "/api/cancelar":
            return self._json({"ok": True, "estado": {k: v for k, v in CANCEL_ESTADO.items() if not k.startswith("_")}})
        if rota == "/api/treino":
            from urllib.parse import parse_qs, urlparse
            ex = parse_qs(urlparse(self.path).query).get("ex", ["claude"])[0]
            arq = {"claude": SKILL_CLAUDE, "muse": SKILL_MUSE,
                   "inicio": f"{P_INSTR}/Prompts de início de nota.md", "teste_muse": f"{P_INSTR}/Teste do Muse.md"}.get(ex, SKILL_CLAUDE)
            p = BASE / arq
            return self._json({"ok": True, "texto": p.read_text(encoding="utf-8") if p.exists() else "",
                               "arquivo": {"claude": "Treinamento do Claude - Espartano.md", "muse": "Treinamento do Muse - Espartano.md"}.get(ex, Path(arq).name)})
        if rota == "/avisar":
            if (self.headers.get("Sec-Fetch-Site") or "none") not in ("none", "same-origin"):
                return self._json({"erro": "abra este endereço digitando na barra do navegador"}, 403)
            from urllib.parse import parse_qs, urlparse
            q = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
            return self._enviar(pagina_avisar(q).encode("utf-8"), "text/html; charset=utf-8")
        if rota == "/api/fila/modelo":
            return self._enviar(planilha_modelo().encode("utf-8"), "text/csv; charset=utf-8",
                                extra={"Content-Disposition": 'attachment; filename="Espartano - planilha da fila.csv"'})
        if rota == "/api/leia_texto":
            from urllib.parse import parse_qs, urlparse
            q = parse_qs(urlparse(self.path).query)
            ex = q.get("ex", ["claude"])[0]
            ex = ex if ex in ("claude", "muse") else "claude"
            e = atualizar_cnaes(q.get("cnpj", [""])[0]) or empresa(q.get("cnpj", [""])[0])
            escrever_leia(e)
            return self._json({"ok": True, "texto": leia_texto(e, ex),
                               "arquivo": f"{EXECUTORES[ex]['nome'].upper()} - LEIA-ME {e['cnpj']}.md"})
        if rota == "/api/estado":
            emps = empresas()
            certs = {c["doc"]: c for c in certificados() if c["chave"]}
            gente = pessoas()
            for c, e in emps.items():
                e["pasta"] = str(pasta_empresa(e))
                doc = e.get("procurador_cpf") if e["via"] in ("procuracao", "govbr") else c
                cert = certs.get(doc)
                e["cert"] = {k: cert[k] for k in ("validade", "dias", "vencido", "nome")} if cert and e["via"] != "govbr" else None
                e["senha_guardada"] = (senha_existe(alvo_portal(c)) if e["via"] == "senha" else
                                       senha_existe(alvo_govbr(e["procurador_cpf"])) if e["via"] == "govbr" else None)
            for c, p in gente.items():
                p["senha_govbr"] = senha_existe(alvo_govbr(c))
                cert = certs.get(c)
                p["cert"] = {k: cert[k] for k in ("validade", "dias", "vencido")} if cert else None
            return self._json({"versao": VERSAO, "pasta": str(BASE), "empresas": emps, "pessoas": gente, "config": config(),
                               "executor_detectado": executor_detectado(), "liberado": cert_auto_liberado(),
                               "rodando": ESTADO["rodando"], "ultimo": ESTADO["ultimo"], "importando": IMPORTANDO,
                               "login": {k: ESTADO.get(k) for k in ("cnpj", "executor", "desde")}, "agora": time.time(),
                               "navegador": nav_ativo(), "perfis_chrome": perfis_chrome(), "perfil_chrome": perfil_escolhido(),
                               "prompts": {k: {"titulo": v[0], "desc": v[1]} for k, v in MODELOS.items()},
                               "repositorio": repositorio(), "contatos": CONTATOS, "inicio": INICIO,
                               "fila": {k: FILA_ESTADO[k] for k in ("rodando", "etapa", "cnpj")},
                               "ocupado": ocupado(), "cancelar": {k: CANCEL_ESTADO[k] for k in ("rodando", "etapa")},
                               "ia": ia_trabalhando(), "downloads": len([x for x in downloads_listar() if x["estado"] != "baixada" and not x.get("simulada")]),
                               "certificados": len(certificados())})
        if rota.startswith("/leia"):
            from urllib.parse import parse_qs, urlparse
            import html as _html
            ex = rota.rstrip("/").split("/")[-1]
            ex = ex if ex in ("claude", "muse") else "claude"
            cnpj = parse_qs(urlparse(self.path).query).get("cnpj", [""])[0] or ESTADO.get("cnpj") or ""
            try:
                texto = leia_texto(empresa(cnpj), ex)
            except KeyError:
                texto = "Nenhuma empresa logada no Espartano. Faça o login e abra esta página de novo."
            pag = (f"<!doctype html><meta charset='utf-8'><title>{EXECUTORES[ex]['nome']}, leia · {NOME}</title>"
                   "<style>body{background:#0f1720;color:#e6edf3;font:15px/1.55 system-ui;margin:0;padding:28px}"
                   "pre{white-space:pre-wrap;max-width:980px;margin:auto}</style><pre>" + _html.escape(texto) + "</pre>")
            return self._enviar(pag.encode("utf-8"), "text/html; charset=utf-8")
        if rota == "/api/foto_perfil":
            from urllib.parse import parse_qs, urlparse
            pid = parse_qs(urlparse(self.path).query).get("id", [""])[0]
            raiz = Path(os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data"))
            foto = raiz / pid / "Google Profile Picture.png"
            if pid and pid in {p["id"] for p in perfis_chrome()} and foto.exists():
                return self._enviar(foto.read_bytes(), "image/png")
            return self.send_error(404)
        if rota == "/api/log":
            return self._json({"log": LOG[-120:], "rodando": ESTADO["rodando"], "ultimo": ESTADO["ultimo"]})
        if rota == "/api/certificados":
            return self._json({"certificados": certificados(novo="novo" in self.path)})
        if rota == "/api/comunicacao":
            from urllib.parse import parse_qs, urlparse
            cnpj = parse_qs(urlparse(self.path).query).get("cnpj", [""])[0]
            arq = pasta_empresa(empresa(cnpj)) / "comunicacao.md"
            return self._json({"texto": arq.read_text(encoding="utf-8") if arq.exists() else ""})
        self.send_error(404)

    def do_POST(self):
        motivo = self._barrar()
        if motivo:
            return self._json({"erro": motivo}, 403)
        if (self.headers.get("Origin") or "") not in ORIGENS_OK:
            return self._json({"erro": "origem não permitida"}, 403)
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._json({"erro": "formato não permitido"}, 415)
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_CORPO:
            return self._json({"erro": "pedido grande demais"}, 413)
        d = json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n else {}
        try:
            return self._json(self._acao(self.path, d))
        except Exception as ex:
            print("Erro na ação", self.path.split("?")[0], type(ex).__name__, _limpar_lgpd(str(ex)[:200], set())[0])
            return self._json({"erro": str(ex)[:300]})

    def do_PUT(self):
        return self._json({"erro": "método não permitido"}, 405)

    do_DELETE = do_PATCH = do_PUT

    def _acao(self, rota, d):
        if rota == "/api/empresa":
            return {"ok": True, "empresa": salvar_empresa(d)}
        if rota == "/api/empresa/remover":
            return remover_empresa(d["cnpj"], d.get("apagar_senha", False))
        if rota == "/api/pessoa":
            return {"ok": True, "pessoa": salvar_pessoa(d)}
        if rota == "/api/pessoa/remover":
            return remover_pessoa(d["cpf"], d.get("apagar_senha", True))
        if rota == "/api/senha/apagar":
            senha_apagar(alvo_govbr(d["doc"]) if d.get("tipo") == "govbr" else alvo_portal(d["doc"]))
            return {"ok": True}
        if rota == "/api/publico":
            return dados_publicos(d["cnpj"])
        if rota == "/api/importar":
            if not IMPORTANDO["rodando"]:
                threading.Thread(target=importar_certificados, daemon=True).start()
            return {"ok": True}
        if rota == "/api/config":
            c = _ler(CONFIG, {})
            c.update({k: v for k, v in d.items() if k in ("executor_padrao", "repositorio", "perfil_chrome", "configurado", "privado", "manter_ligado", "retencao_horas", "minutos_ia", "aprender_perguntado", "consultar_receita")})
            _gravar(CONFIG, c)
            return config()
        if rota == "/api/login":
            if ESTADO["rodando"]:
                return {"erro": "Já há um login em andamento: uma empresa por vez."}
            if FILA_ESTADO["rodando"] or CANCEL_ESTADO["rodando"]:
                return {"erro": "O Espartano está emitindo ou cancelando: espere terminar."}
            msg = lock_login_pegar(f"{EXECUTORES.get(d.get('executor') or '', {}).get('nome', 'Você')} (tela)", d["cnpj"], d.get("executor") or "")
            if msg:
                return {"erro": msg}
            LOG.clear()
            ESTADO.update(cnpj=d["cnpj"], executor=d.get("executor") or "", desde=time.time())

            def rodar():
                ESTADO["rodando"] = True
                try:
                    fazer_login(d["cnpj"], d.get("executor"), origem="tela", ja_travado=True)
                finally:
                    ESTADO["rodando"] = False
            threading.Thread(target=rodar, daemon=True).start()
            return {"ok": True}
        if rota == "/api/prompt":
            arq, texto = gerar_prompt(d["cnpj"], d["tipo"], d.get("executor"), d.get("pedido", ""),
                                      d.get("contato", ""), d.get("desde", ""), d.get("modo", ""))
            return {"ok": True, "arquivo": str(arq), "texto": texto}
        if rota == "/api/validar":
            r = validar_nota(d["cnpj"], d.get("ficha") or {})
            e = empresa(d["cnpj"])
            arq = pasta_empresa(e) / f"validacao_{time.strftime('%Y%m%d_%H%M%S')}.json"
            arq.write_text(json.dumps({"ficha": d.get("ficha"), **r}, ensure_ascii=False, indent=1), encoding="utf-8")
            comunicar(e, NOME, f"Validei uma ficha de nota: **{r['resultado']}** ({len(r['erros'])} erro(s), {len(r['avisos'])} aviso(s)).")
            return {"ok": True, **r}
        if rota == "/api/fila/salvar":
            return {"ok": True, "item": fila_salvar(d["cnpj"], d)}
        if rota == "/api/fila/remover":
            return fila_remover(d["cnpj"], d["id"])
        if rota == "/api/fila/marcar-emitida":
            return fila_marcar_emitida(d["cnpj"], d["id"], d.get("chave") or "", d.get("numero") or "")
        if rota == "/api/autorizacao":
            return autorizacao_conceder(d["cnpj"], d.get("quantidade"), d.get("prazo", d.get("minutos")), d.get("confirmacao"),
                                        d.get("unidade") or "minutos")
        if rota == "/api/notas/buscar":
            return notas_buscar(d["cnpj"], d.get("filtro") or {})
        if rota == "/api/notas/conferir":
            return conferir_portal(d["cnpj"], d.get("filtro") or {}, d.get("quem") or "Você")
        if rota == "/api/notas/baixar":
            return notas_baixar(d["cnpj"], d.get("chaves") or [], d.get("destino") or "", bool(d.get("lembrar")))
        if rota == "/api/notas/estado":
            return {"ok": True, **{k: v for k, v in BAIXAR_ESTADO.items()}, "pasta_padrao": config().get("pasta_baixar") or str(pasta_downloads())}
        if rota == "/api/notas/resumo":
            return resumo_notas(d["cnpj"], d.get("periodo"))
        if rota == "/api/notas/filtros":
            return filtros_salvos(d.get("acao") or "listar", d.get("nome") or "", d.get("filtro"))
        if rota == "/api/notas/escolher_pasta":
            return escolher_pasta()
        if rota == "/api/autorizacao/avisos":
            return autorizacao_avisos()
        if rota == "/api/autorizacao/revogar":
            return autorizacao_revogar(d.get("cnpj") or "")
        if rota == "/api/fila/emitir":
            return fila_emitir(d["cnpj"], d.get("ids"), bool(d.get("teste")), bool(d.get("ciente")), d.get("quem") or "")
        if rota == "/api/modelos":
            e = empresa(d["cnpj"])
            return {"ok": True, "modelo": modelo_empresa(e["cnpj"]), **opcoes_modelos(e), "base": base_cnae(e),
                    "regime": regime_de(e) or "não informado", "aprendendo": APRENDER_ESTADO["rodando"]}
        if rota == "/api/modelos/resumo":
            todas, mods = empresas(), modelos_todos()
            sem = [c for c in todas if not (mods.get(c) or {}).get("codigos")]
            return {"ok": True, "sem_modelo": sem, "total": len(todas), "estado": APRENDER_ESTADO,
                    "pendentes": modelos_pendentes(),
                    "perguntar": bool(sem) and not config().get("aprender_perguntado") and not APRENDER_ESTADO["rodando"],
                    "app_baixar": (BAIXAR_APP_DIR / "XML").exists()}
        if rota == "/api/modelos/aprender":
            return aprender_empresas(d.get("cnpjs") or list(empresas()), bool(d.get("portal", True)))
        if rota == "/api/modelos/decidir":
            return modelo_decidir(d["cnpj"], d["id"], d["acao"])
        if rota == "/api/modelos/salvar":
            return modelo_salvar(d["cnpj"], d.get("aliquota") or "", d.get("codigos") or {}, d.get("remover") or [])
        if rota == "/api/modelos/xml":
            return modelo_importar_xml(d["cnpj"], d["xml"])
        if rota == "/api/regime":
            return {"ok": True, **detectar_regime(d["cnpj"], bool(d.get("consultar", True)))}
        if rota == "/api/regime/confirmar":
            return confirmar_regime(d["cnpj"], d["regime"], d.get("aliquota") or "")
        if rota == "/api/modelos/refazer":
            return modelo_refazer(d["cnpj"])
        if rota == "/api/modelos/aliquotas":
            return {"ok": True, "empresas": aliquotas_por_empresa()}
        if rota == "/api/modelos/replicar":
            return modelo_replicar(d["cnpj"], d["de"], d.get("para") or [])
        if rota == "/api/recomendacao":
            return {"ok": True, **recomendacao_servico(empresa(d["cnpj"]), d.get("servico") or ""),
                    "aviso": AVISO_FORA, "responsabilidade": AVISO_RESPONSABILIDADE}
        if rota == "/api/fila/importar":
            return {"ok": True, **fila_importar(d["cnpj"], d.get("nome", ""), d["conteudo"], d.get("quem") or "Você")}
        if rota == "/api/portal/notas":
            return portal_ir("/Notas/Emitidas")
        if rota == "/api/avisar":
            return avisar(d.get("quem") or "", d.get("cnpj") or "", d.get("numero") or "", d.get("chave") or "", bool(d.get("fim")),
                          bool(d.get("teste")), d.get("baixar") or "")
        if rota == "/api/cancelar/listar":
            return cancelar_listar(d["cnpj"])
        if rota == "/api/cancelar":
            return cancelar_notas(d["cnpj"], d.get("chaves") or [], d.get("motivo"), d.get("justificativa"),
                                  d.get("confirmacao"), bool(d.get("conferido")))
        if rota == "/api/ia/comecar":
            return {"ok": True, "ia": ia_comecar(d["quem"], d.get("cnpj") or ESTADO.get("cnpj") or "")}
        if rota == "/api/ia/terminou":
            ia_terminar()
            return {"ok": True}
        if rota == "/api/downloads/visto":
            return downloads_mudar(d.get("ids") or [], visto=True)
        if rota == "/api/downloads/portal":
            ids = d.get("ids") or []
            downloads_mudar(ids, visto=True, escolha="portal")
            sim = all(x.get("simulada") for x in _downloads() if x["id"] in ids)
            r = portal_ir("/Notas/Rascunhos" if sim else "/Notas/Emitidas")
            return {**r, "simulada": sim}
        if rota == "/api/downloads/app":
            return downloads_esperar_app(d.get("ids") or [])
        if rota == "/api/downloads/baixar":
            return downloads_baixar(d.get("ids") or [])
        if rota == "/api/downloads/remover":
            return downloads_remover(d.get("ids") or [])
        if rota == "/api/fila/parar":
            FILA_ESTADO["parar"] = True
            return {"ok": True}
        if rota == "/api/leia":
            arqs = escrever_leia(atualizar_cnaes(d["cnpj"]) or empresa(d["cnpj"]))
            return {"ok": True, "arquivos": {k: str(v) for k, v in arqs.items()}}
        if rota == "/api/limpar":
            return {"ok": True, "apagados": limpar_temporarios(d.get("horas"))}
        if rota == "/api/comunicar":
            comunicar(empresa(d["cnpj"]), d.get("quem") or "Você", d["texto"])
            return {"ok": True}
        if rota == "/api/abrir_pasta":
            p = pasta_empresa(empresa(d["cnpj"])) if d.get("cnpj") else BASE
            p.mkdir(parents=True, exist_ok=True)
            os.startfile(str(p))
            return {"ok": True}
        if rota == "/api/trocar":
            if ESTADO["rodando"]:
                return {"erro": "Há um login em andamento: espere terminar."}
            return trocar_empresa()
        if rota == "/api/reabrir":
            return reabrir_na_conta()
        if rota == "/api/enviar_claude":
            return enviar_claude(d["texto"], d.get("enviar", True))
        if rota == "/api/preparar_claude":
            nav_abrir(EXTENSAO_CLAUDE)
            return {"ok": True}
        if rota == "/api/liberar_certificado":
            return cert_auto_liberar()
        if rota == "/api/certificado/instalar":
            return instalar_pfx(d.get("nome", ""), d["conteudo"], d.get("senha", ""))
        if rota == "/api/certificado/excluir":
            return excluir_certificado(d["tp"])
        if rota == "/api/atualizacao":
            return procurar_atualizacao()
        if rota == "/api/atualizar":
            return atualizar()
        if rota == "/api/empacotar":
            return empacotar()
        if rota == "/api/evolucoes/exportar":
            r = evolucoes_exportar()
            try:
                subprocess.Popen(["explorer.exe", r["pasta"]])
            except Exception:
                pass
            return r
        if rota == "/api/evolucoes/registrar":
            return evolucao_registrar(d.get("texto"), d.get("quem") or "Você")
        raise ValueError("ação desconhecida")


def manter_ligado_loop():
    """Opção "Manter o PC ligado": com o computador parado há 4 minutos, dá uma micro mexida no mouse (1 pixel e
    volta) e avisa o Windows para não dormir nem apagar a tela. Liga e desliga na tela (fica salvo)."""
    class LII(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
    k, u = ctypes.windll.kernel32, ctypes.windll.user32
    while True:
        try:
            if config().get("manter_ligado"):
                k.SetThreadExecutionState(0x80000000 | 0x00000002 | 0x00000001)
                li = LII(); li.cbSize = ctypes.sizeof(LII); u.GetLastInputInfo(ctypes.byref(li))
                if (k.GetTickCount() - li.dwTime) / 1000 > 240:
                    u.mouse_event(0x0001, 1, 0, 0, 0); time.sleep(0.05); u.mouse_event(0x0001, -1, 0, 0, 0)
            else:
                k.SetThreadExecutionState(0x80000000)
        except Exception:
            pass
        time.sleep(60)


def abrir_tela():
    url = f"http://127.0.0.1:{PORTA_TELA}/"
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORTA_TELA), Tela)
    except OSError:  # já está aberto (atalho ou Ctrl+Shift+H de novo): traz a janela para a frente
        trazer_espartano()
        return
    if not EMPRESAS.exists():  # primeira abertura: já deixa prontos os cadastros dos certificados do computador
        _gravar(EMPRESAS, {})
        threading.Thread(target=importar_certificados, daemon=True).start()
    print(f"{NOME} {VERSAO} aberto em {url} (feche esta janela para encerrar).")
    threading.Thread(target=manter_ligado_loop, daemon=True).start()
    threading.Thread(target=limpeza_loop, daemon=True).start()
    threading.Thread(target=modelos_loop, daemon=True).start()
    threading.Thread(target=guardar_oficial, daemon=True).start()
    threading.Thread(target=trabalho_loop, daemon=True).start()
    threading.Thread(target=gerar_base_cnae, daemon=True).start()
    threading.Thread(target=aviso_loop, daemon=True).start()

    def mostrar():
        try:
            abrir_app(url)  # janela de aplicativo no navegador escolhido: o portal entra numa janela ao lado
        except Exception:
            webbrowser.open(url)
    threading.Timer(0.6, mostrar).start()
    srv.serve_forever()


def configurar_sozinho(executor="voce", perfil=None, retencao=None, pre=False):
    """Parametrização sem a tela (o Claude pode rodar): lê os certificados, cadastra as empresas, escolhe o perfil do
    Chrome que tem a extensão do Claude (ou o navegador do Espartano) e grava o "leia-me" de cada empresa.
    Não pede nem grava senha: senha de gov.br/portal é sempre a pessoa que digita na tela."""
    DADOS.mkdir(exist_ok=True)
    if not EMPRESAS.exists():
        _gravar(EMPRESAS, {})
    r = importar_certificados()
    if perfil is None:
        com_claude = [p for p in perfis_chrome() if p["claude"]]
        perfil = com_claude[0]["id"] if com_claude else ""
    c = _ler(CONFIG, {})
    if pre:  # pré-parametrização do Claude: a configuração inicial (conta do Google, quem emite, autorização) é da pessoa
        c.update({"configurado": False, "executor_padrao": executor})
    else:
        c.update({"configurado": True, "executor_padrao": executor, "perfil_chrome": perfil})
    if retencao:
        c["retencao_horas"] = int(retencao)
    _gravar(CONFIG, c)
    leias = 0
    for cnpj in empresas():
        try:
            escrever_leia(atualizar_cnaes(cnpj) or empresa(cnpj))
            leias += 1
        except Exception as erro:
            print("Leia-me:", cnpj[:4] + "…", erro)
    falta = [doc_fmt(c) for c, e in empresas().items() if e["via"] in ("govbr", "senha")
             and not (senha_existe(alvo_govbr(e["procurador_cpf"])) if e["via"] == "govbr" else senha_existe(alvo_portal(c)))]
    return {"ok": True, "empresas": len(empresas()), "novas": r.get("cadastradas", 0), "leia_me": leias,
            "perfil_chrome": "a pessoa escolhe na tela" if pre else (perfil or "navegador do Espartano"), "executor_padrao": executor,
            "faltam_senhas_digitadas_pela_pessoa": falta}


def _arg(args, nome, padrao=None):
    if nome in args:
        i = args.index(nome)
        v = args[i + 1] if i + 1 < len(args) else padrao
        del args[i:i + 2]
        return v
    return padrao


def main(argv):
    if sys.stdout is None:  # aberto pelo atalho (sem janela preta)
        DADOS.mkdir(exist_ok=True)
        sys.stdout = sys.stderr = open(DADOS / "espartano.log", "a", encoding="utf-8", buffering=1)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
    args = list(argv)
    executor = _arg(args, "--executor")
    pedido, contato, desde = _arg(args, "--pedido", ""), _arg(args, "--contato", ""), _arg(args, "--desde", "")
    if executor and executor not in EXECUTORES:
        print("Executor inválido: use voce, claude ou muse.")
        return 2
    if not args:
        abrir_tela()
        return 0
    cmd = args[0]
    if cmd == "instalar":
        instalar("--sem-area-de-trabalho" not in args)
        return 0
    if cmd == "empresas":
        for c, e in empresas().items():
            print(f"{doc_fmt(c)}  {e.get('razao') or e.get('fantasia')}  [{VIAS[e['via']]}]  {pasta_empresa(e)}")
        return 0
    if cmd == "login" and len(args) >= 2:
        r = fazer_login(args[1], executor)
        print(json.dumps(r, ensure_ascii=False))
        return 0 if r.get("ok") else 1
    if cmd == "prompt" and len(args) >= 3:
        arq, texto = gerar_prompt(args[1], args[2], executor, pedido, contato, desde, _arg(args, "--modo", ""))
        print(f"Prompt gravado em: {arq}\n\n{texto}")
        return 0
    if cmd == "validar" and len(args) >= 2:
        st = "--sem-tomador" in args
        if st:
            args.remove("--sem-tomador")
        ficha = {k: _arg(args, "--" + a, "") for k, a in (("tomador", "tomador"), ("servico", "servico"),
                 ("valor", "valor"), ("descricao", "descricao"), ("competencia", "competencia"),
                 ("aliquota_iss", "aliquota"), ("iss_retido", "retido"), ("ibs", "ibs"), ("cbs", "cbs"))}
        ficha["descricao"] = ficha["descricao"] or pedido
        if st:
            ficha["sem_tomador"] = "sim"
        usados = completar_ficha(empresa(args[1]), ficha)  # igual à fila: alíquota e campos do modelo aprendido
        r = validar_nota(args[1], ficha)
        if usados:
            r["avisos"].append("Preenchido pelo modelo aprendido: " + ", ".join(usados) + ".")
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    if cmd == "leia" and len(args) >= 2:
        for ex, arq in escrever_leia(atualizar_cnaes(args[1]) or empresa(args[1])).items():
            print(f"{EXECUTORES[ex]['nome']}: {arq}")
        return 0
    if cmd == "fila" and len(args) >= 3:
        cnpj, acao = args[1], args[2]
        if acao == "adicionar":
            st = "--sem-tomador" in args
            if st:
                args.remove("--sem-tomador")
            ficha = {k: _arg(args, "--" + k, "") for k in CAMPOS_FICHA}
            if st:
                ficha["sem_tomador"] = "sim"
            ficha["descricao"] = ficha["descricao"] or pedido
            item = fila_salvar(cnpj, {"ficha": ficha, "pronta": "--pronta" in args,
                                      "quem": EXECUTORES.get(executor or "claude", {}).get("nome", "Claude") + " (terminal)"})
            print(json.dumps(item, ensure_ascii=False, indent=1))
            return 0 if item["status"] == "pronta" or "--pronta" not in args else 1
        if acao == "listar":
            for x in fila_ler(cnpj):
                print(x["id"], x["status"], x["ficha"].get("tomador"), x["ficha"].get("valor"), (x.get("resultado") or {}).get("numero") or "")
            return 0
        if acao == "emitir":
            real = "--teste" not in args
            ids = _arg(args, "--ids")
            if real:
                aut = autorizacao_ler(cnpj)
                if not aut:
                    print("Emissão de verdade pelo terminal só com a AUTORIZAÇÃO da pessoa, dada na tela (Cadastros → "
                          "🔐 Autorizações para IAs: empresa ou todas, quantas notas e prazo). Sem ela: `fila <CNPJ> emitir --teste`.")
                    return 2
                prontas = [x["id"] for x in fila_ler(cnpj) if x["status"] == "pronta" and (not ids or x["id"] in ids.split(","))]
                if not prontas:
                    print("Nenhuma ficha pronta.")
                    return 1
                lista = prontas if aut.get("restantes") is None else prontas[:int(aut["restantes"])]
                if not tela_aberta():
                    threading.Thread(target=aviso_loop, daemon=True).start()
                fila_emitir(cnpj, lista, teste=False, ciente=True, quem="Claude (autorizado pela pessoa)")
                FILA_ESTADO["_thread"].join()
                SINAL_AVISO.unlink(missing_ok=True)
                feitas = [x for x in fila_ler(cnpj) if x["id"] in lista and x["status"] == "emitida"]
                _autorizacao_usar(len(feitas), cnpj)
                for x in fila_ler(cnpj):
                    if x["id"] in lista:
                        r = x.get("resultado") or {}
                        print(x["id"], x["status"], r.get("numero", ""), r.get("chave", ""), r.get("tempos", ""), r.get("status", ""))
                print(FILA_ESTADO["mensagem"])
                if len(prontas) > len(lista):
                    print(f"A autorização cobria {len(lista)} nota(s); {len(prontas) - len(lista)} ficaram na fila.")
                return 0 if len(feitas) == len(lista) else 1
            if not tela_aberta():  # com a tela aberta, ela mostra a tarja e acompanha a fila (um aviso só)
                threading.Thread(target=aviso_loop, daemon=True).start()
            fila_emitir(cnpj, ids.split(",") if ids else None, teste=True)
            FILA_ESTADO["_thread"].join()
            SINAL_AVISO.unlink(missing_ok=True)
            for x in fila_ler(cnpj):
                r = x.get("resultado") or {}
                print(x["id"], x["status"], r.get("status", ""), r.get("rascunho_url", ""), r.get("tempos", ""))
            print(FILA_ESTADO["mensagem"])
            return 0
        if acao == "marcar-emitida" and len(args) >= 4:
            print(json.dumps(fila_marcar_emitida(cnpj, args[3], _arg(args, "--chave", ""), _arg(args, "--numero", "")), ensure_ascii=False, indent=1))
            return 0
        print("Ações: adicionar [--pronta], listar, emitir --teste [--ids a,b], marcar-emitida <id> --chave <chave>. Emitir de verdade: pela tela, ou `emitir` "
              "com a autorização dada pela pessoa na tela.")
        return 2
    if cmd == "aviso":
        mostrar_aviso()
        return 0
    if cmd == "status":
        print(json.dumps(ocupado(), ensure_ascii=False))
        return 0
    if cmd == "avisar":
        r = avisar(executor or _arg(args, "--quem", "claude"), args[1] if len(args) > 1 and not args[1].startswith("--") else "",
                   _arg(args, "--numero", ""), _arg(args, "--chave", ""), "--fim" in args, "--teste" in args,
                   _arg(args, "--baixar", ""))
        print(json.dumps(r, ensure_ascii=False))
        return 0 if r.get("ok") else 1
    if cmd == "configurar":
        pre = "--pre" in args
        args = [a for a in args if a != "--pre"]
        r = configurar_sozinho(executor or "voce", _arg(args, "--perfil"), _arg(args, "--horas"), pre=pre)
        if pre:
            r["proximo_passo"] = "A pessoa abre o Espartano pelo atalho e faz a configuração inicial na tela."
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    if cmd == "limpar":
        horas = _arg(args, "--horas")
        a = limpar_temporarios(int(horas) if horas else None)
        print(f"Apaguei {len(a)} arquivo(s) de pedido.")
        return 0
    if cmd == "atualizar":
        print(json.dumps(atualizar(), ensure_ascii=False, indent=1))
        return 0
    if cmd == "autorizacao":
        alvo = args[1] if len(args) >= 2 else ""
        print(json.dumps(autorizacao_ler(alvo) if alvo else autorizacoes_listar(), ensure_ascii=False, indent=1))
        return 0
    if cmd == "evolucao" and len(args) >= 2:
        if args[1] == "backup":
            print(json.dumps(evolucao_backup(), ensure_ascii=False))
            return 0
        if args[1] == "registrar" and len(args) >= 3:
            print(json.dumps(evolucao_registrar(" ".join(args[2:]), EXECUTORES.get(executor or "claude", {}).get("nome", "")), ensure_ascii=False))
            return 0
        if args[1] == "exportar":
            print(json.dumps(evolucoes_exportar(), ensure_ascii=False, indent=1))
            return 0
        if args[1] == "status":
            print(json.dumps(evolucoes_alteradas(), ensure_ascii=False, indent=1))
            return 0
    if cmd == "empacotar":
        r = empacotar()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
