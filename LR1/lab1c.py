import sys
import math


def get_coef(index, prompt):
    try:
        coef_str = sys.argv[index]
        coef = float(coef_str)
        return coef
    except (IndexError, ValueError):
        pass

    while True:
        print(prompt)
        coef_str = input()
        try:
            coef = float(coef_str)
            return coef
        except ValueError:
            print("Некорректное значение")


def get_roots(a, b, c):
    if a == 0.0:
        return ('Не биквадратное',)

    D = b * b - 4.0 * a * c

    if D < 0.0:
        return ('Нет корней',)

    sqD = math.sqrt(D)
    y1 = (-b + sqD) / (2.0 * a)
    y2 = (-b - sqD) / (2.0 * a)

    roots = []

    for y in (y1, y2):
        if y > 0.0:
            r = math.sqrt(y)
            roots.append(r)
            roots.append(-r)
        elif y == 0.0:
            roots.append(0.0)

    unique_roots = []
    for r in roots:
        if all(abs(r - u) > 1e-12 for u in unique_roots):
            unique_roots.append(r)

    if len(unique_roots) == 0:
        return ('Нет корней',)
    elif len(unique_roots) == 1:
        return ('Один корень', unique_roots[0])
    elif len(unique_roots) == 2:
        return ('Два корня', unique_roots[0], unique_roots[1])
    else:
        return ('Четыре корня',
                unique_roots[0], unique_roots[1],
                unique_roots[2], unique_roots[3])


def print_roots(roots_tuple):
    match roots_tuple:
        case ('Не биквадратное',):
            print('Уравнение не является биквадратным')
        case ('Нет корней',):
            print('Нет действительных корней')
        case ('Один корень', root):
            print(f'Один корень: {root}')
        case ('Два корня', root1, root2):
            print(f'Два корня: {root1} и {root2}')
        case ('Четыре корня', root1, root2, root3, root4):
            print(f'Четыре корня: {root1}, {root2}, {root3}, {root4}')


def main():

    a = get_coef(1, 'Введите коэффициент А:')
    b = get_coef(2, 'Введите коэффициент B:')
    c = get_coef(3, 'Введите коэффициент C:')

    roots = get_roots(a, b, c)
    print_roots(roots)


if __name__ == "__main__":
    main()
