# SIC/XE Assembler

This is our group project for CSCI-C 335 Computer Structures. It is a two-pass assembler written in Python. It reads a SIC/XE assembly program from a text file and creates the listing and the object program.

## Requirements

- Python 3 (we used Python 3.13 on Windows)
- Nothing else needs to be installed

## How to Run

Open a terminal in the project folder.

To use the window:

```
python assembler_gui.py
```

Click a file in the list and click Assemble. Use Browse to pick a file that is not in the list. Export All saves the source file, the listing, and the object program to a folder.

To run one file from the terminal:

```
python assembler.py input/basic.txt
```

To run all of the files in the input folder:

```
python assembler.py --all
```

To run the tests:

```
python -m unittest discover -s tests
```

## Output

The files are saved in the output folder. For basic.txt they are:

- `basic_intermediate.txt` - the locations and symbol table from pass 1
- `basic_listing.txt` - the source program with the locations and object codes
- `basic_object.txt` - the object program

If the program has an error, it is shown in the listing under that line and the object program is not created.

## How It Works

1. Macros are expanded first.
2. Pass 1 finds the location of each line and builds the symbol table (SYMTAB).
3. Pass 2 uses the opcode table (OPTAB) and SYMTAB to create the object code. For format 3 it tries PC relative first, then base relative.
4. The object program is created with the H, D, R, T, M, and E records.

It supports instruction formats 1 to 4, literals, program blocks, control sections, and macros.

## Notes

- macros.txt has no LTORG, so its literals would normally go at END. That is after the 4096 byte buffer, which is too far for the format 3 TD, RD, and WD instructions to reach, and there is no BASE. Because of this, the assembler puts the literals before the first RESW (RETADR) instead. This makes RETADR, LENGTH, and BUFFER 2 bytes higher than if the literals were at END.
- The assembler only does this when a program has no LTORG and does not work with the literals at END. All other programs use the normal rules.
- `ADD =X'100'` uses a literal and `ADD X'100'` uses the address 100 in hex.
- If a hex literal or BYTE has an odd number of digits, a 0 is added to the front, so `=X'100'` becomes `=X'0100'`.
- Expressions can only use + and -.
