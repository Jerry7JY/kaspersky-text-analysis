# app/api/endpoints.py
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from concurrent.futures import ThreadPoolExecutor
import os
import uuid
import shutil
import asyncio
import logging
from app.core.config import settings
from app.core.concurrency import acquire_processing_slot, release_processing_slot
from app.domain.services import process_file_logic
from app.infrastructure.excel_writer import ExcelReportGenerator

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/public/report", tags=["Report"])

executor = ThreadPoolExecutor(max_workers=settings.MAX_CONCURRENT_TASKS)

def cleanup_files(*paths: str):
    for path in paths:
        if path and os.path.exists(path):
            try:
                os.remove(path)
                logger.info(f"Удалён временный файл: {path}")
            except Exception as e:
                logger.warning(f"Не удалось удалить {path}: {e}")

@router.post("/export")
async def export_report(file: UploadFile = File(...)):
    logger.info(f"Получен файл: {file.filename}")
    
    if not file.filename or not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="Только .txt файлы")

    await acquire_processing_slot()
    temp_path = None
    output_path = None
    
    try:
        # Сохраняем файл
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        temp_filename = f"{uuid.uuid4()}_{file.filename}"
        temp_path = os.path.join(settings.UPLOAD_DIR, temp_filename)
        
        logger.info(f"Сохраняем во временный файл: {temp_path}")
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Обрабатываем
        logger.info("Запуск обработки файла...")
        loop = asyncio.get_event_loop()
        stats, total_lines = await loop.run_in_executor(
            executor,
            process_file_logic,
            temp_path
        )
        logger.info(f"Обработка завершена. Найдено уникальных слов: {len(stats)}")

        # Генерируем Excel
        os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
        output_filename = f"report_{uuid.uuid4()}.xlsx"
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        logger.info(f"Генерация отчета: {output_path}")
        generator = ExcelReportGenerator()
        generator.generate(stats, total_lines, output_filename)

        # Возвращаем файл с правильной очисткой
        logger.info("Отправляем файл клиенту")
        
        # ✅ Правильное использование BackgroundTasks
        background = BackgroundTasks()
        background.add_task(cleanup_files, temp_path, output_path)
        
        return FileResponse(
            path=output_path,
            filename=output_filename,
            media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            background=background
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"❌ Критическая ошибка: {type(e).__name__}: {e}")
        # Очищаем файлы при ошибке
        cleanup_files(temp_path, output_path)
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка: {type(e).__name__}: {e}")
    finally:
        release_processing_slot()