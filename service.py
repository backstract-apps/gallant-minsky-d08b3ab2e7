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


async def get_hearts(
    request: Request,
    db: Session,
):

    query = db.query(models.Hearts)

    hearts_all = query.all()
    hearts_all = (
        [new_data.to_dict() for new_data in hearts_all] if hearts_all else hearts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hearts_all": hearts_all},
    }
    return res


async def get_hearts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Hearts)
    query = query.filter(and_(models.Hearts.id == id))

    hearts_one = query.first()

    hearts_one = (
        (hearts_one.to_dict() if hasattr(hearts_one, "to_dict") else vars(hearts_one))
        if hearts_one
        else hearts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hearts_one": hearts_one},
    }
    return res


async def post_hearts(
    request: Request,
    db: Session,
    raw_data: schemas.PostHearts,
):
    user_id: Union[int, float] = raw_data.user_id
    post_id: Union[int, float] = raw_data.post_id
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "created_at": created_at,
    }
    new_hearts = models.Hearts(**record_to_be_added)
    db.add(new_hearts)
    db.commit()
    db.refresh(new_hearts)
    hearts_inserted_record = new_hearts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hearts_inserted_record": hearts_inserted_record},
    }
    return res


async def put_hearts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHeartsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    post_id: Union[int, float] = raw_data.post_id
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Hearts)
    query = query.filter(and_(models.Hearts.id == id))
    hearts_edited_record = query.first()

    if hearts_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "created_at": created_at,
        }.items():
            setattr(hearts_edited_record, key, value)

        db.commit()

        db.refresh(hearts_edited_record)

        hearts_edited_record = (
            hearts_edited_record.to_dict()
            if hasattr(hearts_edited_record, "to_dict")
            else vars(hearts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hearts_edited_record": hearts_edited_record},
    }
    return res


async def delete_hearts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Hearts)
    query = query.filter(and_(models.Hearts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hearts_deleted = record_to_delete.to_dict()
    else:
        hearts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hearts_deleted": hearts_deleted},
    }
    return res


async def get_color_filter_groups(
    request: Request,
    db: Session,
):

    query = db.query(models.ColorFilterGroups)

    color_filter_groups_all = query.all()
    color_filter_groups_all = (
        [new_data.to_dict() for new_data in color_filter_groups_all]
        if color_filter_groups_all
        else color_filter_groups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"color_filter_groups_all": color_filter_groups_all},
    }
    return res


async def get_color_filter_groups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ColorFilterGroups)
    query = query.filter(and_(models.ColorFilterGroups.id == id))

    color_filter_groups_one = query.first()

    color_filter_groups_one = (
        (
            color_filter_groups_one.to_dict()
            if hasattr(color_filter_groups_one, "to_dict")
            else vars(color_filter_groups_one)
        )
        if color_filter_groups_one
        else color_filter_groups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"color_filter_groups_one": color_filter_groups_one},
    }
    return res


async def post_color_filter_groups(
    request: Request,
    db: Session,
    raw_data: schemas.PostColorFilterGroups,
):
    hue_family: str = raw_data.hue_family
    display_label: str = raw_data.display_label
    representative_hex: str = raw_data.representative_hex
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "hue_family": hue_family,
        "sort_order": sort_order,
        "display_label": display_label,
        "representative_hex": representative_hex,
    }
    new_color_filter_groups = models.ColorFilterGroups(**record_to_be_added)
    db.add(new_color_filter_groups)
    db.commit()
    db.refresh(new_color_filter_groups)
    color_filter_groups_inserted_record = new_color_filter_groups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "color_filter_groups_inserted_record": color_filter_groups_inserted_record
        },
    }
    return res


async def put_color_filter_groups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutColorFilterGroupsId,
):
    id: str = raw_data.id
    hue_family: str = raw_data.hue_family
    display_label: str = raw_data.display_label
    representative_hex: str = raw_data.representative_hex
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.ColorFilterGroups)
    query = query.filter(and_(models.ColorFilterGroups.id == id))
    color_filter_groups_edited_record = query.first()

    if color_filter_groups_edited_record:
        for key, value in {
            "id": id,
            "hue_family": hue_family,
            "sort_order": sort_order,
            "display_label": display_label,
            "representative_hex": representative_hex,
        }.items():
            setattr(color_filter_groups_edited_record, key, value)

        db.commit()

        db.refresh(color_filter_groups_edited_record)

        color_filter_groups_edited_record = (
            color_filter_groups_edited_record.to_dict()
            if hasattr(color_filter_groups_edited_record, "to_dict")
            else vars(color_filter_groups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "color_filter_groups_edited_record": color_filter_groups_edited_record
        },
    }
    return res


async def delete_color_filter_groups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ColorFilterGroups)
    query = query.filter(and_(models.ColorFilterGroups.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        color_filter_groups_deleted = record_to_delete.to_dict()
    else:
        color_filter_groups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"color_filter_groups_deleted": color_filter_groups_deleted},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    recipient_user_id: Union[int, float] = raw_data.recipient_user_id
    actor_user_id: Union[int, float] = raw_data.actor_user_id
    post_id: Union[int, float] = raw_data.post_id
    type: str = raw_data.type
    is_read: Union[int, float] = raw_data.is_read
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "type": type,
        "is_read": is_read,
        "post_id": post_id,
        "created_at": created_at,
        "actor_user_id": actor_user_id,
        "recipient_user_id": recipient_user_id,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    recipient_user_id: Union[int, float] = raw_data.recipient_user_id
    actor_user_id: Union[int, float] = raw_data.actor_user_id
    post_id: Union[int, float] = raw_data.post_id
    type: str = raw_data.type
    is_read: Union[int, float] = raw_data.is_read
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "is_read": is_read,
            "post_id": post_id,
            "created_at": created_at,
            "actor_user_id": actor_user_id,
            "recipient_user_id": recipient_user_id,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.Posts)

    posts_all = query.all()
    posts_all = (
        [new_data.to_dict() for new_data in posts_all] if posts_all else posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_all": posts_all},
    }
    return res


async def get_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    posts_one = query.first()

    posts_one = (
        (posts_one.to_dict() if hasattr(posts_one, "to_dict") else vars(posts_one))
        if posts_one
        else posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_one": posts_one},
    }
    return res


async def post_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPosts,
):
    user_id: Union[int, float] = raw_data.user_id
    type: str = raw_data.type
    image_url: str = raw_data.image_url
    hex_code: str = raw_data.hex_code
    dominant_color: str = raw_data.dominant_color
    hue_family: str = raw_data.hue_family
    caption: str = raw_data.caption
    heart_count: Union[int, float] = raw_data.heart_count
    is_trending: Union[int, float] = raw_data.is_trending
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "type": type,
        "caption": caption,
        "user_id": user_id,
        "hex_code": hex_code,
        "image_url": image_url,
        "created_at": created_at,
        "hue_family": hue_family,
        "heart_count": heart_count,
        "is_trending": is_trending,
        "dominant_color": dominant_color,
    }
    new_posts = models.Posts(**record_to_be_added)
    db.add(new_posts)
    db.commit()
    db.refresh(new_posts)
    posts_inserted_record = new_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_inserted_record": posts_inserted_record},
    }
    return res


async def put_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    type: str = raw_data.type
    image_url: str = raw_data.image_url
    hex_code: str = raw_data.hex_code
    dominant_color: str = raw_data.dominant_color
    hue_family: str = raw_data.hue_family
    caption: str = raw_data.caption
    heart_count: Union[int, float] = raw_data.heart_count
    is_trending: Union[int, float] = raw_data.is_trending
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))
    posts_edited_record = query.first()

    if posts_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "caption": caption,
            "user_id": user_id,
            "hex_code": hex_code,
            "image_url": image_url,
            "created_at": created_at,
            "hue_family": hue_family,
            "heart_count": heart_count,
            "is_trending": is_trending,
            "dominant_color": dominant_color,
        }.items():
            setattr(posts_edited_record, key, value)

        db.commit()

        db.refresh(posts_edited_record)

        posts_edited_record = (
            posts_edited_record.to_dict()
            if hasattr(posts_edited_record, "to_dict")
            else vars(posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_edited_record": posts_edited_record},
    }
    return res


async def delete_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        posts_deleted = record_to_delete.to_dict()
    else:
        posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_deleted": posts_deleted},
    }
    return res


async def get_trending_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.TrendingSnapshots)

    trending_snapshots_all = query.all()
    trending_snapshots_all = (
        [new_data.to_dict() for new_data in trending_snapshots_all]
        if trending_snapshots_all
        else trending_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trending_snapshots_all": trending_snapshots_all},
    }
    return res


async def get_trending_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TrendingSnapshots)
    query = query.filter(and_(models.TrendingSnapshots.id == id))

    trending_snapshots_one = query.first()

    trending_snapshots_one = (
        (
            trending_snapshots_one.to_dict()
            if hasattr(trending_snapshots_one, "to_dict")
            else vars(trending_snapshots_one)
        )
        if trending_snapshots_one
        else trending_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trending_snapshots_one": trending_snapshots_one},
    }
    return res


async def post_trending_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrendingSnapshots,
):
    post_id: Union[int, float] = raw_data.post_id
    heart_count_snapshot: Union[int, float] = raw_data.heart_count_snapshot
    window_start: str = raw_data.window_start
    window_end: str = raw_data.window_end
    is_featured: Union[int, float] = raw_data.is_featured
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "post_id": post_id,
        "created_at": created_at,
        "window_end": window_end,
        "is_featured": is_featured,
        "window_start": window_start,
        "heart_count_snapshot": heart_count_snapshot,
    }
    new_trending_snapshots = models.TrendingSnapshots(**record_to_be_added)
    db.add(new_trending_snapshots)
    db.commit()
    db.refresh(new_trending_snapshots)
    trending_snapshots_inserted_record = new_trending_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "trending_snapshots_inserted_record": trending_snapshots_inserted_record
        },
    }
    return res


async def put_trending_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTrendingSnapshotsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    heart_count_snapshot: Union[int, float] = raw_data.heart_count_snapshot
    window_start: str = raw_data.window_start
    window_end: str = raw_data.window_end
    is_featured: Union[int, float] = raw_data.is_featured
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.TrendingSnapshots)
    query = query.filter(and_(models.TrendingSnapshots.id == id))
    trending_snapshots_edited_record = query.first()

    if trending_snapshots_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "created_at": created_at,
            "window_end": window_end,
            "is_featured": is_featured,
            "window_start": window_start,
            "heart_count_snapshot": heart_count_snapshot,
        }.items():
            setattr(trending_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(trending_snapshots_edited_record)

        trending_snapshots_edited_record = (
            trending_snapshots_edited_record.to_dict()
            if hasattr(trending_snapshots_edited_record, "to_dict")
            else vars(trending_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trending_snapshots_edited_record": trending_snapshots_edited_record},
    }
    return res


async def delete_trending_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TrendingSnapshots)
    query = query.filter(and_(models.TrendingSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trending_snapshots_deleted = record_to_delete.to_dict()
    else:
        trending_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trending_snapshots_deleted": trending_snapshots_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at": created_at,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at": created_at,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "created_at": created_at,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "created_at": created_at,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSsxMDNAbm92b3N0YWNrLmNvbSIsICJ1c2VyX2lkIjogIjExZDU5MDRhMzM4NDQwODA5MzEyMTA1YjAxNTlhMDI0IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjEiLCAidXNlcl9uYW1lIjogInNoaXZhbTA5MzQ4Njk1ODc5NjUiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3Nzg1NzY4MjEsICJleHBpcnlfdGltZSI6IDE3Nzg1NzY4MjF9QPtN9YEAaSYnw3UTjrx8G389nxhWahUPszf1-7Wxd-CnK9_4X6Ha9PSvpNo4LP6PgcQZTrz1EpvPXAoPknrVAA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_88e4eb43a83446d38eca065820a98b8e",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """V6SRo932167WoJ7qdvHM6MSzALttjR7mzO-LcX17EMM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """V6SRo932167WoJ7qdvHM6MSzALttjR7mzO-LcX17EMM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """V6SRo932167WoJ7qdvHM6MSzALttjR7mzO-LcX17EMM=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
