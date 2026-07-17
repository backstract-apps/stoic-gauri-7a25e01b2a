from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_integration_telegram_send_photo(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationTelegramSendPhoto,
):
    chat_id: str = raw_data.chat_id
    photo: str = raw_data.photo
    caption: str = raw_data.caption
    parse_mode: str = raw_data.parse_mode
    reply_markup: dict = raw_data.reply_markup

    # POST to Telegram Bot API to send a photo; optional caption / parse_mode / reply_markup only if provided
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot" + str(telegram_bot_token) + "/sendPhoto"
        )
        headers = {"Content-Type": "application/json"}
        json_data = {"chat_id": chat_id, "photo": photo}
        if caption:
            json_data["caption"] = caption
        if parse_mode:
            json_data["parse_mode"] = parse_mode
        if reply_markup:
            json_data["reply_markup"] = reply_markup
        api_response = requests.post(telegram_api_url, headers=headers, json=json_data)
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(status_code=502, detail="Telegram sendPhoto failed")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Photo sent successfully.",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def post_integration_telegram_send_message(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationTelegramSendMessage,
):
    chat_id: str = raw_data.chat_id
    text: str = raw_data.text
    parse_mode: str = raw_data.parse_mode
    reply_markup: dict = raw_data.reply_markup

    # POST to Telegram Bot API to send a text message; optional parse_mode / reply_markup only if provided
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot" + str(telegram_bot_token) + "/sendMessage"
        )
        headers = {"Content-Type": "application/json"}
        json_data = {"chat_id": chat_id, "text": text}
        if parse_mode:
            json_data["parse_mode"] = parse_mode
        if reply_markup:
            json_data["reply_markup"] = reply_markup
        api_response = requests.post(telegram_api_url, headers=headers, json=json_data)
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(status_code=502, detail="Telegram sendMessage failed")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Message sent successfully.",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def post_integration_telegram_edit_message_text(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationTelegramEditMessageText,
):
    chat_id: str = raw_data.chat_id
    message_id: Union[int, float] = raw_data.message_id
    inline_message_id: str = raw_data.inline_message_id
    text: str = raw_data.text
    parse_mode: str = raw_data.parse_mode
    reply_markup: dict = raw_data.reply_markup

    # POST to Telegram Bot API to edit text; optional parse_mode / reply_markup only if provided
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot"
            + str(telegram_bot_token)
            + "/editMessageText"
        )
        headers = {"Content-Type": "application/json"}
        json_data = {"chat_id": chat_id, "message_id": message_id, "text": text}
        if parse_mode:
            json_data["parse_mode"] = parse_mode
        if reply_markup:
            json_data["reply_markup"] = reply_markup
        api_response = requests.post(telegram_api_url, headers=headers, json=json_data)
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(status_code=502, detail="Telegram editMessageText failed")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Message text edited successfully.",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def post_integration_telegram_answer_callback_query(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationTelegramAnswerCallbackQuery,
):
    callback_query_id: str = raw_data.callback_query_id
    text: str = raw_data.text
    show_alert: bool = raw_data.show_alert
    url: str = raw_data.url
    cache_time: Union[int, float] = raw_data.cache_time

    # POST to Telegram to acknowledge a button click; optional text / show_alert only if provided
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot"
            + str(telegram_bot_token)
            + "/answerCallbackQuery"
        )
        headers = {"Content-Type": "application/json"}
        json_data = {"callback_query_id": callback_query_id}
        if text:
            json_data["text"] = text
        if show_alert is not None:
            json_data["show_alert"] = show_alert
        if url:
            json_data["url"] = url
        if cache_time is not None:
            json_data["cache_time"] = cache_time
        api_response = requests.post(telegram_api_url, headers=headers, json=json_data)
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(
            status_code=502, detail="Telegram answerCallbackQuery failed"
        )
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Callback query answered successfully.",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def get_integration_telegram_get_me(
    request: Request,
    db: Session,
):

    # GET from Telegram Bot API to verify token and get bot info
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot" + str(telegram_bot_token) + "/getMe"
        )
        headers = {"Content-Type": "application/json"}
        api_response = requests.get(telegram_api_url, headers=headers)
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(status_code=502, detail="Telegram getMe failed")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Refer to data.telegram_response for bot info.",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def post_integration_telegram_set_webhook(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationTelegramSetWebhook,
):
    url: str = raw_data.url

    # POST to Telegram Bot API to register a webhook URL
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot" + str(telegram_bot_token) + "/setWebhook"
        )
        headers = {"Content-Type": "application/json"}
        json_data = {"url": url}
        api_response = requests.post(telegram_api_url, headers=headers, json=json_data)
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(status_code=502, detail="Telegram setWebhook failed")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Refer to data.telegram_response for Telegram response.",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def post_integration_telegram_delete_webhook(
    request: Request,
    db: Session,
    raw_data: schemas.PostIntegrationTelegramDeleteWebhook,
):
    drop_pending_updates: bool = raw_data.drop_pending_updates

    # POST to Telegram Bot API to remove the registered webhook
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot" + str(telegram_bot_token) + "/deleteWebhook"
        )
        headers = {"Content-Type": "application/json"}
        api_response = requests.post(telegram_api_url, headers=headers, json={})
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(status_code=502, detail="Telegram deleteWebhook failed")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Webhook deleted.",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def get_integration_telegram_get_webhook_info(
    request: Request,
    db: Session,
):

    # GET from Telegram Bot API to check current webhook status and errors
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot" + str(telegram_bot_token) + "/getWebhookInfo"
        )
        headers = {"Content-Type": "application/json"}
        api_response = requests.get(telegram_api_url, headers=headers)
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(status_code=502, detail="Telegram getWebhookInfo failed")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Refer to data.telegram_response for webhook info.",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def get_integration_telegram_get_updates(
    request: Request,
    db: Session,
    offset: Union[int, float],
    limit: Union[int, float],
    timeout: Union[int, float],
):

    # GET pending updates (use this to discover chat_id; conflict if a webhook is set)
    import os
    import requests

    try:
        telegram_bot_token = os.getenv("KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper())
        telegram_api_url = (
            "https://api.telegram.org/bot" + str(telegram_bot_token) + "/getUpdates"
        )
        headers = {"Content-Type": "application/json"}
        params = {}
        if offset is not None:
            params["offset"] = offset
        if limit is not None:
            params["limit"] = limit
        if timeout is not None:
            params["timeout"] = timeout
        api_response = requests.get(telegram_api_url, headers=headers, params=params)
        telegram_response = api_response.json()
        telegram_ok = bool(telegram_response.get("ok"))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Raise if Telegram returned ok:false
    if not telegram_ok:

        # Telegram Bot API returned ok:false
        raise HTTPException(status_code=502, detail="Telegram getUpdates failed")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success. Refer to data.telegram_response for updates (includes chat_id).",
        "data": {"telegram_response": telegram_response},
    }
    return res


async def post_integration_telegram_webhook(
    request: Request,
    db: Session,
):

    # Placeholder: ack Telegram update and reply with a stub message. Replace this block with your business logic.
    import os
    import requests

    try:
        mayson_input = await request.json()
        update = mayson_input if isinstance(mayson_input, dict) else {}
        message = update.get("message") or update.get("edited_message") or {}
        callback = update.get("callback_query") or {}
        chat_id = None
        if message:
            chat_id = (message.get("chat") or {}).get("id")
        elif callback:
            chat_id = ((callback.get("message") or {}).get("chat") or {}).get("id")
        telegram_response = {
            "status": "placeholder",
            "detail": "Message received but nothing implemented",
            "chat_id": chat_id,
            "update_id": update.get("update_id"),
        }
        if chat_id is not None:
            telegram_bot_token = os.getenv(
                "KEY_070563F26E4945A9ABDED6F7FED2D5D7".upper()
            )
            requests.post(
                "https://api.telegram.org/bot"
                + str(telegram_bot_token)
                + "/sendMessage",
                headers={"Content-Type": "application/json"},
                json={
                    "chat_id": chat_id,
                    "text": "Message received but nothing implemented",
                },
                timeout=10,
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Message received but nothing implemented.",
        "data": {"telegram_response": telegram_response},
    }
    return res
