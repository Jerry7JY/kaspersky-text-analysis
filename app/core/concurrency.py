import asyncio
from app.core.config import settings

# Семафор для ограничения количества одновременных тяжелых задач
processing_semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_TASKS)

async def acquire_processing_slot():
    await processing_semaphore.acquire()

def release_processing_slot():
    processing_semaphore.release()