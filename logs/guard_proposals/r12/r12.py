"""R12 candidate: `ls` (= eza alias in the agent shell) uses whose output eza breaks.

Self-contained copies of guardia-bash.py's helpers (senza_heredoc, senza_apici) so it can be tested alone.
Returns a list of (kind, message); kind "stop" or "warn".
"""
import re


def senza_heredoc(cmd):
    righe, out, fine = cmd.split("\n"), [], None
    for r in righe:
        if fine is not None:
            if r.strip() == fine:
                fine = None
            continue
        out.append(r)
        m = re.search(r"<<-?\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?", r)
        if m:
            fine = m.group(1)
    return "\n".join(out)


def apici_via_ma_sostituzioni(cmd):
    """Single-quoted strings removed; a double-quoted string is replaced by the `$( … )` it contains
    (zsh runs those, and the alias applies there), each on its own `;`-separated slot."""
    def dq(m):
        inner = re.findall(r"\$\((?:[^()]|\([^()]*\))*\)", m.group(0))
        return " ; ".join(inner) if inner else "''"
    return re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", lambda m: "''" if m.group(0)[0] == "'" else dq(m), cmd)


# `ls`/`ll`/`la` in command position. `/bin/ls`, `command ls`, `\ls`, `git ls-files`, `eza`, `lsof` never match.
LS = re.compile(r"(?:^|[;&|({`]\s*|\b(?:do|then|else|time|nice)\s+)(ls|ll|la)(?![\w./-])"
                r"((?:[ \t]+(?:\d?>>?&?\s*[^\s;&|()`<>]+|<\s*[^\s;&|()`<>]+|[^\s;&|()`<>]+))*)", re.M)

MSG_A = ("qui `ls` è eza e, senza una cartella, legge i nomi dallo stdin: nel tool Bash non stampa nulla (exit 0) o "
         "resta fermo finché lo stdin non si chiude (`cd … && ls && python3 - <<'EOF'`: fermo 120 s, 24/11). Scrivi la "
         "cartella (`ls .`, `ls <dir>`) o `/bin/ls` (R12, acic-eval 24/11).")
MSG_C = ("qui `ls` è eza: `ls -l … | awk` legge colonne diverse (taglia `27M`, nessun conteggio dei link: `$5` ha dato "
         "0 per un file di 26 MB il 24/11). Usa `stat -f %z <file>`, `du -k`, o `/bin/ls -l` (R12).")
MSG_B = ("qui `ls` è eza: in `$(ls …)` un link simbolico torna come `percorso -> destinazione` (`PY=$(ls …/python)`, "
         "exit 127 il 24/11). Per un percorso usa il percorso stesso o `[ -e p ]`; per una lista `/bin/ls` (R12).")


def problemi_ls(cmd):
    nudo = apici_via_ma_sostituzioni(senza_heredoc(cmd))
    stop, warn = [], []
    for m in LS.finditer(nudo):
        nome, args = m.group(1), m.group(2) or ""
        toks = args.split()
        flags = [t for t in toks if t.startswith("-")]
        if any(re.fullmatch(r"-[A-Za-z]*[tD][A-Za-z]*", t) for t in flags):
            continue                                    # the existing `-t`/`-D` rule already stops it
        operandi = [t for t in toks if not t.startswith(("-", "<", ">", "&")) and not re.match(r"\d>", t)]
        stdin_rediretto = re.search(r"(?:^|\s)<\s*\S", args)
        prima = nudo[:m.start(1)].rstrip()
        catturato = prima.endswith(("$(", "`"))
        pipe = re.match(r"\s*\|(?!\|)\s*(\w+)", nudo[m.end():])
        lungo = nome in ("ll", "la") or any(re.fullmatch(r"-[A-Za-z]*l[A-Za-z]*", t) for t in flags)
        if not operandi and not stdin_rediretto:
            stop.append(MSG_A)
        elif lungo and pipe and pipe.group(1) == "awk":
            stop.append(MSG_C)
        elif catturato and not (pipe and pipe.group(1) == "wc"):
            warn.append(MSG_B)
    return sorted(set(stop)), sorted(set(warn))
