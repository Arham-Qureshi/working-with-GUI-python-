# NFA → DFA Converter

A desktop GUI app built with PyQt5 that converts Nondeterministic Finite Automata (NFA) to Deterministic Finite Automata (DFA) using the subset construction algorithm, and renders an interactive DFA graph.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/) [![Framework](https://img.shields.io/badge/GUI-PyQt5-41b883.svg)](https://www.riverbankcomputing.com/software/pyqt/) [![Graph](https://img.shields.io/badge/Graph-NetworkX%20%2B%20Matplotlib-ff69b4.svg)](https://networkx.org/) [![License](https://img.shields.io/badge/License-MIT-green.svg)](#license)

---

## Table of Contents
- [Features](#features)
- [Quick Start](#quick-start)
- [How It Works](#how-it-works)
- [Call Flow / Stack](#call-flow--stack)
- [Architecture](#architecture)
- [Input Format](#input-format)
- [Graph Rendering](#graph-rendering)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Features
- PyQt5 GUI with larger fonts, resizable window, and bold headers for readability
- NFA → DFA conversion via subset construction (BFS over NFA state-sets)
- Clean DFA visualization with high-contrast, thick borders, and prominent directed edges
- One-click save of the rendered DFA as a PNG image to the `assets/` folder
- Built-in example loader and comprehensive input validation

---

## Quick Start

1) Install dependencies
```powershell
pip install -r requirements.txt
```

2) Run the app
```powershell
python main.py
```

Optional: use the helper script on Windows
```powershell
./run_nfa_converter.bat
```

---

## How It Works

At a high level, the app:
1) Parses user-provided NFA (states, alphabet, start, finals, transitions)
2) Validates the input and constructs an `NFA` object
3) Converts NFA → DFA using subset construction
4) Displays the resulting `DFA` definition and renders a graph using NetworkX + Matplotlib
5) Allows saving the graph to `assets/dfa_graph_YYYYMMDD_HHMMSS.png`

---

## Call Flow / Stack

Flow from button click to visualization:
```text
main.py:main()
  └── QApplication → MainWindow.show()
      └── MainWindow.convert_nfa_to_dfa()
          ├── NFA.from_string_input(...)
          ├── ConversionWorker(QThread).start()
          │     └── ConversionWorker.run()
          │           └── SubsetConstruction.nfa_to_dfa(nfa) → DFA
          └── MainWindow.on_conversion_complete(dfa)
                ├── Update output_text with NFA & DFA definitions
                └── Enable "Visualize" → MainWindow.visualize_dfa()
                      └── GraphVisualizer.create_dfa_graph(dfa) → QPixmap
                            └── Display QPixmap in GUI (and enable "Save")
```

Mermaid sequence diagram of the main interaction:
```mermaid
sequenceDiagram
  autonumber
  participant User
  participant GUI as MainWindow (GUI)
  participant Worker as ConversionWorker (QThread)
  participant Algo as SubsetConstruction
  participant Viz as GraphVisualizer

  User->>GUI: Click "Convert"
  GUI->>GUI: Parse + build NFA
  GUI->>Worker: start()
  Worker->>Algo: nfa_to_dfa(nfa)
  Algo-->>Worker: DFA
  Worker-->>GUI: conversion_complete(DFA)
  GUI->>Viz: create_dfa_graph(DFA)
  Viz-->>GUI: QPixmap
  GUI-->>User: Show DFA + Graph
```

---

## Architecture

Top-level modules and responsibilities:

- `main.py`
  - Creates `QApplication`, sets app metadata, shows `MainWindow`
- `src/gui/main_window.py`
  - Primary UI: inputs (states, alphabet, start, finals, transitions), results pane, and actions (Convert, Visualize, Save)
  - Spawns `ConversionWorker` (QThread) to keep UI responsive
- `src/automata/nfa.py`
  - `NFA` data model, validation, and `from_string_input(...)`
- `src/automata/dfa.py`
  - `DFA` data model (states, alphabet, δ, q0, F)
  - `SubsetConstruction.nfa_to_dfa(nfa)` algorithm
- `src/gui/graph_visualizer.py`
  - Builds NetworkX graph, renders with Matplotlib, returns `QPixmap`, and supports saving PNGs
- `src/utils/validators.py`
  - Input checks with user-friendly messages

Module relationships:
```mermaid
graph TD
  A[main.py] --> B[MainWindow]
  B -->|creates| C[NFA]
  B -->|starts| D[ConversionWorker]
  D --> E[SubsetConstruction]
  E --> F[DFA]
  B -->|visualize| G[GraphVisualizer]
  G -->|render| H[QPixmap]
```

---

## Input Format

- States: comma-separated (`q0, q1, q2`)
- Alphabet: comma-separated (`a, b`)
- Start State: single state (`q0`)
- Final States: comma-separated (`q1, q2`)
- Transitions (one per line):
```
state, symbol = next_state1, next_state2
```
Example:
```
q0, a = q0, q1
q0, b = q0
q1, b = q2
```

---

## Graph Rendering

The renderer uses a spring layout with layout adjustments for readability:
- Larger figure size and thicker node borders for clarity
- Node colors distinguish start, final, and normal states
- Edge labels are boxed, bold, and centrally placed
- Directed edges use a prominent arrow style with increased width and size

Outputs are saved to `assets/` with timestamped filenames.

---

## Testing

Run all tests (unittest):
```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Run a single test case:
```powershell
python -m unittest tests.test_automata.TestNFA.test_nfa_creation_basic
```

---

## Troubleshooting

- If the window appears small or text is hard to read, the UI is already configured with larger fonts and resizable panes. Resize or maximize the window as needed.
- If edges/arrows in the graph look faint, ensure the graph is re-generated using the Visualize button after conversion.
- If PyQt complains about platform plugins, reinstall PyQt5: `pip install --force-reinstall PyQt5`.

---

## License

This project is open source under the MIT License.

