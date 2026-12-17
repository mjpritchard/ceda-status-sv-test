import datetime as dt
import typing
from enum import Enum
from typing import Annotated, Optional

import pydantic
from pydantic import BaseModel, Field, HttpUrl

INPUT_DATE_FORMAT = "%Y-%m-%dT%H:%M"

T = typing.TypeVar("T")


def check_date_format(value: T) -> T:
    """Makes sure the datetime format matches what the MOTD and CEDA status page expect"""
    if isinstance(value, str):
        dt.datetime.strptime(value, INPUT_DATE_FORMAT)
    return value


def empty_url_to_none(value: object) -> object:
    if value == "":
        return None
    return value


class Status(Enum):
    """A set of pre-defined statuses for an incident"""

    DOWN = "down"
    RESOLVED = "resolved"
    DEGRADED = "degraded"
    AT_RISK = "at risk"


class Update(BaseModel):
    """An update contains further details and an optional URL for more info"""

    date: Annotated[dt.datetime, pydantic.BeforeValidator(check_date_format)]
    details: str
    url: Annotated[Optional[HttpUrl], pydantic.BeforeValidator(empty_url_to_none)] = (
        None
    )

    @pydantic.field_serializer("date")
    def serialize_date(
        self, date: dt.datetime, _info: pydantic.FieldSerializationInfo
    ) -> str:
        return str(date.strftime(INPUT_DATE_FORMAT))


class Incident(BaseModel):
    """An incident contains details and a list of updates associated with it"""

    status: Status
    affectedServices: str
    summary: str
    date: Annotated[dt.datetime, pydantic.BeforeValidator(check_date_format)]
    updates: list[Update] = Field(min_length=1)

    @pydantic.field_serializer("date")
    def serialize_date(
        self, date: dt.datetime, _info: pydantic.FieldSerializationInfo
    ) -> str:
        return str(date.strftime(INPUT_DATE_FORMAT))


class StatusPage(BaseModel):
    """The root of the status page object, containing a list of incidents"""

    incidents: list[Incident]
