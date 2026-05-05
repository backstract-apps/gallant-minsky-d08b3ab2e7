from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ColorFilterGroups(Base):
    __tablename__ = "color_filter_groups"

    id = Column(Integer, primary_key=True, autoincrement=True)
    hue_family = Column(String)
    display_label = Column(String)
    representative_hex = Column(String)
    sort_order = Column(Integer)


class Hearts(Base):
    __tablename__ = "hearts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    post_id = Column(Integer)
    created_at = Column(String, nullable=True)


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient_user_id = Column(Integer)
    actor_user_id = Column(Integer)
    post_id = Column(Integer)
    type = Column(String)
    is_read = Column(Integer)
    created_at = Column(String, nullable=True)


class Posts(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    type = Column(String)
    image_url = Column(String, nullable=True)
    hex_code = Column(String, nullable=True)
    dominant_color = Column(String)
    hue_family = Column(String)
    caption = Column(String, nullable=True)
    heart_count = Column(Integer)
    is_trending = Column(Integer)
    created_at = Column(String, nullable=True)


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String)
    avatar_url = Column(String, nullable=True)
    created_at = Column(String, nullable=True)


class TrendingSnapshots(Base):
    __tablename__ = "trending_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer)
    heart_count_snapshot = Column(Integer)
    window_start = Column(String)
    window_end = Column(String)
    is_featured = Column(Integer)
    created_at = Column(String, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at = Column(String, nullable=True)


