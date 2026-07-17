from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile,Query, Form
from sqlalchemy.orm import Session
from typing import List,Annotated
import service, models, schemas
from fastapi import Query
from database import SessionLocal, engine
from middleware.application_middleware import telegram_bot_integration_platform_telegram_bot_integration_group_dependency, default_dependency
models.Base.metadata.create_all(bind=engine)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post('/integration/telegram/send-photo')
async def post_integration_telegram_send_photo(request: Request, raw_data: schemas.PostIntegrationTelegramSendPhoto, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_telegram_send_photo(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/telegram/send-message')
async def post_integration_telegram_send_message(request: Request, raw_data: schemas.PostIntegrationTelegramSendMessage, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_telegram_send_message(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/telegram/edit-message-text')
async def post_integration_telegram_edit_message_text(request: Request, raw_data: schemas.PostIntegrationTelegramEditMessageText, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_telegram_edit_message_text(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/telegram/answer-callback-query')
async def post_integration_telegram_answer_callback_query(request: Request, raw_data: schemas.PostIntegrationTelegramAnswerCallbackQuery, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_telegram_answer_callback_query(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/telegram/get-me')
async def get_integration_telegram_get_me(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_telegram_get_me(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/telegram/set-webhook')
async def post_integration_telegram_set_webhook(request: Request, raw_data: schemas.PostIntegrationTelegramSetWebhook, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_telegram_set_webhook(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/telegram/delete-webhook')
async def post_integration_telegram_delete_webhook(request: Request, raw_data: schemas.PostIntegrationTelegramDeleteWebhook, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_telegram_delete_webhook(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/telegram/get-webhook-info')
async def get_integration_telegram_get_webhook_info(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_telegram_get_webhook_info(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/telegram/get-updates')
async def get_integration_telegram_get_updates(request: Request, query: schemas.GetIntegrationTelegramGetUpdatesQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_telegram_get_updates(request, db, query.offset, query.limit, query.timeout)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/telegram/webhook')
async def post_integration_telegram_webhook(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(telegram_bot_integration_platform_telegram_bot_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_telegram_webhook(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

