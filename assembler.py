# SIC/XE Assembler
# CSCI-C 335 Computer Structures
# Drew White and Rifaya Riazuddeen
# Run one file: python assembler.py input/basic.txt
# Run all files: python assembler.py --all

import os
import sys


# TABLES

# OPTAB dictionary containing the opcode and format of each SIC/XE instruction
# Format 2 instructions also have "operands" so we know if they use registers or a number
OPTAB = {
    "ADD":    {"format": "3/4", "Opcode": "18"},
    "ADDF":   {"format": "3/4", "Opcode": "58"},
    "ADDR":   {"format": "2",   "Opcode": "90", "operands": "r1,r2"},
    "AND":    {"format": "3/4", "Opcode": "40"},
    "CLEAR":  {"format": "2",   "Opcode": "B4", "operands": "r1"},
    "COMP":   {"format": "3/4", "Opcode": "28"},
    "COMPF":  {"format": "3/4", "Opcode": "88"},
    "COMPR":  {"format": "2",   "Opcode": "A0", "operands": "r1,r2"},
    "DIV":    {"format": "3/4", "Opcode": "24"},
    "DIVF":   {"format": "3/4", "Opcode": "64"},
    "DIVR":   {"format": "2",   "Opcode": "9C", "operands": "r1,r2"},
    "FIX":    {"format": "1",   "Opcode": "C4"},
    "FLOAT":  {"format": "1",   "Opcode": "C0"},
    "HIO":    {"format": "1",   "Opcode": "F4"},
    "J":      {"format": "3/4", "Opcode": "3C"},
    "JEQ":    {"format": "3/4", "Opcode": "30"},
    "JGT":    {"format": "3/4", "Opcode": "34"},
    "JLT":    {"format": "3/4", "Opcode": "38"},
    "JSUB":   {"format": "3/4", "Opcode": "48"},
    "LDA":    {"format": "3/4", "Opcode": "00"},
    "LDB":    {"format": "3/4", "Opcode": "68"},
    "LDCH":   {"format": "3/4", "Opcode": "50"},
    "LDF":    {"format": "3/4", "Opcode": "70"},
    "LDL":    {"format": "3/4", "Opcode": "08"},
    "LDS":    {"format": "3/4", "Opcode": "6C"},
    "LDT":    {"format": "3/4", "Opcode": "74"},
    "LDX":    {"format": "3/4", "Opcode": "04"},
    "LPS":    {"format": "3/4", "Opcode": "D0"},
    "MUL":    {"format": "3/4", "Opcode": "20"},
    "MULF":   {"format": "3/4", "Opcode": "60"},
    "MULR":   {"format": "2",   "Opcode": "98", "operands": "r1,r2"},
    "NORM":   {"format": "1",   "Opcode": "C8"},
    "OR":     {"format": "3/4", "Opcode": "44"},
    "RD":     {"format": "3/4", "Opcode": "D8"},
    "RMO":    {"format": "2",   "Opcode": "AC", "operands": "r1,r2"},
    "RSUB":   {"format": "3/4", "Opcode": "4C", "operands": "none"},
    "SHIFTL": {"format": "2",   "Opcode": "A4", "operands": "r1,n"},
    "SHIFTR": {"format": "2",   "Opcode": "A8", "operands": "r1,n"},
    "SIO":    {"format": "1",   "Opcode": "F0"},
    "SSK":    {"format": "3/4", "Opcode": "EC"},
    "STA":    {"format": "3/4", "Opcode": "0C"},
    "STB":    {"format": "3/4", "Opcode": "78"},
    "STCH":   {"format": "3/4", "Opcode": "54"},
    "STF":    {"format": "3/4", "Opcode": "80"},
    "STI":    {"format": "3/4", "Opcode": "D4"},
    "STL":    {"format": "3/4", "Opcode": "14"},
    "STS":    {"format": "3/4", "Opcode": "7C"},
    "STSW":   {"format": "3/4", "Opcode": "E8"},
    "STT":    {"format": "3/4", "Opcode": "84"},
    "STX":    {"format": "3/4", "Opcode": "10"},
    "SUB":    {"format": "3/4", "Opcode": "1C"},
    "SUBF":   {"format": "3/4", "Opcode": "5C"},
    "SUBR":   {"format": "2",   "Opcode": "94", "operands": "r1,r2"},
    "SVC":    {"format": "2",   "Opcode": "B0", "operands": "n"},
    "TD":     {"format": "3/4", "Opcode": "E0"},
    "TIO":    {"format": "1",   "Opcode": "F8"},
    "TIX":    {"format": "3/4", "Opcode": "2C"},
    "TIXR":   {"format": "2",   "Opcode": "B8", "operands": "r1"},
    "WD":     {"format": "3/4", "Opcode": "DC"},
}

# Register numbers
REGISTERS = {
    "A": 0,
    "X": 1,
    "L": 2,
    "B": 3,
    "S": 4,
    "T": 5,
    "F": 6,
    "PC": 8,
    "SW": 9,
}

# Assembler directives
DIRECTIVES = [
    "START", "END", "BYTE", "WORD", "RESB", "RESW", "BASE", "NOBASE", "EQU",
    "ORG", "LTORG", "USE", "CSECT", "EXTDEF", "EXTREF", "MACRO", "MEND",
]

# These directives do not show a location in the listing
NO_LOCATION_DIRECTIVES = ["END", "BASE", "NOBASE", "LTORG", "EXTDEF", "EXTREF"]

DEFAULT_BLOCK_NAME = "(default)"
MAX_TEXT_RECORD_BYTES = 30 # Max bytes in one T record
PC_RELATIVE_MIN = -2048
PC_RELATIVE_MAX = 2047
BASE_RELATIVE_MAX = 4095
FORMAT_4_MAX_ADDRESS = 0xFFFFF
MAX_MACRO_NESTING = 20

# The six sample files
SAMPLE_PROGRAMS = [
    "basic.txt", "functions.txt", "literals.txt",
    "prog_blocks.txt", "control_section.txt", "macros.txt",
]


# ERRORS

# Used when a line cannot be assembled
class AssemblerError(Exception):
    pass


# Save an error with its line number
def report_error(statement, message, errors):
    statement["errors"].append(message)
    full_message = f"Line {statement['display_line']}: {message}"
    if statement["macro_name"] != "":
        full_message += f" (in expansion of macro {statement['macro_name']})"
    errors.append(full_message)


# Save a warning with its line number
def report_warning(statement, message, warnings):
    statement["warnings"].append(message)
    if statement["display_line"] == "":
        warnings.append(message)
    else:
        warnings.append(f"Line {statement['display_line']}: {message}")


# READING THE SOURCE LINES

# Dictionary that holds the information for one line
def new_statement(line_number, source_text):
    return {
        "line_number": line_number,
        "display_line": str(line_number),
        "source": source_text,
        "kind": "instruction", # blank, comment, instruction, macro_definition, macro_call or literal
        "label": "",
        "operation": "",
        "extended": False, # True if the opcode starts with '+'
        "operand": "",
        "comment": "",
        "parse_error": "",
        "macro_name": "",
        "section": None,
        "block": None,
        "location": None,
        "address": None, # Final address after the blocks are put together
        "show_location": True,
        "size": 0,
        "object_code": "",
        "literal": None,
        "errors": [],
        "warnings": [],
    }


# Split a line by spaces and tabs, but keep quotes like C'EOF' together
def split_into_tokens(text):
    tokens = []
    position = 0
    while position < len(text):
        if text[position] in " \t":
            position += 1
            continue
        start = position
        inside_quotes = False
        while position < len(text):
            character = text[position]
            if character == "'":
                inside_quotes = not inside_quotes
            elif character in " \t" and not inside_quotes:
                break
            position += 1
        tokens.append((text[start:position], start))
    return tokens


# Split the operand by commas
def split_operand_list(text):
    if text.strip() == "":
        return []
    parts = []
    current_part = ""
    inside_quotes = False
    for character in text:
        if character == "'":
            inside_quotes = not inside_quotes
        if character == "," and not inside_quotes:
            parts.append(current_part.strip())
            current_part = ""
        else:
            current_part += character
    parts.append(current_part.strip())
    return parts


# Check if a word is an instruction, directive, or macro
def is_operation_name(word, macro_names):
    name = word.upper()
    if name.startswith("+"):
        name = name[1:]
    return name in OPTAB or name in DIRECTIVES or name in macro_names


# Check if an opcode needs an operand
def operand_usage(operation, macro_names):
    if operation in OPTAB:
        if OPTAB[operation]["format"] == "1":
            return "none"
        if OPTAB[operation].get("operands") == "none":
            return "none"
        return "required"
    if operation in ["LTORG", "NOBASE", "CSECT", "MEND"]:
        return "none"
    if operation in DIRECTIVES:
        if operation in ["START", "END", "USE", "ORG", "MACRO"]:
            return "optional"
        return "required"
    return "optional"


# Check if a label name is valid
def is_valid_symbol(name):
    if name == "":
        return False
    if not (name[0].isalpha() or name[0] == "$"):
        return False
    for character in name:
        if not (character.isalnum() or character in "$_"):
            return False
    return True


# Split a line into label, opcode, operand, and comment
def parse_line(line_text, line_number, macro_names):
    statement = new_statement(line_number, line_text)
    stripped_line = line_text.strip()

    # Empty line
    if stripped_line == "":
        statement["kind"] = "blank"
        return statement

    # Comment line
    if stripped_line.startswith("."):
        statement["kind"] = "comment"
        statement["comment"] = stripped_line.replace("\t", " ")
        return statement

    tokens = split_into_tokens(line_text)
    token_index = 0

    # Get the label
    starts_in_column_one = line_text[0] not in " \t"
    has_label = False
    if starts_in_column_one:
        if len(tokens) > 1 and tokens[1][0].upper() == "MACRO":
            has_label = True
        elif is_operation_name(tokens[0][0], macro_names):
            has_label = False
        else:
            has_label = True
    if has_label:
        statement["label"] = tokens[0][0]
        token_index = 1

    # Get the opcode
    if token_index >= len(tokens) or tokens[token_index][0].startswith("."):
        statement["parse_error"] = "Missing operation (instruction or directive)"
        return statement
    operation_word = tokens[token_index][0].upper()
    token_index += 1
    if operation_word.startswith("+"):
        statement["extended"] = True # '+' means format 4
        operation_word = operation_word[1:]
    statement["operation"] = operation_word

    # Get the operand
    usage = operand_usage(operation_word, macro_names)
    if usage != "none" and token_index < len(tokens):
        next_word = tokens[token_index][0]
        if not next_word.startswith("."):
            operand = next_word
            token_index += 1
            # Handle a space after the comma, like "BUFFER, X"
            while operand.endswith(",") and token_index < len(tokens):
                operand += tokens[token_index][0]
                token_index += 1
            statement["operand"] = operand

    # The rest of the line is the comment
    if token_index < len(tokens):
        comment_start = tokens[token_index][1]
        statement["comment"] = line_text[comment_start:].strip().replace("\t", " ")

    return statement


# Read the input file into a list of lines
def read_source_file(input_path):
    with open(input_path, "rb") as source_file:
        source_bytes = source_file.read()
    # Some text editors save files as UTF-16 or add a marker to the front
    if source_bytes.startswith(b"\xff\xfe") or source_bytes.startswith(b"\xfe\xff"):
        text = source_bytes.decode("utf-16", errors="replace")
    else:
        text = source_bytes.decode("utf-8-sig", errors="replace")
    return text.splitlines()


# MACROS

# Get the parameters of a macro
def parse_macro_parameters(statement):
    parameters = []
    defaults = {}
    for parameter in split_operand_list(statement["operand"]):
        default_value = None
        if "=" in parameter:
            equals_position = parameter.index("=")
            default_value = parameter[equals_position + 1:]
            parameter = parameter[:equals_position]
        if not parameter.startswith("&") or not is_valid_symbol(parameter[1:]):
            raise AssemblerError(f"Invalid macro parameter '{parameter}' "
                                 "(parameters must look like &NAME)")
        if parameter in parameters:
            raise AssemblerError(f"Macro parameter '{parameter}' is listed twice")
        parameters.append(parameter)
        if default_value is not None:
            defaults[parameter] = default_value
    return parameters, defaults


# Find every &NAME in a line
def find_parameter_references(text):
    references = []
    position = 0
    while position < len(text):
        if text[position] == "&":
            end = position + 1
            while end < len(text) and (text[end].isalnum() or text[end] == "_"):
                end += 1
            references.append(text[position:end])
            position = end
        else:
            position += 1
    return references


# Save the lines between MACRO and MEND
def read_macro_definition(header, raw_lines, line_index, macro_state, output, errors):
    MACROTAB = macro_state["MACROTAB"]
    header["kind"] = "macro_definition"
    output.append(header)

    macro_name = header["label"].upper()
    parameters = []
    defaults = {}
    if macro_name == "":
        report_error(header, "MACRO requires a macro name in the label column", errors)
    elif macro_name in OPTAB or macro_name in DIRECTIVES:
        report_error(header, f"Macro name '{macro_name}' is already an instruction or directive", errors)
    try:
        parameters, defaults = parse_macro_parameters(header)
    except AssemblerError as error:
        report_error(header, str(error), errors)

    body = []
    found_mend = False
    while line_index < len(raw_lines):
        line_text = raw_lines[line_index]
        line_index += 1
        body_statement = parse_line(line_text, line_index, MACROTAB)
        original_kind = body_statement["kind"]
        body_statement["kind"] = "macro_definition"
        output.append(body_statement)

        if original_kind != "instruction":
            continue # Skip comments inside the macro
        if body_statement["operation"] == "MEND":
            found_mend = True
            break
        if body_statement["operation"] == "MACRO":
            report_error(body_statement, "Nested macro definitions are not supported", errors)
            continue
        for reference in find_parameter_references(line_text):
            # X&ID1 is allowed when &ID is a parameter, it becomes XA1
            is_parameter = False
            for parameter in parameters:
                if reference.startswith(parameter):
                    is_parameter = True
            if not is_parameter:
                report_error(body_statement, f"'{reference}' is not a parameter of macro {macro_name}", errors)
        body.append(line_text)

    if not found_mend:
        report_error(header, f"Macro {macro_name} has no matching MEND", errors)
    if macro_name != "":
        if macro_name in MACROTAB:
            report_error(header, f"Macro {macro_name} is defined more than once", errors)
        MACROTAB[macro_name] = {
            "parameters": parameters,
            "defaults": defaults,
            "body": body,
            "line_number": header["line_number"],
        }
    return line_index


# Match the arguments in the call to the macro parameters
def match_macro_arguments(macro_name, definition, operand_text):
    parameters = definition["parameters"]
    argument_values = {}
    positional_parameters = []
    for parameter in parameters:
        if parameter not in definition["defaults"]:
            positional_parameters.append(parameter)

    positional_index = 0
    for argument in split_operand_list(operand_text):
        keyword_name = ""
        if "=" in argument and not argument.startswith("="):
            keyword_name = argument[:argument.index("=")]
            if not keyword_name.startswith("&"):
                keyword_name = "&" + keyword_name
        if keyword_name in parameters:
            argument_values[keyword_name] = argument[argument.index("=") + 1:]
        else:
            if positional_index >= len(positional_parameters):
                raise AssemblerError(f"Too many arguments for macro {macro_name} "
                                     f"(expected {len(positional_parameters)})")
            argument_values[positional_parameters[positional_index]] = argument
            positional_index += 1

    for parameter in parameters:
        if parameter not in argument_values:
            if parameter in definition["defaults"]:
                argument_values[parameter] = definition["defaults"][parameter]
            else:
                argument_values[parameter] = "" # Arguments can be left off the end
    return argument_values


# 1 is AA, 2 is AB, and so on
def make_unique_label_prefix(expansion_number):
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    first_letter = letters[((expansion_number - 1) // 26) % 26]
    second_letter = letters[(expansion_number - 1) % 26]
    return first_letter + second_letter


# Replace a macro call with the lines from the macro
def expand_macro_call(call_statement, macro_state, output, errors, depth):
    MACROTAB = macro_state["MACROTAB"]
    call_statement["kind"] = "macro_call"
    output.append(call_statement)
    macro_name = call_statement["operation"]
    definition = MACROTAB[macro_name]

    if depth > MAX_MACRO_NESTING:
        report_error(call_statement, f"Macro calls nested more than {MAX_MACRO_NESTING} deep", errors)
        return
    if call_statement["extended"]:
        report_error(call_statement, "'+' cannot be used with a macro name", errors)
        return
    try:
        argument_values = match_macro_arguments(macro_name, definition, call_statement["operand"])
    except AssemblerError as error:
        report_error(call_statement, "Invalid macro arguments: " + str(error), errors)
        return

    # Change $LOOP to $AALOOP, $ABLOOP, etc. so the labels are not duplicated
    macro_state["expansion_count"] += 1
    unique_prefix = make_unique_label_prefix(macro_state["expansion_count"])

    # Replace the longer names first so &BUF does not mess up &BUFADR
    parameter_names = sorted(argument_values.keys(), key=len, reverse=True)

    body_line_number = 0
    for body_text in definition["body"]:
        body_line_number += 1
        expanded_text = body_text
        for parameter in parameter_names:
            # &ID->1 joins the argument and the 1
            expanded_text = expanded_text.replace(parameter + "->", argument_values[parameter])
            expanded_text = expanded_text.replace(parameter, argument_values[parameter])
        expanded_text = expanded_text.replace("$", "$" + unique_prefix)

        expanded_statement = parse_line(expanded_text, call_statement["line_number"], MACROTAB)
        expanded_statement["display_line"] = f"{call_statement['display_line']}.{body_line_number}"
        expanded_statement["macro_name"] = macro_name

        if expanded_statement["kind"] == "instruction" and expanded_statement["operation"] in MACROTAB:
            expand_macro_call(expanded_statement, macro_state, output, errors, depth + 1)
        else:
            output.append(expanded_statement)


# Go through the file and expand all of the macros
def expand_macros(raw_lines, errors):
    macro_state = {"MACROTAB": {}, "expansion_count": 0}
    expanded_statements = []
    line_index = 0
    while line_index < len(raw_lines):
        line_number = line_index + 1
        statement = parse_line(raw_lines[line_index], line_number, macro_state["MACROTAB"])
        line_index += 1

        if statement["kind"] != "instruction":
            expanded_statements.append(statement)
        elif statement["operation"] == "MACRO":
            line_index = read_macro_definition(statement, raw_lines, line_index,
                                               macro_state, expanded_statements, errors)
        elif statement["operation"] == "MEND":
            statement["kind"] = "macro_definition"
            report_error(statement, "MEND without a matching MACRO", errors)
            expanded_statements.append(statement)
        elif statement["operation"] in macro_state["MACROTAB"]:
            expand_macro_call(statement, macro_state, expanded_statements, errors, 1)
        else:
            expanded_statements.append(statement)
    return expanded_statements


# CONSTANTS, LITERALS, AND EXPRESSIONS

# Convert C'EOF' to 454F46 and X'F1' to F1
def byte_constant_to_hex(constant):
    if len(constant) < 3 or constant[1] != "'" or constant[-1] != "'":
        raise AssemblerError(f"Invalid constant '{constant}' (expected C'...' or X'...')")
    constant_type = constant[0].upper()
    content = constant[2:-1]

    if constant_type == "C":
        if content == "":
            raise AssemblerError("Character constant C'' is empty")
        hex_digits = ""
        for character in content:
            if ord(character) > 255:
                raise AssemblerError(f"Character '{character}' cannot be stored in one byte")
            hex_digits += format(ord(character), "02X") # Convert each character to its ASCII code in hex
        return hex_digits

    if constant_type == "X":
        if content == "":
            raise AssemblerError("Hexadecimal constant X'' is empty")
        for character in content:
            if character.upper() not in "0123456789ABCDEF":
                raise AssemblerError(f"Invalid hexadecimal digit '{character}' in {constant}")
        if len(content) % 2 != 0:
            raise AssemblerError(f"{constant} has an odd number of hex digits (must fill whole bytes)")
        return content.upper()

    raise AssemblerError(f"Invalid constant '{constant}' (expected C'...' or X'...')")


# Add a 0 if there is an odd number of hex digits, so X'100' is X'0100'
def pad_odd_hex_digits(constant):
    if constant[:2].upper() == "X'" and constant.endswith("'"):
        digits = constant[2:-1]
        if len(digits) % 2 != 0:
            return "X'0" + digits + "'"
    return constant


# Convert a literal to hex
def literal_to_hex(literal):
    constant = literal[1:]
    if constant.startswith("-") and constant[1:].isdigit():
        value = int(constant)
        if value < -0x800000:
            raise AssemblerError(f"Literal {literal} does not fit in one word")
        return format(value & 0xFFFFFF, "06X")
    if constant.isdigit():
        value = int(constant)
        if value > 0xFFFFFF:
            raise AssemblerError(f"Literal {literal} does not fit in one word")
        return format(value, "06X")
    return byte_constant_to_hex(constant)


# Split BUFEND-BUFFER into its terms
def split_expression_terms(expression):
    terms = []
    current_sign = "+"
    current_term = ""
    sign_seen = False
    for character in expression:
        if character in "+-":
            if current_term.strip() == "":
                if len(terms) == 0 and not sign_seen:
                    current_sign = character # Handles a sign at the front like -5
                    sign_seen = True
                else:
                    raise AssemblerError(f"Invalid expression '{expression}'")
            else:
                terms.append((current_sign, current_term.strip()))
                current_sign = character
                current_term = ""
        else:
            current_term += character
    if current_term.strip() == "":
        raise AssemblerError(f"Invalid expression '{expression}'")
    terms.append((current_sign, current_term.strip()))
    return terms


# Find a symbol in the SYMTAB
def look_up_symbol(name, section, pass_number):
    SYMTAB = section["SYMTAB"]
    if name in SYMTAB:
        entry = SYMTAB[name]
        if entry["block"] is None:
            return entry["value"], "absolute", None
        if pass_number == 1:
            return entry["value"], "relative", entry["block"]
        block = section["block_list"][entry["block"]]
        return entry["value"] + block["offset"], "relative", entry["block"]
    if name in section["EXTREF"]:
        return 0, "external", None
    if pass_number == 1:
        raise AssemblerError(f"Symbol '{name}' is undefined or defined later "
                             "(forward references are not allowed here)")
    raise AssemblerError(f"Undefined symbol '{name}'")


# Calculate the value of an operand like BUFEND-BUFFER or *-3
def evaluate_expression(expression, section, pass_number, current_location, current_block):
    result = {"value": 0, "relative_terms": {}, "external_terms": []}
    for sign, term in split_expression_terms(expression):
        if term == "*":
            # * is the current location
            term_value = current_location
            term_kind = "relative"
            term_block = current_block
        elif term.isdigit():
            term_value = int(term)
            term_kind = "absolute"
            term_block = None
        elif is_valid_symbol(term):
            term_value, term_kind, term_block = look_up_symbol(term, section, pass_number)
        elif term[:2].upper() == "X'":
            # X'100' without '=' is just a number written in hex
            digits = pad_odd_hex_digits(term)
            term_value = int(byte_constant_to_hex(digits), 16)
            term_kind = "absolute"
            term_block = None
        elif term[:2].upper() == "C'":
            raise AssemblerError(f"Constant {term} needs '=' in front to be a literal (={term})")
        else:
            raise AssemblerError(f"Invalid term '{term}' in expression '{expression}' "
                                 "(only + and - are supported)")

        if sign == "+":
            result["value"] += term_value
            count_change = 1
        else:
            result["value"] -= term_value
            count_change = -1

        if term_kind == "relative":
            previous_count = result["relative_terms"].get(term_block, 0)
            result["relative_terms"][term_block] = previous_count + count_change
        elif term_kind == "external":
            result["external_terms"].append((sign, term))
    return result


# Check if the value is absolute or relative
def classify_expression(result, pass_number, expression):
    if pass_number == 1:
        leftover_blocks = []
        for block_number in result["relative_terms"]:
            if result["relative_terms"][block_number] != 0:
                leftover_blocks.append(block_number)
        if len(leftover_blocks) == 0:
            return "absolute", None
        only_block = leftover_blocks[0]
        if len(leftover_blocks) == 1 and result["relative_terms"][only_block] == 1:
            return "relative", only_block
        raise AssemblerError(f"Expression '{expression}' is not a valid absolute or "
                             "relocatable value (or mixes program blocks)")

    total_count = 0
    last_block = None
    for block_number in result["relative_terms"]:
        total_count += result["relative_terms"][block_number]
        if result["relative_terms"][block_number] != 0:
            last_block = block_number
    if total_count == 0:
        return "absolute", None
    if total_count == 1:
        return "relative", last_block
    raise AssemblerError(f"Expression '{expression}' is not a valid absolute or relocatable value")


# PASS 1 HELPER FUNCTIONS

# Dictionary that holds the information for one control section
def new_section(name, start_address):
    section = {
        "name": name,
        "start_address": start_address,
        "SYMTAB": {},
        "LITTAB": [],
        "pending_literals": {}, # Literals waiting for LTORG or END
        "blocks": {},
        "block_list": [],
        "current_block": None,
        "saved_org_location": None,
        "EXTDEF": [],
        "EXTREF": [],
        "statements": [],
        "modification_records": [],
        "length": 0,
        "end_address": None,
    }
    section["current_block"] = get_or_create_block(section, DEFAULT_BLOCK_NAME)
    return section


# Get a program block, or make it if it is new
def get_or_create_block(section, block_name):
    if block_name not in section["blocks"]:
        block_number = len(section["block_list"])
        if block_number == 0:
            first_location = section["start_address"]
        else:
            first_location = 0
        block = {
            "name": block_name,
            "number": block_number,
            "location_counter": first_location,
            "first_location": first_location,
            "highest_location": first_location,
            "length": 0,
            "address": 0,
            "offset": 0,
        }
        section["blocks"][block_name] = block
        section["block_list"].append(block)
    return section["blocks"][block_name]


# Add the size to the location counter
def advance_location_counter(section, size):
    block = section["current_block"]
    block["location_counter"] += size
    if block["location_counter"] > block["highest_location"]:
        block["highest_location"] = block["location_counter"]


# Add a label to the SYMTAB
def define_symbol(section, name, value, block_number, statement, errors):
    if not is_valid_symbol(name):
        report_error(statement, f"Invalid symbol name '{name}'", errors)
        return
    if name in section["SYMTAB"]:
        first_line = section["SYMTAB"][name]["line"]
        report_error(statement, f"Duplicate symbol '{name}' (first defined on line {first_line})", errors)
        return
    if name in section["EXTREF"]:
        report_error(statement, f"Symbol '{name}' is declared in EXTREF and cannot also be defined here", errors)
        return
    section["SYMTAB"][name] = {"value": value, "block": block_number, "line": statement["display_line"]}


# Add a literal to the list if it is not already there
def add_literal(section, literal, statement, warnings):
    pending = section["pending_literals"]
    if literal == "=*":
        # =* is the location of this line, so every =* needs its own literal
        literal = f"=* line {statement['display_line']}"
        pending[literal] = {
            "name": "=*",
            "value": "000000",
            "length": 3,
            "block": None,
            "location": None,
            "address": None,
            "location_statement": statement,
        }
    elif literal not in pending:
        padded_literal = "=" + pad_odd_hex_digits(literal[1:])
        value_hex = literal_to_hex(padded_literal)
        if padded_literal != literal:
            report_warning(statement, f"{literal} has an odd number of hex digits; "
                           f"assembled as {padded_literal}", warnings)
        pending[literal] = {
            "name": literal,
            "value": value_hex,
            "length": len(value_hex) // 2,
            "block": None,
            "location": None,
            "address": None,
        }
    statement["literal"] = pending[literal]


# Give each waiting literal an address
def place_literal_pool(section, line_label, output):
    for literal in section["pending_literals"]:
        entry = section["pending_literals"][literal]
        block = section["current_block"]
        entry["block"] = block["number"]
        entry["location"] = block["location_counter"]

        literal_statement = new_statement(line_label, "")
        literal_statement["display_line"] = ""
        literal_statement["kind"] = "literal"
        literal_statement["label"] = "*"
        literal_statement["operation"] = entry["name"]
        literal_statement["section"] = section
        literal_statement["block"] = block["number"]
        literal_statement["location"] = block["location_counter"]
        literal_statement["size"] = entry["length"]
        literal_statement["literal"] = entry

        section["LITTAB"].append(entry)
        section["statements"].append(literal_statement)
        output.append(literal_statement)
        advance_location_counter(section, entry["length"])
    count = len(section["pending_literals"])
    section["pending_literals"] = {}
    return count


# Put the blocks together and get the final addresses
def finish_section(section):
    next_address = section["start_address"]
    for block in section["block_list"]:
        block["length"] = block["highest_location"] - block["first_location"]
        block["address"] = next_address
        # Add this to a location to get the final address
        block["offset"] = block["address"] - block["first_location"]
        next_address += block["length"]
    section["length"] = next_address - section["start_address"]

    for statement in section["statements"]:
        if statement["location"] is not None:
            if statement["block"] is None:
                statement["address"] = statement["location"]
            else:
                statement["address"] = statement["location"] + section["block_list"][statement["block"]]["offset"]
    for entry in section["LITTAB"]:
        entry["address"] = entry["location"] + section["block_list"][entry["block"]]["offset"]


# Get the number for RESW or RESB
def evaluate_count(statement, section):
    block = section["current_block"]
    result = evaluate_expression(statement["operand"], section, 1,
                                 block["location_counter"], block["number"])
    kind, _ = classify_expression(result, 1, statement["operand"])
    if kind != "absolute" or result["external_terms"]:
        raise AssemblerError(f"{statement['operation']} needs an absolute number of units")
    if result["value"] < 0:
        raise AssemblerError(f"{statement['operation']} cannot reserve a negative amount")
    return result["value"]


# PASS 1

# Get the number of bytes for an instruction
def get_instruction_size(statement):
    operation = statement["operation"]
    instruction_format = OPTAB[operation]["format"]
    if statement["extended"]:
        if instruction_format != "3/4":
            raise AssemblerError(f"'+' (format 4) cannot be used with {operation}, "
                                 f"which is a format {instruction_format} instruction")
        return 4
    if instruction_format == "1":
        return 1
    if instruction_format == "2":
        return 2
    return 3


# EQU sets a label to a value
def process_equ(statement, section, errors):
    block = section["current_block"]
    if statement["label"] == "":
        raise AssemblerError("EQU requires a label")
    if statement["operand"] == "":
        raise AssemblerError("EQU requires an operand")
    result = evaluate_expression(statement["operand"], section, 1,
                                 block["location_counter"], block["number"])
    if result["external_terms"]:
        raise AssemblerError("EQU cannot use external (EXTREF) symbols")
    kind, block_number = classify_expression(result, 1, statement["operand"])
    statement["location"] = result["value"]
    statement["block"] = block_number # None means it is an absolute value
    define_symbol(section, statement["label"], result["value"], block_number, statement, errors)


# ORG changes the location counter
def process_org(statement, section):
    block = section["current_block"]
    if statement["operand"] == "":
        if section["saved_org_location"] is None:
            raise AssemblerError("ORG without an operand, but no earlier ORG to return from")
        block["location_counter"] = section["saved_org_location"]
        section["saved_org_location"] = None
        return
    result = evaluate_expression(statement["operand"], section, 1,
                                 block["location_counter"], block["number"])
    kind, block_number = classify_expression(result, 1, statement["operand"])
    if result["external_terms"]:
        raise AssemblerError("ORG cannot use external symbols")
    if kind == "relative" and block_number != block["number"]:
        raise AssemblerError("ORG must refer to a location in the current program block")
    if result["value"] < 0:
        raise AssemblerError("ORG value cannot be negative")
    if section["saved_org_location"] is None:
        section["saved_org_location"] = block["location_counter"]
    block["location_counter"] = result["value"]
    if block["location_counter"] > block["highest_location"]:
        block["highest_location"] = block["location_counter"]


# Save the names from EXTDEF or EXTREF
def process_external_list(statement, section, errors):
    names = split_operand_list(statement["operand"])
    for name in names:
        if not is_valid_symbol(name):
            report_error(statement, f"Invalid symbol name '{name}' in {statement['operation']}", errors)
        elif statement["operation"] == "EXTDEF":
            if name not in section["EXTDEF"]:
                section["EXTDEF"].append(name)
        else:
            if name in section["SYMTAB"]:
                report_error(statement, f"'{name}' is defined in this section and cannot be in EXTREF", errors)
            elif name not in section["EXTREF"]:
                section["EXTREF"].append(name)


# Get the location and size of one line
def process_statement_pass_1(statement, section, output, errors, warnings):
    operation = statement["operation"]
    block = section["current_block"]
    statement["section"] = section
    statement["block"] = block["number"]
    statement["location"] = block["location_counter"]
    section["statements"].append(statement)

    # Add the label and its location to the symbol table
    if statement["label"] != "" and operation != "EQU":
        define_symbol(section, statement["label"], block["location_counter"],
                      block["number"], statement, errors)

    size = 0
    try:
        if statement["kind"] == "macro_call":
            size = 0
        elif operation in OPTAB:
            size = get_instruction_size(statement)
            if statement["operand"].startswith("="):
                add_literal(section, statement["operand"], statement, warnings)
        elif operation == "WORD":
            if statement["operand"] == "":
                raise AssemblerError("WORD requires an operand")
            size = 3
        elif operation == "BYTE":
            padded_constant = pad_odd_hex_digits(statement["operand"])
            size = len(byte_constant_to_hex(padded_constant)) // 2
            if padded_constant != statement["operand"]:
                report_warning(statement, f"{statement['operand']} has an odd number of hex digits; "
                               f"assembled as {padded_constant}", warnings)
        elif operation == "RESW":
            size = 3 * evaluate_count(statement, section) # 3 bytes for each word
        elif operation == "RESB":
            size = evaluate_count(statement, section)
        elif operation == "EQU":
            process_equ(statement, section, errors)
        elif operation == "ORG":
            process_org(statement, section)
        elif operation == "USE":
            if statement["operand"] == "":
                block_name = DEFAULT_BLOCK_NAME
            else:
                block_name = statement["operand"]
            section["current_block"] = get_or_create_block(section, block_name)
            statement["block"] = section["current_block"]["number"]
            statement["location"] = section["current_block"]["location_counter"]
        elif operation == "LTORG":
            statement["show_location"] = False
            place_literal_pool(section, statement["line_number"], output)
        elif operation == "END":
            statement["show_location"] = False
            place_literal_pool(section, statement["line_number"], output)
        elif operation == "BASE":
            statement["show_location"] = False
            if statement["operand"] == "":
                raise AssemblerError("BASE requires an operand")
        elif operation == "NOBASE":
            statement["show_location"] = False
        elif operation in ["EXTDEF", "EXTREF"]:
            statement["show_location"] = False
            if statement["operand"] == "":
                raise AssemblerError(f"{operation} requires a list of symbols")
            process_external_list(statement, section, errors)
        elif operation in ["MACRO", "MEND"]:
            raise AssemblerError(f"{operation} is out of place")
        else:
            raise AssemblerError(f"Invalid operation code '{operation}'")
    except AssemblerError as error:
        report_error(statement, str(error), errors)
        size = 0

    statement["size"] = size
    advance_location_counter(section, size)


# Get the address of every line and build the SYMTAB
def pass_1(statements, default_program_name, errors, warnings, auto_ltorg):
    sections = []
    output = []
    end_statement = None

    # Literals go at LTORG, or at END if there is no LTORG
    # auto_ltorg puts them before the first RESW/RESB instead (not standard)
    program_has_ltorg = False
    for statement in statements:
        if statement["kind"] == "instruction" and statement["operation"] == "LTORG":
            program_has_ltorg = True

    for statement in statements:
        if statement["kind"] not in ["instruction", "macro_call"]:
            output.append(statement)
            continue
        if statement["parse_error"] != "":
            output.append(statement)
            report_error(statement, statement["parse_error"], errors)
            continue
        if end_statement is not None:
            output.append(statement)
            report_error(statement, "Statement after END is ignored", errors)
            continue

        operation = statement["operation"]

        # START gives the program name and starting address
        if operation == "START":
            output.append(statement)
            if len(sections) > 0:
                report_error(statement, "START must be the first statement of the program", errors)
                continue
            start_address = 0
            try:
                start_address = int(statement["operand"], 16)
            except ValueError:
                report_error(statement, f"Invalid START address '{statement['operand']}' (must be hexadecimal)", errors)
            if start_address > FORMAT_4_MAX_ADDRESS:
                report_error(statement, "START address is larger than SIC/XE memory", errors)
                start_address = 0
            program_name = statement["label"]
            if program_name == "":
                program_name = default_program_name
            sections.append(new_section(program_name, start_address))
            section = sections[-1]
            statement["section"] = section
            statement["block"] = 0
            statement["location"] = start_address
            section["statements"].append(statement)
            if statement["label"] != "":
                define_symbol(section, statement["label"], start_address, 0, statement, errors)
            continue

        # If there is no START, begin at 0
        if len(sections) == 0:
            sections.append(new_section(default_program_name, 0))
        section = sections[-1]

        # CSECT starts a new control section
        if operation == "CSECT":
            if len(section["pending_literals"]) > 0:
                count = place_literal_pool(section, statement["line_number"], output)
                report_warning(statement, f"{count} literal(s) without LTORG were placed at the end "
                               f"of control section {section['name']}", warnings)
            output.append(statement)
            section_name = statement["label"]
            if section_name == "":
                report_error(statement, "CSECT requires a label (the control section name)", errors)
                section_name = "NONAME"
            sections.append(new_section(section_name, 0))
            section = sections[-1]
            statement["section"] = section
            statement["block"] = 0
            statement["location"] = 0
            section["statements"].append(statement)
            if statement["label"] != "":
                define_symbol(section, section_name, 0, 0, statement, errors)
            continue

        if (auto_ltorg and not program_has_ltorg and operation in ["RESW", "RESB"]
                and len(section["pending_literals"]) > 0):
            note = new_statement(statement["line_number"], "")
            note["display_line"] = ""
            note["kind"] = "comment"
            note["comment"] = ". No LTORG in the program, so the literals are placed here to be in range"
            output.append(note)
            count = place_literal_pool(section, statement["line_number"], output)
            report_warning(statement, f"--auto-ltorg: {count} literal(s) placed before this "
                           "statement (nonstandard; the source has no LTORG)", warnings)

        output.append(statement)
        process_statement_pass_1(statement, section, output, errors, warnings)
        if operation == "END":
            end_statement = statement

    if len(sections) == 0:
        return sections, output, end_statement

    if end_statement is None:
        last_section = sections[-1]
        warning_statement = new_statement(len(statements), "")
        warning_statement["kind"] = "blank"
        warning_statement["display_line"] = ""
        if len(last_section["pending_literals"]) > 0:
            place_literal_pool(last_section, len(statements), output)
        report_warning(warning_statement, "No END directive found; end of file treated as END", warnings)

    for section in sections:
        finish_section(section)
        program_end = section["start_address"] + section["length"]
        if program_end > FORMAT_4_MAX_ADDRESS + 1 and section["statements"]:
            report_error(section["statements"][-1], f"Control section {section['name']} ends at "
                         f"{program_end:X}, past the end of SIC/XE memory (FFFFF)", errors)
    return sections, output, end_statement


# PASS 2

def get_register_number(register_name):
    register_name = register_name.strip().upper()
    if register_name not in REGISTERS:
        raise AssemblerError(f"Invalid register '{register_name}'")
    return REGISTERS[register_name]


def get_small_number(text, smallest, largest, description):
    text = text.strip()
    if not text.isdigit():
        raise AssemblerError(f"{description} must be a decimal number, found '{text}'")
    value = int(text)
    if value < smallest or value > largest:
        raise AssemblerError(f"{description} must be between {smallest} and {largest}")
    return value


# Format 1 is just the opcode
def assemble_format_1(statement):
    if statement["operand"] != "":
        raise AssemblerError(f"{statement['operation']} does not take an operand")
    return OPTAB[statement["operation"]]["Opcode"]


# Format 2 is the opcode and two registers
def assemble_format_2(statement):
    operation = statement["operation"]
    operand_style = OPTAB[operation]["operands"]
    parts = split_operand_list(statement["operand"])
    r1 = 0
    r2 = 0

    if operand_style == "r1,r2":
        if len(parts) != 2:
            raise AssemblerError(f"{operation} needs two registers, for example {operation} A,S")
        r1 = get_register_number(parts[0])
        r2 = get_register_number(parts[1])
    elif operand_style == "r1":
        if len(parts) != 1:
            raise AssemblerError(f"{operation} needs exactly one register")
        r1 = get_register_number(parts[0])
    elif operand_style == "r1,n":
        if len(parts) != 2:
            raise AssemblerError(f"{operation} needs a register and a shift count, for example {operation} T,4")
        r1 = get_register_number(parts[0])
        shift_count = get_small_number(parts[1], 1, 16, "Shift count")
        r2 = shift_count - 1 # The shift count is stored as n - 1
    elif operand_style == "n":
        if len(parts) != 1:
            raise AssemblerError(f"{operation} needs one number")
        r1 = get_small_number(parts[0], 0, 15, "SVC number")

    opcode_value = int(OPTAB[operation]["Opcode"], 16)
    full_binary = format(opcode_value, "08b") + format(r1, "04b") + format(r2, "04b")
    return format(int(full_binary, 2), "04X")


def add_modification_record(section, address, half_bytes, sign, symbol):
    section["modification_records"].append(
        {"address": address, "length": half_bytes, "sign": sign, "symbol": symbol})


# Find the flags and displacement for format 3 and 4
def assemble_format_3_or_4(statement, section, base_register_value, use_symbol_names):
    operation = statement["operation"]
    opcode_value = int(OPTAB[operation]["Opcode"], 16)
    operand = statement["operand"].strip()
    n, i, x, b, p, e = 1, 1, 0, 0, 0, 0
    if statement["extended"]:
        e = 1

    # RSUB has no operand
    if OPTAB[operation].get("operands") == "none":
        if operand != "":
            raise AssemblerError(f"{operation} does not take an operand")
        target_address = 0
        return build_format_3_or_4_code(opcode_value, n, i, x, b, p, e, target_address)

    if operand == "":
        raise AssemblerError(f"{operation} requires an operand")

    # Set the n and i flags
    if operand.startswith("#"):
        n, i = 0, 1
        operand = operand[1:]
    elif operand.startswith("@"):
        n, i = 1, 0
        operand = operand[1:]

    # Set the x flag if the operand has ',X'
    if operand.upper().endswith(",X"):
        if n == 0 or i == 0:
            raise AssemblerError("Indexed addressing cannot be combined with # or @")
        x = 1
        operand = operand[:-2].strip()

    # Get the target address
    if operand.startswith("="):
        if statement["literal"] is None:
            raise AssemblerError(f"Literal {operand} was not placed in a literal pool")
        if n == 0 or i == 0:
            raise AssemblerError("A literal cannot be used with # or @")
        target_address = statement["literal"]["address"]
        kind = "relative"
        external_terms = []
    else:
        result = evaluate_expression(operand, section, 2, statement["address"], statement["block"])
        kind, _ = classify_expression(result, 2, operand)
        target_address = result["value"]
        external_terms = result["external_terms"]

    if statement["extended"]:
        # Format 4
        if target_address < 0 or target_address > FORMAT_4_MAX_ADDRESS:
            raise AssemblerError(f"Address {target_address} does not fit in the 20-bit format 4 field")
        modification_address = statement["address"] + 1 # The address starts 1 byte into the instruction
        if kind == "relative":
            # Addresses in the program need a modification record
            add_modification_record(section, modification_address, 5, "+",
                                    section["name"] if use_symbol_names else "")
        for sign, symbol in external_terms:
            add_modification_record(section, modification_address, 5, sign, symbol)
        return build_format_3_or_4_code(opcode_value, n, i, x, b, p, e, target_address)

    # Format 3
    if external_terms:
        raise AssemblerError(f"External symbol '{external_terms[0][1]}' needs format 4 (+{operation})")

    if kind == "absolute":
        # Numbers like #3 go right in the displacement
        if target_address < 0 or target_address > BASE_RELATIVE_MAX:
            raise AssemblerError(f"Value {target_address} does not fit in the 12-bit format 3 field "
                                 f"(use +{operation} for format 4)")
        displacement = target_address
        return build_format_3_or_4_code(opcode_value, n, i, x, b, p, e, displacement)

    # Try PC relative first. The PC is the location of the next instruction
    program_counter = statement["address"] + 3
    displacement = target_address - program_counter
    if PC_RELATIVE_MIN <= displacement <= PC_RELATIVE_MAX:
        p = 1
        return build_format_3_or_4_code(opcode_value, n, i, x, b, p, e, displacement)

    # If PC relative does not fit, try base relative
    if base_register_value is not None:
        displacement = target_address - base_register_value
        if 0 <= displacement <= BASE_RELATIVE_MAX:
            b = 1
            return build_format_3_or_4_code(opcode_value, n, i, x, b, p, e, displacement)
        raise AssemblerError(f"Target {target_address:04X} is out of range for both PC-relative and "
                             f"base-relative (B={base_register_value:04X}) addressing; use +{operation}")
    raise AssemblerError(f"Target {target_address:04X} is out of PC-relative range and no BASE is set; "
                         f"use +{operation} or a BASE directive")


# Put the bits together and convert them to hex
def build_format_3_or_4_code(opcode_value, n, i, x, b, p, e, address_field):
    opcode_bits = format(opcode_value >> 2, "06b")
    flag_bits = f"{n}{i}{x}{b}{p}{e}"
    if e == 0:
        # & 0xFFF keeps negative displacements to 12 bits
        full_binary = opcode_bits + flag_bits + format(address_field & 0xFFF, "012b")
        return format(int(full_binary, 2), "06X")
    full_binary = opcode_bits + flag_bits + format(address_field & 0xFFFFF, "020b")
    return format(int(full_binary, 2), "08X")


# Get the object code for WORD
def assemble_word(statement, section, use_symbol_names):
    result = evaluate_expression(statement["operand"], section, 2, statement["address"], statement["block"])
    kind, _ = classify_expression(result, 2, statement["operand"])
    value = result["value"]
    if value < -0x800000 or value > 0xFFFFFF:
        raise AssemblerError(f"WORD value {value} does not fit in 24 bits")
    if kind == "relative":
        add_modification_record(section, statement["address"], 6, "+",
                                section["name"] if use_symbol_names else "")
    for sign, symbol in result["external_terms"]:
        add_modification_record(section, statement["address"], 6, sign, symbol)
    return format(value & 0xFFFFFF, "06X")


# Get the object code for every line
def pass_2(sections, end_statement, errors):
    # Programs with control sections put the symbol name in the M record
    use_symbol_names = len(sections) > 1
    for section in sections:
        if section["EXTDEF"] or section["EXTREF"]:
            use_symbol_names = True

    for section in sections:
        base_register_value = None # Set by the BASE directive
        for statement in section["statements"]:
            if statement["errors"]:
                continue # Skip lines that already had an error in pass 1
            operation = statement["operation"]
            try:
                if statement["kind"] == "literal":
                    if statement["operation"] == "=*":
                        # The value is an address, so it needs a modification record
                        literal_address = statement["literal"]["location_statement"]["address"]
                        statement["literal"]["value"] = format(literal_address, "06X")
                        add_modification_record(section, statement["address"], 6, "+",
                                                section["name"] if use_symbol_names else "")
                    statement["object_code"] = statement["literal"]["value"]
                elif statement["kind"] == "macro_call":
                    pass
                elif operation in OPTAB:
                    instruction_format = OPTAB[operation]["format"]
                    if instruction_format == "1":
                        statement["object_code"] = assemble_format_1(statement)
                    elif instruction_format == "2":
                        statement["object_code"] = assemble_format_2(statement)
                    else:
                        statement["object_code"] = assemble_format_3_or_4(
                            statement, section, base_register_value, use_symbol_names)
                elif operation == "BYTE":
                    statement["object_code"] = byte_constant_to_hex(pad_odd_hex_digits(statement["operand"]))
                elif operation == "WORD":
                    statement["object_code"] = assemble_word(statement, section, use_symbol_names)
                elif operation == "BASE":
                    result = evaluate_expression(statement["operand"], section, 2,
                                                 statement["address"], statement["block"])
                    if result["external_terms"]:
                        raise AssemblerError("BASE cannot use an external symbol")
                    base_register_value = result["value"]
                elif operation == "NOBASE":
                    base_register_value = None
            except AssemblerError as error:
                report_error(statement, str(error), errors)

        # Check that the EXTDEF symbols are defined
        for name in section["EXTDEF"]:
            if name not in section["SYMTAB"]:
                report_error(find_statement(section, "EXTDEF"),
                             f"EXTDEF symbol '{name}' is not defined in control section {section['name']}", errors)

    # The END operand is where the program starts running
    first_section = sections[0]
    first_section["end_address"] = first_section["start_address"]
    if end_statement is not None and end_statement["operand"] != "":
        try:
            result = evaluate_expression(end_statement["operand"], first_section, 2, 0, 0)
            if result["external_terms"]:
                raise AssemblerError("END operand must be defined in the first control section")
            first_section["end_address"] = result["value"]
        except AssemblerError as error:
            report_error(end_statement, str(error), errors)


def find_statement(section, operation):
    for statement in section["statements"]:
        if statement["operation"] == operation:
            return statement
    return section["statements"][0]


# OBJECT PROGRAM

# Make the T records
def build_text_records(section):
    text_records = []
    record_start = None
    record_codes = []
    record_length = 0 # Length in bytes

    def finish_record():
        if record_codes:
            text_records.append(f"T^{record_start:06X}^{record_length:02X}^" + "^".join(record_codes))

    for statement in section["statements"]:
        if statement["kind"] == "instruction" and statement["operation"] in ["USE", "RESW", "RESB", "ORG"]:
            # Start a new T record after RESW, RESB, USE, or ORG
            finish_record()
            record_start = None
            record_codes = []
            record_length = 0
            continue
        if statement["object_code"] == "":
            continue
        remaining_code = statement["object_code"]
        address = statement["address"]
        while remaining_code != "":
            code_bytes = len(remaining_code) // 2
            record_end = None
            if record_start is not None:
                record_end = record_start + record_length
            if record_start is None or address != record_end or record_length == MAX_TEXT_RECORD_BYTES:
                finish_record()
                record_start = address
                record_codes = []
                record_length = 0
            elif code_bytes <= MAX_TEXT_RECORD_BYTES and record_length + code_bytes > MAX_TEXT_RECORD_BYTES:
                # Start a new record if the instruction does not fit
                finish_record()
                record_start = address
                record_codes = []
                record_length = 0
            space_left = MAX_TEXT_RECORD_BYTES - record_length
            piece_bytes = min(code_bytes, space_left)
            record_codes.append(remaining_code[:piece_bytes * 2])
            record_length += piece_bytes
            remaining_code = remaining_code[piece_bytes * 2:]
            address += piece_bytes
    finish_record()
    return text_records


# Make all of the records for the object program
def build_object_program(sections):
    object_lines = []
    for section_number, section in enumerate(sections):
        # H record
        object_lines.append(f"H^{section['name']}^{section['start_address']:06X}^{section['length']:06X}")

        # D record
        if section["EXTDEF"]:
            for group_start in range(0, len(section["EXTDEF"]), 6):
                fields = []
                for name in section["EXTDEF"][group_start:group_start + 6]:
                    value, _, _ = look_up_symbol(name, section, 2)
                    fields.append(f"{name}^{value:06X}")
                object_lines.append("D^" + "^".join(fields))

        # R record
        if section["EXTREF"]:
            for group_start in range(0, len(section["EXTREF"]), 6):
                object_lines.append("R^" + "^".join(section["EXTREF"][group_start:group_start + 6]))

        object_lines.extend(build_text_records(section))

        # M records
        for record in section["modification_records"]:
            line = f"M^{record['address']:06X}^{record['length']:02X}"
            if record["symbol"] != "":
                line += f"^{record['sign']}{record['symbol']}"
            object_lines.append(line)

        # E record
        if section_number == 0:
            object_lines.append(f"E^{section['end_address']:06X}")
        else:
            object_lines.append("E")
    return object_lines


# OUTPUT FILES

def format_location(statement):
    if statement["location"] is None or not statement["show_location"]:
        return ""
    if statement["kind"] in ["blank", "comment", "macro_definition"]:
        return ""
    if statement["operation"] in NO_LOCATION_DIRECTIVES:
        return ""
    return format(statement["location"], "04X")


def format_operation(statement):
    if statement["extended"]:
        return "+" + statement["operation"]
    return statement["operation"]


# Write the listing file
def write_listing(listing_path, input_path, listing_statements, uses_blocks):
    operand_width = 12
    object_width = 13
    for statement in listing_statements:
        operand_width = max(operand_width, len(statement["operand"]) + 2)
        object_width = max(object_width, len(statement["object_code"]) + 2)
    block_width = 7 if uses_blocks else 0
    error_indent = " " * 15

    with open(listing_path, "w", encoding="utf-8") as listing:
        listing.write(f"SIC/XE assembly listing for {input_path}\n\n")
        header = f"{'LINE':<8}{'LOC':<7}"
        if uses_blocks:
            header += f"{'BLOCK':<{block_width}}"
        header += f"{'SYMBOL':<10}{'OPERATION':<11}{'OPERAND':<{operand_width}}{'OBJECT CODE':<{object_width}}COMMENT"
        listing.write(header + "\n")
        listing.write("-" * (len(header) + 20) + "\n")

        for statement in listing_statements:
            line_column = f"{statement['display_line']:<8}"
            if statement["kind"] == "blank":
                listing.write(line_column.rstrip() + "\n")
                continue
            if statement["kind"] == "comment" or (statement["kind"] == "macro_definition"
                                                  and statement["operation"] == ""
                                                  and statement["parse_error"] == ""):
                listing.write(f"{line_column}{'':<7}{'':<{block_width}}{statement['comment']}\n")
                continue

            block_column = ""
            location_column = format_location(statement)
            if uses_blocks:
                if location_column != "" and statement["block"] is not None:
                    block_column = str(statement["block"])
                block_column = f"{block_column:<{block_width}}"
            row = (f"{line_column}{location_column:<7}{block_column}"
                   f"{statement['label']:<10}{format_operation(statement):<11}"
                   f"{statement['operand']:<{operand_width}}{statement['object_code']:<{object_width}}"
                   f"{statement['comment']}")
            listing.write(row.rstrip() + "\n")
            for message in statement["errors"]:
                listing.write(f"{error_indent}*** ERROR: {message}\n")


# Write the intermediate file
def write_intermediate(intermediate_path, sections):
    with open(intermediate_path, "w", encoding="utf-8") as intermediate:
        for section in sections:
            intermediate.write(f"===== Control section {section['name']}: start "
                               f"{section['start_address']:06X}, length {section['length']:06X} =====\n\n")
            intermediate.write(f"{'LOCCTR':<10}{'LABEL':<10}{'OPCODE':<10}{'OPERAND':<10}\n")
            for statement in section["statements"]:
                location_text = format_location(statement)
                intermediate.write(f"{location_text:<10}{statement['label']:<10}"
                                   f"{format_operation(statement):<10}{statement['operand']}\n")

            intermediate.write(f"\nSYMTAB\n{'SYMBOL':<10}{'ADDRESS':<9}TYPE\n")
            for name in section["SYMTAB"]:
                entry = section["SYMTAB"][name]
                if entry["block"] is None:
                    intermediate.write(f"{name:<10}{entry['value']:06X}   absolute\n")
                else:
                    final_address = entry["value"] + section["block_list"][entry["block"]]["offset"]
                    intermediate.write(f"{name:<10}{final_address:06X}   relative\n")

            if section["LITTAB"]:
                intermediate.write(f"\nLITTAB\n{'LITERAL':<12}{'VALUE':<12}{'LENGTH':<8}ADDRESS\n")
                for entry in section["LITTAB"]:
                    intermediate.write(f"{entry['name']:<12}{entry['value']:<12}{entry['length']:<8}"
                                       f"{entry['address']:06X}\n")

            if len(section["block_list"]) > 1: # Only print if the program has blocks
                intermediate.write(f"\nPROGRAM BLOCKS\n{'NAME':<12}{'NUMBER':<8}{'ADDRESS':<9}LENGTH\n")
                for block in section["block_list"]:
                    intermediate.write(f"{block['name']:<12}{block['number']:<8}{block['address']:06X}   "
                                       f"{block['length']:06X}\n")

            if section["EXTDEF"]:
                intermediate.write("\nEXTDEF: " + ", ".join(section["EXTDEF"]) + "\n")
            if section["EXTREF"]:
                intermediate.write("EXTREF: " + ", ".join(section["EXTREF"]) + "\n")
            intermediate.write("\n\n")


# RUN THE ASSEMBLER

# Try the normal way first, then try moving the literals if it fails
def assemble_lines(raw_lines, program_name, auto_ltorg=False, ltorg_fallback=True):
    result = assemble_once(raw_lines, program_name, auto_ltorg)
    if result["errors"] and not auto_ltorg and ltorg_fallback:
        retry = assemble_once(raw_lines, program_name, True)
        literals_were_moved = False
        for warning in retry["warnings"]:
            if "--auto-ltorg" in warning:
                literals_were_moved = True
        # Also use it if it has fewer errors, so only the real errors are shown
        if literals_were_moved and len(retry["errors"]) < len(result["errors"]):
            retry["warnings"].insert(0, f"Standard assembly failed with {len(result['errors'])} error(s) "
                                     "because literals placed at END were out of range; "
                                     "used the automatic literal pool instead")
            return retry
    return result


# Run the macros, pass 1, and pass 2
def assemble_once(raw_lines, program_name, auto_ltorg):
    errors = []
    warnings = []
    statements = expand_macros(raw_lines, errors)
    sections, listing_statements, end_statement = pass_1(statements, program_name, errors,
                                                         warnings, auto_ltorg)
    object_program = []
    if len(sections) == 0:
        errors.append("The source file does not contain any statements")
    else:
        pass_2(sections, end_statement, errors)
        if len(errors) == 0:
            object_program = build_object_program(sections)
    return {
        "sections": sections,
        "listing_statements": listing_statements,
        "object_program": object_program,
        "errors": errors,
        "warnings": warnings,
    }


# Use the file name if there is no START label
def default_program_name(input_path):
    file_name = os.path.splitext(os.path.basename(input_path))[0]
    name = ""
    for character in file_name.upper():
        if character.isalnum():
            name += character
    if name == "":
        name = "NONAME"
    return name[:6]


# Assemble one file and write the output files
def assemble_file(input_path, output_directory, show_output, auto_ltorg):
    print(f"\nAssembling {input_path}")
    if not os.path.isfile(input_path):
        print(f"  ERROR: input file '{input_path}' was not found")
        return False

    raw_lines = read_source_file(input_path)
    result = assemble_lines(raw_lines, default_program_name(input_path), auto_ltorg)
    sections = result["sections"]

    os.makedirs(output_directory, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    listing_path = os.path.join(output_directory, base_name + "_listing.txt")
    object_path = os.path.join(output_directory, base_name + "_object.txt")
    intermediate_path = os.path.join(output_directory, base_name + "_intermediate.txt")

    uses_blocks = False
    symbol_count = 0
    for section in sections:
        symbol_count += len(section["SYMTAB"])
        if len(section["block_list"]) > 1:
            uses_blocks = True

    if sections:
        write_intermediate(intermediate_path, sections)
    write_listing(listing_path, input_path, result["listing_statements"], uses_blocks)
    object_code_count = 0
    for statement in result["listing_statements"]:
        if statement["object_code"] != "":
            object_code_count += 1

    for section in sections:
        print(f"  Pass 1: control section {section['name']:<8} start {section['start_address']:06X}  "
              f"length {section['length']:06X}")
    print(f"  Pass 1: {symbol_count} symbol(s) in SYMTAB")
    print(f"  Pass 2: {object_code_count} object code(s) generated")
    print(f"  Intermediate file: {intermediate_path}")
    print(f"  Listing file:      {listing_path}")

    for warning in result["warnings"]:
        print(f"  WARNING: {warning}")

    if result["errors"]:
        # Do not write the object program if there are errors
        if os.path.exists(object_path):
            os.remove(object_path)
        for error in result["errors"]:
            print(f"  ERROR: {error}")
        print(f"  FAILED with {len(result['errors'])} error(s); no object program written")
        return False

    with open(object_path, "w", encoding="utf-8") as object_file:
        object_file.write("\n".join(result["object_program"]) + "\n")
    print(f"  Object program:    {object_path}")
    if show_output:
        print()
        with open(listing_path, "r", encoding="utf-8") as listing:
            print(listing.read())
        print("\n".join(result["object_program"]))
    print("  SUCCESS")
    return True


def main():
    arguments = sys.argv[1:]
    script_directory = os.path.dirname(os.path.abspath(__file__))
    output_directory = os.path.join(script_directory, "output")

    show_output = "--show" in arguments
    if show_output:
        arguments.remove("--show")
    auto_ltorg = "--auto-ltorg" in arguments
    if auto_ltorg:
        arguments.remove("--auto-ltorg")

    if len(arguments) == 0 or arguments[0] in ["-h", "--help"]:
        print("Usage:")
        print("  python assembler.py input/basic.txt            assemble one file")
        print("  python assembler.py input/a.txt input/b.txt    assemble several files")
        print("  python assembler.py --all                      assemble the six sample programs")
        print("Options:")
        print("  --show         also print the listing and object program")
        print("  --auto-ltorg   (nonstandard) for programs with no LTORG, place literals")
        print("                 before the first RESW/RESB instead of at END")
        return 1

    if arguments == ["--all"]:
        input_directory = os.path.join(script_directory, "input")
        input_paths = []
        for file_name in SAMPLE_PROGRAMS:
            if os.path.isfile(os.path.join(input_directory, file_name)):
                input_paths.append(os.path.join(input_directory, file_name))
        for file_name in sorted(os.listdir(input_directory)):
            if file_name.endswith(".txt") and file_name not in SAMPLE_PROGRAMS:
                input_paths.append(os.path.join(input_directory, file_name))
    else:
        input_paths = arguments

    failures = 0
    for input_path in input_paths:
        if not assemble_file(input_path, output_directory, show_output, auto_ltorg):
            failures += 1

    print(f"\n{len(input_paths) - failures} of {len(input_paths)} file(s) assembled successfully")
    if failures > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
