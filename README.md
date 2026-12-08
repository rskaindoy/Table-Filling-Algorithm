# Table-Filling-Algorithm

CMSC 141 Final Project (Section IV): an object-oriented Python implementation of the table-filling algorithm, used to minimize a DFA.

## What it does

Takes a hardcoded DFA, finds which pairs of states are indistinguishable by marking distinguishable pairs step by step, and builds the minimized DFA from the result.

## Structure

- `State`: a state with a name and its transition row
- `DFA`: the states, final states and alphabet, plus
  - `tableFilling(show)`: returns the table of indistinguishable pairs, and prints each step if `show` is true
  - `minDFA()`: returns the minimized DFA built from the table
- `main()`: hardcodes the DFA, runs the algorithm and prints the results

## Requirements

Python 3.8 or newer. No external libraries.

## How to run

```bash
python table_filling.py
```

## Acknowledgment

This project was made as a final project requirement for the coursework CMSC 141: Automata and Language Theory.