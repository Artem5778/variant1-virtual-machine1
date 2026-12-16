import argparse
from pathlib import Path

from src.isa import OPCODES, FIELD_WIDTHS, encode_instruction


EXPECTED_PARTS_COUNT = 2
COMMENT_SEPARATOR = ";"
INTEGER_BASE = 10
OUTPUT_ENCODING = "utf-8"


def parse_operand(
    value: str,
    mnemonic: str,
    line_number: int,
) -> int:
    try:
        operand = int(value, INTEGER_BASE)
    except ValueError as error:
        raise ValueError(
            f"Строка {line_number}: "
            "операнд должен быть целым"
        ) from error

    max_operand = 1 << FIELD_WIDTHS[mnemonic]

    if operand < 0 or operand >= max_operand:
        raise ValueError(
            f"Строка {line_number}: "
            "операнд вне диапазона"
        )

    return operand


def parse_line(
    raw_line: str,
    line_number: int,
) -> dict[str, int | str] | None:
    line = raw_line.split(COMMENT_SEPARATOR, 1)[0].strip()

    if not line:
        return None

    parts = line.split()

    if len(parts) != EXPECTED_PARTS_COUNT:
        raise ValueError(
            f"Строка {line_number}: "
            "ожидается команда и операнд"
        )

    mnemonic = parts[0].upper()

    if mnemonic not in OPCODES:
        raise ValueError(
            f"Строка {line_number}: "
            f"неизвестная команда {mnemonic}"
        )

    operand = parse_operand(
        parts[1],
        mnemonic,
        line_number,
    )

    return {
        "mnemonic": mnemonic,
        "A": OPCODES[mnemonic],
        "B": operand,
    }


def parse_source(source: str) -> list[dict[str, int | str]]:
    records = []

    for line_number, raw_line in enumerate(
        source.splitlines(),
        start=1,
    ):
        record = parse_line(raw_line, line_number)

        if record is not None:
            records.append(record)

    return records


def show_ir(records: list[dict[str, int | str]]) -> None:
    for index, record in enumerate(records, start=1):
        print(
            f"{index}. A={record['A']}, B={record['B']} "
            f"({record['mnemonic']})"
        )


def assemble(records: list[dict[str, int | str]]) -> bytes:
    return b"".join(
        encode_instruction(
            str(item["mnemonic"]),
            int(item["B"]),
        )
        for item in records
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины"
    )
    parser.add_argument("source")
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("--test", action="store_true")

    return parser


def print_machine_code(machine_code: bytes) -> None:
    byte_text = ", ".join(
        f"0x{byte:02X}" for byte in machine_code
    )
    print("Байты: " + byte_text)


def main() -> int:
    args = build_parser().parse_args()

    try:
        source_path = Path(args.source)
        source = source_path.read_text(encoding=OUTPUT_ENCODING)
        records = parse_source(source)

        if args.test:
            show_ir(records)

        machine_code = assemble(records)
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(machine_code)

        print(
            f"Размер машинного кода: "
            f"{len(machine_code)} байт"
        )

        if args.test:
            print_machine_code(machine_code)

    except (OSError, ValueError) as error:
        print(f"Ошибка ассемблера: {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
