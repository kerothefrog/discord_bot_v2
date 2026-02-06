import time

def get_time():
    local_time = time.localtime(time.time())
    return f"{local_time.tm_hour}:{local_time.tm_min}:{local_time.tm_sec}"