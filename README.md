# Table-Filling-Algorithm

CMSC 141 Final Project (Section IV): an object-oriented Python implementation of the table-filling algorithm, used to minimize a DFA and following the Lesson 2.2.3 method.

## What it does

Takes a hardcoded DFA (written as a transition table), removes its unreachable states, finds which pairs of states are indistinguishable by marking distinguishable pairs step by step, and builds the minimized DFA from the result.

## Files

| File | What it does |
|---|---|
| `table_filling.py` | The classes (`State`, `DFA`), `parseDFA` and `main()`, which holds the hardcoded DFA |
| `test_slides.py` | Runs the algorithm on the lesson's DFAs and checks the results against the lesson's answers |
| `samples/` | The lesson's DFAs, one `.txt` file each, in the slides' table format |
| `README.md` | This file |

## Structure

- `State`: a state with a name and its transition row
  - `delta(symbol)`: returns the next state(s) on a symbol
  - `setNext(transitions)`: sets the state's transition row
- `DFA`: the states, final states and alphabet, plus
  - `tableFilling(show)`: returns the table of indistinguishable pairs
  - `minDFA(show)`: removes unreachable states, runs `tableFilling` and returns the minimized DFA (a new `DFA` object)
  - `getIndistinguishablePairs(table)`: reads the finished table and returns the unmarked pairs
  - `printDFA(title)`: prints a DFA as a transition table
  - `DeltaHat(string)`: optional, used only to test that the minimized DFA accepts the same strings as the original
- `parseDFA(text)`: builds a `DFA` from a transition table written like the slides
- `main()`: hardcodes the DFA, runs the algorithm and prints the results

## Requirements

Python 3.8 or newer. No external libraries.

## How to run

```bash
python table_filling.py
```

The DFA to minimize is hardcoded in `main()` as a table in the `TABLE` text block. To try another DFA, replace that table.

To read the DFA from a file instead:

```bash
python table_filling.py samples/contains_110.txt
```

### Showing the steps

`minDFA(show=True)` prints every step of the algorithm: the unreachable states removed, the empty table, the Basis, each Recursion level and the final equivalent pairs. `main()` uses `show=True`. With `show=False` (the default) nothing is printed and the minimized DFA is just returned, which is how the tests use it.

### Tests

```bash
python test_slides.py
```

Runs `parseDFA` and `minDFA` on every DFA in `samples/` and checks that:
- the merged states match the lesson's answer, and
- the minimized DFA accepts the same strings as the original (all strings up to length 8).

## Input format

The table is written as in the slides:

```
DFA    0   1
-> q0  q0  q1
q1     q0  q2
* q3   q3  q4
```

- The first line is `DFA` followed by the input symbols.
- Each row is a state: `->` marks the start state and `*` marks final states, then the state's name, then its next state for each symbol in the order of the first line.
- There must be exactly one start state.
- `#` starts a comment.

## Method

1. **Remove the unreachable states.** Starting from the start state, follow every transition. States that are never reached are left out of the table.
2. **Table:** make a lower-triangular table with one cell per pair of states.
3. **Basis:** every pair where exactly one state is final is distinguishable (marked `X`).
4. **Recursion (one level at a time):** for each pair marked in the previous level, find the unmarked pairs whose transitions on some symbol land on that pair, and mark them. This is printed as `[marked pair]: [pairs it marked]`.
5. **Stop** when a whole level marks nothing new.
6. **Non-distinguishable (unmarked) pairs are equivalent states.**
7. **Minimization:** equivalent states merge into one state. The new start state is the one containing the original start state, and a new state is final if it contains a final state.

## Sample output

Part of the output of `python table_filling.py` (with `show=True`). In the table, `X` means distinguishable and `o` means not marked (yet):

```
Unreachable states removed first: ['D']

Basis: accepting and non-accepting states are distinguishable.
   [A, C], [B, C], [C, E], [C, F], [C, G], [C, H]
   B | o
   C | X  X
   E | o  o  X
   F | o  o  X  o
   G | o  o  X  o  o
   H | o  o  X  o  o  o
       A  B  C  E  F  G

Recursion (level 2): if the destinations are distinguishable, the sources with the same transition are also distinguishable.
   [B, G]: [A, G]
   [E, F]: [E, G]
   None: [A, B], [A, F], [A, H], [B, E], [B, F], [E, H], [F, G], [F, H], [G, H]
   B | X
   C | X  X
   E | o  X  X
   F | X  X  X  X
   G | X  X  X  X  X
   H | X  o  X  X  X  X
       A  B  C  E  F  G

Non-distinguishable pairs are equivalent states:
   [A, E], [B, H]

--- MINIMIZED DFA ---
States   | 0     | 1
------------------------
-> {A,E} | {B,H} | F
{B,H}    | G     | C
* C      | {A,E} | C
F        | C     | G
G        | G     | {A,E}
(Note: -> start state, * final state)
```

## Notes

- Unreachable states are removed first, so they never appear in the table or in the result.
- The constructor prints an error if a state is missing a transition, uses a symbol that isn't in the alphabet, or goes to a state that doesn't exist. `parseDFA` raises an error for a row with the wrong number of next states, a transition to a state with no row, or a table without exactly one start state.
- `DeltaHat` is only a test helper (the spec says table filling is "w/o deltaHat"). `main()` and `test_slides.py` use it to check that the original and minimized DFA agree on every string up to length 8.
- `samples/` only holds the lesson's minimization DFAs. The lesson's equivalence exercises hold two DFAs in one table and are not part of this task.

## Acknowledgment

This project was made as a final project requirement for the coursework CMSC 141: Automata and Language Theory.