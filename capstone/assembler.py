"""
Capstone Part B - Hack Assembler
Usage:  python assembler.py Prog.asm      ->  writes Prog.hack next to it

Two readings (passes):
  1st: strip comments/blank lines, record where each (LABEL) points.
  2nd: turn each line into 16 bits; new variables get RAM 16, 17, 18, ...

Extra features (one is required for your K; all three are included):
  K mod 3 == 0 : saves every label and variable with its address in symbols.txt
  K mod 3 == 1 : a bad line prints "Line N: invalid instruction ..." instead of crashing
  K mod 3 == 2 : warns when the same label is written twice
"""
import os
import sys

# ---------------- Tables ----------------
COMP = {
    # a = 0
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
    "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    # a = 1
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
# Accept the commutative spellings too (A+D, M+D, A&D ...)
for k, v in list(COMP.items()):
    for op in "+&|":
        if op in k and not k.startswith("-"):
            x, y = k.split(op)
            COMP.setdefault(y + op + x, v)

JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

PREDEFINED = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
              "SCREEN": 16384, "KBD": 24576}
PREDEFINED.update({f"R{i}": i for i in range(16)})


class AsmError(Exception):
    pass


def clean(line):
    """Remove the comment and all spaces from one source line."""
    return line.split("//")[0].replace(" ", "").replace("\t", "").strip()


def valid_symbol(s):
    ok = s and not s[0].isdigit()
    return ok and all(c.isalnum() or c in "_.$:" for c in s)


def dest_bits(dest):
    if dest and (any(c not in "AMD" for c in dest) or len(set(dest)) != len(dest)):
        raise AsmError(f"bad dest '{dest}'")
    return ("1" if "A" in dest else "0") + ("1" if "D" in dest else "0") + ("1" if "M" in dest else "0")


def assemble(lines):
    symbols = dict(PREDEFINED)
    labels, variables = {}, {}
    errors = []

    # ---------- First reading: labels ----------
    code = []  # (source line number, cleaned instruction)
    for num, raw in enumerate(lines, start=1):
        s = clean(raw)
        if not s:
            continue
        if s.startswith("("):
            name = s[1:-1]
            if not s.endswith(")") or not valid_symbol(name):
                errors.append(f"Line {num}: invalid label '{raw.strip()}'")
                continue
            if name in labels:   # feature for K mod 3 == 2
                print(f"Warning: Line {num}: label '{name}' is written twice "
                      f"(first use kept, address {labels[name]})")
                continue
            labels[name] = len(code)
            symbols[name] = len(code)
        else:
            code.append((num, s))

    # ---------- Second reading: translate ----------
    out = []
    next_var = 16
    for num, s in code:
        try:
            if s.startswith("@"):                      # A-instruction
                v = s[1:]
                if v.isdigit():
                    value = int(v)
                    if value > 32767:
                        raise AsmError(f"number {value} is too big (max 32767)")
                elif valid_symbol(v):
                    if v not in symbols:               # new variable
                        symbols[v] = next_var
                        variables[v] = next_var
                        next_var += 1
                    value = symbols[v]
                else:
                    raise AsmError(f"bad symbol '{v}'")
                out.append(format(value, "016b"))
            else:                                       # C-instruction
                dest, comp, jump = "", s, ""
                if "=" in comp:
                    dest, comp = comp.split("=", 1)
                if ";" in comp:
                    comp, jump = comp.split(";", 1)
                if comp not in COMP:
                    raise AsmError(f"bad comp '{comp}'")
                if jump not in JUMP:
                    raise AsmError(f"bad jump '{jump}'")
                out.append("111" + COMP[comp] + dest_bits(dest) + JUMP[jump])
        except AsmError as e:                           # feature for K mod 3 == 1
            errors.append(f"Line {num}: invalid instruction '{s}' ({e})")

    return out, labels, variables, errors


def write_symbols(path, labels, variables):
    """Feature for K mod 3 == 0: save labels and variables to symbols.txt."""
    with open(path, "w") as f:
        f.write("# Labels (ROM address)\n")
        for name, addr in labels.items():
            f.write(f"{name:<30} {addr}\n")
        f.write("\n# Variables (RAM address)\n")
        for name, addr in variables.items():
            f.write(f"{name:<30} {addr}\n")


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)
    src = sys.argv[1]
    with open(src) as f:
        lines = f.read().splitlines()

    out, labels, variables, errors = assemble(lines)
    if errors:
        for e in errors:
            print(e)
        print(f"{len(errors)} error(s) - no .hack file written.")
        sys.exit(1)

    dst = src[:-4] + ".hack"
    with open(dst, "w") as f:
        f.write("\n".join(out) + "\n")
    sym = os.path.join(os.path.dirname(os.path.abspath(src)), "symbols.txt")
    write_symbols(sym, labels, variables)
    print(f"Wrote {dst} ({len(out)} instructions) and {sym}")


if __name__ == "__main__":
    main()
