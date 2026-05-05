from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ColorFilterGroups(BaseModel):
    hue_family: str
    display_label: str
    representative_hex: str
    sort_order: int


class ReadColorFilterGroups(BaseModel):
    hue_family: str
    display_label: str
    representative_hex: str
    sort_order: int
    class Config:
        from_attributes = True


class Hearts(BaseModel):
    user_id: int
    post_id: int
    created_at: Optional[str]=None


class ReadHearts(BaseModel):
    user_id: int
    post_id: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    recipient_user_id: int
    actor_user_id: int
    post_id: int
    type: str
    is_read: int
    created_at: Optional[str]=None


class ReadNotifications(BaseModel):
    recipient_user_id: int
    actor_user_id: int
    post_id: int
    type: str
    is_read: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Posts(BaseModel):
    user_id: int
    type: str
    image_url: Optional[str]=None
    hex_code: Optional[str]=None
    dominant_color: str
    hue_family: str
    caption: Optional[str]=None
    heart_count: int
    is_trending: int
    created_at: Optional[str]=None


class ReadPosts(BaseModel):
    user_id: int
    type: str
    image_url: Optional[str]=None
    hex_code: Optional[str]=None
    dominant_color: str
    hue_family: str
    caption: Optional[str]=None
    heart_count: int
    is_trending: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    created_at: Optional[str]=None


class ReadProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class TrendingSnapshots(BaseModel):
    post_id: int
    heart_count_snapshot: int
    window_start: str
    window_end: str
    is_featured: int
    created_at: Optional[str]=None


class ReadTrendingSnapshots(BaseModel):
    post_id: int
    heart_count_snapshot: int
    window_start: str
    window_end: str
    is_featured: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at: Optional[str]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at: Optional[str]=None
    class Config:
        from_attributes = True




class PostHearts(BaseModel):
    user_id: Union[int, float] = Field(...)
    post_id: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutHeartsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    post_id: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostColorFilterGroups(BaseModel):
    hue_family: str = Field(..., max_length=10)
    display_label: str = Field(..., max_length=30)
    representative_hex: str = Field(..., max_length=7)
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutColorFilterGroupsId(BaseModel):
    id: str = Field(..., max_length=100)
    hue_family: str = Field(..., max_length=10)
    display_label: str = Field(..., max_length=30)
    representative_hex: str = Field(..., max_length=7)
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    recipient_user_id: Union[int, float] = Field(...)
    actor_user_id: Union[int, float] = Field(...)
    post_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=20)
    is_read: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipient_user_id: Union[int, float] = Field(...)
    actor_user_id: Union[int, float] = Field(...)
    post_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=20)
    is_read: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostPosts(BaseModel):
    user_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=10)
    image_url: Optional[str]=None
    hex_code: Optional[str]=None
    dominant_color: str = Field(..., max_length=7)
    hue_family: str = Field(..., max_length=10)
    caption: Optional[str]=None
    heart_count: Union[int, float] = Field(...)
    is_trending: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=10)
    image_url: Optional[str]=None
    hex_code: Optional[str]=None
    dominant_color: str = Field(..., max_length=7)
    hue_family: str = Field(..., max_length=10)
    caption: Optional[str]=None
    heart_count: Union[int, float] = Field(...)
    is_trending: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostTrendingSnapshots(BaseModel):
    post_id: Union[int, float] = Field(...)
    heart_count_snapshot: Union[int, float] = Field(...)
    window_start: str = Field(..., max_length=100)
    window_end: str = Field(..., max_length=100)
    is_featured: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutTrendingSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    heart_count_snapshot: Union[int, float] = Field(...)
    window_start: str = Field(..., max_length=100)
    window_end: str = Field(..., max_length=100)
    is_featured: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetHeartsIdQueryParams(BaseModel):
    """Query parameter validation for get_hearts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHeartsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hearts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetColorFilterGroupsIdQueryParams(BaseModel):
    """Query parameter validation for get_color_filter_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteColorFilterGroupsIdQueryParams(BaseModel):
    """Query parameter validation for delete_color_filter_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTrendingSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_trending_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTrendingSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_trending_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
