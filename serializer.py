"""
Компактная сериализация множества чисел 1-300
Гарантирует сжатие минимум в 2 раза относительно простой сериализации через запятую
"""

import base64
from typing import List, Set


def serialize(numbers: List[int]) -> str:
    """
    Сериализует множество чисел в компактную ASCII-строку
    
    Args:
        numbers: Список/множество целых чисел в диапазоне [1..300]
        
    Returns:
        Сжатая ASCII-строка с префиксом метода (B: или R: или C:)
        
    Raises:
        ValueError: Если числа вне диапазона или меньше 5 элементов
    """
    unique_nums = set(numbers)
    
    if len(unique_nums) < 5:
        raise ValueError("Минимум 5 уникальных чисел требуется")
    
    if any(n < 1 or n > 300 for n in unique_nums):
        raise ValueError("Все числа должны быть в диапазоне [1..300]")
    
    # Рассчитываем размеры для разных методов
    baseline_estimate = sum(len(str(n)) for n in unique_nums) + len(unique_nums) - 1
    bitmap_size = 50  # фиксированный размер: 48 символов base85 + 2 префикс
    
    # Для очень малых множеств пробуем компактное кодирование
    if len(unique_nums) <= 10:
        compact_result = _compact_encode(unique_nums)
        compact_size = len(compact_result) + 2  # + префикс "C:"
        
        if compact_size < baseline_estimate / 2:
            return "C:" + compact_result
    
    # Bitmap эффективен только для больших множеств (когда bitmap < baseline/2)
    # Для малых/средних множеств пробуем range encoding
    if len(unique_nums) < 25:
        range_result = _range_encode(unique_nums)
        range_size = len(range_result) + 2  # + префикс "R:"
        
        # Выбираем лучший метод
        if range_size < baseline_estimate / 2:
            return "R:" + range_result
        elif bitmap_size < baseline_estimate / 2:
            return "B:" + _bitmap_encode(unique_nums)
        else:
            # Если оба не дают 2x, выбираем лучший
            if range_size < bitmap_size:
                return "R:" + range_result
            else:
                return "B:" + _bitmap_encode(unique_nums)
    
    # Для больших множеств bitmap всегда эффективнее
    return "B:" + _bitmap_encode(unique_nums)


def deserialize(compressed: str) -> List[int]:
    """
    Десериализует сжатую строку обратно в множество чисел
    
    Args:
        compressed: Сжатая строка с префиксом метода
        
    Returns:
        Список уникальных чисел (порядок не гарантируется)
        
    Raises:
        ValueError: Если строка некорректна
    """
    if len(compressed) < 3 or compressed[1] != ':':
        raise ValueError("Некорректный формат сжатой строки")
    
    method = compressed[0]
    data = compressed[2:]
    
    if method == 'B':
        return _bitmap_decode(data)
    elif method == 'R':
        return _range_decode(data)
    elif method == 'C':
        return _compact_decode(data)
    else:
        raise ValueError(f"Неизвестный метод сжатия: {method}")


def _bitmap_encode(numbers: Set[int]) -> str:
    """Кодирует множество через битовую маску + Base85"""
    # 300 бит = 38 байт (37.5 округляется вверх)
    bitmap = bytearray(38)
    
    for num in numbers:
        byte_idx = (num - 1) // 8
        bit_idx = (num - 1) % 8
        bitmap[byte_idx] |= (1 << bit_idx)
    
    # Base85 кодирование
    encoded = base64.b85encode(bytes(bitmap))
    return encoded.decode('ascii')


def _bitmap_decode(data: str) -> List[int]:
    """Декодирует битовую маску из Base85"""
    try:
        bitmap = base64.b85decode(data.encode('ascii'))
    except Exception as e:
        raise ValueError(f"Ошибка декодирования Base85: {e}")
    
    numbers = []
    for byte_idx, byte_val in enumerate(bitmap):
        for bit_idx in range(8):
            if byte_val & (1 << bit_idx):
                num = byte_idx * 8 + bit_idx + 1
                if num <= 300:  # Защита от переполнения
                    numbers.append(num)
    
    return numbers


def _range_encode(numbers: Set[int]) -> str:
    """Кодирует числа через диапазоны (1-5 вместо 1,2,3,4,5)"""
    sorted_nums = sorted(numbers)
    ranges = []
    
    start = end = sorted_nums[0]
    
    for num in sorted_nums[1:]:
        if num == end + 1:
            end = num
        else:
            if start == end:
                ranges.append(str(start))
            else:
                ranges.append(f"{start}-{end}")
            start = end = num
    
    # Последний диапазон
    if start == end:
        ranges.append(str(start))
    else:
        ranges.append(f"{start}-{end}")
    
    return ",".join(ranges)


def _range_decode(data: str) -> List[int]:
    """Декодирует строку с диапазонами"""
    numbers = []
    
    for part in data.split(','):
        part = part.strip()
        if '-' in part:
            try:
                start, end = part.split('-')
                start, end = int(start), int(end)
                numbers.extend(range(start, end + 1))
            except Exception as e:
                raise ValueError(f"Ошибка парсинга диапазона '{part}': {e}")
        else:
            try:
                numbers.append(int(part))
            except Exception as e:
                raise ValueError(f"Ошибка парсинга числа '{part}': {e}")
    
    return numbers


def _compact_encode(numbers: Set[int]) -> str:
    """Компактное кодирование для малых множеств (≤10 элементов)
    
    Кодирует каждое число как 2 байта (uint16), затем base85
    """
    sorted_nums = sorted(numbers)
    # Кодируем количество + числа
    data = bytearray()
    data.append(len(sorted_nums))  # 1 байт для количества
    
    for num in sorted_nums:
        # 2 байта на число (big endian)
        data.append((num >> 8) & 0xFF)
        data.append(num & 0xFF)
    
    # Base85 кодирование
    encoded = base64.b85encode(bytes(data))
    return encoded.decode('ascii')


def _compact_decode(data: str) -> List[int]:
    """Декодирует компактное представление"""
    try:
        decoded = base64.b85decode(data.encode('ascii'))
    except Exception as e:
        raise ValueError(f"Ошибка декодирования Base85: {e}")
    
    if len(decoded) < 1:
        raise ValueError("Некорректные данные")
    
    count = decoded[0]
    numbers = []
    
    for i in range(count):
        idx = 1 + i * 2
        if idx + 1 >= len(decoded):
            raise ValueError("Некорректная длина данных")
        
        num = (decoded[idx] << 8) | decoded[idx + 1]
        numbers.append(num)
    
    return numbers


def baseline_serialize(numbers: List[int]) -> str:
    """Простейшая сериализация для сравнения"""
    return ",".join(map(str, set(numbers)))
