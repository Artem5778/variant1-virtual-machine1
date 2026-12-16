#!/bin/bash

cd "$(dirname "$0")"

echo "Запуск тестов виртуальной машины..."
python3 -m unittest discover -s tests -v

if [ $? -ne 0 ]; then
    echo "Обнаружены ошибки при выполнении тестов."
    exit 1
fi

echo "Все тесты успешно завершены."
