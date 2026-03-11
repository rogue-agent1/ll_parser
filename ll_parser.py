#!/usr/bin/env python3
"""LL(1) parser with FIRST/FOLLOW sets — zero deps."""

def compute_first(grammar, terminals):
    first = {s: set() for s in grammar}
    for t in terminals: first[t] = {t}
    first[''] = {''}
    changed = True
    while changed:
        changed = False
        for lhs, prods in grammar.items():
            for prod in prods:
                for sym in prod:
                    sym_first = first.get(sym, {sym})
                    before = len(first[lhs])
                    first[lhs] |= sym_first - {''}
                    if '' not in sym_first: break
                else:
                    first[lhs].add('')
                if len(first[lhs]) > before: changed = True
    return first

def compute_follow(grammar, first, start):
    follow = {s: set() for s in grammar}
    follow[start].add('$')
    changed = True
    while changed:
        changed = False
        for lhs, prods in grammar.items():
            for prod in prods:
                trailer = set(follow[lhs])
                for sym in reversed(prod):
                    if sym in grammar:
                        before = len(follow[sym])
                        follow[sym] |= trailer
                        if len(follow[sym]) > before: changed = True
                        if '' in first.get(sym, set()):
                            trailer = trailer | (first[sym] - {''})
                        else:
                            trailer = first.get(sym, {sym})
                    else:
                        trailer = first.get(sym, {sym})
    return follow

def build_table(grammar, first, follow, terminals):
    table = {}
    for lhs, prods in grammar.items():
        for prod in prods:
            first_prod = set()
            for sym in prod:
                sf = first.get(sym, {sym})
                first_prod |= sf - {''}
                if '' not in sf: break
            else:
                first_prod.add('')
            for t in first_prod:
                if t and t != '': table[(lhs, t)] = prod
            if '' in first_prod:
                for t in follow[lhs]:
                    table[(lhs, t)] = prod
    return table

def test():
    # E → T E', E' → + T E' | ε, T → ( E ) | id
    grammar = {"E": [["T","E'"]], "E'": [["+","T","E'"], [""]], "T": [["(","E",")"], ["id"]]}
    terminals = {"+", "(", ")", "id"}
    first = compute_first(grammar, terminals)
    follow = compute_follow(grammar, first, "E")
    assert "(" in first["E"] and "id" in first["E"]
    assert "$" in follow["E"]
    assert "+" in follow["T"] or ")" in follow["T"]
    print(f"FIRST(E): {first['E']}")
    print(f"FOLLOW(E): {follow['E']}")
    print("All tests passed!")

if __name__ == "__main__": test()
