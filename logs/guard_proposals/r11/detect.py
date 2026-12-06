"""R11 candidate: `$name:<modifier>` outside braces, where zsh applies a history modifier."""
import re

# letters zsh 5.9 acts on after `$name:` (checked one by one in zsh -f; man zshexpn "Modifiers"):
# a A c e h l P q Q r s t u change the value or fail; f/w only before one of those; g before s or &;
# W and F take a delimiter. b d g i j k m n o p v x y z and the other capitals are left alone.
MOD = r"(?:[aAcehlPqQrstu]|[fw][aAcehlPqQrstu]|g[s&]|[WF][^\w\s])"
REF = re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*|[0-9])(?:\[[^\]\s]*\])?:(" + MOD + r")")


def heredoc_bodies_quoted_removed(cmd):
    """Drop the bodies of quoted heredocs (`<<'EOF'`, `<<"EOF"`, `<<\\EOF`): zsh expands nothing there.
    Unquoted heredoc bodies stay: zsh expands `$t:l` in them too."""
    out, end = [], None
    for line in cmd.split("\n"):
        if end is not None:
            if line.strip() == end:
                end = None
            continue
        out.append(line)
        m = re.search(r"<<-?\s*(['\"\\])([A-Za-z_][A-Za-z0-9_]*)", line)
        if m:
            end = m.group(2)
    return "\n".join(out)


def expanded_dollars(cmd):
    """Offsets of `$` that zsh expands: not in single quotes, $'…', comments, nor after a backslash."""
    s, i, n, st, pos = cmd, 0, len(cmd), "N", []
    while i < n:
        c = s[i]
        if st == "S":                      # '…'
            if c == "'":
                st = "N"
        elif st == "C":                    # $'…'
            if c == "\\":
                i += 1
            elif c == "'":
                st = "N"
        elif st == "D":                    # "…"
            if c == "\\":
                i += 1
            elif c == '"':
                st = "N"
            elif c == "$":
                pos.append(i)
        else:                              # unquoted
            if c == "\\":
                i += 1
            elif c == "'":
                st = "S"
            elif c == '"':
                st = "D"
            elif c == "$" and i + 1 < n and s[i + 1] == "'":
                st, i = "C", i + 1
            elif c == "$":
                pos.append(i)
            elif c == "#" and (i == 0 or s[i - 1] in " \t\n;&|("):
                j = s.find("\n", i)
                i = n if j < 0 else j
                continue
        i += 1
    return pos


def zsh_modifier_refs(cmd):
    """The `$name:x` that zsh would read as `$name` + modifier `:x` (list of matched strings)."""
    body = heredoc_bodies_quoted_removed(cmd)
    hits = []
    for p in expanded_dollars(body):
        m = REF.match(body, p)
        if m:
            hits.append(body[p:p + len(m.group(0)) + 8].split("\n")[0])
    return hits


MESSAGE = ("`$nome:lettera` in zsh: dopo un parametro senza graffe `:a :A :c :e :h :l :P :q :Q :r :s :t :u` sono "
           "modificatori, non testo — `\"$t:logs/x\"` diventa `c-freezeogs/x` (`:l` = minuscole) senza errore, "
           "`$c:answers` diventa un percorso assoluto (`:a`), `$host:tmp/` perde tutto fino all'ultima `/`. "
           "Scrivi `\"${t}:logs/x\"`. Se il modificatore è voluto, scrivilo tra graffe: `${f:t}` "
           "(acic-eval R11: 19/11 e 24/11).")


if __name__ == "__main__":
    pos = ['git -C "$a" show "$t:logs/interventions.md"', "git rev-parse $c:answers", 'scp f "$host:tmp/x"',
           'echo "$1:l"', "echo $arr[1]:t", 'x="$t:sx/y/"', "rsync -a d/ $host:home/u/", 'print $f:wu',
           "cat <<EOF\n$t:logs\nEOF"]
    neg = ['export PATH="$PATH:/usr/bin"', 'echo "$HOME:$x"', 'scp f "$host:dir/x"', "docker run image:$tag",
           "echo '$t:logs'", "python3 - <<'EOF'\nprint('$t:logs')\nEOF", 'git show "${t}:logs/x"', 'echo "${f:t}"',
           'echo "$t:123"', 'echo "$t::x"', 'echo \\$t:logs', "echo x # see $t:logs", "awk '{print $1:x}' f",
           "echo $'$t:l'", 'echo "$t:/abs"', 'echo "$t:-x"', 'echo "$host:data"', 'echo "it\'s $t:dir"']
    bad = [c for c in pos if not zsh_modifier_refs(c)] + [c for c in neg if zsh_modifier_refs(c)]
    print("self-test failures:", bad or "none")
