# Five-minute demonstration guide

## Before the demo (do this the day before and again 10 minutes before)

```powershell
cd C:\Users\Drew\Downloads\Assembler
python --version                               # should print Python 3.13.x
python -m unittest discover -s tests           # should end with "OK"
python assembler.py --all                      # should print "6 of 6 file(s) assembled successfully"
```

In VS Code, open these files in tabs so you can switch quickly:
`output/basic_intermediate.txt`, `output/functions_listing.txt`, `output/functions_object.txt`,
`output/control_section_object.txt`, `output/macros_listing.txt`.

macros.txt will show two warnings in the terminal about the literal pool. That is expected (see step 5).

---

## The demo (about 5 minutes)

### 1. Run everything (30 seconds)

```powershell
python assembler.py --all
```

Say: "One command assembles all six sample programs. For each file the assembler runs a macro
processor, then Pass 1, then Pass 2, and writes a listing, an object program and a Pass 1
intermediate file to the output folder. Nothing is hardcoded; the professor's unseen files go
through the same code."

### 2. Pass 1 on basic.txt (45 seconds)

Open `output/basic_intermediate.txt`.

Say:
- "Pass 1 calculates the location of every statement and builds the symbol table."
- "There's no START, so LOCCTR starts at 0. LDS, LDT and LDX are format 3, so 3 bytes each.
  ADDR and COMPR are format 2, so 2 bytes each."
- "ALPHA RESW 100 reserves 300 bytes (decimal), which is 12C hex, so BETA is at 0019 + 012C = 0145."
- "SYMTAB maps each label to its address. Pass 2 uses it to find target addresses."

### 3. Pass 2 on functions.txt (90 seconds)

Open `output/functions_listing.txt`.

Explain these lines:

| Line | What to say |
|---|---|
| `0000 FIRST STL RETADR 17202D` | "STL's opcode is 14. Simple addressing gives n=1, i=1, so the first byte is 14+3 = 17. The target RETADR is 0030 and PC is the next instruction, 0003, so disp = 0030 - 0003 = 02D. That fits in -2048 to 2047, so p=1 and xbpe = 0010 = 2. Result: 17 2 02D." |
| `1049 COMPR A,S A004` | "Format 2: opcode A0, register A = 0, register S = 4." |
| `0003 LDB #LENGTH 69202D` | "# is immediate: n=0, i=1, so 68+1 = 69." |
| `104E STCH BUFFER,X 57C003` | "PC-relative would be 0036 - 1051, which is too far back. BASE LENGTH says B = 0033, so we use base-relative: disp = 0036 - 0033 = 3, with x=1 and b=1, so xbpe = 1100 = C." |
| `0006 CLOOP +JSUB RDREC 4B101036` | "+ means format 4: e=1 and the full 20-bit address 01036. Because that address must change if the program is loaded somewhere else, it gets a modification record." |
| `0017 J CLOOP 3F2FEC` | "A backward jump: disp = 0006 - 001A = -20, stored in 12-bit two's complement as FEC." |

### 4. The object program (45 seconds)

Open `output/functions_object.txt`.

Say:
- "H: the program name COPY, starting address 000000, length 001077 bytes."
- "T: text records hold the object code. Each has a starting address and a length in bytes
  (1D = 29). A record holds at most 30 bytes. A new one starts after RESW/RESB because there's
  a gap in memory."
- "M^000007^05: the loader must add the load address to 5 half-bytes starting at address 000007.
  That's the address field of the +JSUB at 0006."
- "E^000000: execution starts at FIRST."
- "This matches Figure 2.8 in the textbook exactly, and the automated tests check that."

If time allows, open `output/control_section_object.txt`:
"Each control section gets its own H...E. D lists the symbols this section exports, R lists
the ones it imports. M^000028^06^+BUFEND and M^000028^06^-BUFFER mean the loader computes
BUFEND - BUFFER for the WORD in RDREC. This matches textbook Figure 2.17."

### 5. Macros (45 seconds)

Open `output/macros_listing.txt`.

Say: "The macro processor runs before Pass 1. It stores RDBUFF and WRBUFF, and each call is
expanded with the arguments substituted. Line 37 is the call, and lines 37.1 to 37.13 are the
generated statements. &INDEV became F1, so `TD =X'&INDEV'` became `TD =X'F1'`. `JEQ *-3` jumps
back to the TD three bytes earlier."

Then point at the `*  =X'F1'` lines just before `RETADR RESW 1`:
"macros.txt has no LTORG, so by the SIC/XE rules the literals go at END, after the 4096-byte
buffer. That's address 106D, too far for PC-relative, and there's no BASE. The assembler
detects that, places the literals before the first RESW (where the textbook puts LTORG), and
prints a warning in the terminal because this isn't standard behavior. Programs that assemble the normal way
are never changed by this."

### 6. Tests (15 seconds, optional)

```powershell
python -m unittest discover -s tests -v
```

"54 tests. They compare four programs to the textbook figures and also check every
instruction format, addressing mode and error message."

---

## Counting lines of Python code

```powershell
(Get-Content assembler.py).Count
(Get-Content assembler.py | Where-Object { $_.Trim() -ne "" -and -not $_.Trim().StartsWith("#") }).Count
```

The first command counts all lines (about 1,710). The second leaves out blank lines and `#`
comment lines (about 1,370). The tests are a separate file,
`tests/test_assembler.py` (about 600 lines).

---

## Questions the professor might ask

**Why two passes?**
Forward references. `STL RETADR` is on the first line, but RETADR isn't defined until later.
Pass 1 finds every symbol's address, and then Pass 2 can compute every displacement.

**How do you choose between PC-relative and base-relative?**
PC-relative first: disp = TA - (LOC + 3), if it's between -2048 and 2047. Otherwise base-relative:
disp = TA - B, if it's between 0 and 4095 and a BASE directive is in effect. Otherwise it's an
error telling the programmer to use format 4. The assembler doesn't load register B itself.
BASE only tells the assembler what the programmer put in B with LDB.

**Why does `+LDT #4096` have no modification record but `+JSUB RDREC` does?**
4096 is a constant and stays the same wherever the program is loaded. RDREC is an address inside
the program, so it is relocatable. The same is true for `#MAXLEN`: MAXLEN = BUFEND - BUFFER, and
the difference of two relocatable symbols is absolute.

**How are negative displacements stored?**
As 12-bit two's complement: `displacement & 0xFFF`. -20 becomes FEC.

**What does LTORG do?**
It places all literals used since the last pool at the current location. Without it, they go at
END. Each literal is stored once per pool even if it's used several times.

**How do program blocks work?**
Each USE block has its own location counter. After Pass 1, the blocks are placed one after
another (default, then CDATA, then CBLKS), and each symbol's final address = block start +
offset within the block. The listing shows block-relative addresses, like Figure 2.12.

**How do control sections work?**
Each CSECT is assembled like a separate program, with its own SYMTAB and location counter starting
at 0. References to other sections must be declared with EXTREF, must use format 4 (or WORD), and
get a 0 in the address field plus an M record naming the symbol. The loader fills them in.

**How are macro labels kept unique?**
A label written as $LOOP in a macro body becomes $AALOOP in the first expansion, $ABLOOP in
the second, and so on, like the textbook.

**What happens with an error?**
The error message includes the line number (for example `Line 37.5`, the 5th statement of the macro
called on line 37). It also appears under that line in the listing. No object program is written.

**What isn't supported?**
Multiplication/division in expressions, forward references in EQU/ORG, SIC compatibility mode,
floating-point constants, and conditional macro expansion. These are listed in the README.
