from collections.abc import Callable

from redis import Redis
from rq import Queue
from rq.job import Job

from vidgen.external.queue.queue_port import QueuePort


class RedisAdapter(QueuePort):
    def __init__(self, redis_url: str, queue_name: str = "default") -> None:
        self._redis = Redis.from_url(redis_url)
        self._queue = Queue(queue_name, connection=self._redis)

    def enqueue(self, func: Callable, *args, **kwargs) -> str:
        job = self._queue.enqueue(func, *args, **kwargs)
        return job.id

    def get_status(self, job_id: str) -> str:
        job = Job.fetch(job_id, connection=self._redis)
        return job.get_status()
