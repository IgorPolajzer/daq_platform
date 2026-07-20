import functools
import threading
from typing import Callable, ParamSpec

P = ParamSpec("P")

def run_in_thread(method: Callable[P, None]) -> Callable[P, threading.Thread]:
    @functools.wraps(method)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> threading.Thread:
        thread = threading.Thread(target=method, args=args, kwargs=kwargs, daemon=True)
        thread.start()
        return thread
    return wrapper