"""
CMSC 141 Final Project
IV. Table-Filling Algorithm

Classes following the project spec: 
    - State 
    - DFA (with tableFilling + minDFA).

Notes:
    - Everything is written by hand (no automata libraries), and
    - The DFA to be minimized is hardcoded in main() at the bottom.
"""
import copy
from itertools import product

class State:
    def __init__(self, name):       # constructor
        self.name = name            # name of the state
        self.next = {}              # empty dictionary; transition row: {symbol: [State, ...]}

    def delta(self, symbol):
        # returns a LIST of next states for this symbol (list so NFA can reuse this class)
        return self.next.get(symbol, [])        # empty list as the default

    def setNext(self, transitions):
        # set the transition row ex. {'0': [stateB], '1': [stateC]}
        self.next = transitions

    def __repr__(self):
        return self.name


class DFA:
    def __init__(self, q, f, sigma=None):
        self.q = copy.deepcopy(q)            # list of State; q[0] is the start state
        self.f = copy.deepcopy(f)            # list of names of final states
        self.sigma = sigma if sigma else ['0', '1']
        self._checkTransitions()             #  calls a method that checks every transition symbol is valid

    # optional check required: are all transition symbols valid?
    # print an error if a transition uses a symbol not in sigma, or goes to a state that doesn't exist
    def _checkTransitions(self):
        names = [s.name for s in self.q]
        for s in self.q:
            for sym, targets in s.next.items():
                if sym not in self.sigma:
                    print(f"Error: state {s.name} uses symbol '{sym}' not in sigma")
                for t in targets:
                    if t.name not in names:
                        print(f"Error: state {s.name} goes to unknown state {t.name}")
            for sym in self.sigma:
                if sym not in s.next:
                    print(f"Error: state {s.name} has no transition on '{sym}'")

    # True if this State is a final state (check name in self.f)
    def isFinal(self, state):
        return state.name in self.f

    def getState(self, name):
        for s in self.q:
            if s.name == name:
                return s
        return None

    # extended transition function.
    # start at q[0], follow one symbol at a time, return True if you end in a final state. 
    # Spec says table filling is "w/o deltaHat", so this is just here to test minimized DFA.
    def DeltaHat(self, string):
        current = self.q[0]
        for ch in string:
            if ch not in self.sigma:
                return False
            current = current.delta(ch)[0]
        return self.isFinal(current)

    # the table-filling algorithm. 
    # returns the table as a list of lists of chars:
    #   'X' = distinguishable (marked)
    #   'o' = indistinguishable (can be merged)
    #   ' ' = unused cell (diagonal / upper half)
    # cell [i][j] with i > j is the pair (q[i], q[j])
    #
    # Basis then Recursion
    def tableFilling(self, show=False):
        n = len(self.q)
        table = [[' ' for _ in range(n)] for _ in range(n)]
        for i in range(n):
            for j in range(i):
                table[i][j] = 'o'

        def nm(pair):  # pair (i, j) with i > j  ->  "[qj, qi]"
            return f"[{self.q[pair[1]].name}, {self.q[pair[0]].name}]"

        if show:
            print("Table format:")
            self._printTable(table)

        # Basis: accepting and non-accepting states are distinguishable
        current = []
        for j in range(n):
            for i in range(j + 1, n):
                if self.isFinal(self.q[i]) != self.isFinal(self.q[j]):
                    table[i][j] = 'X'
                    current.append((i, j))
        if show:
            print("Basis: accepting and non-accepting states are distinguishable.")
            print("   " + (", ".join(nm(p) for p in current) if current else "None"))
            self._printTable(table)

        # Recursion: if the destination pair is marked, the sources are marked too
        level = 1
        while current:
            nextLevel = []
            withSources = []
            noSources = []
            for (a, b) in current:
                sources = []
                for j in range(n):
                    for i in range(j + 1, n):
                        if table[i][j] != 'o':
                            continue
                        for sym in self.sigma:
                            x = self._index(self.q[i].delta(sym)[0])
                            y = self._index(self.q[j].delta(sym)[0])
                            if (max(x, y), min(x, y)) == (a, b):
                                table[i][j] = 'X'
                                sources.append((i, j))
                                break
                if sources:
                    withSources.append(((a, b), sources))
                else:
                    noSources.append((a, b))
                nextLevel.extend(sources)
            if show:
                print(f"Recursion (level {level}): if the destinations are distinguishable, "
                      f"the sources with the same transition are also distinguishable.")
                for pair, sources in withSources:
                    print(f"   {nm(pair)}: " + ", ".join(nm(p) for p in sources))
                if noSources:
                    print("   None: " + ", ".join(nm(p) for p in noSources))
                self._printTable(table)
            current = sorted(nextLevel, key=lambda p: (p[1], p[0]))
            level += 1

        if show:
            pairs = self.getIndistinguishablePairs(table)
            print("Non-distinguishable pairs are equivalent states:")
            print("   " + (", ".join(f"[{x}, {y}]" for x, y in pairs) if pairs else "None"))
            print()
        return table

    # read the finished table and return the unmarked pairs as a list of (name1, name2) tuples
    def getIndistinguishablePairs(self, table):
        pairs = []
        for i in range(len(self.q)):
            for j in range(i):
                if table[i][j] == 'o':
                    pairs.append((self.q[j].name, self.q[i].name))
        return pairs

    # return the index of a State inside self.q
    def _index(self, state):
        for k, s in enumerate(self.q):
            if s.name == state.name:
                return k
            
    # optional; print the table nicely if show=True
    def _printTable(self, table):
        n = len(self.q)
        w = max(len(s.name) for s in self.q) + 1
        for i in range(1, n):
            row = " ".join(table[i][j].ljust(w) for j in range(i))
            print("   " + self.q[i].name.ljust(w) + "| " + row)
        print("   " + " " * w + "  " + " ".join(self.q[j].name.ljust(w) for j in range(n - 1)))
        print()

    # additional: return the list of states reachable from start state q[0]. 
    # Table filling assumes every state is reachable.
    def _reachable(self):
        seen = [self.q[0]]
        stack = [self.q[0]]
        while stack:
            cur = stack.pop()
            for a in self.sigma:
                nxt = cur.delta(a)[0]
                if all(nxt.name != s.name for s in seen):
                    seen.append(nxt)
                    stack.append(nxt)
        return seen

    # TODO 13: build the minimized DFA
    #   - make one new State per group (name it like "{A,E}")
    #   - new transitions: take any member of the group, and for each symbol
    #     point to the group that member's next state belongs to
    #   - a group is final if any member is final
    #   - the group with the old start state must be first in the list
    #   - return DFA(newStates, newFinals, sigma)
    def minDFA(self, show=False):
        # 1) drop unreachable states first (table-filling assumes all are reachable)
        reach = self._reachable()
        removed = [s.name for s in self.q if all(s.name != r.name for r in reach)]
        base = self
        if removed:
            if show:
                print("Unreachable states removed first:", removed)
            reachNames = [r.name for r in reach]
            keep = copy.deepcopy([s for s in self.q if s.name in reachNames])  # keep original order
            base = DFA.__new__(DFA)
            base.sigma = self.sigma
            base.f = [f for f in self.f if f not in removed]
            base.q = keep
            # re-point transitions to the copied states
            lookup = {s.name: s for s in keep}
            for s in keep:
                s.next = {a: [lookup[t.name] for t in ts] for a, ts in s.next.items()}

        table = base.tableFilling(show)

        # 2) group the states: unmarked pair goes in the same group
        group = {s.name: s.name for s in base.q}
        for a, b in base.getIndistinguishablePairs(table):
            ga, gb = group[a], group[b]
            for k in group:
                if group[k] == gb:
                    group[k] = ga

        # 3) one new State per group (start group goes first)
        groupNames = []
        for s in base.q:  # base.q[0] is the start state, so its group comes first
            if group[s.name] not in groupNames:
                groupNames.append(group[s.name])

        def label(g):
            members = [s.name for s in base.q if group[s.name] == g]
            return "{" + ",".join(members) + "}" if len(members) > 1 else members[0]

        newStates = {g: State(label(g)) for g in groupNames}
        for g in groupNames:
            rep = next(s for s in base.q if group[s.name] == g)  # any member works
            row = {}
            for a in base.sigma:
                row[a] = [newStates[group[rep.delta(a)[0].name]]]
            newStates[g].setNext(row)

        newFinals = [newStates[g].name for g in groupNames
                     if any(s.name in base.f for s in base.q if group[s.name] == g)]
        return DFA([newStates[g] for g in groupNames], newFinals, base.sigma)
        

    # optional: print start state, finals and transition table like in the lessons
    def printDFA(self, title="DFA"):
        # -> marks the start state, * marks final states
        print(f"--- {title} ---")
        labels = []

        for k, s in enumerate(self.q):
            mark = ("->" if k == 0 else "") + ("*" if self.isFinal(s) else "")
            labels.append((mark + " " if mark else "") + s.name)
            
        w = max(len("States"), max(len(l) for l in labels))
        cols = [max(len(a), max(len(s.delta(a)[0].name) for s in self.q)) for a in self.sigma]

        # table header
        header = "States".ljust(w) + " | " + " | ".join(a.ljust(c) for a, c in zip(self.sigma, cols))
        print(header)
        print("-" * len(header))

        for label, s in zip(labels, self.q):
            row = " | ".join(s.delta(a)[0].name.ljust(c) for a, c in zip(self.sigma, cols))
            print(label.ljust(w) + " | " + row)
        
        print("(Note: -> start state, * final state)")
        print()


# ----------------------------------------------------------------------
# MAIN: the problem is hardcoded here
# ----------------------------------------------------------------------
def main():
    # Hardcoded DFA to minimize. Start = A, final = C.
    #        0  1
    #   A    B  F
    #   B    G  C
    #   C    A  C
    #   D    C  G
    #   E    H  F
    #   F    C  G
    #   G    G  E
    #   H    G  C

    A, B, C, D, E, F, G, H = (State(x) for x in "ABCDEFGH")
    A.setNext({'0': [B], '1': [F]})
    B.setNext({'0': [G], '1': [C]})
    C.setNext({'0': [A], '1': [C]})
    D.setNext({'0': [C], '1': [G]})
    E.setNext({'0': [H], '1': [F]})
    F.setNext({'0': [C], '1': [G]})
    G.setNext({'0': [G], '1': [E]})
    H.setNext({'0': [G], '1': [C]})

    # print the original DFA
    dfa = DFA([A, B, C, D, E, F, G, H], ['C'], ['0', '1'])
    dfa.printDFA("ORIGINAL DFA")

    # call minDFA(show=True) and print the minimized DFA
    mini = dfa.minDFA(show=True)   # show=True prints the step-by-step process
    mini.printDFA("MINIMIZED DFA")

    # optional, test that the original and minimized DFA accept the same strings
    # (loop over all strings of 0/1 up to length 8 and compare DeltaHat results)
    ok = True
    for length in range(0, 9):
        for combo in product(['0', '1'], repeat=length):
            w = "".join(combo)
            if dfa.DeltaHat(w) != mini.DeltaHat(w):
                ok = False
                print("MISMATCH on", repr(w))
    print("Original and minimized DFA agree on all strings up to length 8:", ok)


if __name__ == "__main__":
    main()