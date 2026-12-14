INSTRUCTION_SIZE = 4
OPCODE_WIDTH = 7
OPCODE_MASK = (1 << OPCODE_WIDTH) - 1

OPCODES = {
    "PUSH": 76,
    "LOAD": 124,
    "STORE": 20,
    "EQ": 84,
}

FIELD_WIDTHS = {
    "PUSH": 23,
    "LOAD": 14,
    "STORE": 14,
    "EQ": 24,
}

OPCODE_NAMES = {
    opcode: mnemonic
    for mnemonic, opcode in OPCODES.items()
}


def encode_instruction(mnemonic: str, operand: int) -> bytes:
    if mnemonic not in OPCODES:
        raise ValueError(f"Неизвестная команда: {mnemonic}")

    if not isinstance(operand, int):
        raise ValueError("Операнд должен быть целым числом")

    if operand < 0 or operand >= (1 << FIELD_WIDTHS[mnemonic]):
        raise ValueError("Операнд вне допустимого диапазона")

    word = OPCODES[mnemonic] | (operand << OPCODE_WIDTH)

    return word.to_bytes(INSTRUCTION_SIZE, byteorder="little")


def decode_word(word: int) -> tuple[str, int]:
    opcode = word & OPCODE_MASK
    operand = word >> OPCODE_WIDTH

    if opcode not in OPCODE_NAMES:
        raise ValueError(f"Неизвестный код операции: {opcode}")

    mnemonic = OPCODE_NAMES[opcode]

    if operand >= (1 << FIELD_WIDTHS[mnemonic]):
        raise ValueError("Некорректное поле операнда")

    return mnemonic, operand


def decode_instruction(data: bytes) -> tuple[str, int]:
    if len(data) != INSTRUCTION_SIZE:
        raise ValueError("Инструкция должна содержать 4 байта")

    word = int.from_bytes(data, byteorder="little")

    return decode_word(word)
