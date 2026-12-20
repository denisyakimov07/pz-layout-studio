"""A small Lua 5.1 interpreter (pure Python, no I/O) to read layout data out of mod Lua files.

It runs plain data-building code: locals, tables, numeric / generic for, if, while, repeat, closures, string
concatenation, the usual operators and a few library functions (ipairs, pairs, math.*, string.*, table.*). It has
no file, OS or network access, so it is safe to run untrusted mod code; game APIs are absent. Unknown globals can
be given a permissive stub (any field / call returns the stub) so a mod file's top level can run to the end.

    rt = Runtime(stub_unknown=True)
    scope = rt.run_file("SafeTown_Plus.lua")       # top-level locals of the chunk stay reachable
    plus = rt.G["SafeTown"]["Plus"]                 # LuaTable
    spots = rt.call(plus["forestSpots"])            # list of return values
    to_py(spots[0])                                 # LuaTable -> list / dict
"""
import math
import re

KEYWORDS = {
    "and", "break", "do", "else", "elseif", "end", "false", "for", "function", "if", "in",
    "local", "nil", "not", "or", "repeat", "return", "then", "true", "until", "while",
}
SYMBOLS = ["...", "..", "==", "~=", "<=", ">=", "+", "-", "*", "/", "%", "^", "#", "<", ">", "=",
           "(", ")", "{", "}", "[", "]", ";", ":", ",", "."]


class LuaError(Exception):
    pass


# ----------------------------------------------------------------------------------------------------- lexer
_NUM = re.compile(r"0[xX][0-9a-fA-F]+|(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?[fF]?")
_NAME = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
_ESC = {"n": "\n", "t": "\t", "r": "\r", "a": "\a", "b": "\b", "f": "\f", "v": "\v", "\\": "\\", '"': '"',
        "'": "'", "\n": "\n"}


def tokenize(src):
    toks = []
    i, n, line = 0, len(src), 1
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c in " \t\r\f\v\ufeff":
            i += 1
            continue
        if src.startswith("--", i):
            i += 2
            m = re.match(r"\[(=*)\[", src[i:i + 64])
            if m:
                close = "]" + m.group(1) + "]"
                j = src.find(close, i)
                if j < 0:
                    raise LuaError(f"line {line}: unfinished long comment")
                line += src.count("\n", i, j)
                i = j + len(close)
            else:
                while i < n and src[i] != "\n":
                    i += 1
            continue
        if c == "[":
            m = re.match(r"\[(=*)\[", src[i:i + 64])
            if m:
                close = "]" + m.group(1) + "]"
                j = src.find(close, i)
                if j < 0:
                    raise LuaError(f"line {line}: unfinished long string")
                s = src[i + len(m.group(0)):j]
                if s.startswith("\n"):
                    s = s[1:]
                toks.append(("str", s, line))
                line += src.count("\n", i, j)
                i = j + len(close)
                continue
        if c in "\"'":
            j = i + 1
            buf = []
            while True:
                if j >= n:
                    raise LuaError(f"line {line}: unfinished string")
                d = src[j]
                if d == c:
                    break
                if d == "\n":
                    raise LuaError(f"line {line}: unfinished string")
                if d == "\\":
                    e = src[j + 1]
                    if e in _ESC:
                        buf.append(_ESC[e])
                        j += 2
                    elif e.isdigit():
                        m = re.match(r"\d{1,3}", src[j + 1:j + 4])
                        buf.append(chr(int(m.group(0))))
                        j += 1 + len(m.group(0))
                    else:
                        buf.append(e)
                        j += 2
                    continue
                buf.append(d)
                j += 1
            toks.append(("str", "".join(buf), line))
            i = j + 1
            continue
        if c.isdigit() or (c == "." and i + 1 < n and src[i + 1].isdigit()):
            m = _NUM.match(src, i)
            t = m.group(0).rstrip("fF")
            v = int(t, 16) if t[:2].lower() == "0x" else float(t)
            if isinstance(v, float) and v.is_integer() and abs(v) < 2 ** 53:
                v = int(v)
            toks.append(("num", v, line))
            i = m.end()
            continue
        m = _NAME.match(src, i)
        if m:
            w = m.group(0)
            toks.append(("kw" if w in KEYWORDS else "name", w, line))
            i = m.end()
            continue
        for s in SYMBOLS:
            if src.startswith(s, i):
                toks.append(("sym", s, line))
                i += len(s)
                break
        else:
            raise LuaError(f"line {line}: unexpected character {c!r}")
    toks.append(("eof", None, line))
    return toks


# ----------------------------------------------------------------------------------------------------- parser
BINPRI = {
    "or": (1, 1), "and": (2, 2),
    "<": (3, 3), ">": (3, 3), "<=": (3, 3), ">=": (3, 3), "~=": (3, 3), "==": (3, 3),
    "..": (5, 4), "+": (6, 6), "-": (6, 6), "*": (7, 7), "/": (7, 7), "%": (7, 7), "^": (10, 9),
}
UNARY_PRI = 8


class Parser:
    def __init__(self, toks):
        self.t = toks
        self.p = 0

    def peek(self, k=0):
        return self.t[self.p + k]

    def is_(self, kind, val=None, k=0):
        tk = self.t[self.p + k]
        return tk[0] == kind and (val is None or tk[1] == val)

    def accept(self, kind, val=None):
        if self.is_(kind, val):
            self.p += 1
            return True
        return False

    def expect(self, kind, val=None):
        tk = self.t[self.p]
        if not self.is_(kind, val):
            raise LuaError(f"line {tk[2]}: expected {val or kind}, got {tk[1]!r}")
        self.p += 1
        return tk

    def line(self):
        return self.t[self.p][2]

    def chunk(self):
        b = self.block()
        self.expect("eof")
        return b

    def block_end(self):
        return self.is_("eof") or (self.peek()[0] == "kw" and self.peek()[1] in ("end", "else", "elseif", "until"))

    def block(self):
        stmts = []
        while not self.block_end():
            if self.is_("kw", "return"):
                ln = self.line()
                self.p += 1
                exps = []
                if not self.block_end() and not self.is_("sym", ";"):
                    exps = self.explist()
                self.accept("sym", ";")
                stmts.append(("return", exps, ln))
                break
            if self.is_("kw", "break"):
                self.p += 1
                self.accept("sym", ";")
                stmts.append(("break",))
                break
            st = self.statement()
            if st is not None:
                stmts.append(st)
            self.accept("sym", ";")
        return stmts

    def statement(self):
        ln = self.line()
        if self.accept("sym", ";"):
            return None
        if self.accept("kw", "if"):
            arms = []
            cond = self.expr()
            self.expect("kw", "then")
            arms.append((cond, self.block()))
            other = None
            while True:
                if self.accept("kw", "elseif"):
                    c = self.expr()
                    self.expect("kw", "then")
                    arms.append((c, self.block()))
                elif self.accept("kw", "else"):
                    other = self.block()
                    self.expect("kw", "end")
                    break
                else:
                    self.expect("kw", "end")
                    break
            return ("if", arms, other)
        if self.accept("kw", "while"):
            c = self.expr()
            self.expect("kw", "do")
            b = self.block()
            self.expect("kw", "end")
            return ("while", c, b)
        if self.accept("kw", "do"):
            b = self.block()
            self.expect("kw", "end")
            return ("do", b)
        if self.accept("kw", "for"):
            n1 = self.expect("name")[1]
            if self.accept("sym", "="):
                a = self.expr()
                self.expect("sym", ",")
                b = self.expr()
                c = self.expr() if self.accept("sym", ",") else None
                self.expect("kw", "do")
                body = self.block()
                self.expect("kw", "end")
                return ("fornum", n1, a, b, c, body, ln)
            names = [n1]
            while self.accept("sym", ","):
                names.append(self.expect("name")[1])
            self.expect("kw", "in")
            exps = self.explist()
            self.expect("kw", "do")
            body = self.block()
            self.expect("kw", "end")
            return ("forin", names, exps, body, ln)
        if self.accept("kw", "repeat"):
            b = self.block()
            self.expect("kw", "until")
            return ("repeat", b, self.expr())
        if self.accept("kw", "function"):
            path = [self.expect("name")[1]]
            method = False
            while self.accept("sym", "."):
                path.append(self.expect("name")[1])
            if self.accept("sym", ":"):
                path.append(self.expect("name")[1])
                method = True
            f = self.funcbody(method, ".".join(path))
            return ("funcdecl", path, f)
        if self.accept("kw", "local"):
            if self.accept("kw", "function"):
                name = self.expect("name")[1]
                return ("localfunc", name, self.funcbody(False, name))
            names = [self.expect("name")[1]]
            while self.accept("sym", ","):
                names.append(self.expect("name")[1])
            exps = self.explist() if self.accept("sym", "=") else []
            return ("local", names, exps)
        e = self.suffixedexp()
        if self.is_("sym", "=") or self.is_("sym", ","):
            targets = [e]
            while self.accept("sym", ","):
                targets.append(self.suffixedexp())
            self.expect("sym", "=")
            for t in targets:
                if t[0] not in ("name", "index"):
                    raise LuaError(f"line {ln}: cannot assign to {t[0]}")
            return ("assign", targets, self.explist(), ln)
        if e[0] not in ("call", "method"):
            raise LuaError(f"line {ln}: syntax error (expression statement)")
        return ("exprstat", e)

    def funcbody(self, method, name):
        ln = self.line()
        self.expect("sym", "(")
        params = ["self"] if method else []
        vararg = False
        if not self.is_("sym", ")"):
            while True:
                if self.accept("sym", "..."):
                    vararg = True
                    break
                params.append(self.expect("name")[1])
                if not self.accept("sym", ","):
                    break
        self.expect("sym", ")")
        body = self.block()
        self.expect("kw", "end")
        return ("function", params, vararg, body, name, ln)

    def primaryexp(self):
        tk = self.peek()
        if tk[0] == "name":
            self.p += 1
            return ("name", tk[1], tk[2])
        if self.accept("sym", "("):
            e = self.expr()
            self.expect("sym", ")")
            return ("paren", e)
        raise LuaError(f"line {tk[2]}: unexpected {tk[1]!r}")

    def suffixedexp(self):
        e = self.primaryexp()
        while True:
            ln = self.line()
            if self.accept("sym", "."):
                e = ("index", e, ("const", self.expect("name")[1]), ln)
            elif self.accept("sym", "["):
                k = self.expr()
                self.expect("sym", "]")
                e = ("index", e, k, ln)
            elif self.accept("sym", ":"):
                name = self.expect("name")[1]
                e = ("method", e, name, self.callargs(), ln)
            elif self.is_("sym", "(") or self.is_("str") or self.is_("sym", "{"):
                e = ("call", e, self.callargs(), ln)
            else:
                return e

    def callargs(self):
        if self.is_("str"):
            return [("const", self.expect("str")[1])]
        if self.is_("sym", "{"):
            return [self.table()]
        self.expect("sym", "(")
        if self.accept("sym", ")"):
            return []
        a = self.explist()
        self.expect("sym", ")")
        return a

    def table(self):
        self.expect("sym", "{")
        items = []   # ("pos", e) | ("kv", k, v)
        while not self.accept("sym", "}"):
            if self.accept("sym", "["):
                k = self.expr()
                self.expect("sym", "]")
                self.expect("sym", "=")
                items.append(("kv", k, self.expr()))
            elif self.is_("name") and self.is_("sym", "=", 1):
                k = self.expect("name")[1]
                self.expect("sym", "=")
                items.append(("kv", ("const", k), self.expr()))
            else:
                items.append(("pos", self.expr()))
            if not (self.accept("sym", ",") or self.accept("sym", ";")):
                self.expect("sym", "}")
                break
        return ("table", items)

    def explist(self):
        es = [self.expr()]
        while self.accept("sym", ","):
            es.append(self.expr())
        return es

    def expr(self, limit=0):
        tk = self.peek()
        if (tk[0] == "kw" and tk[1] == "not") or (tk[0] == "sym" and tk[1] in ("-", "#")):
            self.p += 1
            e = ("unop", tk[1], self.expr(UNARY_PRI), tk[2])
        else:
            e = self.simple()
        while True:
            tk = self.peek()
            op = tk[1] if tk[0] in ("sym", "kw") else None
            if op not in BINPRI or BINPRI[op][0] <= limit:
                return e
            self.p += 1
            rhs = self.expr(BINPRI[op][1])
            e = ("binop", op, e, rhs, tk[2])

    def simple(self):
        tk = self.peek()
        if tk[0] == "num" or tk[0] == "str":
            self.p += 1
            return ("const", tk[1])
        if tk[0] == "kw":
            if tk[1] == "nil":
                self.p += 1
                return ("const", None)
            if tk[1] == "true":
                self.p += 1
                return ("const", True)
            if tk[1] == "false":
                self.p += 1
                return ("const", False)
            if tk[1] == "function":
                self.p += 1
                return self.funcbody(False, "<anon>")
        if self.is_("sym", "..."):
            self.p += 1
            return ("vararg",)
        if self.is_("sym", "{"):
            return self.table()
        return self.suffixedexp()


def parse(src):
    return Parser(tokenize(src)).chunk()


# ----------------------------------------------------------------------------------------------------- runtime
class LuaTable:
    __slots__ = ("h", "meta")

    def __init__(self, d=None):
        self.h = {}
        self.meta = None
        if d:
            for k, v in d.items():
                self[k] = v

    @staticmethod
    def _k(k):
        if isinstance(k, float) and k.is_integer():
            return int(k)
        return k

    def __getitem__(self, k):
        return self.h.get(self._k(k))

    def __setitem__(self, k, v):
        if k is None:
            raise LuaError("table index is nil")
        k = self._k(k)
        if v is None:
            self.h.pop(k, None)
        else:
            self.h[k] = v

    def length(self):
        n = 0
        while (n + 1) in self.h:
            n += 1
        return n

    def __repr__(self):
        return f"LuaTable({len(self.h)} keys)"


class LuaFunction:
    __slots__ = ("params", "vararg", "body", "scope", "name")

    def __init__(self, params, vararg, body, scope, name):
        self.params, self.vararg, self.body, self.scope, self.name = params, vararg, body, scope, name

    def __repr__(self):
        return f"<lua function {self.name}>"


class Stub:
    """Permissive stand-in for an unknown game API: any field is the stub, any call returns nil."""

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"<stub {self.name}>"


class Scope:
    __slots__ = ("vars", "parent")

    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def find(self, name):
        s = self
        while s is not None:
            if name in s.vars:
                return s
            s = s.parent
        return None


class _Break(Exception):
    pass


class _Return(Exception):
    def __init__(self, values):
        self.values = values


def tostr(v):
    if v is None:
        return "nil"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, float):
        if v.is_integer() and abs(v) < 1e15:
            return str(int(v))
        return "%.14g" % v
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return v
    return repr(v)


def truthy(v):
    return v is not None and v is not False


def _num(v, where):
    if isinstance(v, bool) or v is None:
        raise LuaError(f"{where}: attempt to perform arithmetic on a {type_name(v)} value")
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        try:
            f = float(v)
            return int(f) if f.is_integer() else f
        except ValueError:
            pass
    raise LuaError(f"{where}: attempt to perform arithmetic on a {type_name(v)} value")


def type_name(v):
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, LuaTable):
        return "table"
    if isinstance(v, (LuaFunction,)) or callable(v):
        return "function"
    return "userdata"


def _norm(v):
    if isinstance(v, float) and v.is_integer() and abs(v) < 2 ** 53:
        return int(v)
    return v


class Runtime:
    def __init__(self, stub_unknown=False, max_steps=50_000_000, globals_=None):
        self.G = LuaTable()
        self.stub_unknown = stub_unknown
        self.steps = 0
        self.max_steps = max_steps
        self.printed = []
        self._install_stdlib()
        for k, v in (globals_ or {}).items():
            self.G[k] = v

    # ---- library
    def _install_stdlib(self):
        G = self.G

        def ipairs(t):
            def it(tbl, i):
                i = i + 1
                v = tbl[i]
                return (None,) if v is None else (i, v)
            return (it, t, 0)

        def pairs(t):
            if not isinstance(t, LuaTable):
                raise LuaError(f"bad argument to pairs ({type_name(t)})")
            keys = list(t.h.keys())
            ints = sorted(k for k in keys if isinstance(k, int))
            others = [k for k in keys if not isinstance(k, int)]
            order = ints + others
            state = {"i": 0}

            def it(tbl, _k):
                while state["i"] < len(order):
                    k = order[state["i"]]
                    state["i"] += 1
                    v = tbl[k]
                    if v is not None:
                        return (k, v)
                return (None,)
            return (it, t, None)

        def tonumber(v, base=None):
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                return v
            if isinstance(v, str):
                try:
                    if base:
                        return int(v, int(base))
                    f = float(v)
                    return int(f) if f.is_integer() else f
                except ValueError:
                    return None
            return None

        def tinsert(t, a, b=None):
            if b is None:
                t[t.length() + 1] = a
            else:
                n = t.length()
                for i in range(n, a - 1, -1):
                    t[i + 1] = t[i]
                t[a] = b

        def tremove(t, pos=None):
            n = t.length()
            if n == 0:
                return None
            pos = n if pos is None else pos
            v = t[pos]
            for i in range(pos, n):
                t[i] = t[i + 1]
            t[n] = None
            return v

        def sfind(s, pat, init=1, plain=False):
            s = tostr(s)
            init = int(init or 1)
            if init < 0:
                init = len(s) + init + 1
            if plain or not any(ch in pat for ch in "^$*+?.([%-"):
                i = s.find(pat, max(0, init - 1))
                return (None,) if i < 0 else (i + 1, i + len(pat))
            m = re.compile(_lua_pat(pat)).search(s, max(0, init - 1))
            if not m:
                return (None,)
            return (m.start() + 1, m.end()) + tuple(m.groups())

        def ssub(s, i, j=-1):
            s = tostr(s)
            n = len(s)
            i, j = int(i), int(j if j is not None else -1)
            if i < 0:
                i = max(n + i + 1, 1)
            elif i == 0:
                i = 1
            if j < 0:
                j = n + j + 1
            elif j > n:
                j = n
            return s[i - 1:j] if i <= j else ""

        def sformat(fmt, *args):
            out, ai = [], 0
            for m in re.finditer(r"%([-+ #0]*\d*(?:\.\d+)?)([sdifgxXqc%])|[^%]+", fmt):
                if not m.group(2):
                    out.append(m.group(0))
                    continue
                flag, conv = m.group(1), m.group(2)
                if conv == "%":
                    out.append("%")
                    continue
                a = args[ai] if ai < len(args) else None
                ai += 1
                if conv == "s":
                    out.append(("%" + flag + "s") % tostr(a))
                elif conv in "di":
                    out.append(("%" + flag + "d") % int(_num(a, "format")))
                elif conv == "q":
                    out.append('"' + tostr(a) + '"')
                elif conv == "c":
                    out.append(chr(int(a)))
                else:
                    out.append(("%" + flag + conv) % _num(a, "format"))
            return "".join(out)

        def lprint(*a):
            self.printed.append("\t".join(tostr(v) for v in a))

        def mfloor(v):
            return math.floor(_num(v, "math.floor"))

        def mceil(v):
            return math.ceil(_num(v, "math.ceil"))

        def mmax(*a):
            return max(_num(v, "math.max") for v in a)

        def mmin(*a):
            return min(_num(v, "math.min") for v in a)

        def unpack(t, i=1, j=None):
            j = t.length() if j is None else j
            return tuple(t[k] for k in range(i, j + 1))

        def select(n, *a):
            if n == "#":
                return len(a)
            return tuple(a[int(n) - 1:])

        def lerror(msg=None, *_):
            raise LuaError(f"error(): {tostr(msg)}")

        def pcall(f, *a):
            try:
                return (True,) + tuple(self.call(f, list(a)))
            except LuaError as ex:
                return (False, str(ex))

        G["ipairs"] = ipairs
        G["pairs"] = pairs
        G["next"] = lambda t, k=None: (None,)
        G["tostring"] = tostr
        G["tonumber"] = tonumber
        G["type"] = type_name
        G["print"] = lprint
        G["unpack"] = unpack
        G["select"] = select
        G["error"] = lerror
        G["assert"] = lambda v, msg=None, *r: (v, msg) + r if truthy(v) else lerror(msg or "assertion failed")
        G["pcall"] = pcall
        G["require"] = lambda *a: None
        G["setmetatable"] = lambda t, m: t
        G["getmetatable"] = lambda t: None
        G["rawget"] = lambda t, k: t[k]
        G["rawset"] = lambda t, k, v: t.__setitem__(k, v)
        G["math"] = LuaTable({
            "floor": mfloor, "ceil": mceil, "max": mmax, "min": mmin, "abs": lambda v: abs(_num(v, "abs")),
            "huge": math.inf, "pi": math.pi, "sqrt": lambda v: math.sqrt(_num(v, "sqrt")),
            "fmod": lambda a, b: math.fmod(a, b), "random": lambda *a: 0, "randomseed": lambda *a: None,
            "sin": math.sin, "cos": math.cos, "atan2": math.atan2, "modf": lambda v: (math.trunc(v), v - math.trunc(v)),
        })
        G["string"] = LuaTable({
            "sub": ssub, "format": sformat, "find": sfind, "len": lambda s: len(tostr(s)),
            "rep": lambda s, n, sep="": (sep or "").join([tostr(s)] * int(n)), "lower": lambda s: tostr(s).lower(),
            "upper": lambda s: tostr(s).upper(), "byte": lambda s, i=1: ord(tostr(s)[int(i) - 1]),
            "char": lambda *a: "".join(chr(int(c)) for c in a),
            "match": lambda s, p, init=1: _smatch(tostr(s), p, init),
            "gsub": lambda s, p, r, n=None: _sgsub(self, tostr(s), p, r, n),
        })
        G["table"] = LuaTable({
            "insert": tinsert, "remove": tremove,
            "concat": lambda t, sep="", i=1, j=None: (sep or "").join(
                tostr(t[k]) for k in range(int(i), int(j if j is not None else t.length()) + 1)),
            "sort": lambda t, f=None: _tsort(self, t, f),
        })
        G["_G"] = G

    # ---- running
    def run(self, src, name="chunk"):
        """Run a chunk; returns its top-level Scope (local variables stay readable)."""
        tree = parse(src)
        scope = Scope()
        try:
            self.exec_block(tree, scope)
        except _Return:
            pass
        except _Break:
            raise LuaError(f"{name}: break outside a loop")
        return scope

    def run_file(self, path, encoding="utf-8-sig"):
        with open(path, encoding=encoding, errors="replace") as f:
            return self.run(f.read(), str(path))

    def call(self, f, args=()):
        """Call a Lua or Python function; returns a list of results."""
        if isinstance(f, LuaFunction):
            scope = Scope(f.scope)
            args = list(args)
            for i, p in enumerate(f.params):
                scope.vars[p] = args[i] if i < len(args) else None
            if f.vararg:
                scope.vars["..."] = args[len(f.params):]
            try:
                self.exec_block(f.body, scope)
            except _Return as r:
                return r.values
            return []
        if isinstance(f, Stub):
            return []
        if callable(f):
            r = f(*args)
            if isinstance(r, tuple):
                return list(r)
            return [r]
        raise LuaError(f"attempt to call a {type_name(f)} value")

    def tick(self):
        self.steps += 1
        if self.steps > self.max_steps:
            raise LuaError("step limit reached (infinite loop?)")

    # ---- statements
    def exec_block(self, stmts, scope):
        for st in stmts:
            self.exec_stmt(st, scope)

    def exec_stmt(self, st, scope):
        self.tick()
        k = st[0]
        if k == "local":
            vals = self.eval_list(st[2], scope, len(st[1]))
            for i, nm in enumerate(st[1]):
                scope.vars[nm] = vals[i] if i < len(vals) else None
        elif k == "assign":
            vals = self.eval_list(st[2], scope, len(st[1]))
            for i, t in enumerate(st[1]):
                self.assign(t, vals[i] if i < len(vals) else None, scope)
        elif k == "exprstat":
            self.eval_multi(st[1], scope)
        elif k == "localfunc":
            scope.vars[st[1]] = None
            scope.vars[st[1]] = self.make_func(st[2], scope)
        elif k == "funcdecl":
            path, f = st[1], st[2]
            fn = self.make_func(f, scope)
            if len(path) == 1:
                self.assign(("name", path[0], 0), fn, scope)
            else:
                obj = self.lookup(path[0], scope)
                for p in path[1:-1]:
                    obj = self.index(obj, p)
                self.setindex(obj, path[-1], fn)
        elif k == "if":
            for cond, body in st[1]:
                if truthy(self.eval(cond, scope)):
                    self.exec_block(body, Scope(scope))
                    return
            if st[2] is not None:
                self.exec_block(st[2], Scope(scope))
        elif k == "fornum":
            _, var, a, b, c, body, ln = st
            start = _num(self.eval(a, scope), f"line {ln}: for")
            stop = _num(self.eval(b, scope), f"line {ln}: for")
            step = _num(self.eval(c, scope), f"line {ln}: for") if c is not None else 1
            if step == 0:
                raise LuaError(f"line {ln}: for step is zero")
            i = start
            try:
                while (step > 0 and i <= stop) or (step < 0 and i >= stop):
                    self.tick()
                    inner = Scope(scope)
                    inner.vars[var] = _norm(i)
                    self.exec_block(body, inner)
                    i += step
            except _Break:
                pass
        elif k == "forin":
            _, names, exps, body, ln = st
            vals = self.eval_list(exps, scope, 3)
            f, state, ctl = (vals + [None, None, None])[:3]
            try:
                while True:
                    self.tick()
                    rs = self.call(f, [state, ctl])
                    if not rs or rs[0] is None:
                        break
                    ctl = rs[0]
                    inner = Scope(scope)
                    for i, nm in enumerate(names):
                        inner.vars[nm] = rs[i] if i < len(rs) else None
                    self.exec_block(body, inner)
            except _Break:
                pass
        elif k == "while":
            try:
                while truthy(self.eval(st[1], scope)):
                    self.tick()
                    self.exec_block(st[2], Scope(scope))
            except _Break:
                pass
        elif k == "repeat":
            try:
                while True:
                    self.tick()
                    inner = Scope(scope)
                    self.exec_block(st[1], inner)
                    if truthy(self.eval(st[2], inner)):
                        break
            except _Break:
                pass
        elif k == "do":
            self.exec_block(st[1], Scope(scope))
        elif k == "return":
            raise _Return(self.eval_list(st[1], scope))
        elif k == "break":
            raise _Break()
        else:
            raise LuaError(f"unknown statement {k}")

    def make_func(self, f, scope):
        _, params, vararg, body, name, _ln = f
        return LuaFunction(params, vararg, body, scope, name)

    def lookup(self, name, scope):
        s = scope.find(name)
        if s is not None:
            return s.vars[name]
        v = self.G[name]
        if v is None and self.stub_unknown:
            return Stub(name)
        return v

    def assign(self, target, value, scope):
        if target[0] == "name":
            s = scope.find(target[1])
            if s is not None:
                s.vars[target[1]] = value
            else:
                self.G[target[1]] = value
        else:
            obj = self.eval(target[1], scope)
            key = self.eval(target[2], scope)
            self.setindex(obj, key, value, target[3])

    def index(self, obj, key, ln=0):
        if isinstance(obj, LuaTable):
            return obj[key]
        if isinstance(obj, Stub):
            return Stub(f"{obj.name}.{key}")
        if isinstance(obj, str):
            return self.G["string"][key]
        raise LuaError(f"line {ln}: attempt to index a {type_name(obj)} value (key {tostr(key)})")

    def setindex(self, obj, key, value, ln=0):
        if isinstance(obj, LuaTable):
            obj[key] = value
            return
        if isinstance(obj, Stub):
            return
        raise LuaError(f"line {ln}: attempt to index a {type_name(obj)} value")

    # ---- expressions
    def eval_list(self, exps, scope, want=None):
        out = []
        for i, e in enumerate(exps):
            if i == len(exps) - 1 and e[0] in ("call", "method", "vararg"):
                out.extend(self.eval_multi(e, scope))
            else:
                out.append(self.eval(e, scope))
        return out

    def eval_multi(self, e, scope):
        k = e[0]
        if k == "call":
            f = self.eval(e[1], scope)
            if f is None:
                raise LuaError(f"line {e[3]}: attempt to call a nil value ({_desc(e[1])})")
            return self.call(f, self.eval_list(e[2], scope))
        if k == "method":
            obj = self.eval(e[1], scope)
            f = self.index(obj, e[2], e[4])
            if f is None:
                raise LuaError(f"line {e[4]}: attempt to call method {e[2]!r} (a nil value)")
            return self.call(f, [obj] + self.eval_list(e[3], scope))
        if k == "vararg":
            s = scope.find("...")
            return list(s.vars["..."]) if s else []
        return [self.eval(e, scope)]

    def eval(self, e, scope):
        k = e[0]
        if k == "const":
            return e[1]
        if k == "name":
            return self.lookup(e[1], scope)
        if k == "index":
            return self.index(self.eval(e[1], scope), self.eval(e[2], scope), e[3])
        if k in ("call", "method", "vararg"):
            r = self.eval_multi(e, scope)
            return r[0] if r else None
        if k == "paren":
            return self.eval(e[1], scope)
        if k == "binop":
            return self.binop(e, scope)
        if k == "unop":
            op, v, ln = e[1], self.eval(e[2], scope), e[3]
            if op == "not":
                return not truthy(v)
            if op == "-":
                return -_num(v, f"line {ln}")
            if isinstance(v, LuaTable):
                return v.length()
            if isinstance(v, str):
                return len(v)
            raise LuaError(f"line {ln}: attempt to get length of a {type_name(v)} value")
        if k == "table":
            t = LuaTable()
            n = 1
            items = e[1]
            for idx, it in enumerate(items):
                if it[0] == "kv":
                    t[self.eval(it[1], scope)] = self.eval(it[2], scope)
                else:
                    if idx == len(items) - 1 and it[1][0] in ("call", "method", "vararg"):
                        for v in self.eval_multi(it[1], scope):
                            t[n] = v
                            n += 1
                    else:
                        t[n] = self.eval(it[1], scope)
                        n += 1
            return t
        if k == "function":
            return self.make_func(e, scope)
        raise LuaError(f"unknown expression {k}")

    def binop(self, e, scope):
        op, ln = e[1], e[4]
        if op == "and":
            a = self.eval(e[2], scope)
            return self.eval(e[3], scope) if truthy(a) else a
        if op == "or":
            a = self.eval(e[2], scope)
            return a if truthy(a) else self.eval(e[3], scope)
        a = self.eval(e[2], scope)
        b = self.eval(e[3], scope)
        if op == "..":
            for v in (a, b):
                if not isinstance(v, (str, int, float)) or isinstance(v, bool):
                    raise LuaError(f"line {ln}: attempt to concatenate a {type_name(v)} value")
            return tostr(a) + tostr(b)
        if op == "==":
            return _eq(a, b)
        if op == "~=":
            return not _eq(a, b)
        if op in ("<", ">", "<=", ">="):
            if isinstance(a, str) and isinstance(b, str):
                pass
            else:
                a, b = _num(a, f"line {ln}: compare"), _num(b, f"line {ln}: compare")
            return {"<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]
        a, b = _num(a, f"line {ln}"), _num(b, f"line {ln}")
        if op == "+":
            return _norm(a + b)
        if op == "-":
            return _norm(a - b)
        if op == "*":
            return _norm(a * b)
        if op == "/":
            if b == 0:
                return math.inf if a > 0 else (-math.inf if a < 0 else math.nan)
            return _norm(a / b)
        if op == "%":
            if b == 0:
                return math.nan
            return _norm(a - math.floor(a / b) * b)
        if op == "^":
            return _norm(float(a) ** b)
        raise LuaError(f"line {ln}: unknown operator {op}")


def _eq(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (LuaTable, LuaFunction, Stub)) or isinstance(b, (LuaTable, LuaFunction, Stub)):
        return a is b
    return a == b


def _desc(e):
    if e[0] == "name":
        return e[1]
    if e[0] == "index" and e[2][0] == "const":
        return _desc(e[1]) + "." + tostr(e[2][1])
    return e[0]


def _lua_pat(p):
    """Translate a (simple) Lua pattern to a Python regex."""
    out, i = [], 0
    classes = {"a": "[A-Za-z]", "d": "[0-9]", "l": "[a-z]", "s": r"\s", "u": "[A-Z]", "w": "[A-Za-z0-9]",
               "x": "[0-9A-Fa-f]", "p": r"[^\w\s]", "c": r"[\x00-\x1f]",
               "A": "[^A-Za-z]", "D": "[^0-9]", "S": r"\S", "W": "[^A-Za-z0-9]"}
    while i < len(p):
        c = p[i]
        if c == "%" and i + 1 < len(p):
            d = p[i + 1]
            out.append(classes.get(d, re.escape(d)))
            i += 2
            continue
        if c == "-":
            out.append("*?")
        elif c in "^$*+?.()[]":
            out.append(c)
        else:
            out.append(re.escape(c))
        i += 1
    return "".join(out)


def _smatch(s, p, init=1):
    m = re.compile(_lua_pat(p)).search(s, max(0, int(init) - 1))
    if not m:
        return None
    return tuple(m.groups()) if m.groups() else m.group(0)


def _sgsub(rt, s, p, r, n=None):
    rx = re.compile(_lua_pat(p))
    count = [0]

    def rep(m):
        count[0] += 1
        if isinstance(r, str):
            return re.sub(r"%(\d)", lambda mm: m.group(int(mm.group(1))) if mm.group(1) != "0" else m.group(0), r)
        if isinstance(r, LuaTable):
            v = r[m.group(1) if m.groups() else m.group(0)]
        else:
            v = (rt.call(r, list(m.groups()) or [m.group(0)]) or [None])[0]
        return m.group(0) if v is None or v is False else tostr(v)

    out = rx.sub(rep, s, count=int(n) if n else 0)
    return (out, count[0])


def _tsort(rt, t, f):
    n = t.length()
    vals = [t[i] for i in range(1, n + 1)]
    import functools

    if f is None:
        vals.sort()
    else:
        def cmp(a, b):
            if truthy(rt.call(f, [a, b])[0]):
                return -1
            if truthy(rt.call(f, [b, a])[0]):
                return 1
            return 0
        vals.sort(key=functools.cmp_to_key(cmp))
    for i, v in enumerate(vals):
        t[i + 1] = v


def to_py(v):
    """LuaTable -> list (keys 1..n only) or dict; recursive. Functions become None."""
    if isinstance(v, LuaTable):
        n = v.length()
        if n and n == len(v.h):
            return [to_py(v[i]) for i in range(1, n + 1)]
        if not v.h:
            return []
        return {k: to_py(x) for k, x in v.h.items()}
    if isinstance(v, (LuaFunction, Stub)) or callable(v):
        return None
    return v
