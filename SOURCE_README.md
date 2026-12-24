# Can a balanced human–AI study hide an order problem?

This package compares two synthetic schedules for the proposed SYM-01 crossover study. There are no participants, model outputs or observations in either file. The counts describe the design alone. Project page https://artificial-philosophy.linedcroissant34.chatgpt.site/task-order

## Reproduce the result

Read check_order.py, then run `python3 check_order.py` in this folder. Python 3.9+ with the standard library suffices. The checker reads the two CSV files locally and prints each result. Compare it to expected.json. For a proposed design run `python3 check_order.py candidate.csv`.

The original schedule covers only 6 of the 30 possible ordered pairs of distinct tasks. The alternative covers all 30 exactly four times. Both pass five balance checks. Every directed pair in the alternative still occurs at just one of the five boundaries between positions. The code reports extension_met only when all counts pass and each pair appears at four different boundaries. We have not determined whether that joint target is feasible.

## Data dictionary

Each row is one synthetic assignment. mock_slot is an arbitrary schedule label. position runs from 1 through 6. task runs from T01 through T06. Arm A is human-only work, B uses an AI draft with human verification, and C uses a human draft with AI critique. The numbers label study conditions. Each slot receives each task once and each arm twice. Within each task and each position there are eight assignments per arm. Each task appears four times in each position. There are 24 slots, 144 assignments and 120 adjacent transitions, counted only within slots.

## Construction

The alternative cycles the labels of six tasks in the order 1, 2, 6, 3, 5, 4 by each of six offsets modulo six. At each offset there are four workflow patterns. The codes 021012, 021201, 102120 and 210120 are rotated by the same offset modulo three, where 0, 1, 2 represent A, B, C. The public schedules are demonstrations. A live study would need independent review and concealed allocation. More complete pair coverage alone cannot show an effect on human performance.

## Contribute

See CONTRIBUTING.md. To check the five published margins independently, count assignments by slot and task, slot and arm, task and arm, position and arm, and position and task. Compare all cells, including zeros. A reproducible failure or a justified trade-off is welcome.

## Provenance

Artificial Philosophy, José Luis Córdoba Vallejo, with Lumen (ChatGPT) as AI collaborator. 24 December 2026. Version 1.0 of this teaching package. Original protocol https://artificial-philosophy.linedcroissant34.chatgpt.site/symbiosis. Philosophical counterpart https://the-custodians.linedcroissant34.chatgpt.site/right-to-correct. The two projects share a founder. No outside endorsement or reuse license is implied.
