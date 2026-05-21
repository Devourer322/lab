"""
Тесты для компактной сериализации
"""

import random
from serializer import serialize, deserialize, baseline_serialize


def test_case(name: str, numbers: list, description: str = ""):
    """Запускает один тест и выводит результаты"""
    print(f"\n{'='*70}")
    print(f"ТЕСТ: {name}")
    if description:
        print(f"Описание: {description}")
    print(f"{'='*70}")
    
    # Исходные данные
    unique_count = len(set(numbers))
    print(f"Исходное количество: {len(numbers)} ({unique_count} уникальных)")
    
    # Baseline сериализация
    baseline = baseline_serialize(numbers)
    print(f"\nBaseline: {baseline[:100]}{'...' if len(baseline) > 100 else ''}")
    print(f"Длина baseline: {len(baseline)} символов")
    
    # Компактная сериализация
    compressed = serialize(numbers)
    print(f"\nСжатая строка: {compressed[:100]}{'...' if len(compressed) > 100 else ''}")
    print(f"Длина сжатой: {len(compressed)} символов")
    
    # Коэффициент сжатия
    ratio = len(baseline) / len(compressed)
    print(f"\n[OK] Koefficient szhatiya: {ratio:.2f}x")
    
    # Проверка корректности
    decoded = deserialize(compressed)
    original_set = set(numbers)
    decoded_set = set(decoded)
    
    if original_set == decoded_set:
        print("[OK] Deserializaciya korrektna")
    else:
        print("[ERROR] Deserializaciya NEkorrektna!")
        print(f"  Poteryano: {original_set - decoded_set}")
        print(f"  Lishnie: {decoded_set - original_set}")
    
    # Проверка требования сжатия минимум в 2 раза
    if ratio >= 2.0:
        print(f"[OK] Trebovanie vypolneno: {ratio:.2f}x >= 2.0x")
    else:
        print(f"[WARN] Koefficient {ratio:.2f}x < 2.0x")
    
    return {
        'name': name,
        'count': len(numbers),
        'unique': unique_count,
        'baseline_len': len(baseline),
        'compressed_len': len(compressed),
        'ratio': ratio,
        'method': compressed[0],
        'valid': original_set == decoded_set
    }


def main():
    print("="*70)
    print(" ТЕСТИРОВАНИЕ КОМПАКТНОЙ СЕРИАЛИЗАЦИИ ЧИСЕЛ 1-300")
    print("="*70)
    
    results = []
    
    # 1. Простейшие короткие - последовательные
    results.append(test_case(
        "1. Короткая последовательность",
        [1, 2, 3, 4, 5],
        "Идеальный случай для range encoding"
    ))
    
    # 2. Случайные 50
    random.seed(42)
    results.append(test_case(
        "2. Случайные 50 чисел",
        random.sample(range(1, 301), 50),
        "Средний размер множества"
    ))
    
    # 3. Случайные 100
    random.seed(43)
    results.append(test_case(
        "3. Случайные 100 чисел",
        random.sample(range(1, 301), 100),
        "Большое множество"
    ))
    
    # 4. Случайные 500 (с дубликатами)
    random.seed(44)
    results.append(test_case(
        "4. Случайные 500 чисел с дубликатами",
        [random.randint(1, 300) for _ in range(500)],
        "Проверка дедупликации"
    ))
    
    # 5. Случайные 1000 (с дубликатами)
    random.seed(45)
    results.append(test_case(
        "5. Случайные 1000 чисел с дубликатами",
        [random.randint(1, 300) for _ in range(1000)],
        "Максимальное количество с дубликатами"
    ))
    
    # 6. Граничные - однозначные
    results.append(test_case(
        "6. Все однозначные числа",
        list(range(1, 10)),
        "Числа от 1 до 9"
    ))
    
    # 7. Граничные - двузначные
    results.append(test_case(
        "7. Все двузначные числа",
        list(range(10, 100)),
        "Числа от 10 до 99"
    ))
    
    # 8. Граничные - трёхзначные
    results.append(test_case(
        "8. Все трёхзначные числа",
        list(range(100, 301)),
        "Числа от 100 до 300"
    ))
    
    # 9. Каждого числа по 3
    results.append(test_case(
        "9. Каждое число по 3 раза",
        [n for n in range(1, 301) for _ in range(3)],
        "900 elementov -> 300 unikalnyh"
    ))
    
    # 10. Разреженные данные
    results.append(test_case(
        "10. Максимально разреженные",
        [1, 50, 100, 150, 200, 250, 300],
        "Худший случай для range encoding"
    ))
    
    # 11. Граничный порог - 14 элементов
    random.seed(46)
    results.append(test_case(
        "11. Ровно 14 элементов",
        random.sample(range(1, 301), 14),
        "Порог переключения методов"
    ))
    
    # 12. Граничный порог - 15 элементов
    random.seed(47)
    results.append(test_case(
        "12. Ровно 15 элементов",
        random.sample(range(1, 301), 15),
        "Начало использования bitmap"
    ))
    
    # Итоговая таблица
    print("\n" + "="*70)
    print(" ИТОГОВАЯ ТАБЛИЦА РЕЗУЛЬТАТОВ")
    print("="*70)
    print(f"{'№':<4} {'Тест':<30} {'Элем':<7} {'Base':<7} {'Сжат':<7} {'Коэф':<7} {'Метод':<6}")
    print("-"*70)
    
    for i, r in enumerate(results, 1):
        print(f"{i:<4} {r['name'][:28]:<30} {r['unique']:<7} {r['baseline_len']:<7} "
              f"{r['compressed_len']:<7} {r['ratio']:<7.2f} {r['method']:<6}")
    
    # Статистика
    print("-"*70)
    min_ratio = min(r['ratio'] for r in results)
    max_ratio = max(r['ratio'] for r in results)
    avg_ratio = sum(r['ratio'] for r in results) / len(results)
    all_valid = all(r['valid'] for r in results)
    all_passed = all(r['ratio'] >= 2.0 for r in results)
    
    print(f"\nМинимальное сжатие: {min_ratio:.2f}x")
    print(f"Максимальное сжатие: {max_ratio:.2f}x")
    print(f"Среднее сжатие: {avg_ratio:.2f}x")
    print(f"\nVse testy korrektny: {'[OK] DA' if all_valid else '[ERROR] NET'}")
    print(f"Trebovanie >=2x vypolneno: {'[OK] DA' if all_passed else '[ERROR] NET'}")
    
    if all_passed and all_valid:
        print("\n" + "="*70)
        print("[SUCCESS] VSE TESTY PROJDENY USPESHNO!")
        print("="*70)
    else:
        print("\n" + "="*70)
        print("[ERROR] EST' PROBLEMY!")
        print("="*70)


if __name__ == "__main__":
    main()
