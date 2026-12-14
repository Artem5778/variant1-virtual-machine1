DEFAULT_MEMORY_SIZE = 1 << 24


class Stack:
    def __init__(self):
        self._items = []

    def push(self, value: int) -> None:
        self._items.append(value)

    def pop(self) -> int:
        if not self._items:
            raise RuntimeError("Стек пуст")

        return self._items.pop()

    def peek(self) -> int:
        if not self._items:
            raise RuntimeError("Стек пуст")

        return self._items[-1]

    def is_empty(self) -> bool:
        return not self._items

    def __len__(self) -> int:
        return len(self._items)


class UnifiedMemory:
    def __init__(self, size: int = DEFAULT_MEMORY_SIZE):
        if size <= 0:
            raise ValueError("Размер памяти должен быть положительным")

        self.size = size
        self._cells = {}

    def _check_address(self, address: int) -> None:
        if not isinstance(address, int):
            raise TypeError("Адрес должен быть целым числом")

        if address < 0 or address >= self.size:
            raise IndexError("Адрес находится вне памяти")

    def read(self, address: int) -> int:
        self._check_address(address)

        return self._cells.get(address, 0)

    def write(self, address: int, value: int) -> None:
        self._check_address(address)

        if not isinstance(value, int):
            raise TypeError("Значение должно быть целым числом")

        self._cells[address] = value

    def load_program(self, words: list[int]) -> None:
        if len(words) > self.size:
            raise ValueError("Программа превышает размер памяти")

        for address, word in enumerate(words):
            self.write(address, word)

    def items(self):
        return self._cells.items()
