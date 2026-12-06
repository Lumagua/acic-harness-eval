"""R10 candidate: `$?` read right after a pipeline (standalone, for measurement)."""
import re

def senza_heredoc(cmd):
    righe, out, fine = cmd.split("\n"), [], None
    for r in righe:
        if fine is not None:
            if r.strip() == fine:
                fine = None
            continue
        out.append(r)
        m = re.search(r"(?<!<)<<-?\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?", r)
        if m:
            fine = m.group(1)
    return "\n".join(out)

def segmenti(cmd):
    """[(testo_senza_apici_singoli, separatore_dopo)] fuori dagli apici. Separatori: `|` (anche `|&`), `||`, `&&`, `;`,
    `&`, a capo, `(`, `)`, `{`/`}` come parole. Il testo tra apici singoli diventa `''` (lì `$?` non si espande); quello
    tra apici doppi resta (lì sì)."""
    out, cur, i, n = [], [], 0, len(cmd)
    def chiudi(sep):
        out.append(("".join(cur), sep)); cur.clear()
    while i < n:
        c = cmd[i]
        if c == "\\" and i + 1 < n:
            cur.append(cmd[i:i + 2]); i += 2
        elif c == "'":
            j = cmd.find("'", i + 1); j = n if j < 0 else j
            cur.append("''"); i = j + 1
        elif c == '"':
            j = i + 1
            while j < n and cmd[j] != '"':
                j += 2 if cmd[j] == "\\" else 1
            cur.append(cmd[i:j + 1]); i = j + 1
        elif c == "#" and (not cur or cur[-1][-1:].isspace()):
            j = cmd.find("\n", i); i = n if j < 0 else j
        elif cmd.startswith("||", i):
            chiudi("||"); i += 2
        elif cmd.startswith("|&", i):
            chiudi("|"); i += 2
        elif c == "|":
            chiudi("|"); i += 1
        elif cmd.startswith("&&", i):
            chiudi("&&"); i += 2
        elif c == "&" and (i and cmd[i - 1] in "<>" or cmd[i + 1:i + 2] == ">"):
            cur.append(c); i += 1                      # `2>&1`, `&>`, `>&2`: redirection, not a separator
        elif c in ";&\n()":
            chiudi(c); i += 1
        else:
            cur.append(c); i += 1
    chiudi("")
    return out

STATO = re.compile(r"\$\{?\?\}?")
# the last command of the pipe whose status is the point: `grep -q`, `diff`, `cmp`, `test`/`[`, `jq -e`, `read`
PREDICATO = re.compile(r"^\s*(?:!\s*)?(?:grep\s+(?:-\w+\s+)*-\w*[qc]|diff\b|cmp\b|test\b|\[|jq\s+(?:-\w+\s+)*-\w*e|read\b)")
# the pipe ends in a filter that only shows output: then `$?` is the filter's, never the program's (`… | python3 hook.py;
# echo $?` reads the program under test on purpose and passes)
FILTRO = re.compile(r"^\s*(?:tail|head|grep|egrep|rg|cut|sed|awk|sort|uniq|wc|tr|cat|tee|column|less|more|fold|nl|jq|od|xxd)\b")

def stato_dopo_una_pipe(cmd):
    """The first command that reads `$?` right after a pipeline, as text (or None). A pipeline = >= 2 commands joined by `|`;
    the command that reads `$?` is the next one after `;`, newline, `&&` or `||` (a `)` that closes a subshell or `$(…)` in
    between does not change anything: its status is the pipeline's). Not stopped: heredoc bodies, `$?` in single quotes,
    `pipefail` or `pipestatus` named anywhere in the command, a pipeline whose last command is a predicate (`grep -q`, `diff`…)."""
    corpo = senza_heredoc(cmd)
    if re.search(r"pipe_?fail|pipestatus", corpo, re.I):
        return None
    seg = segmenti(corpo)
    k = 0
    while k < len(seg):
        if seg[k][1] != "|" or not seg[k][0].strip():
            k += 1
            continue
        j = k
        while j < len(seg) and seg[j][1] == "|":
            j += 1
        ultimo, sep = seg[j][0] if j < len(seg) else "", seg[j][1] if j < len(seg) else ""
        k = j + 1
        if PREDICATO.match(ultimo) or not FILTRO.match(ultimo) or sep not in (";", "\n", "&&", "||", ")"):
            continue
        m = j + 1                                     # skip empty segments and `)` closers
        while m < len(seg) and not seg[m][0].strip() and seg[m][1] in (")", "\n", ";", ""):
            m += 1
        if m < len(seg) and STATO.search(seg[m][0]) and not re.match(r"\s*(?:\w+\s+)*\(", seg[m][0]):
            return seg[m][0].strip()
    return None

MESSAGGIO = ("`$?` letto subito dopo una pipe è il codice dell'ultimo comando della pipe (`tail`, `head`, `grep -v`…), non "
             "del controllo: un test finito con un traceback ha stampato «exit=0» (acic-eval R10, 24/11). Scrivi "
             "`cmd > \"$TMPDIR/out.log\" 2>&1; rc=$?; tail -n 40 \"$TMPDIR/out.log\"; echo \"exit=$rc\"`. In zsh "
             "`${pipestatus[1]}` va bene solo se l'ultimo comando legge tutto l'input (`tail`, `grep`), non con `head` "
             "(SIGPIPE: 120/141); `set -o pipefail` ha lo stesso limite con `head`.")
