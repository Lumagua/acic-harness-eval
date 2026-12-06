#!/usr/bin/env python3
"""ricevuta — esegue un controllo senza alterarlo e ne conserva la prova.

Prototipo isolato (08/11/2026). Specifica:
~/Documents/ChatGPT/Harness/docs/specs/2026-11-08-libreria-workflow-design.md, decisione 7.

Uso:
    ricevuta.py esegui --id NOME [--input PERCORSO [PERCORSO ...] ...] [--parser pytest|nessuno]
                       [--timeout SECONDI] [--coda N] [--radice DIR] -- COMANDO [ARG ...]
    ricevuta.py stato [--id NOME] [--radice DIR] [--json]

`esegui`:
- lancia COMANDO come argv, senza shell aggiunta, con stdin ereditato;
- scrive stdout e stderr del comando, uniti e byte per byte, in
  <radice>/logs/verifiche/<AAAAMMGG-hhmmss-micro>-<id>-<pid>/log.txt;
- scrive accanto ricevuta.json: prima «in_corso», poi completa, sempre con sostituzione atomica;
- esce con il codice del comando. Eccezioni: 124 per il timeout, 128+N se il comando muore
  per il segnale N, 127/126 se non parte, 2 per un errore d'uso dello strumento.

`stato` rilegge le ricevute senza scrivere nulla. Per ogni id valuta la più recente
completa: `valida`, `obsoleta` (input cambiato o mancante), `log_alterato`. Le esecuzioni
senza fine sono `in_corso` se il processo vive ancora, altrimenti `incompleta`.
Esce con 0 solo se ogni id è verificato (esito `superato` e ricevuta `valida`, senza
un'esecuzione più recente rimasta a metà), 1 altrimenti, 2 per un errore d'uso.
Una ricevuta senza input dichiarati è `non_legata`: non può diventare obsoleta, quindi
`stato` non la conta mai come verificata (revisione del 08/11, rilievo 2).

Limiti dichiarati:
- un codice perso dentro il comando (`a | tail`) non si recupera: passare il comando senza
  pipe, oppure `bash -o pipefail -c '...'`;
- stdout e stderr finiscono nello stesso log, senza distinguere da quale flusso arrivino;
- se `ricevuta` viene uccisa con SIGKILL il comando, che vive in un proprio gruppo di
  processi, può continuare: la ricevuta resta `incompleta` e indica `pid_comando`;
- le impronte riguardano solo gli input dichiarati; un comando che scrive dentro una
  cartella di input (cache, dati) rende l'esito `indeterminato`: si dichiarano cartelle più
  strette (escluse di default solo .git, __pycache__, .pytest_cache);
- con `--parser pytest` i conteggi sono la riga di riepilogo letta dal log: testimonianza
  del comando, non un conteggio verificato in modo indipendente.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shlex
import signal
import subprocess
import sys
import time

VERSIONE = "0.1"
SOTTO = os.path.join("logs", "verifiche")
ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,80}$")
ESCLUSE = {".git", "__pycache__", ".pytest_cache"}
CODICE_TIMEOUT = 124
CODA_PREDEFINITA = 30
LARGHEZZA_RIGA = 300


class Interrotta(Exception):
    pass


# ---------- impronte ----------

def sha256_file(percorso):
    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        for blocco in iter(lambda: f.read(1 << 20), b""):
            h.update(blocco)
    return h.hexdigest()


def impronta(percorso, da_escludere):
    """Impronta di un file o di una cartella; `da_escludere` è la cartella dei log."""
    if not os.path.lexists(percorso):
        return {"tipo": "mancante"}
    if os.path.isfile(percorso):
        return {"tipo": "file", "sha256": sha256_file(percorso), "byte": os.path.getsize(percorso)}
    if os.path.isdir(percorso):
        mappa = {}
        escl = os.path.realpath(da_escludere)
        for cartella, sottocartelle, files in os.walk(percorso):
            sottocartelle[:] = sorted(
                d for d in sottocartelle
                if d not in ESCLUSE and os.path.realpath(os.path.join(cartella, d)) != escl
            )
            for nome in sorted(files):
                p = os.path.join(cartella, nome)
                if os.path.isfile(p):
                    mappa[os.path.relpath(p, percorso)] = sha256_file(p)
        h = hashlib.sha256()
        for rel in sorted(mappa):
            h.update(f"{rel}\0{mappa[rel]}\n".encode())
        return {"tipo": "cartella", "sha256": h.hexdigest(), "file": mappa}
    return {"tipo": "altro"}


def differenze(prima, dopo):
    """Elenco leggibile di ciò che è cambiato fra due impronte dello stesso input."""
    if prima.get("tipo") != dopo.get("tipo"):
        return [f"{prima.get('tipo')} -> {dopo.get('tipo')}"]
    if prima.get("sha256") == dopo.get("sha256"):
        return []
    if prima["tipo"] != "cartella":
        return ["contenuto cambiato"]
    a, b = prima["file"], dopo["file"]
    out = [f"aggiunto {k}" for k in sorted(b.keys() - a.keys())]
    out += [f"tolto {k}" for k in sorted(a.keys() - b.keys())]
    out += [f"cambiato {k}" for k in sorted(a.keys() & b.keys()) if a[k] != b[k]]
    return out or ["contenuto cambiato"]


def git(cartella, *argomenti):
    try:
        r = subprocess.run(["git", "-C", cartella, *argomenti], capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def info_git(percorsi):
    """Informativo: HEAD e impronta di `git diff HEAD` dei repo che contengono gli input."""
    out = {}
    for p in percorsi:
        c = p if os.path.isdir(p) else os.path.dirname(p) or "."
        if not os.path.isdir(c):
            continue
        top = git(c, "rev-parse", "--show-toplevel")
        if not top:
            continue
        top = top.decode().strip()
        if top in out:
            continue
        head = git(top, "rev-parse", "--verify", "-q", "HEAD")
        diff = git(top, "diff", "HEAD", "--binary") if head else None
        out[top] = {
            "head": head.decode().strip() if head else None,
            "diff_sha256": hashlib.sha256(diff).hexdigest() if diff is not None else None,
        }
    return out


# ---------- parser ----------

RIGA_PYTEST = re.compile(
    r"^=*\s*(?P<corpo>no tests ran|\d+ [a-z]+(?: [a-z]+)?(?:, \d+ [a-z]+(?: [a-z]+)?)*)"
    r"\s+in\s+[\d.]+s(?:\s*\([^)]*\))?\s*=*\s*$"
)
# pytest >= 9 aggiunge «N subtests passed/failed/skipped»: nome di due parole, unito con «_»
NOMI_PYTEST = {"error": "errors", "warning": "warnings"}
FALLIMENTI = ("failed", "errors", "subtests_failed")


def parser_pytest(testo):
    """Conteggi dalla riga di riepilogo di pytest, oppure None se non c'è."""
    for riga in reversed(testo.splitlines()):
        m = RIGA_PYTEST.match(riga.strip())
        if not m:
            continue
        corpo = m.group("corpo")
        if corpo == "no tests ran":
            return {"no_tests": True}
        conteggi = {}
        for pezzo in corpo.split(", "):
            n, nome = pezzo.split(" ", 1)
            nome = NOMI_PYTEST.get(nome, nome).replace(" ", "_")
            conteggi[nome] = int(n)
        return conteggi
    return None


def coda_testo(percorso, max_byte=256 * 1024):
    with open(percorso, "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - max_byte))
        return f.read().decode("utf-8", errors="replace")


# ---------- esito ----------

def decidi(codice, timeout, segnale, interrotta, cambiati, parser, conteggi, non_avviato):
    """Restituisce (esito, base). Nessun ramo incerto porta a «superato»."""
    if interrotta:
        return "indeterminato", "ricevuta interrotta durante l'esecuzione"
    if timeout:
        return "indeterminato", "timeout"
    if segnale:
        return "indeterminato", f"comando terminato dal segnale {segnale}"
    if cambiati:
        return "indeterminato", "input cambiati durante l'esecuzione"
    if non_avviato:
        return "fallito", "comando non avviato"
    if parser == "pytest":
        if codice == 5 or (conteggi or {}).get("no_tests"):
            return "non_eseguito", "parser pytest: nessun test eseguito"
        if codice != 0:
            return "fallito", "codice d'uscita"
        if conteggi is None:
            return "indeterminato", "parser pytest: riepilogo non riconosciuto"
        eseguiti = sum(conteggi.get(k, 0) for k in ("passed", "failed", "errors", "xfailed", "xpassed"))
        if eseguiti == 0:
            return "non_eseguito", "parser pytest: 0 test eseguiti"
        if any(conteggi.get(k, 0) for k in FALLIMENTI):
            return "indeterminato", "parser pytest: fallimenti con codice 0"
        if not conteggi.get("passed", 0):  # solo xfailed/xpassed: nessun test passato davvero
            return "non_eseguito", "parser pytest: nessun test passato"
        return "superato", "parser pytest (riepilogo letto dal log)"
    if codice == 0:
        return "superato", "solo codice d'uscita"
    return "fallito", "codice d'uscita"


# ---------- utilità ----------

def adesso():
    return dt.datetime.now().astimezone()


def scrivi_atomico(percorso, dati):
    tmp = f"{percorso}.tmp-{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, percorso)


def trova_radice(radice):
    if radice:
        return os.path.realpath(radice)
    top = git(os.getcwd(), "rev-parse", "--show-toplevel")
    return top.decode().strip() if top else os.path.realpath(os.getcwd())


def termina_gruppo(p, attesa=5):
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(p.pid, sig)
        except ProcessLookupError:
            return
        try:
            p.wait(timeout=attesa)
            return
        except subprocess.TimeoutExpired:
            continue


def _gestore(signum, _frame):
    raise Interrotta(signum)


# ---------- esegui ----------

def esegui(a):
    if not ID_RE.match(a.id):
        print(f"ricevuta: id non valido: {a.id!r} (ammessi lettere, cifre, . _ -)", file=sys.stderr)
        return 2
    argv = a.comando[1:] if a.comando[:1] == ["--"] else a.comando
    if not argv:
        print("ricevuta: manca il comando dopo -- (senza `--`, --input prende anche le parole del comando)",
              file=sys.stderr)
        return 2
    radice = trova_radice(a.radice)
    base_log = os.path.join(radice, SOTTO)
    inizio = adesso()
    cartella = os.path.join(base_log, f"{inizio.strftime('%Y%m%d-%H%M%S-%f')}-{a.id}-{os.getpid()}")
    try:
        os.makedirs(cartella)
    except OSError as e:
        print(f"ricevuta: impossibile creare {cartella}: {e}", file=sys.stderr)
        return 2
    log_path = os.path.join(cartella, "log.txt")
    ric_path = os.path.join(cartella, "ricevuta.json")
    percorsi = [os.path.abspath(p) for p in a.input]
    ingressi = [{"dato": d, "percorso": p, **impronta(p, base_log)} for d, p in zip(a.input, percorsi)]
    ric = {
        "formato": 1,
        "strumento": {"nome": "ricevuta", "versione": VERSIONE, "python": platform.python_version(),
                      "sistema": platform.platform()},
        "id": a.id,
        "comando": argv,
        "comando_testo": shlex.join(argv),
        "cartella_lavoro": os.getcwd(),
        "radice": radice,
        "inizio": inizio.isoformat(),
        "fine": None,
        "stato": "in_corso",
        "pid_ricevuta": os.getpid(),
        "pid_comando": None,
        "timeout_s": a.timeout,
        "parser": a.parser,
        "input": ingressi,
        "git_informativo": info_git(percorsi),
    }
    scrivi_atomico(ric_path, ric)

    vecchi = {s: signal.signal(s, _gestore) for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)}
    t0 = time.monotonic()
    p = None
    codice = None
    timeout = interrotta = non_avviato = False
    segnale = None
    nota = None
    try:
        with open(log_path, "wb") as log:
            try:
                p = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            except FileNotFoundError:
                codice, non_avviato, nota = 127, True, f"comando non trovato: {argv[0]}"
            except PermissionError:
                codice, non_avviato, nota = 126, True, f"comando non eseguibile: {argv[0]}"
            except OSError as e:
                codice, non_avviato, nota = 126, True, f"comando non avviato: {e}"
            if p is not None:
                ric["pid_comando"] = p.pid
                scrivi_atomico(ric_path, ric)
                try:
                    rc = p.wait(timeout=a.timeout)
                    if rc < 0:
                        segnale, codice = -rc, 128 - rc
                    else:
                        codice = rc
                except subprocess.TimeoutExpired:
                    timeout, codice = True, CODICE_TIMEOUT
                    nota = f"timeout dopo {a.timeout} s: gruppo di processi terminato, log fino a quel punto"
                    termina_gruppo(p)
    except Interrotta as e:
        interrotta = True
        segnale_ricevuto = e.args[0]
        if p is not None:
            termina_gruppo(p)
        codice = 128 + segnale_ricevuto
        nota = f"ricevuta interrotta dal segnale {segnale_ricevuto}"
    finally:
        for s, h in vecchi.items():
            signal.signal(s, h)
    durata = time.monotonic() - t0

    dopo = {e["percorso"]: impronta(e["percorso"], base_log) for e in ingressi}
    cambiati = {e["dato"]: differenze(e, dopo[e["percorso"]]) for e in ingressi}
    cambiati = {k: v for k, v in cambiati.items() if v}
    conteggi = None
    if a.parser == "pytest" and os.path.exists(log_path):
        try:
            conteggi = parser_pytest(coda_testo(log_path))
        except Exception as e:  # un parser rotto non diventa mai un successo
            nota = (nota + "; " if nota else "") + f"parser fallito: {e}"
            conteggi = None
    esito, base = decidi(codice, timeout, segnale, interrotta, cambiati, a.parser, conteggi, non_avviato)

    if os.path.exists(log_path):
        log_sha, log_byte = sha256_file(log_path), os.path.getsize(log_path)
    else:
        log_sha, log_byte = None, None
        esito, base = "indeterminato", "log assente"
    ric.update({
        "fine": adesso().isoformat(),
        "stato": "completa",
        "durata_s": round(durata, 3),
        "codice_uscita": codice,
        "timeout": timeout,
        "segnale": segnale,
        "esito": esito,
        "base_esito": base,
        "conteggi": conteggi,
        "input_cambiati_durante": cambiati or None,
        "nota": nota,
        "log": {"percorso": log_path, "byte": log_byte, "sha256": log_sha},
    })
    scrivi_atomico(ric_path, ric)
    stampa_riepilogo(ric, ric_path, a.coda)
    return codice


def stampa_riepilogo(r, ric_path, coda):
    comando = r["comando_testo"].replace("\r", "\\r").replace("\n", "\\n")  # una riga sola nel riepilogo
    if len(comando) > LARGHEZZA_RIGA:
        comando = comando[:LARGHEZZA_RIGA] + " …(accorciato; intero nella ricevuta)"
    righe = [f"ricevuta {r['id']}: {r['esito'].upper()} (base: {r['base_esito']})",
             f"comando: {comando}  (cartella: {r['cartella_lavoro']})"]
    extra = ""
    if r["timeout"]:
        extra = f" (timeout dopo {r['timeout_s']} s)"
    elif r["segnale"]:
        extra = f" (segnale {r['segnale']})"
    righe.append(f"codice d'uscita: {r['codice_uscita']}{extra} · durata {r['durata_s']} s")
    if r["conteggi"]:
        righe.append("controlli: " + ", ".join(f"{k}={v}" for k, v in r["conteggi"].items()))
    else:
        righe.append("controlli: conteggi non forniti dal comando" if r["parser"] == "nessuno"
                     else "controlli: riepilogo del parser non trovato")
    righe.append(f"impronte: {len(r['input'])} input dichiarati" if r["input"]
                 else "impronte: nessun input dichiarato: ricevuta non legata, `stato` non la conta come verificata")
    lg = r["log"]
    righe.append(f"log: {lg['percorso']} ({lg['byte']} byte, sha256 {(lg['sha256'] or '-')[:12]})")
    righe.append(f"ricevuta: {ric_path}" + (f" · nota: {r['nota']}" if r["nota"] else ""))
    print("\n".join(righe))
    if r["esito"] != "superato" and coda > 0 and lg["sha256"]:
        testo = coda_testo(lg["percorso"]).splitlines()[-coda:]
        print(f"--- ultime {len(testo)} righe del log ---")
        for t in testo:
            print(t if len(t) <= LARGHEZZA_RIGA else t[:LARGHEZZA_RIGA] + " …(riga accorciata)")
    sys.stdout.flush()


# ---------- stato ----------

def vivo(pid):
    if not pid or pid == os.getpid():
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def valuta(r):
    """(validità, dettagli) di una ricevuta completa sui file di oggi."""
    lg = r.get("log") or {}
    if not lg.get("percorso") or not os.path.exists(lg["percorso"]):
        return "log_alterato", ["log mancante"]
    if lg.get("sha256") != sha256_file(lg["percorso"]):
        return "log_alterato", ["sha256 del log diverso"]
    base_log = os.path.join(r["radice"], SOTTO)
    dett = []
    for e in r.get("input", []):
        ora = impronta(e["percorso"], base_log)
        if ora["tipo"] == "mancante" and e["tipo"] != "mancante":
            dett.append(f"{e['dato']}: input mancante")
        else:
            dett += [f"{e['dato']}: {d}" for d in differenze(e, ora)]
    if dett:
        return "obsoleta", dett
    if not r.get("input"):
        return "non_legata", ["nessun input dichiarato: non può diventare obsoleta, quindi non verifica nulla"]
    return "valida", []


def stato(a):
    radice = trova_radice(a.radice)
    base_log = os.path.join(radice, SOTTO)
    ricevute, illeggibili = [], []
    if os.path.isdir(base_log):
        for nome in sorted(os.listdir(base_log)):
            p = os.path.join(base_log, nome, "ricevuta.json")
            if not os.path.isfile(p):
                continue
            try:
                with open(p, encoding="utf-8") as f:
                    r = json.load(f)
                r["_percorso"] = p
                ricevute.append(r)
            except (OSError, ValueError):
                illeggibili.append(p)
    if a.id:
        ricevute = [r for r in ricevute if r.get("id") == a.id]
    gruppi = {}
    for r in ricevute:
        gruppi.setdefault(r.get("id"), []).append(r)

    risultati = []
    for ident in sorted(gruppi, key=str):
        tutte = sorted(gruppi[ident], key=lambda r: r.get("inizio", ""))
        complete = [r for r in tutte if r.get("stato") == "completa" and r.get("fine")]
        ultima = complete[-1] if complete else None
        avvisi = []
        dopo = [r for r in tutte if r not in complete and (ultima is None or r.get("inizio", "") > ultima["inizio"])]
        for r in dopo:
            v = "in_corso" if vivo(r.get("pid_ricevuta")) else "incompleta"
            avvisi.append(f"esecuzione {v} del {r.get('inizio')} ({os.path.dirname(r['_percorso'])}, "
                          f"pid_comando {r.get('pid_comando')})")
        if ultima is None:
            validita = "in_corso" if any("in_corso" in x for x in avvisi) else "incompleta"
            risultati.append({"id": ident, "esito": None, "validita": validita, "verificato": False,
                              "inizio": tutte[-1].get("inizio"), "dettagli": avvisi, "ricevuta": tutte[-1]["_percorso"]})
            continue
        validita, dett = valuta(ultima)
        verificato = ultima.get("esito") == "superato" and validita == "valida" and not dopo
        risultati.append({"id": ident, "esito": ultima.get("esito"), "base_esito": ultima.get("base_esito"),
                          "validita": validita, "verificato": verificato, "inizio": ultima.get("inizio"),
                          "dettagli": dett + avvisi, "ricevuta": ultima["_percorso"]})

    if a.json:
        print(json.dumps({"radice": radice, "ricevute": risultati, "illeggibili": illeggibili},
                         ensure_ascii=False, indent=1))
    else:
        if not risultati:
            print(f"nessuna ricevuta in {base_log}" + (f" per l'id {a.id}" if a.id else ""))
        for x in risultati:
            print(f"{x['id']}: {x['esito'] or '-'} · {x['validita']} · verificato: {'sì' if x['verificato'] else 'no'}"
                  f" · {x['inizio']}")
            for d in x["dettagli"]:
                print(f"  - {d}")
        for p in illeggibili:
            print(f"ricevuta illeggibile: {p}")
    return 0 if risultati and all(x["verificato"] for x in risultati) and not illeggibili else 1


# ---------- main ----------

def main(argv=None):
    ap = argparse.ArgumentParser(prog="ricevuta", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="azione", required=True)
    e = sub.add_parser("esegui", help="esegue un controllo e ne scrive la ricevuta")
    e.add_argument("--id", required=True)
    # Più percorsi dopo un solo --input (`--input a b c -- cmd`): prima diventavano il comando («comando non
    # eseguibile: <secondo input>», oliver-wyman-hackathon R2, 11/11 e 12/11). Il `--` separa il comando.
    e.add_argument("--input", action="extend", nargs="+", default=[],
                   help="file o cartelle da cui dipende la verifica (uno o più)")
    e.add_argument("--parser", choices=["nessuno", "pytest"], default="nessuno")
    e.add_argument("--timeout", type=float, default=None)
    e.add_argument("--coda", type=int, default=CODA_PREDEFINITA, help="righe di log mostrate se non superato")
    e.add_argument("--radice", default=None, help="cartella che contiene logs/verifiche (predefinita: radice git)")
    e.add_argument("comando", nargs=argparse.REMAINDER)
    s = sub.add_parser("stato", help="valuta le ricevute senza scrivere nulla")
    s.add_argument("--id", default=None)
    s.add_argument("--radice", default=None)
    s.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    return esegui(a) if a.azione == "esegui" else stato(a)


if __name__ == "__main__":
    sys.exit(main())
