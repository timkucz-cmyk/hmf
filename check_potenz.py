# -*- coding: utf-8 -*-
"""Prueft den Potenzgesetze-Pool mathematisch mit sympy.

Fuer jede Frage: (Aufgabenterm, {Buchstabe: Optionsterm}).
Erwartung: genau die als 'answer' hinterlegte Option ist gleichwertig,
alle anderen sind es nicht.
"""
import json, sys
from pathlib import Path
from sympy import symbols, sympify, simplify, Rational, sqrt, nsimplify

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

a, b, x, y, n = symbols('a b x y n', positive=True)
LOCALS = {'a': a, 'b': b, 'x': x, 'y': y, 'n': n,
          'Rational': Rational, 'sqrt': sqrt}

# id -> (Aufgabenterm, {Option: Term})
CASES = {
 "pot_l_01": ("2**3*2**4",            {"A":"2**7","B":"2**12","C":"4**7","D":"4**12"}),
 "pot_l_02": ("5**8/5**3",            {"A":"5**11","B":"5**24","C":"5**5","D":"1**5"}),
 "pot_l_03": ("(3**2)**4",            {"A":"3**6","B":"3**8","C":"3**16","D":"6**8"}),
 "pot_l_04": ("7**0",                 {"A":"0","B":"7","C":"70","D":"1"}),
 "pot_l_05": ("4**(-2)",              {"A":"Rational(1,16)","B":"-16","C":"Rational(1,8)","D":"-Rational(1,16)"}),
 "pot_l_06": ("1/3**5",               {"A":"-3**5","B":"5**(-3)","C":"3**(-5)","D":"(-3)**5"}),
 "pot_l_07": ("(2*5)**3",             {"A":"2*5**3","B":"2**3*5**3","C":"2**3+5**3","D":"2**3*5"}),
 "pot_l_08": ("Rational(3,4)**2",     {"A":"Rational(3,16)","B":"Rational(9,4)","C":"Rational(6,8)","D":"Rational(9,16)"}),
 "pot_l_09": ("x**5*x**2",            {"A":"x**7","B":"x**10","C":"x**3","D":"2*x**7"}),
 "pot_l_10": ("a**6/a**6",            {"A":"0","B":"a","C":"1","D":"a**12"}),
 "pot_l_11": ("(-2)**4",              {"A":"-16","B":"16","C":"8","D":"-8"}),
 "pot_l_12": ("10**4*10**3",          {"A":"10**12","B":"100**7","C":"10**1","D":"10**7"}),
 "pot_l_13": ("(y**3)**2",            {"A":"y**6","B":"y**5","C":"y**9","D":"2*y**3"}),
 "pot_l_14": ("sqrt(a)",              {"A":"a**2","B":"a**Rational(-1,2)","C":"a**Rational(1,2)","D":"a/2"}),
 "pot_l_15": ("x**7/x**3",            {"A":"x**10","B":"x**4","C":"x**21","D":"x**Rational(7,3)"}),

 "pot_m_01": ("3*x**2*4*x**5",        {"A":"12*x**10","B":"7*x**7","C":"12*x**3","D":"12*x**7"}),
 "pot_m_02": ("(2*a**3)**4",          {"A":"16*a**12","B":"2*a**12","C":"8*a**12","D":"16*a**7"}),
 "pot_m_03": ("12*x**8/(3*x**5)",     {"A":"4*x**13","B":"9*x**3","C":"4*x**3","D":"4*x**Rational(8,5)"}),
 "pot_m_04": ("2**(-3)*2**5",         {"A":"256","B":"4","C":"Rational(1,256)","D":"Rational(1,4)"}),
 "pot_m_05": ("(x**3/y**2)**3",       {"A":"x**6/y**5","B":"x**9/y**2","C":"x**27/y**8","D":"x**9/y**6"}),
 "pot_m_06": ("a**(-2)/a**(-5)",      {"A":"a**3","B":"a**(-7)","C":"a**(-3)","D":"a**7"}),
 "pot_m_07": ("(x**2)**Rational(1,3)",{"A":"x**Rational(3,2)","B":"x**6","C":"x**Rational(2,3)","D":"x**Rational(-2,3)"}),
 "pot_m_08": ("(3*10**5)*(2*10**(-2))",{"A":"6*10**(-10)","B":"6*10**3","C":"5*10**3","D":"6*10**7"}),
 "pot_m_09": ("Rational(2,3)**(-2)",  {"A":"-Rational(4,9)","B":"Rational(4,9)","C":"-Rational(9,4)","D":"Rational(9,4)"}),
 "pot_m_10": ("(x**2)**3/x**4",       {"A":"x**2","B":"x**5","C":"x**12","D":"x**Rational(3,2)"}),
 "pot_m_11": ("(2*x**2*y)**3",        {"A":"6*x**6*y**3","B":"8*x**5*y**3","C":"8*x**6*y**3","D":"2*x**6*y**3"}),
 "pot_m_12": ("16**Rational(1,2)",    {"A":"8","B":"4","C":"32","D":"256"}),
 "pot_m_13": ("(-2)**3*(-2)**2",      {"A":"32","B":"-64","C":"64","D":"-32"}),
 "pot_m_15": ("6**5/2**5",            {"A":"4**5","B":"3**10","C":"3**5","D":"6**3"}),

 "pot_s_01": ("(3*a**2*b)**3*a/(9*a**4*b**2)", {"A":"a**3*b","B":"3*a**3*b","C":"3*a**4*b","D":"3*a**3*b**3"}),
 "pot_s_02": ("(16*x**8)**Rational(1,4)",      {"A":"4*x**2","B":"2*x**4","C":"8*x**2","D":"2*x**2"}),
 "pot_s_03": ("8**Rational(2,3)",              {"A":"4","B":"16","C":"6","D":"64"}),
 "pot_s_04": ("((a**(-2)*b**3)/(a**4*b**(-1)))**(-1)",
              {"A":"b**4/a**6","B":"a**6/b**2","C":"a**6/b**4","D":"a**(-6)*b**4"}),
 "pot_s_05": ("3*10**8*Rational(15,10)*10**(-5)",
              {"A":"Rational(45,10)*10**13","B":"Rational(45,10)*10**3","C":"Rational(45,10)*10**(-40)","D":"Rational(15,10)*10**3"}),
 "pot_s_07": ("(x**Rational(1,2))**6*x**(-2)", {"A":"x","B":"x**5","C":"x**(-1)","D":"x**4"}),
 "pot_s_09": ("sqrt(x**3)*x**Rational(1,3)/x", {"A":"x**Rational(11,6)","B":"x**Rational(5,6)","C":"x**Rational(1,2)","D":"x**Rational(7,6)"}),
 "pot_s_10": ("4**20",                         {"A":"2**20","B":"8**20","C":"2**24","D":"2**40"}),
 "pot_s_11": ("5**(n+2)/5**n",                 {"A":"25","B":"5**(2*n)","C":"5**n","D":"10"}),
 "pot_s_12": ("2**5+2**5",                     {"A":"2**10","B":"4**5","C":"2**6","D":"2**25"}),
 "pot_s_13": ("((x**3*y**(-2))/(x**(-1)*y))**2",
              {"A":"x**4/y**3","B":"x**8/y**6","C":"x**8*y**6","D":"x**6/y**6"}),
 "pot_s_14": ("2**30/2**10",                   {"A":"2**3","B":"2**300","C":"2**40","D":"2**20"}),
 "pot_s_15": ("sqrt(a)*a**Rational(1,4)",      {"A":"a**Rational(3,4)","B":"a**Rational(1,8)","C":"a**Rational(2,3)","D":"a**Rational(1,6)"}),
}

# Gleichungs-Aufgaben: Optionsbuchstabe -> eingesetzter x/n-Wert, Gleichung muss stimmen
EQUATIONS = {
 "pot_m_14": ("2**v - 32", {"A":5,"B":4,"C":6,"D":5.5}),   # D ist n=16 -> separat unten
 "pot_s_06": ("3**(v+1) - 81", {"A":4,"B":27,"C":2,"D":3}),
}
EQUATIONS["pot_m_14"] = ("2**v - 32", {"A":5,"B":4,"C":6,"D":16})

def eq(e1, e2):
    return simplify(sympify(e1, locals=LOCALS) - sympify(e2, locals=LOCALS)) == 0

pool = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
by_id = {q['id']: q for q in pool}
problems = []
checked = 0

for qid, (task, opts) in CASES.items():
    q = by_id.get(qid)
    if q is None:
        problems.append(f"{qid}: nicht im Pool"); continue
    matches = [L for L, term in opts.items() if eq(task, term)]
    if matches != [q['answer']]:
        problems.append(f"{qid}: gleichwertig zu Aufgabe sind {matches}, hinterlegt ist '{q['answer']}'")
    checked += 1

from sympy import Symbol
v = Symbol('v')
for qid, (expr, vals) in EQUATIONS.items():
    q = by_id.get(qid)
    matches = [L for L, val in vals.items()
               if simplify(sympify(expr, locals={'v': v}).subs(v, val)) == 0]
    if matches != [q['answer']]:
        problems.append(f"{qid}: Loesung stimmt fuer {matches}, hinterlegt ist '{q['answer']}'")
    checked += 1

# pot_s_08: gesucht ist der NICHT gleichwertige Term zu 1/a**3
s08 = by_id['pot_s_08']
s08_opts = {"A":"a**(-3)","B":"(1/a)**3","C":"-a**3","D":"(a**3)**(-1)"}
not_equiv = [L for L, t in s08_opts.items() if not eq("1/a**3", t)]
if not_equiv != [s08['answer']]:
    problems.append(f"pot_s_08: nicht gleichwertig sind {not_equiv}, hinterlegt ist '{s08['answer']}'")
checked += 1

print(f"Mathematisch geprueft: {checked} von {len(pool)} Fragen")
if problems:
    print("\nPROBLEME:")
    for p in problems: print("  -", p)
    sys.exit(1)
print("Alle geprueften Fragen: genau eine gleichwertige Option, und zwar die hinterlegte.")
