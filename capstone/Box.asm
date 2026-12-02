// Capstone Part C - Box.asm
// While any key is pressed, a black box is drawn; when released, it is erased.
//
// Roll no. 2501730226 -> K = 26:  rows 26-45, 48 px (3 words) wide
// Box for my K:  top row = K,  height = 20 rows,
//                width   = 16 * ((K mod 4) + 1) pixels, from the left edge.
//
// >>> CHANGE THIS ONE NUMBER TO YOUR K (last two digits of your roll number) <<<
    @26
    D=A
    @k
    M=D

// ---------- Setup 1: start = SCREEN + 32*k  (address of row k, column 0) ----------
    @SCREEN
    D=A
    @start
    M=D
    @k
    D=M
    @n
    M=D             // n = k (counter)
(MULLOOP)
    @n
    D=M
    @MULDONE
    D;JEQ           // if n == 0, done
    @32
    D=A
    @start
    M=M+D           // start = start + 32
    @n
    M=M-1
    @MULLOOP
    0;JMP
(MULDONE)

// ---------- Setup 2: words = (k mod 4) + 1  (one word = 16 pixels) ----------
    @k
    D=M
    @m
    M=D             // m = k
(MODLOOP)
    @4
    D=A
    @m
    D=M-D           // D = m - 4
    @MODDONE
    D;JLT           // if m < 4, m is k mod 4
    @m
    M=D             // m = m - 4
    @MODLOOP
    0;JMP
(MODDONE)
    @m
    D=M+1
    @words
    M=D             // words = (k mod 4) + 1

// ---------- Main loop: check the keyboard ----------
(LOOP)
    @color
    M=0             // assume no key: white (0)
    @KBD
    D=M
    @DRAW
    D;JEQ           // no key pressed -> draw white
    @color
    M=-1            // key pressed -> black (-1 = all 16 bits on)

// ---------- Paint the box with 'color' ----------
(DRAW)
    @start
    D=M
    @row
    M=D             // row = address of the first word of the top row
    @20
    D=A
    @rows
    M=D             // rows left = 20
(ROWLOOP)
    @row
    D=M
    @p
    M=D             // p = start of this row
    @words
    D=M
    @w
    M=D             // w = words left in this row
(WORDLOOP)
    @color
    D=M
    @p
    A=M
    M=D             // RAM[p] = color
    @p
    M=M+1           // next word to the right
    @w
    MD=M-1
    @WORDLOOP
    D;JGT           // more words in this row?
    @32
    D=A
    @row
    M=M+D           // next screen row = row + 32
    @rows
    MD=M-1
    @ROWLOOP
    D;JGT           // more rows?
    @LOOP
    0;JMP           // go back and check the keyboard again
