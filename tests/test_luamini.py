import pytest

from pzls.luamini import LuaError, LuaTable, Runtime, to_py


def run(src, **kw):
    rt = Runtime(**kw)
    scope = rt.run(src)
    return rt, scope


def test_arith_loops_tables():
    rt, s = run("""
        local t = {}
        for x = 1, 10, 3 do t[#t + 1] = x * 2 end
        local s = 0
        for i, v in ipairs(t) do s = s + v end
        local m = 7 % 3 .. "," .. -7 % 3 .. "," .. 7 / 2 .. "," .. 2 ^ 3
        R = { t = t, s = s, m = m, n = #t, f = math.floor(7.9), str = string.sub("abcdef", 2, 4) }
    """)
    r = to_py(rt.G["R"])
    assert r["t"] == [2, 8, 14, 20] and r["s"] == 44 and r["n"] == 4 and r["f"] == 7 and r["str"] == "bcd"
    assert r["m"] == "1,2,3.5,8"


def test_closures_locals_and_queue():
    rt, s = run("""
        local queue = nil
        local function add(t, x, y) queue[#queue + 1] = { t = t, x = x, y = y } end
        local function build()
            if queue then return end
            queue = {}
            local function pair(x) add("a", x, 1); add("b", x, 2) end
            for _, gx in ipairs({ 5, 7 }) do pair(gx) end
            for y = 1, 3 do if y ~= 2 then add("c", 0, y) end end
        end
    """)
    rt.call(s.vars["build"])
    q = to_py(s.vars["queue"])
    assert [(e["t"], e["x"], e["y"]) for e in q] == [("a", 5, 1), ("b", 5, 2), ("a", 7, 1), ("b", 7, 2),
                                                       ("c", 0, 1), ("c", 0, 3)]


def test_methods_varargs_multiple_returns():
    rt, s = run("""
        local Obj = {}
        function Obj.new(v) local o = { v = v }; function o:get() return self.v, self.v + 1 end; return o end
        local function sum(...) local t = { ... }; local s = 0; for _, v in ipairs(t) do s = s + v end; return s end
        local o = Obj.new(4)
        local a, b = o:get()
        R = { a, b, sum(1, 2, 3), select("#", 1, 2) }
    """)
    assert to_py(rt.G["R"]) == [4, 5, 6, 2]


def test_stubs_and_unknown_globals():
    rt, s = run("""
        if isClient() then return end
        Events.OnTick.Add(function() end)
        X = 1
    """, stub_unknown=True)
    assert rt.G["X"] == 1
    with pytest.raises(LuaError):
        run("undefinedFn()")


def test_step_limit():
    with pytest.raises(LuaError):
        run("while true do end", max_steps=10_000)


def test_pairs_and_string_format():
    rt, s = run("""
        local t = { b = 2, a = 1, 10, 20 }
        local n = 0
        for k, v in pairs(t) do n = n + v end
        R = string.format("%d-%s-%.1f", n, "x", 1.25)
    """)
    assert rt.G["R"] == "33-x-1.2" or rt.G["R"] == "33-x-1.3"


def test_to_py():
    t = LuaTable({1: "a", 2: "b"})
    assert to_py(t) == ["a", "b"]
    assert to_py(LuaTable({"k": LuaTable({1: 1})})) == {"k": [1]}
