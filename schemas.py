from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re



class PostIntegrationTelegramSendPhoto(BaseModel):
    chat_id: str = Field(..., max_length=100)
    photo: str = Field(..., max_length=100)
    caption: Optional[str]=None
    parse_mode: Optional[str]=None
    reply_markup: Optional[Any]=None

    class Config:
        from_attributes = True



class PostIntegrationTelegramSendMessage(BaseModel):
    chat_id: str = Field(..., max_length=100)
    text: str = Field(..., max_length=100)
    parse_mode: Optional[str]=None
    reply_markup: Optional[Any]=None

    class Config:
        from_attributes = True



class PostIntegrationTelegramEditMessageText(BaseModel):
    chat_id: Optional[str]=None
    message_id: Optional[Union[int, float]]=None
    inline_message_id: Optional[str]=None
    text: str = Field(..., max_length=100)
    parse_mode: Optional[str]=None
    reply_markup: Optional[Any]=None

    class Config:
        from_attributes = True



class PostIntegrationTelegramAnswerCallbackQuery(BaseModel):
    callback_query_id: str = Field(..., max_length=100)
    text: Optional[str]=None
    show_alert: Optional[bool]=None
    url: Optional[str]=None
    cache_time: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostIntegrationTelegramSetWebhook(BaseModel):
    url: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostIntegrationTelegramDeleteWebhook(BaseModel):
    drop_pending_updates: Optional[bool]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetIntegrationTelegramGetUpdatesQueryParams(BaseModel):
    """Query parameter validation for get_integration_telegram_get_updates"""
    offset: Optional[Union[int, float]] = Field(None)
    limit: Optional[Union[int, float]] = Field(None)
    timeout: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True
