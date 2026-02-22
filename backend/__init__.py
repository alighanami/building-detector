# وقتی Django بالا میاد، Celery app هم لود بشه
# این باعث می‌شه @shared_task درست کار کنه
from .celery import app as celery_app

__all__ = ('celery_app',)
