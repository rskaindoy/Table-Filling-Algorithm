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
import sys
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
        # show the state's name when printed
        return self.name


class DFA:
    def __init__(self, q, f, sigma=None):
        self.q = copy.deepcopy(q)            # list of State; q[0] is the start state
        self.f = copy.deepcopy(f)            # list of names of final states
        self.sigma = sigma if sigma else ['0', '1']
        self._checkTransitions()             #  calls a method that checks every transition symbol is valid

    # optional (spec says this check is optional): are all transition symbols valid?
    # print an error if a transition uses a symbol not in sigma, or goes to a state that doesn't exist
    def _checkTransitions(self):
        # list of all the state names
        names = [s.name for s in self.q]

        # check the transitions of every state
        for s in self.q:
            for sym, targets in s.next.items():
                # the symbol must be in sigma
                if sym not in self.sigma:
                    print(f"Error: state {s.name} uses symbol '{sym}' not in sigma")
                # the target state must exist
                for t in targets:
                    if t.name not in names:
                        print(f"Error: state {s.name} goes to unknown state {t.name}")

            # every symbol in sigma needs a transition
            for sym in self.sigma:
                if sym not in s.next:
                    print(f"Error: state {s.name} has no transition on '{sym}'")

    # True if this State is a final state (check name in self.f)
    def isFinal(self, state):
        return state.name in self.f

    # optional (not used by the program): return the State with this name (None if not found)
    def getState(self, name):
        for s in self.q:
            if s.name == name:
                return s
        return None

    # optional (testing only): extended transition function.
    # start at q[0], follow one symbol at a time, return True if you end in a final state. 
    # Spec says table filling is "w/o deltaHat", so this is just here to test minimized DFA.
    def DeltaHat(self, string):
        # start at the start state
        current = self.q[0]

        # follow the string one symbol at a time
        for ch in string:
            # reject if the symbol is not in sigma
            if ch not in self.sigma:
                return False
            # move to the next state (a DFA has only one)
            current = current.delta(ch)[0]

        # accept if we end in a final state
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
        # make an n x n table, blank cells are unused
        n = len(self.q)
        table = [[' ' for _ in range(n)] for _ in range(n)]

        # every pair (i > j) starts as unmarked
        for i in range(n):
            for j in range(i):
                table[i][j] = 'o'

        # helper: turn a pair of indices into a readable name like [A, B]
        def nm(pair):  # pair (i, j) with i > j  ->  "[qj, qi]"
            return f"[{self.q[pair[1]].name}, {self.q[pair[0]].name}]"

        # print the empty table
        if show:
            print("Table format:")
            self._printTable(table)

        # Basis: accepting and non-accepting states are distinguishable
        # "current" holds the marked pairs we still need to process
        current = []
        for j in range(n):
            for i in range(j + 1, n):
                # mark the pair if exactly one of the two states is final
                if self.isFinal(self.q[i]) != self.isFinal(self.q[j]):
                    table[i][j] = 'X'
                    current.append((i, j))

        # print the basis result
        if show:
            print("Basis: accepting and non-accepting states are distinguishable.")
            print("   " + (", ".join(nm(p) for p in current) if current else "None"))
            self._printTable(table)

        # Recursion: if the destination pair is marked, the sources are marked too
        # keep going while there are newly marked pairs to process
        level = 1
        while current:
            nextLevel = []      # pairs newly marked in this level
            withSources = []    # marked pairs that marked other pairs (for printing)
            noSources = []      # marked pairs that marked nothing (for printing)

            # for each marked pair [a, b], find the sources that lead to it
            for (a, b) in current:
                sources = []
                for j in range(n):
                    for i in range(j + 1, n):
                        # only check pairs that are still unmarked
                        if table[i][j] != 'o':
                            continue
                        for sym in self.sigma:
                            # where do both states go on this symbol?
                            x = self._index(self.q[i].delta(sym)[0])
                            y = self._index(self.q[j].delta(sym)[0])
                            # if they land on the marked pair (either order), mark this pair too
                            if (max(x, y), min(x, y)) == (a, b):
                                table[i][j] = 'X'
                                sources.append((i, j))
                                break

                # sort the result into "has sources" or "None"
                if sources:
                    withSources.append(((a, b), sources))
                else:
                    noSources.append((a, b))
                nextLevel.extend(sources)

            # print this level, then the table
            if show:
                print(f"Recursion (level {level}): if the destinations are distinguishable, "
                      f"the sources with the same transition are also distinguishable.")
                for pair, sources in withSources:
                    print(f"   {nm(pair)}: " + ", ".join(nm(p) for p in sources))
                if noSources:
                    print("   None: " + ", ".join(nm(p) for p in noSources))
                self._printTable(table)

            # the newly marked pairs get processed in the next level
            current = sorted(nextLevel, key=lambda p: (p[1], p[0]))
            level += 1

        # pairs that are still unmarked are equivalent states
        if show:
            pairs = self.getIndistinguishablePairs(table)
            print("Non-distinguishable pairs are equivalent states:")
            print("   " + (", ".join(f"[{x}, {y}]" for x, y in pairs) if pairs else "None"))
            print()
        return table

    # read the finished table and return the unmarked pairs as a list of (name1, name2) tuples
    def getIndistinguishablePairs(self, table):
        pairs = []

        # collect every pair still marked 'o'
        for i in range(len(self.q)):
            for j in range(i):
                if table[i][j] == 'o':
                    pairs.append((self.q[j].name, self.q[i].name))
        return pairs

    # return the index of a State inside self.q
    def _index(self, state):
        # compare by name, since the states may be copies
        for k, s in enumerate(self.q):
            if s.name == state.name:
                return k
            
    # optional (only used when show=True): print the table nicely
    def _printTable(self, table):
        # get width for the columns
        n = len(self.q)
        w = max(len(s.name) for s in self.q) + 1

        # print each row: state name, then its cells
        for i in range(1, n):
            row = " ".join(table[i][j].ljust(w) for j in range(i))
            print("   " + self.q[i].name.ljust(w) + "| " + row)

        # print the column labels at the bottom
        print("   " + " " * w + "  " + " ".join(self.q[j].name.ljust(w) for j in range(n - 1)))
        print()

    # optional but recommended: return the list of states reachable from start state q[0]. 
    # Table filling assumes every state is reachable.
    def _reachable(self):
        # start from the start state
        seen = [self.q[0]]
        stack = [self.q[0]]

        # visit every state we can get to
        while stack:
            cur = stack.pop()
            for a in self.sigma:
                nxt = cur.delta(a)[0]
                # remember the state if we haven't seen it yet
                if all(nxt.name != s.name for s in seen):
                    seen.append(nxt)
                    stack.append(nxt)
        return seen

    # build the minimized DFA: merge each group of equivalent states into one new state
    # returns the minimized DFA (a new DFA object)
    def minDFA(self, show=False):
        # 1) drop unreachable states first (table-filling assumes all are reachable)
        # find the reachable states, then the names of the ones that are not
        reach = self._reachable()
        removed = [s.name for s in self.q if all(s.name != r.name for r in reach)]
        base = self

        if removed:
            if show:
                print("Unreachable states removed first:", removed)

            # make a copy of the DFA without the unreachable states (keep original order)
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

        # run table filling on the reachable states
        table = base.tableFilling(show)

        # 2) group the states: unmarked pair goes in the same group
        # start with every state in its own group
        group = {s.name: s.name for s in base.q}

        # merge the groups of each indistinguishable pair
        for a, b in base.getIndistinguishablePairs(table):
            ga, gb = group[a], group[b]
            for k in group:
                if group[k] == gb:
                    group[k] = ga

        # 3) one new State per group (start group goes first)
        # list the group names in order
        groupNames = []
        for s in base.q:  # base.q[0] is the start state, so its group comes first
            if group[s.name] not in groupNames:
                groupNames.append(group[s.name])

        # label for a group, ex. {A,E}
        def label(g):
            members = [s.name for s in base.q if group[s.name] == g]
            return "{" + ",".join(members) + "}" if len(members) > 1 else members[0]

        # create a new State for each group
        newStates = {g: State(label(g)) for g in groupNames}

        # set the transitions: copy them from any member of the group
        for g in groupNames:
            rep = next(s for s in base.q if group[s.name] == g)  # any member works
            row = {}
            for a in base.sigma:
                row[a] = [newStates[group[rep.delta(a)[0].name]]]
            newStates[g].setNext(row)

        # a group is final if any of its members is final
        newFinals = [newStates[g].name for g in groupNames
                     if any(s.name in base.f for s in base.q if group[s.name] == g)]

        # build and return the minimized DFA
        return DFA([newStates[g] for g in groupNames], newFinals, base.sigma)
        

    # optional: print start state, finals and transition table like in the lessons
    def printDFA(self, title="DFA"):
        # -> marks the start state, * marks final states
        print(f"--- {title} ---")
        labels = []

        # build each row label
        for k, s in enumerate(self.q):
            mark = ("->" if k == 0 else "") + ("*" if self.isFinal(s) else "")
            labels.append((mark + " " if mark else "") + s.name)

        # get width for the columns
        w = max(len("States"), max(len(l) for l in labels))
        cols = [max(len(a), max(len(s.delta(a)[0].name) for s in self.q)) for a in self.sigma]

        # print table header
        header = "States".ljust(w) + " | " + " | ".join(a.ljust(c) for a, c in zip(self.sigma, cols))
        print(header)
        print("-" * len(header))

        # print table cells
        for label, s in zip(labels, self.q):
            row = " | ".join(s.delta(a)[0].name.ljust(c) for a, c in zip(self.sigma, cols))
            print(label.ljust(w) + " | " + row)
        
        print("(Note: -> start state, * final state)")
        print()


# ----------------------------------------------------------------------
# Set up the DFA outside the classes: read a transition table written like
# the one in the slides (the problem is still hardcoded, as text in main())
# ----------------------------------------------------------------------
def parseDFA(text):
    # remove comments (#) and blank lines
    lines = [l.split('#')[0].strip() for l in text.strip().splitlines()]
    lines = [l for l in lines if l]

    # first line: "DFA" followed by the input symbols
    sigma = lines[0].split()[1:]

    # every other line is a state: markers, name, then the next state per symbol
    rows = []
    finals = []
    starts = []
    for line in lines[1:]:
        tokens = line.split()

        # markers before the name: "->" marks the start state, "*" marks a final state
        markers = []
        while set(tokens[0]) <= set("->*"):
            markers.append(tokens.pop(0))
        name, targets = tokens[0], tokens[1:]
        if any("->" in m for m in markers):
            starts.append(name)
        if any("*" in m for m in markers):
            finals.append(name)

        if len(targets) != len(sigma):
            raise ValueError(f"Row {name} needs {len(sigma)} next states, got {len(targets)}")
        rows.append((name, targets))

    # a DFA has exactly one start state
    if len(starts) != 1:
        raise ValueError(f"Expected 1 start state, found {len(starts)} "
                         f"(a file with two DFAs is not supported)")
    start = starts[0]

    # create the states, then set the transitions of each one
    states = {name: State(name) for name, _ in rows}
    for name, targets in rows:
        for t in targets:
            if t not in states:
                raise ValueError(f"State {name} goes to {t}, which has no row")
        states[name].setNext({a: [states[t]] for a, t in zip(sigma, targets)})

    # the start state must be first in the list
    order = [name for name, _ in rows]
    order.remove(start)
    order.insert(0, start)
    return DFA([states[n] for n in order], finals, sigma)


# ----------------------------------------------------------------------
# MAIN: the problem is hardcoded here
# ----------------------------------------------------------------------
def main():
    # Hardcoded DFA to minimize. -> marks the start state, * marks final states.
    # For the defense, replace this table with the given problem.
    TABLE = """
    DFA    0   1
    -> q0  q1  q5
    q1     q6  q2
    * q2   q0  q2
    q3     q2  q6
    q4     q7  q5
    q5     q2  q6
    q6     q6  q4
    q7     q6  q2
    """

    # (optional) python table_filling.py file.txt reads the table from a file instead
    if len(sys.argv) > 1:
        TABLE = open(sys.argv[1]).read()

    # build the original DFA from the table and print it
    dfa = parseDFA(TABLE)
    dfa.printDFA("ORIGINAL DFA")

    # call minDFA(show=True) and print the minimized DFA
    mini = dfa.minDFA(show=True)   # show=True prints the step-by-step process
    mini.printDFA("MINIMIZED DFA")

    # optional, test that the original and minimized DFA accept the same strings
    # (loop over all strings of 0/1 up to length 8 and compare DeltaHat results)
    ok = True
    for length in range(0, 9):
        for combo in product(dfa.sigma, repeat=length):
            w = "".join(combo)
            # report any string the two DFAs treat differently
            if dfa.DeltaHat(w) != mini.DeltaHat(w):
                ok = False
                print("MISMATCH on", repr(w))
    print("Original and minimized DFA agree on all strings up to length 8:", ok)


if __name__ == "__main__":
    main()
