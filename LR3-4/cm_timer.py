import time
from contextlib import contextmanager
from time import sleep

class cm_timer_1:
    def __enter__(self):
        self.start = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        print(f"time: {time.time() - self.start:.1f}")
        return False

#contextlib
@contextmanager
def cm_timer_2():
    start = time.time()
    try:
        yield
    finally:
        print(f"time: {time.time() - start:.1f}")

if __name__ == '__main__':
    with cm_timer_1():
        sleep(1.5)
    with cm_timer_2():
        sleep(1.5)
