# SIC/XE Assembler

A two-pass SIC/XE assembler written in Python for our Computer Structures group project.

## Current Progress

### Pass 1

Pass 1 is currently functional for `basic.txt`.

The assembler currently:

- Reads SIC/XE assembly code from a text file
- Processes the source file line by line
- Ignores comments when parsing instructions
- Identifies labels, opcodes, and operands
- Uses an opcode table (OPTAB) to store instruction formats and machine opcodes
- Uses a location counter (LOCCTR) to calculate instruction addresses
- Handles Format 2 and Format 3 instructions used in `basic.txt`
- Recognizes and processes the `RESW` assembler directive
- Builds a symbol table (SYMTAB) containing labels and their addresses
- Generates an intermediate file containing the LOCCTR, label, opcode, and operand for each statement

Current SYMTAB output for `basic.txt`:

```text
ADDLP -> 0009
ALPHA -> 0019
BETA  -> 0145
GAMMA -> 0271
```

### Next Steps

- Begin Pass 2 using the intermediate file and SYMTAB
- Generate object code for instructions
- Implement SIC/XE addressing modes
- Add support for additional assembler directives such as `WORD`, `BYTE`, and `RESB`
- Improve parsing to support the additional provided test programs
- Add error handling for invalid opcodes and duplicate symbols

## Project Structure

```text
Assembler/
├── assembler.py
├── input/
│   ├── basic.txt
│   ├── control_section.txt
│   ├── functions.txt
│   ├── literals.txt
│   ├── macros.txt
│   └── prog_blocks.txt
├── output/
│   └── intermediate.txt
└── README.md
```

## Development Status

The assembler is currently being developed and tested using `basic.txt`. Pass 1 works for this test program, but additional parsing and directive support will be needed before the assembler can process all provided input files.

Pass 2 development is the next major stage of the project.