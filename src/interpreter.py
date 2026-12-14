import argparse
import csv
from pathlib import Path

from src.isa import (
    INSTRUCTION_SIZE,
    decode_word,
)
from src.memory import Stack, UnifiedMemory


DEFAULT_MAX_STEPS = 100000


class VirtualMachine:
    def __init__(
        self,
        memory_size: int = 1 << 24,
        max_steps: int = DEFAULT_MAX_STEPS
    ):
        self.memory = UnifiedMemory(memory_size)
        self.stack = Stack()
        self.pc = 0
        self.program_size = 0
        self.max_steps = max_steps

    def load_program(self, code: bytes) -> None:
        if len(code) % INSTRUCTION_SIZE != 0:
            raise ValueError(
                "Размер программы должен быть кратен 4 байтам"
            )

        words = []

        for offset in range(0, len(code), INSTRUCTION_SIZE):
            word = int.from_bytes(
                code[offset:offset + INSTRUCTION_SIZE],
                byteorder="little"
            )
            words.append(word)

        self.memory.load_program(words)
        self.program_size = len(words)
        self.pc = 0
        self.stack = Stack()

    def execute_instruction(self, mnemonic: str, operand: int) -> None:
        if mnemonic == "PUSH":
            self.stack.push(operand)

        elif mnemonic == "LOAD":
            base_address = self.stack.pop()
            address = base_address + operand
            value = self.memory.read(address)
            self.stack.push(value)

        elif mnemonic == "STORE":
            address = self.stack.pop()
            value = self.stack.pop()
            self.memory.write(address + operand, value)

        elif mnemonic == "EQ":
            value = self.stack.pop()
            result = int(value == self.memory.read(operand))
            self.stack.push(result)

        else:
            raise ValueError(
                f"Неизвестная команда: {mnemonic}"
            )

    def step(self) -> None:
        if self.pc >= self.program_size:
            return

        word = self.memory.read(self.pc)
        self.pc += 1

        mnemonic, operand = decode_word(word)

        self.execute_instruction(mnemonic, operand)

    def run(self) -> None:
        steps = 0

        while self.pc < self.program_size:
            if steps >= self.max_steps:
                raise RuntimeError(
                    "Превышено максимальное количество шагов"
                )

            self.step()
            steps += 1

    def dump_csv(
        self,
        output_path: str | Path,
        start: int,
        end: int
    ) -> None:
        if start < 0 or end < start or end >= self.memory.size:
            raise ValueError("Некорректный диапазон памяти")

        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)

        with target.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow(["address", "value"])

            for address in range(start, end + 1):
                writer.writerow([
                    address,
                    self.memory.read(address)
                ])


def parse_range(value: str) -> tuple[int, int]:
    try:
        start_text, end_text = value.split(":")
        start = int(start_text)
        end = int(end_text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "Диапазон должен иметь вид НАЧАЛО:КОНЕЦ"
        ) from error

    if start < 0 or end < start:
        raise argparse.ArgumentTypeError(
            "Некорректный диапазон"
        )

    return start, end


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины"
    )
    parser.add_argument("program")
    parser.add_argument("--dump", required=True)
    parser.add_argument(
        "--range",
        type=parse_range,
        default=(0, 255)
    )

    return parser


def main() -> int:
    args = build_parser().parse_args()

    try:
        code = Path(args.program).read_bytes()

        vm = VirtualMachine()
        vm.load_program(code)
        vm.run()

        start, end = args.range

        vm.dump_csv(
            args.dump,
            start,
            end
        )

        print("Выполнение программы завершено")
        print(f"Выполнено инструкций: {vm.program_size}")
        print(f"Содержимое памяти сохранено: {args.dump}")

    except (OSError, ValueError, RuntimeError, IndexError) as error:
        print(f"Ошибка интерпретатора: {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
