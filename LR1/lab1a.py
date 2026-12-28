import sys
import math

def get_coef(index, prompt):
    try:
        # Пробуем прочитать коэффициент из командной строки
        coef_str = sys.argv[index]
    except:
    # Вводим с клавиатуры
        print(prompt)
        coef_str = input()
    # Переводим строку в действительное число
    coef = float(coef_str)
    return coef

def get_roots(a, b, c):
    result = []
    D = b*b - 4*a*c
    if D == 0.0:
        root_pos = -b / (2.0*a)
        if root_pos > 0:
            result.append(math.sqrt(root_pos))
        root_neg = -b / (2.0*a)
        if root_neg > 0:
            result.append(-math.sqrt(root_neg))
    elif D > 0.0:
        sqD = math.sqrt(D)
        root1_pos = (-b + sqD) / (2.0*a)
        if root1_pos > 0:
            result.append(math.sqrt(root1_pos))
        root1_neg = (-b + sqD) / (2.0*a)
        if root1_neg > 0:
            result.append(-math.sqrt(root1_neg))
        root2_pos = (-b - sqD) / (2.0*a)
        if root2_pos > 0:
            result.append(math.sqrt(root2_pos))
        root2_neg = (-b - sqD) / (2.0*a)
        if root2_neg > 0:
            result.append(-math.sqrt(root2_neg))
    return result

def main():
    a = get_coef(1, 'Введите коэффициент А:')
    b = get_coef(2, 'Введите коэффициент B:')
    c = get_coef(3, 'Введите коэффициент C:')
    # Вычисление корней
    roots = get_roots(a,b,c)
    # Вывод корней
    len_roots = len(roots)
    if len_roots == 0:
        print('Нет корней')
    elif len_roots == 1:
            print('Один корень: {}'.format(roots[0]))
    elif len_roots == 2:
        print('Два корня: {} и {}'.format(roots[0], roots[1]))
    elif len_roots == 3:
        print('Три корня: {}, {} и {}'.format(roots[0], roots[1], roots[2]))
    elif len_roots == 4:
        print('Четыре корня: {}, {}, {} и {}'.format(roots[0], roots[1], roots[2], roots[3]))

if __name__ == "__main__":
    main()
