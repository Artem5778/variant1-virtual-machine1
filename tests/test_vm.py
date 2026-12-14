import unittest

from src.isa import (
    OPCODES,
    FIELD_WIDTHS,
    encode_instruction,
    decode_instruction,
)
from src.assembler import parse_source, assemble
from src.memory import Stack, UnifiedMemory
from src.interpreter import VirtualMachine, parse_range


class TestInstructionSet(unittest.TestCase):

    def test_instruction_set(self):
        self.assertEqual(
            OPCODES,
            {
                "PUSH": 76,
                "LOAD": 124,
                "STORE": 20,
                "EQ": 84,
            }
        )

    def test_field_widths(self):
        self.assertEqual(FIELD_WIDTHS["PUSH"], 23)
        self.assertEqual(FIELD_WIDTHS["LOAD"], 14)
        self.assertEqual(FIELD_WIDTHS["STORE"], 14)
        self.assertEqual(FIELD_WIDTHS["EQ"], 24)

    def test_encode_instruction(self):
        result = encode_instruction("PUSH", 954)

        self.assertEqual(
            result,
            bytes.fromhex("4C DD 01 00")
        )

    def test_decode_instruction(self):
        result = decode_instruction(
            bytes.fromhex("4C DD 01 00")
        )

        self.assertEqual(result, ("PUSH", 954))

    def test_all_instructions(self):
        for mnemonic in OPCODES:
            operand = 10
            encoded = encode_instruction(mnemonic, operand)
            decoded = decode_instruction(encoded)

            self.assertEqual(decoded, (mnemonic, operand))

    def test_unknown_instruction(self):
        with self.assertRaises(ValueError):
            encode_instruction("UNKNOWN", 10)

    def test_negative_operand(self):
        with self.assertRaises(ValueError):
            encode_instruction("PUSH", -1)

    def test_operand_overflow(self):
        with self.assertRaises(ValueError):
            encode_instruction("PUSH", 1 << FIELD_WIDTHS["PUSH"])


class TestAssembler(unittest.TestCase):

    def test_parse_source(self):
        records = parse_source("PUSH 10\nLOAD 20")

        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["mnemonic"], "PUSH")
        self.assertEqual(records[0]["B"], 10)

    def test_parse_comments(self):
        records = parse_source("PUSH 10 ; comment")

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["B"], 10)

    def test_parse_empty_lines(self):
        records = parse_source("\nPUSH 10\n\n")

        self.assertEqual(len(records), 1)

    def test_parse_unknown_instruction(self):
        with self.assertRaises(ValueError):
            parse_source("UNKNOWN 10")

    def test_parse_invalid_operand(self):
        with self.assertRaises(ValueError):
            parse_source("PUSH abc")

    def test_parse_missing_operand(self):
        with self.assertRaises(ValueError):
            parse_source("PUSH")

    def test_parse_operand_overflow(self):
        source = f"PUSH {1 << FIELD_WIDTHS['PUSH']}"

        with self.assertRaises(ValueError):
            parse_source(source)

    def test_assemble(self):
        records = parse_source("PUSH 954")

        self.assertEqual(
            assemble(records),
            bytes.fromhex("4C DD 01 00")
        )


class TestStack(unittest.TestCase):

    def test_push_and_pop(self):
        stack = Stack()
        stack.push(10)
        stack.push(20)

        self.assertEqual(stack.pop(), 20)
        self.assertEqual(stack.pop(), 10)

    def test_peek(self):
        stack = Stack()
        stack.push(15)

        self.assertEqual(stack.peek(), 15)
        self.assertEqual(len(stack), 1)

    def test_empty_stack(self):
        stack = Stack()

        self.assertTrue(stack.is_empty())

    def test_pop_empty_stack(self):
        with self.assertRaises(RuntimeError):
            Stack().pop()

    def test_peek_empty_stack(self):
        with self.assertRaises(RuntimeError):
            Stack().peek()


class TestUnifiedMemory(unittest.TestCase):

    def test_write_and_read(self):
        memory = UnifiedMemory()
        memory.write(100, 25)

        self.assertEqual(memory.read(100), 25)

    def test_empty_cell(self):
        memory = UnifiedMemory()

        self.assertEqual(memory.read(100), 0)

    def test_invalid_address(self):
        memory = UnifiedMemory(size=100)

        with self.assertRaises(IndexError):
            memory.read(100)

    def test_negative_address(self):
        with self.assertRaises(IndexError):
            UnifiedMemory().read(-1)

    def test_load_program(self):
        memory = UnifiedMemory()
        memory.load_program([10, 20, 30])

        self.assertEqual(memory.read(0), 10)
        self.assertEqual(memory.read(1), 20)
        self.assertEqual(memory.read(2), 30)


class TestInterpreter(unittest.TestCase):

    def create_vm(self, source):
        records = parse_source(source)
        code = assemble(records)

        vm = VirtualMachine()
        vm.load_program(code)
        vm.run()

        return vm

    def test_push_instruction(self):
        vm = self.create_vm("PUSH 25")

        self.assertEqual(vm.stack.pop(), 25)

    def test_store_instruction(self):
        source = "PUSH 50\nPUSH 100\nSTORE 0"
        vm = self.create_vm(source)

        self.assertEqual(vm.memory.read(100), 50)

    def test_load_instruction(self):
        source = (
            "PUSH 50\n"
            "PUSH 100\n"
            "STORE 0\n"
            "PUSH 100\n"
            "LOAD 0"
        )
        vm = self.create_vm(source)

        self.assertEqual(vm.stack.pop(), 50)

    def test_eq_instruction(self):
        source = (
            "PUSH 90\n"
            "PUSH 90\n"
            "STORE 0\n"
            "PUSH 90\n"
            "EQ 90"
        )
        vm = self.create_vm(source)

        self.assertEqual(vm.stack.pop(), 1)

    def test_eq_not_equal(self):
        source = (
            "PUSH 90\n"
            "PUSH 90\n"
            "STORE 0\n"
            "PUSH 12\n"
            "EQ 90"
        )
        vm = self.create_vm(source)

        self.assertEqual(vm.stack.pop(), 0)

    def test_parse_range(self):
        self.assertEqual(parse_range("10:20"), (10, 20))

    def test_invalid_program_size(self):
        vm = VirtualMachine()

        with self.assertRaises(ValueError):
            vm.load_program(b"\x01\x02")


class TestExamplePrograms(unittest.TestCase):

    def execute_program(self, source):
        records = parse_source(source)
        code = assemble(records)

        vm = VirtualMachine()
        vm.load_program(code)
        vm.run()

        return vm

    def test_copy_array(self):
        source = (
            "PUSH 11\n"
            "PUSH 100\n"
            "STORE 0\n"
            "PUSH 22\n"
            "PUSH 101\n"
            "STORE 0\n"
            "PUSH 33\n"
            "PUSH 102\n"
            "STORE 0\n"
            "PUSH 44\n"
            "PUSH 103\n"
            "STORE 0\n"
            "PUSH 55\n"
            "PUSH 104\n"
            "STORE 0\n"
            "PUSH 100\n"
            "LOAD 0\n"
            "PUSH 200\n"
            "STORE 0\n"
            "PUSH 101\n"
            "LOAD 0\n"
            "PUSH 201\n"
            "STORE 0\n"
            "PUSH 102\n"
            "LOAD 0\n"
            "PUSH 202\n"
            "STORE 0\n"
            "PUSH 103\n"
            "LOAD 0\n"
            "PUSH 203\n"
            "STORE 0\n"
            "PUSH 104\n"
            "LOAD 0\n"
            "PUSH 204\n"
            "STORE 0"
        )

        vm = self.execute_program(source)

        expected = [11, 22, 33, 44, 55]

        for offset, value in enumerate(expected):
            self.assertEqual(
                vm.memory.read(200 + offset),
                value
            )

    def test_vector_comparison(self):
        source = (
            "PUSH 90\n"
            "PUSH 100\n"
            "STORE 0\n"
            "PUSH 12\n"
            "PUSH 101\n"
            "STORE 0\n"
            "PUSH 90\n"
            "PUSH 102\n"
            "STORE 0\n"
            "PUSH 45\n"
            "PUSH 103\n"
            "STORE 0\n"
            "PUSH 90\n"
            "PUSH 104\n"
            "STORE 0\n"
            "PUSH 90\n"
            "PUSH 90\n"
            "STORE 0\n"
            "PUSH 100\n"
            "LOAD 0\n"
            "EQ 90\n"
            "PUSH 200\n"
            "STORE 0\n"
            "PUSH 101\n"
            "LOAD 0\n"
            "EQ 90\n"
            "PUSH 201\n"
            "STORE 0\n"
            "PUSH 102\n"
            "LOAD 0\n"
            "EQ 90\n"
            "PUSH 202\n"
            "STORE 0\n"
            "PUSH 103\n"
            "LOAD 0\n"
            "EQ 90\n"
            "PUSH 203\n"
            "STORE 0\n"
            "PUSH 104\n"
            "LOAD 0\n"
            "EQ 90\n"
            "PUSH 204\n"
            "STORE 0"
        )

        vm = self.execute_program(source)

        expected = [1, 0, 1, 0, 1]

        for offset, value in enumerate(expected):
            self.assertEqual(
                vm.memory.read(200 + offset),
                value
            )

if __name__ == "__main__":
    unittest.main()
