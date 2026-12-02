# Capstone – Make the Computer Draw a Box

| File | Part | What it is |
|---|---|---|
| CPU.hdl, Memory.hdl, Computer.hdl | A | The Hack computer, built from the lab chips |
| assembler.py | B | Two-pass Hack assembler in Python |
| Box.asm / Box.hack | C | The box program, and its output from my assembler |

## Part A
Load each test (CPU.tst, Memory.tst, ComputerAdd.tst, ComputerMax.tst, ComputerRect.tst) in the Hardware Simulator.
Lower-level chips (ALU, PC, RAM16K, registers) come from my earlier labs.

## Part B
    python assembler.py Add.asm      # -> Add.hack + symbols.txt
Tested on Add, Max, Rect and Pong: the output is identical to the official assembler.
Extra features: symbols.txt (K mod 3 = 0), line-numbered error messages (K mod 3 = 1),
duplicate-label warning (K mod 3 = 2 — this is my required feature, since K = 26).

## Part C
Set K in the first instruction of Box.asm (`@26`), then
    python assembler.py Box.asm
Load Box.hack in the CPU Emulator, set the speed to Fast and the keyboard to enabled, then hold a key.
Box: top row K, 20 rows tall, 16 × ((K mod 4) + 1) pixels wide, from the left edge.
