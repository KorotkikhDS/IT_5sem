def field(items, *args):
    assert len(args) > 0, "Необходимо передать хотя бы одно имя поля"
    if len(args) == 1:
        key = args[0]
        for item in items:
            value = item.get(key)
            if value is not None:
                yield value
    else:
        for item in items:
            result = {k: item[k] for k in args if item.get(k) is not None}
            if result:
                yield result

if __name__ == '__main__':
    goods = [
        {'title': 'Ковер', 'price': 2000, 'color': 'green'},
        {'title': 'Диван для отдыха', 'price': 5300, 'color': 'black'},
        {'title': 'Стол', 'color': 'brown'}
    ]
    print(list(field(goods, 'title')))
    print(list(field(goods, 'title', 'price')))
