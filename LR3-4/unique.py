class Unique(object):
    def __init__(self, items, **kwargs):
        self.ignore_case = kwargs.get('ignore_case', False)
        self.items = iter(items)
        self.seen = set()

    def __next__(self):
        while True:
            item = next(self.items)
            key = item.lower() if (self.ignore_case and isinstance(item, str)) else item
            if key in self.seen:
                continue
            self.seen.add(key)
            return item

    def __iter__(self):
        return self

if __name__ == '__main__':
    print(list(Unique([1, 1, 1, 1, 2, 2, 2, 2])))
    print(list(Unique(['a', 'A', 'b', 'B', 'a', 'A'])))
    print(list(Unique(['a', 'A', 'b', 'B', 'a', 'A'], ignore_case=True)))

    from gen_random import gen_random
    print(list(Unique(gen_random(10, 1, 3))))
