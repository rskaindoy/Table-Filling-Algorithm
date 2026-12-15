"""
Tests the table-filling program against the lesson's answers.
Run:  python test_slides.py
(keep it next to table_filling.py and the samples folder)
"""
from itertools import product
from tf_algo import parseDFA

FOLDER = "samples"      # folder with one .txt file per DFA (rename it if you like)

# file name -> states of the minimized DFA, as the lesson shows them
LESSON_ANSWERS = {
    "contains_110.txt":       ['q0', 'q1', 'q2', '{q3,q4,q5}'],
    "lesson_exercise_9.txt":  ['{A,E}', '{B,H}', 'C', 'F', 'G'],
    "no_defined_language.txt": ['{q0,q4}', '{q1,q7}', 'q2', 'q5', 'q6'],
}

for fileName, expected in LESSON_ANSWERS.items():
    # read the DFA from its file and minimize it
    dfa = parseDFA(open(f"{FOLDER}/{fileName}").read())
    mini = dfa.minDFA(show=False)
    got = [s.name for s in mini.q]

    # the minimized DFA must accept the same strings as the original
    same = all(dfa.DeltaHat("".join(w)) == mini.DeltaHat("".join(w))
               for n in range(9) for w in product(dfa.sigma, repeat=n))

    print(f"{fileName}: {got}")
    print("   matches lesson:", got == expected, "| same language:", same)
