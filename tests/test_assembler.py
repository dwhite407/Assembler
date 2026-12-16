# Tests for the assembler
# Run with: python -m unittest discover -s tests

import contextlib
import io
import os
import sys
import tempfile
import unittest

PROJECT_DIRECTORY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIRECTORY)
import assembler

INPUT_DIRECTORY = os.path.join(PROJECT_DIRECTORY, "input")


def assemble_sample(file_name, auto_ltorg=False, ltorg_fallback=True):
    path = os.path.join(INPUT_DIRECTORY, file_name)
    raw_lines = assembler.read_source_file(path)
    return assembler.assemble_lines(raw_lines, assembler.default_program_name(path),
                                    auto_ltorg, ltorg_fallback)


def assemble_text(source_text, auto_ltorg=False):
    return assembler.assemble_lines(source_text.split("\n"), "TEST", auto_ltorg)


# Get the location and object code of each line
def location_and_object_codes(result):
    pairs = []
    for statement in result["listing_statements"]:
        if statement["object_code"] != "":
            pairs.append((format(statement["location"], "04X"), statement["object_code"]))
    return pairs


def object_codes(result):
    return [code for _, code in location_and_object_codes(result)]


def all_errors(result):
    return "\n".join(result["errors"])


# Expected answers from the textbook
FIGURE_2_6 = [
    ("0000", "17202D"), ("0003", "69202D"), ("0006", "4B101036"), ("000A", "032026"),
    ("000D", "290000"), ("0010", "332007"), ("0013", "4B10105D"), ("0017", "3F2FEC"),
    ("001A", "032010"), ("001D", "0F2016"), ("0020", "010003"), ("0023", "0F200D"),
    ("0026", "4B10105D"), ("002A", "3E2003"), ("002D", "454F46"), ("1036", "B410"),
    ("1038", "B400"), ("103A", "B440"), ("103C", "75101000"), ("1040", "E32019"),
    ("1043", "332FFA"), ("1046", "DB2013"), ("1049", "A004"), ("104B", "332008"),
    ("104E", "57C003"), ("1051", "B850"), ("1053", "3B2FEA"), ("1056", "134000"),
    ("1059", "4F0000"), ("105C", "F1"), ("105D", "B410"), ("105F", "774000"),
    ("1062", "E32011"), ("1065", "332FFA"), ("1068", "53C003"), ("106B", "DF2008"),
    ("106E", "B850"), ("1070", "3B2FEF"), ("1073", "4F0000"), ("1076", "05"),
]

FIGURE_2_8 = [
    "H^COPY^000000^001077",
    "T^000000^1D^17202D^69202D^4B101036^032026^290000^332007^4B10105D^3F2FEC^032010",
    "T^00001D^13^0F2016^010003^0F200D^4B10105D^3E2003^454F46",
    "T^001036^1D^B410^B400^B440^75101000^E32019^332FFA^DB2013^A004^332008^57C003^B850",
    "T^001053^1D^3B2FEA^134000^4F0000^F1^B410^774000^E32011^332FFA^53C003^DF2008^B850",
    "T^001070^07^3B2FEF^4F0000^05",
    "M^000007^05",
    "M^000014^05",
    "M^000027^05",
    "E^000000",
]

# Location, block, object code
FIGURE_2_12 = [
    ("0000", 0, "172063"), ("0003", 0, "4B2021"), ("0006", 0, "032060"), ("0009", 0, "290000"),
    ("000C", 0, "332006"), ("000F", 0, "4B203B"), ("0012", 0, "3F2FEE"), ("0015", 0, "032055"),
    ("0018", 0, "0F2056"), ("001B", 0, "010003"), ("001E", 0, "0F2048"), ("0021", 0, "4B2029"),
    ("0024", 0, "3E203F"), ("0027", 0, "B410"), ("0029", 0, "B400"), ("002B", 0, "B440"),
    ("002D", 0, "75101000"), ("0031", 0, "E32038"), ("0034", 0, "332FFA"), ("0037", 0, "DB2032"),
    ("003A", 0, "A004"), ("003C", 0, "332008"), ("003F", 0, "57A02F"), ("0042", 0, "B850"),
    ("0044", 0, "3B2FEA"), ("0047", 0, "13201F"), ("004A", 0, "4F0000"), ("0006", 1, "F1"),
    ("004D", 0, "B410"), ("004F", 0, "772017"), ("0052", 0, "E3201B"), ("0055", 0, "332FFA"),
    ("0058", 0, "53A016"), ("005B", 0, "DF2012"), ("005E", 0, "B850"), ("0060", 0, "3B2FEF"),
    ("0063", 0, "4F0000"), ("0007", 1, "454F46"), ("000A", 1, "05"),
]

FIGURE_2_13 = [
    "H^COPY^000000^001071",
    "T^000000^1E^172063^4B2021^032060^290000^332006^4B203B^3F2FEE^032055^0F2056^010003",
    "T^00001E^09^0F2048^4B2029^3E203F",
    "T^000027^1D^B410^B400^B440^75101000^E32038^332FFA^DB2032^A004^332008^57A02F^B850",
    "T^000044^09^3B2FEA^13201F^4F0000",
    "T^00006C^01^F1",
    "T^00004D^19^B410^772017^E3201B^332FFA^53A016^DF2012^B850^3B2FEF^4F0000",
    "T^00006D^04^454F46^05",
    "E^000000",
]

FIGURE_2_16 = [
    # COPY
    ("0000", "172027"), ("0003", "4B100000"), ("0007", "032023"), ("000A", "290000"),
    ("000D", "332007"), ("0010", "4B100000"), ("0014", "3F2FEC"), ("0017", "032016"),
    ("001A", "0F2016"), ("001D", "010003"), ("0020", "0F200A"), ("0023", "4B100000"),
    ("0027", "3E2000"), ("0030", "454F46"),
    # RDREC
    ("0000", "B410"), ("0002", "B400"), ("0004", "B440"), ("0006", "77201F"),
    ("0009", "E3201B"), ("000C", "332FFA"), ("000F", "DB2015"), ("0012", "A004"),
    ("0014", "332009"), ("0017", "57900000"), ("001B", "B850"), ("001D", "3B2FE9"),
    ("0020", "13100000"), ("0024", "4F0000"), ("0027", "F1"), ("0028", "000000"),
    # WRREC
    ("0000", "B410"), ("0002", "77100000"), ("0006", "E32012"), ("0009", "332FFA"),
    ("000C", "53900000"), ("0010", "DF2008"), ("0013", "B850"), ("0015", "3B2FEE"),
    ("0018", "4F0000"), ("001B", "05"),
]

FIGURE_2_17 = [
    "H^COPY^000000^001033",
    "D^BUFFER^000033^BUFEND^001033^LENGTH^00002D",
    "R^RDREC^WRREC",
    "T^000000^1D^172027^4B100000^032023^290000^332007^4B100000^3F2FEC^032016^0F2016",
    "T^00001D^0D^010003^0F200A^4B100000^3E2000",
    "T^000030^03^454F46",
    "M^000004^05^+RDREC",
    "M^000011^05^+WRREC",
    "M^000024^05^+WRREC",
    "E^000000",
    "H^RDREC^000000^00002B",
    "R^BUFFER^LENGTH^BUFEND",
    "T^000000^1D^B410^B400^B440^77201F^E3201B^332FFA^DB2015^A004^332009^57900000^B850",
    "T^00001D^0E^3B2FE9^13100000^4F0000^F1^000000",
    "M^000018^05^+BUFFER",
    "M^000021^05^+LENGTH",
    "M^000028^06^+BUFEND",
    "M^000028^06^-BUFFER",
    "E",
    "H^WRREC^000000^00001C",
    "R^LENGTH^BUFFER",
    "T^000000^1C^B410^77100000^E32012^332FFA^53900000^DF2008^B850^3B2FEE^4F0000^05",
    "M^000003^05^+LENGTH",
    "M^00000D^05^+BUFFER",
    "E",
]


# Files that have answers in the textbook
class TextbookProgramTests(unittest.TestCase):
    def test_professor_examples(self):
        result = assemble_sample("functions.txt")
        codes = location_and_object_codes(result)
        self.assertIn(("0000", "17202D"), codes)
        self.assertIn(("1049", "A004"), codes)

    def test_functions_listing_matches_figure_2_6(self):
        result = assemble_sample("functions.txt")
        self.assertEqual(result["errors"], [])
        self.assertEqual(location_and_object_codes(result), FIGURE_2_6)

    def test_functions_object_program_matches_figure_2_8(self):
        result = assemble_sample("functions.txt")
        self.assertEqual(result["object_program"], FIGURE_2_8)

    def test_functions_symbol_table(self):
        SYMTAB = assemble_sample("functions.txt")["sections"][0]["SYMTAB"]
        self.assertEqual(SYMTAB["RETADR"]["value"], 0x30)
        self.assertEqual(SYMTAB["LENGTH"]["value"], 0x33)
        self.assertEqual(SYMTAB["BUFFER"]["value"], 0x36)
        self.assertEqual(SYMTAB["RDREC"]["value"], 0x1036)
        self.assertEqual(SYMTAB["WRREC"]["value"], 0x105D)
        self.assertEqual(SYMTAB["OUTPUT"]["value"], 0x1076)

    def test_literals_listing_matches_figure_2_10(self):
        result = assemble_sample("literals.txt")
        self.assertEqual(result["errors"], [])
        self.assertEqual(location_and_object_codes(result), FIGURE_2_6)
        section = result["sections"][0]
        littab = [(entry["name"], entry["address"], entry["value"]) for entry in section["LITTAB"]]
        self.assertEqual(littab, [("=C'EOF'", 0x2D, "454F46"), ("=X'05'", 0x1076, "05")])
        self.assertEqual(section["SYMTAB"]["MAXLEN"], {"value": 0x1000, "block": None, "line": "22"})
        self.assertEqual(section["SYMTAB"]["BUFEND"]["value"], 0x1036)
        self.assertEqual(result["object_program"], FIGURE_2_8)

    def test_program_blocks_listing_matches_figure_2_12(self):
        result = assemble_sample("prog_blocks.txt")
        self.assertEqual(result["errors"], [])
        actual = []
        for statement in result["listing_statements"]:
            if statement["object_code"] != "":
                actual.append((format(statement["location"], "04X"), statement["block"], statement["object_code"]))
        self.assertEqual(actual, FIGURE_2_12)

    def test_program_block_table(self):
        section = assemble_sample("prog_blocks.txt")["sections"][0]
        blocks = [(block["name"], block["number"], block["address"], block["length"])
                  for block in section["block_list"]]
        self.assertEqual(blocks, [("(default)", 0, 0x0000, 0x0066),
                                  ("CDATA", 1, 0x0066, 0x000B),
                                  ("CBLKS", 2, 0x0071, 0x1000)])
        self.assertEqual(section["length"], 0x1071)

    def test_program_blocks_object_program_matches_figure_2_13(self):
        self.assertEqual(assemble_sample("prog_blocks.txt")["object_program"], FIGURE_2_13)

    def test_control_sections_listing_matches_figure_2_16(self):
        result = assemble_sample("control_section.txt")
        self.assertEqual(result["errors"], [])
        self.assertEqual(location_and_object_codes(result), FIGURE_2_16)
        names = [section["name"] for section in result["sections"]]
        self.assertEqual(names, ["COPY", "RDREC", "WRREC"])

    def test_control_sections_object_program_matches_figure_2_17(self):
        self.assertEqual(assemble_sample("control_section.txt")["object_program"], FIGURE_2_17)


# Files we checked by hand
class HandVerifiedProgramTests(unittest.TestCase):
    def test_basic(self):
        result = assemble_sample("basic.txt")
        self.assertEqual(result["errors"], [])
        self.assertEqual(location_and_object_codes(result), [
            ("0000", "6D0003"), ("0003", "75012C"), ("0006", "050000"), ("0009", "03A00D"),
            ("000C", "1BA136"), ("000F", "0FA25F"), ("0012", "9041"), ("0014", "A015"),
            ("0016", "3B2FF0")])
        SYMTAB = result["sections"][0]["SYMTAB"]
        self.assertEqual([(name, SYMTAB[name]["value"]) for name in SYMTAB],
                         [("ADDLP", 0x09), ("ALPHA", 0x19), ("BETA", 0x145), ("GAMMA", 0x271)])
        self.assertEqual(result["object_program"], [
            "H^BASIC^000000^00039D",
            "T^000000^19^6D0003^75012C^050000^03A00D^1BA136^0FA25F^9041^A015^3B2FF0",
            "E^000000"])
        self.assertEqual(len(result["warnings"]), 1) # No END in basic.txt

    def test_macro_expansion(self):
        result = assemble_sample("macros.txt")
        expanded = [s for s in result["listing_statements"] if s["macro_name"] != ""]
        self.assertEqual(len(expanded), 13 + 8 + 8)
        operands = [s["operand"] for s in expanded]
        self.assertIn("=X'F1'", operands)
        self.assertIn("BUFFER,X", operands)
        self.assertIn("THREE", operands)
        self.assertEqual(result["sections"][0]["SYMTAB"]["CLOOP"]["value"], 0x0003)
        self.assertEqual(result["sections"][0]["SYMTAB"]["ENDFIL"]["value"], 0x0048)

    def test_macros_literals_out_of_range_without_ltorg(self):
        # The literals are too far away at END, so there should be 6 errors
        result = assemble_sample("macros.txt", ltorg_fallback=False)
        self.assertEqual(len(result["errors"]), 6)
        self.assertIn("out of PC-relative range", all_errors(result))
        self.assertEqual(result["object_program"], [])

    def test_macros_with_auto_ltorg_option(self):
        result = assemble_sample("macros.txt", auto_ltorg=True)
        self.assertEqual(result["errors"], [])
        self.assertEqual(len(result["warnings"]), 1)
        self.assertEqual(result["object_program"], [
            "H^COPY^000000^00106F",
            "T^000000^1E^172066^B410^B400^B440^75101000^E32057^332FFA^DB2051^A004^332008^57A051",
            "T^00001E^1C^B850^3B2FEA^132046^032043^290000^332019^B410^772038^53A038^E3202E",
            "T^00003A^1C^332FFA^DF2028^B850^3B2FEF^3F2FBB^B410^772017^53A01F^E32015^332FFA",
            "T^000056^13^DF200F^B850^3B2FEF^3E2008^454F46^000003^F1^05",
            "E^000000"])

    def test_auto_ltorg_does_not_change_programs_that_use_ltorg(self):
        for file_name in ["functions.txt", "literals.txt", "prog_blocks.txt", "control_section.txt"]:
            normal = assemble_sample(file_name)["object_program"]
            with_option = assemble_sample(file_name, auto_ltorg=True)["object_program"]
            self.assertEqual(normal, with_option, file_name)

    def test_macros_uses_fallback_by_default(self):
        default = assemble_sample("macros.txt")
        self.assertEqual(default["errors"], [])
        self.assertIn("Standard assembly failed", default["warnings"][0])
        self.assertEqual(default["object_program"],
                         assemble_sample("macros.txt", auto_ltorg=True)["object_program"])

    def test_fallback_never_changes_programs_that_assemble_normally(self):
        # These literals can be reached, so they should stay at END
        result = assemble_text("A\tSTART\t0\n\tLDA\t=C'EOF'\nX\tRESW\t1\n\tEND")
        self.assertEqual(result["warnings"], [])
        self.assertEqual(location_and_object_codes(result), [("0000", "032003"), ("0006", "454F46")])
        for file_name in assembler.SAMPLE_PROGRAMS:
            fallback_on = assemble_sample(file_name)
            fallback_off = assemble_sample(file_name, ltorg_fallback=False)
            if fallback_off["errors"] == []:
                self.assertEqual(fallback_on["object_program"], fallback_off["object_program"], file_name)

    def test_only_real_errors_are_shown(self):
        source = "\n".join(["A\tSTART\t0", "\tLDA\t=C'EOF'", "\tLDA\tNOPE",
                            "BUF\tRESB\t4096", "\tEND"])
        result = assemble_text(source)
        self.assertEqual(result["errors"], ["Line 3: Undefined symbol 'NOPE'"])
        self.assertEqual(result["object_program"], [])


# macros.txt with a line added
class EditedMacroTests(unittest.TestCase):
    def assemble_with_line(self, new_line):
        raw_lines = assembler.read_source_file(os.path.join(INPUT_DIRECTORY, "macros.txt"))
        position = raw_lines.index("\tSTX\t&RECLTH\t.SAVE RECORD LENGTH")
        raw_lines.insert(position, new_line)
        return assembler.assemble_lines(raw_lines, "TEST")

    def test_odd_hex_literal_is_padded_with_warning(self):
        result = self.assemble_with_line("\tADD =X'100'\t")
        self.assertEqual(result["errors"], [])
        self.assertIn("assembled as =X'0100'", "\n".join(result["warnings"]))
        self.assertIn(("0023", "1B2045"), location_and_object_codes(result))
        self.assertIn(("006B", "0100"), location_and_object_codes(result))

    def test_hex_number_without_equals_sign(self):
        for line in ["\tADD\tX'100'", "\tADD X'100'"]:
            result = self.assemble_with_line(line)
            self.assertEqual(result["errors"], [])
            self.assertIn(("0023", "1B0100"), location_and_object_codes(result))

    def test_other_hex_and_negative_numbers(self):
        source = "\n".join(["A\tSTART\t0", "\tADD\t#X'100'", "\tADD\t=-1", "\t+ADD\tX'1000'",
                            "W\tWORD\tX'10'", "B\tBYTE\tX'100'", "\tEND"])
        result = assemble_text(source)
        self.assertEqual(result["errors"], [])
        self.assertEqual(object_codes(result), ["190100", "1B2009", "1B101000", "000010", "0100", "FFFFFF"])


class InstructionFormatTests(unittest.TestCase):

    FORMAT_PROGRAM = "\n".join([
        "TEST\tSTART\t1000",
        "\tFIX",
        "\tFLOAT",
        "\tSHIFTL\tT,4",
        "\tSHIFTR\tA,1",
        "\tSVC\t2",
        "\tRMO\tA,S",
        "\tTIXR\tT",
        "\tCLEAR\tSW",
        "\tLDA\t#5",
        "\tLDA\t@PTR",
        "\tLDA\tTABLE,X",
        "\t+LDA\tTABLE",
        "\t+LDA\t#4096",
        "\tRSUB",
        "PTR\tWORD\tTABLE",
        "TABLE\tRESW\t2",
        "\tEND",
    ])

    def test_all_formats_and_addressing_modes(self):
        result = assemble_text(self.FORMAT_PROGRAM)
        self.assertEqual(result["errors"], [])
        self.assertEqual(location_and_object_codes(result), [
            ("1000", "C4"),
            ("1001", "C0"),
            ("1002", "A453"),
            ("1004", "A800"),
            ("1006", "B020"),
            ("1008", "AC04"),
            ("100A", "B850"),
            ("100C", "B490"),
            ("100E", "010005"),
            ("1011", "02200E"),
            ("1014", "03A00E"),
            ("1017", "03101025"),
            ("101B", "01101000"),
            ("101F", "4F0000"),
            ("1022", "001025"),
        ])
        self.assertEqual(result["object_program"], [
            "H^TEST^001000^00002B",
            "T^001000^1B^C4^C0^A453^A800^B020^AC04^B850^B490^010005^02200E^03A00E^03101025",
            "T^00101B^0A^01101000^4F0000^001025",
            "M^001018^05",
            "M^001022^06",
            "E^001000"])

    def test_base_relative_and_negative_pc_displacement(self):
        result = assemble_text("\n".join([
            "BASEX\tSTART\t0",
            "FIRST\t+LDB\t#FAR",
            "\tBASE\tFAR",
            "LOOP\tLDA\tFAR",
            "\tSTA\tFAR+3",
            "\tJ\tLOOP",
            "\tRESB\t3000",
            "FAR\tRESW\t2",
            "\tEND\tFIRST",
        ]))
        self.assertEqual(result["errors"], [])
        self.assertEqual(object_codes(result), ["69100BC5", "034000", "0F4003", "3F2FF7"])
        self.assertEqual(result["object_program"], [
            "H^BASEX^000000^000BCB",
            "T^000000^0D^69100BC5^034000^0F4003^3F2FF7",
            "M^000001^05",
            "E^000000"])

    def test_nobase_turns_off_base_relative(self):
        result = assemble_text("\n".join([
            "B\tSTART\t0", "\tBASE\tFAR", "\tNOBASE", "\tLDA\tFAR",
            "\tRESB\t3000", "FAR\tRESW\t1", "\tEND"]))
        self.assertIn("out of PC-relative range and no BASE", all_errors(result))

    def test_spaces_instead_of_tabs(self):
        result = assemble_text("\n".join([
            "COPY START 1000",
            "FIRST LDA FIVE   . comment without tabs",
            "RSUB",
            "FIVE WORD 5",
            "  END FIRST"]))
        self.assertEqual(result["errors"], [])
        self.assertEqual(object_codes(result), ["032003", "4F0000", "000005"])
        self.assertEqual(result["object_program"][-1], "E^001000")

    def test_comment_without_period(self):
        result = assemble_text("A\tSTART\t0\nL\tJEQ\tL\tLOOP UNTIL READY\n\tRSUB\t\tRETURN\n\tEND")
        self.assertEqual(result["errors"], [])
        self.assertEqual(object_codes(result), ["332FFD", "4F0000"])

    def test_literal_pools_and_duplicates(self):
        result = assemble_text("\n".join([
            "L\tSTART\t0",
            "\tLDA\t=C'EOF'",
            "\tLDA\t=C'EOF'",
            "\tLDA\t=5",
            "\tLTORG",
            "\tLDA\t=C'EOF'",
            "\tEND"]))
        self.assertEqual(result["errors"], [])
        self.assertEqual(location_and_object_codes(result), [
            ("0000", "032006"), ("0003", "032003"), ("0006", "032003"),
            ("0009", "454F46"), ("000C", "000005"),
            ("000F", "032000"), ("0012", "454F46")])
        self.assertEqual(len(result["sections"][0]["LITTAB"]), 3)

    def test_current_location_literal(self):
        result = assemble_text("\n".join(["L\tSTART\t1000", "\tLDB\t=*", "\tLDA\t=*", "\tEND"]))
        self.assertEqual(result["errors"], [])
        self.assertEqual(object_codes(result), ["6B2003", "032003", "001000", "001003"])
        self.assertEqual([r for r in result["object_program"] if r[0] == "M"], ["M^001006^06", "M^001009^06"])

    def test_long_constant_is_split_across_text_records(self):
        result = assemble_text("A\tSTART\t0\nS\tBYTE\tC'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'\n\tEND")
        self.assertEqual(result["errors"], [])
        text_records = [line for line in result["object_program"] if line.startswith("T")]
        self.assertEqual(len(text_records), 2)
        self.assertTrue(text_records[0].startswith("T^000000^1E^"))
        self.assertTrue(text_records[1].startswith("T^00001E^06^"))

    def test_reserved_memory_breaks_text_records(self):
        result = assemble_text("A\tSTART\t0\n\tRSUB\nX\tRESB\t10\n\tRSUB\n\tEND")
        self.assertEqual([line for line in result["object_program"] if line.startswith("T")],
                         ["T^000000^03^4F0000", "T^00000D^03^4F0000"])

    def test_org(self):
        result = assemble_text("\n".join([
            "O\tSTART\t0", "TAB\tRESB\t6", "\tORG\tTAB", "F1\tRESB\t3", "F2\tRESB\t3",
            "\tORG", "NEXT\tWORD\t1", "\tEND"]))
        SYMTAB = result["sections"][0]["SYMTAB"]
        self.assertEqual((SYMTAB["F1"]["value"], SYMTAB["F2"]["value"], SYMTAB["NEXT"]["value"]), (0, 3, 6))
        self.assertEqual(result["sections"][0]["length"], 9)

    def test_csect_with_pending_literals_gets_warning(self):
        result = assemble_text("A\tSTART\t0\n\tLDA\t=X'01'\nB\tCSECT\n\tRSUB\n\tEND")
        self.assertEqual(result["errors"], [])
        self.assertEqual(len(result["warnings"]), 1)
        self.assertEqual(object_codes(result), ["032000", "01", "4F0000"])


class MacroTests(unittest.TestCase):

    def test_unique_labels_for_repeated_calls(self):
        result = assemble_text("\n".join([
            "M\tSTART\t0",
            "LOOPM\tMACRO\t&R",
            "$L\tTIXR\t&R",
            "\tJLT\t$L",
            "\tMEND",
            "\tLOOPM\tT",
            "\tLOOPM\tS",
            "\tEND"]))
        self.assertEqual(result["errors"], [])
        self.assertEqual(object_codes(result), ["B850", "3B2FFB", "B840", "3B2FFB"])
        self.assertIn("$AAL", result["sections"][0]["SYMTAB"])
        self.assertIn("$ABL", result["sections"][0]["SYMTAB"])

    def test_keyword_parameters_and_nested_calls(self):
        result = assemble_text("\n".join([
            "M\tSTART\t0",
            "DEV\tMACRO\t&R,&D=F1",
            "\tCLEAR\t&R",
            "\tTD\t=X'&D'",
            "\tMEND",
            "TWO\tMACRO",
            "\tDEV\tA",
            "\tDEV\tS,D=05",
            "\tMEND",
            "\tTWO",
            "\tEND"]))
        self.assertEqual(result["errors"], [])
        operands = [s["operand"] for s in result["listing_statements"]
                    if s["operation"] == "TD" and s["macro_name"] != ""]
        self.assertEqual(operands, ["=X'F1'", "=X'05'"])

    def test_wrong_number_of_arguments(self):
        source = "M\tSTART\t0\nTWOARG\tMACRO\t&A,&B\n\tCLEAR\t&A\n\tMEND\n\tTWOARG\t{}\n\tEND"
        self.assertEqual(assemble_text(source.format("A"))["errors"], []) # &B can be left off
        self.assertIn("Too many arguments", all_errors(assemble_text(source.format("A,B,C"))))

    def test_joining_parameters(self):
        source = "\n".join(["M\tSTART\t0", "SUM\tMACRO\t&ID", "\tLDA\tX&ID1", "\tADD\tX&ID->2", "\tMEND",
                            "\tSUM\tA", "XA1\tWORD\t1", "XA2\tWORD\t2", "\tEND"])
        result = assemble_text(source)
        self.assertEqual(result["errors"], [])
        self.assertEqual(object_codes(result), ["032003", "1B2003", "000001", "000002"])

    def test_joining_with_similar_names(self):
        source = "\n".join(["M\tSTART\t0", "SUM\tMACRO\t&ID,&ID1", "\tLDA\tX&ID->1", "\tADD\tX&ID1", "\tMEND",
                            "\tSUM\tA,B", "XA1\tWORD\t1", "XB\tWORD\t2", "\tEND"])
        result = assemble_text(source)
        self.assertEqual(result["errors"], [])
        self.assertEqual(object_codes(result), ["032003", "1B2003", "000001", "000002"])

    def test_missing_mend(self):
        result = assemble_text("M\tSTART\t0\nX\tMACRO\n\tRSUB\n")
        self.assertIn("no matching MEND", all_errors(result))


class ErrorTests(unittest.TestCase):

    def check_error(self, body_lines, expected_text):
        result = assemble_text("\n".join(["E\tSTART\t0"] + body_lines + ["\tEND"]))
        self.assertIn(expected_text, all_errors(result))
        self.assertEqual(result["object_program"], [])

    def test_duplicate_symbol(self):
        self.check_error(["A\tRSUB", "A\tRSUB"], "Duplicate symbol 'A' (first defined on line 2)")

    def test_undefined_symbol(self):
        self.check_error(["\tLDA\tNOPE"], "Line 2: Undefined symbol 'NOPE'")

    def test_invalid_operation(self):
        self.check_error(["\tFOO\tX"], "Invalid operation code 'FOO'")

    def test_invalid_register(self):
        self.check_error(["\tCOMPR\tA,Q"], "Invalid register 'Q'")

    def test_invalid_format_4(self):
        self.check_error(["\t+CLEAR\tX"], "'+' (format 4) cannot be used with CLEAR")

    def test_invalid_byte_constants(self):
        self.check_error(["B\tBYTE\tX'GG'"], "Invalid hexadecimal digit")
        self.check_error(["B\tBYTE\tZ'12'"], "Invalid constant")

    def test_displacement_overflow(self):
        self.check_error(["\tLDA\tFAR", "\tRESB\t3000", "FAR\tRESW\t1"], "out of PC-relative range")

    def test_immediate_too_large_for_format_3(self):
        self.check_error(["\tLDA\t#5000"], "does not fit in the 12-bit format 3 field")

    def test_address_overflow_format_4(self):
        self.check_error(["\t+LDA\t#1048576"], "does not fit in the 20-bit")

    def test_program_larger_than_memory(self):
        self.check_error(["\tRESB\t1048577"], "past the end of SIC/XE memory")

    def test_indexed_with_immediate(self):
        self.check_error(["\tLDA\t#5,X"], "Indexed addressing cannot be combined")

    def test_missing_operand(self):
        self.check_error(["\tLDA"], "LDA requires an operand")

    def test_malformed_directives(self):
        self.check_error(["\tEQU\t5"], "EQU requires a label")
        self.check_error(["X\tEQU\tLATER", "LATER\tRSUB"], "forward references are not allowed")
        self.check_error(["\tRESW\tABC"], "undefined")

    def test_invalid_start_address(self):
        result = assemble_text("E\tSTART\tXYZ\n\tEND")
        self.assertIn("Invalid START address", all_errors(result))

    def test_external_reference_needs_format_4(self):
        self.check_error(["\tEXTREF\tOTHER", "\tLDA\tOTHER"], "needs format 4")

    def test_extdef_must_be_defined(self):
        self.check_error(["\tEXTDEF\tMISSING", "\tRSUB"], "EXTDEF symbol 'MISSING' is not defined")

    def test_error_line_numbers_inside_macros(self):
        result = assemble_text("M\tSTART\t0\nBAD\tMACRO\n\tLDA\tNOPE\n\tMEND\n\tBAD\n\tEND")
        self.assertIn("Line 5.1: Undefined symbol 'NOPE' (in expansion of macro BAD)", all_errors(result))


# Tests for the output files
class FileTests(unittest.TestCase):
    def setUp(self):
        self.hide_output = contextlib.redirect_stdout(io.StringIO())
        self.hide_output.__enter__()

    def tearDown(self):
        self.hide_output.__exit__(None, None, None)

    def test_missing_input_file(self):
        with tempfile.TemporaryDirectory() as output_directory:
            ok = assembler.assemble_file(os.path.join(output_directory, "nope.txt"),
                                         output_directory, False, False)
            self.assertFalse(ok)

    def test_files_saved_by_different_editors(self):
        source = "A\tSTART\t0\n\tADD\tX'100'\n\tEND\n"
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "edited.txt")
            for encoding in ["utf-8", "utf-8-sig", "utf-16"]:
                for line_ending in ["\n", "\r\n", "\r"]:
                    with open(path, "wb") as source_file:
                        source_file.write(source.replace("\n", line_ending).encode(encoding))
                    result = assembler.assemble_lines(assembler.read_source_file(path), "TEST")
                    self.assertEqual(result["errors"], [])
                    self.assertEqual(object_codes(result), ["1B0100"])

    def test_output_files_are_written(self):
        with tempfile.TemporaryDirectory() as output_directory:
            ok = assembler.assemble_file(os.path.join(INPUT_DIRECTORY, "functions.txt"),
                                         output_directory, False, False)
            self.assertTrue(ok)
            for suffix in ["_listing.txt", "_object.txt", "_intermediate.txt"]:
                self.assertTrue(os.path.isfile(os.path.join(output_directory, "functions" + suffix)))
            with open(os.path.join(output_directory, "functions_object.txt")) as object_file:
                self.assertEqual(object_file.read().splitlines(), FIGURE_2_8)

    def test_no_object_file_when_there_are_errors(self):
        with tempfile.TemporaryDirectory() as output_directory:
            source_path = os.path.join(output_directory, "bad.txt")
            with open(source_path, "w") as source_file:
                source_file.write("B\tSTART\t0\n\tLDA\tNOPE\n\tEND\n")
            ok = assembler.assemble_file(source_path, output_directory, False, False)
            self.assertFalse(ok)
            self.assertFalse(os.path.exists(os.path.join(output_directory, "bad_object.txt")))
            self.assertTrue(os.path.exists(os.path.join(output_directory, "bad_listing.txt")))


if __name__ == "__main__":
    unittest.main()
