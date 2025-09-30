import datetime
import time
from functools import wraps


def get_current_time() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def format_time(time: float) -> str:
    if time < 1:
        return f"{time * 1000:.2f} ms"
    elif time < 60:
        return f"{time:.2f} s"
    elif time < 3600:
        return f"{time / 60:.2f} min"
    return f"{time / 3600:.2f} hours"


def timeit(func):
    # https://dev.to/kcdchennai/python-decorator-to-measure-execution-time-54hk
    @wraps(func)
    def timeit_wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        total_time = end_time - start_time
        print(
            f"{get_current_time()} -- Function {func.__name__} Took {format_time(total_time)}"
        )
        return result

    return timeit_wrapper
