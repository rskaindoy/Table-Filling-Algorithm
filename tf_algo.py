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

class State:
    def __init__(self, name):       # constructor
        self.name = name            # name of the state
        self.next = {}              # empty dictionary; transition row: {symbol: [State, ...]}

    def delta(self, symbol):
        # returns a LIST of next states for this symbol (list so NFA can reuse this class)
        return self.next.get(symbol, [])        # empty list as the default

    def setNext(self, transitions):
        # set the transition row, e.g. {'0': [stateB], '1': [stateC]}
        self.next = transitions

    def __repr__(self):
        return self.name


class DFA:
    # TODO 4: constructor
    #   - deepcopy the list of states and list of finals
    #   - sigma defaults to ['0', '1']
    #   - q[0] is the start state
    #   - (optional) call a method that checks every transition symbol is valid
    def __init__(self, q, f, sigma=None):
        pass

    # TODO 5: helper -> True if this State is a final state (check name in self.f)
    def isFinal(self, state):
        pass

    # TODO 6: helper -> return the index of a State inside self.q
    def _index(self, state):
        pass

    # TODO 7 (optional): print an error if a transition uses a symbol
    #   not in sigma, or goes to a state that doesn't exist
    def _checkTransitions(self):
        pass

    # TODO 8 (optional, testing only): extended transition function.
    #   Start at q[0], follow one symbol at a time, return True if you
    #   end in a final state. Spec says table filling is "w/o deltaHat",
    #   so you can use this just to test your minimized DFA.
    def DeltaHat(self, string):
        pass

    # TODO 9: the table-filling algorithm. Return list of lists of chars:
    #   'X' = distinguishable, 'o' = indistinguishable, ' ' = unused cell
    #   Cell [i][j] with i > j is the pair (q[i], q[j]).
    #
    #   Step 1: make an n x n table, set every pair (i > j) to 'o'
    #   Step 2: mark 'X' every pair where exactly one state is final
    #   Step 3: repeat until a full pass marks nothing new:
    #             for each unmarked pair (i, j):
    #               for each symbol a:
    #                 find where each state goes on a
    #                 if those two next states are different AND that pair is 'X',
    #                 mark (i, j) as 'X'
    #   If show is True, print what you did at each step.
    def tableFilling(self, show=False):
        pass

    # TODO 10: read the finished table and return the unmarked pairs
    #   as a list of (name1, name2) tuples
    def getIndistinguishablePairs(self, table):
        pass

    # TODO 11 (optional, for show=True): print the table nicely
    def _printTable(self, table):
        pass

    # TODO 12 (optional but recommended): return the list of states
    #   reachable from q[0]. Table filling assumes every state is reachable.
    #   (hint: keep a list "seen" and a stack; try each symbol from each state)
    def _reachable(self):
        pass

    # TODO 13: build the minimized DFA
    #   - (optional) drop unreachable states first
    #   - run tableFilling to get the table
    #   - group states: an unmarked pair goes in the same group
    #   - make one new State per group (name it like "{A,E}")
    #   - new transitions: take any member of the group, and for each symbol
    #     point to the group that member's next state belongs to
    #   - a group is final if any member is final
    #   - the group with the old start state must be first in the list
    #   - return DFA(newStates, newFinals, sigma)
    def minDFA(self, show=False):
        pass

    # TODO 14 (optional): print start state, finals and transition table
    def printDFA(self, title="DFA"):
        pass


# ----------------------------------------------------------------------
# MAIN: the problem is hardcoded here
# ----------------------------------------------------------------------
def main():
    # TODO 15: hardcode a DFA to minimize
    #   - create the State objects
    #   - call setNext on each one
    #   - build the DFA (start state first, list of final state names)
    #   Example to test with (start = A, final = C):
    #        0  1
    #   A    B  F
    #   B    G  C
    #   C    A  C
    #   D    C  G
    #   E    H  F
    #   F    C  G
    #   G    G  E
    #   H    G  C
    #   Expected: A and E merge, B and H merge, D is unreachable.

    # TODO 16: print the original DFA

    # TODO 17: call minDFA(show=True) and print the minimized DFA

    # TODO 18 (optional): test that the original and minimized DFA accept
    #   the same strings (loop over all strings of 0/1 up to length 8
    #   and compare DeltaHat results)
    pass


if __name__ == "__main__":
    main()