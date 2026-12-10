"""Typed IR: parser, printer, canonicalizer, type checker, lint, fingerprints."""

import random

import pytest

from qros.core.errors import LintError, ParseError, TypeCheckError
from qros.ir.ast import Call, Name, Num
from qros.ir.canon import canonicalize
from qros.ir.compiler import compile_expression
from qros.ir.lint import LintConfig
from qros.ir.parser import parse
from qros.ir.printer import to_str
from qros.ir.signatures import load_signatures

SIGS = load_signatures()


@pytest.mark.parametrize("src,expected", [
    ("a + b * c", Call("add", (Name("a"), Call("multiply", (Name("b"), Name("c")))))),
    ("(a + b) * c", Call("multiply", (Call("add", (Name("a"), Name("b"))), Name("c")))),
    ("a - b - c", Call("subtract", (Call("subtract", (Name("a"), Name("b"))), Name("c")))),
    ("-x", Call("reverse", (Name("x"),))),
    ("-5", Num(-5.0)),
    ("a > b ? c : d", Call("if_else", (Call("greater", (Name("a"), Name("b"))), Name("c"), Name("d")))),
    ("rank(x, rate=2)", Call("rank", (Name("x"),), (("rate", Num(2.0)),))),
    ("a < b && c >= d", Call("and", (Call("less", (Name("a"), Name("b"))), Call("greater_equal", (Name("c"), Name("d")))))),
])
def test_parse_precedence(src, expected):
    assert parse(src) == expected


@pytest.mark.parametrize("bad", ["", "rank(", "a +", "f(x=1, y)", "a ; b", "rank(x))", "x $ y"])
def test_parse_errors(bad):
    with pytest.raises(ParseError):
        parse(bad)


def test_print_parse_roundtrip():
    for src in ["rank(-ts_sum(returns, 5))", "group_rank(ts_mean(gross_profit / assets, 60), industry)",
                "a > b ? rank(x) : -rank(y)", "rank(x, rate=0)", "1 - (a - b)", "a / (b * c)"]:
        t = parse(src)
        assert parse(to_str(t)) == t


def _rand_expr(rng: random.Random, depth: int = 0) -> str:
    leaves = ["gross_profit", "assets", "returns", "close", "volume", "2", "0.5"]
    if depth > 3 or rng.random() < 0.3:
        return rng.choice(leaves)
    kind = rng.choice(["bin", "un", "ts", "cs", "grp"])
    if kind == "bin":
        return f"({_rand_expr(rng, depth + 1)} {rng.choice('+-*/')} {_rand_expr(rng, depth + 1)})"
    if kind == "un":
        return f"{rng.choice(['abs', 'sign', 'reverse', 'log'])}({_rand_expr(rng, depth + 1)})"
    if kind == "ts":
        return f"{rng.choice(['ts_mean', 'ts_rank', 'ts_delta'])}({_rand_expr(rng, depth + 1)}, {rng.choice([5, 20, 60])})"
    if kind == "cs":
        return f"{rng.choice(['rank', 'zscore'])}({_rand_expr(rng, depth + 1)})"
    return f"group_neutralize({_rand_expr(rng, depth + 1)}, {rng.choice(['industry', 'sector'])})"


def test_canonicalization_is_idempotent_and_roundtrips():
    rng = random.Random(1)
    for _ in range(400):
        t = parse(_rand_expr(rng))
        c1 = canonicalize(t, SIGS)
        assert canonicalize(c1, SIGS) == c1, to_str(t)
        assert canonicalize(parse(to_str(c1)), SIGS) == c1, to_str(c1)


@pytest.mark.parametrize("a,b", [
    ("rank(a + b)", "rank(b + a)"),
    ("rank(rank(x))", "rank(x)"),
    ("rank(zscore(x))", "rank(x)"),
    ("a > b", "b < a"),
    ("-(-x)", "x"),
    ("x * 1 + 0", "x"),
    ("(a + b) + c", "a + (c + b)"),
    ("2 * 3 + x", "x + 6"),
])
def test_equivalent_forms_share_one_canonical(a, b):
    assert canonicalize(parse(a), SIGS) == canonicalize(parse(b), SIGS)


def test_non_equivalent_forms_differ():
    assert canonicalize(parse("a - b"), SIGS) != canonicalize(parse("b - a"), SIGS)
    assert canonicalize(parse("rank(ts_mean(x, 5))"), SIGS) != canonicalize(parse("rank(ts_mean(x, 20))"), SIGS)


def test_typecheck_catches_errors_before_simulation(catalog):
    cases = {
        "rank(not_a_field)": "unknown data field",
        "rank(ts_mean(gross_profit, assets))": "integer lookback",
        "ts_mean(news_tone_vec, 5)": "vector field",
        "group_rank(gross_profit, assets)": "expects a group",
        "rank(gross_profit, 3)": "positional args",
        "made_up_op(gross_profit)": "not available",
        "industry": "must be a matrix",
    }
    for expr, msg in cases.items():
        with pytest.raises(TypeCheckError) as e:
            compile_expression(expr, catalog)
        assert msg in str(e.value), (expr, str(e.value))


def test_lint_rules(catalog):
    with pytest.raises(LintError, match="outside the approved grid"):
        compile_expression("rank(ts_mean(gross_profit, 7))", catalog)
    with pytest.raises(LintError, match="noise injection"):
        compile_expression("rank(gross_profit + 0.00001 * returns)", catalog)
    with pytest.raises(LintError, match="distinct fields"):
        compile_expression("rank(gross_profit + assets + cogs + revenue + close)", catalog,
                           lint_cfg=LintConfig(max_distinct_fields=4))
    ok = compile_expression("rank(ts_mean(gross_profit, 7))", catalog, lint_cfg=LintConfig(enforce_window_grid=False))
    assert ok.windows == [7]


def test_fingerprints_group_variants(catalog):
    a = compile_expression("rank(ts_mean(gross_profit / assets, 60))", catalog)
    b = compile_expression("rank(ts_mean(gross_profit / assets, 120))", catalog)
    c = compile_expression("rank(ts_mean(revenue / assets, 60))", catalog)
    assert a.fp.h_expr != b.fp.h_expr
    assert a.fp.h_skel == b.fp.h_skel          # same alpha up to lookback -> plateau family
    assert a.fp.h_skel != c.fp.h_skel
    assert a.fp.h_shape == c.fp.h_shape        # same idea on different fundamental fields


def test_entitlement_restricts_operators(market):
    cat = market.catalog(operators=["rank", "divide"])
    compile_expression("rank(gross_profit / assets)", cat)
    with pytest.raises(TypeCheckError, match="not available"):
        compile_expression("rank(ts_mean(gross_profit, 20))", cat)
