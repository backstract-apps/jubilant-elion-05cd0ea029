from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv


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


async def get_users(request: Request, db: Session):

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


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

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
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "is_unlocked": is_unlocked,
        "created_at_dt": created_at_dt,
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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "is_unlocked": is_unlocked,
            "created_at_dt": created_at_dt,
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


async def get_prompts(request: Request, db: Session):

    query = db.query(models.Prompts)

    prompts_all = query.all()
    prompts_all = (
        [new_data.to_dict() for new_data in prompts_all] if prompts_all else prompts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_all": prompts_all},
    }
    return res


async def get_prompts_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Prompts)
    query = query.filter(and_(models.Prompts.id == id))

    prompts_one = query.first()

    prompts_one = (
        (
            prompts_one.to_dict()
            if hasattr(prompts_one, "to_dict")
            else vars(prompts_one)
        )
        if prompts_one
        else prompts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_one": prompts_one},
    }
    return res


async def post_prompts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrompts,
):
    text: str = raw_data.text
    category: str = raw_data.category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "text": text,
        "category": category,
        "created_at_dt": created_at_dt,
    }
    new_prompts = models.Prompts(**record_to_be_added)
    db.add(new_prompts)
    db.commit()
    db.refresh(new_prompts)
    prompts_inserted_record = new_prompts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_inserted_record": prompts_inserted_record},
    }
    return res


async def put_prompts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromptsId,
):
    id: Union[int, float] = raw_data.id
    text: str = raw_data.text
    category: str = raw_data.category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Prompts)
    query = query.filter(and_(models.Prompts.id == id))
    prompts_edited_record = query.first()

    if prompts_edited_record:
        for key, value in {
            "id": id,
            "text": text,
            "category": category,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(prompts_edited_record, key, value)

        db.commit()

        db.refresh(prompts_edited_record)

        prompts_edited_record = (
            prompts_edited_record.to_dict()
            if hasattr(prompts_edited_record, "to_dict")
            else vars(prompts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_edited_record": prompts_edited_record},
    }
    return res


async def delete_prompts_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Prompts)
    query = query.filter(and_(models.Prompts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prompts_deleted = record_to_delete.to_dict()
    else:
        prompts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prompts_deleted": prompts_deleted},
    }
    return res


async def get_sessions(request: Request, db: Session):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_sessions_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    feature_id: Union[int, float] = raw_data.feature_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "feature_id": feature_id,
        "created_at_dt": created_at_dt,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    feature_id: Union[int, float] = raw_data.feature_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "feature_id": feature_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_sessions_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res


async def get_features(request: Request, db: Session):

    query = db.query(models.Features)

    features_all = query.all()
    features_all = (
        [new_data.to_dict() for new_data in features_all]
        if features_all
        else features_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"features_all": features_all},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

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


async def get_features_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Features)
    query = query.filter(and_(models.Features.id == id))

    features_one = query.first()

    features_one = (
        (
            features_one.to_dict()
            if hasattr(features_one, "to_dict")
            else vars(features_one)
        )
        if features_one
        else features_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"features_one": features_one},
    }
    return res


async def post_features(
    request: Request,
    db: Session,
    raw_data: schemas.PostFeatures,
):
    name: str = raw_data.name
    is_locked: Union[int, float] = raw_data.is_locked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_locked": is_locked,
        "created_at_dt": created_at_dt,
    }
    new_features = models.Features(**record_to_be_added)
    db.add(new_features)
    db.commit()
    db.refresh(new_features)
    features_inserted_record = new_features.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"features_inserted_record": features_inserted_record},
    }
    return res


async def put_features_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFeaturesId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    is_locked: Union[int, float] = raw_data.is_locked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Features)
    query = query.filter(and_(models.Features.id == id))
    features_edited_record = query.first()

    if features_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_locked": is_locked,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(features_edited_record, key, value)

        db.commit()

        db.refresh(features_edited_record)

        features_edited_record = (
            features_edited_record.to_dict()
            if hasattr(features_edited_record, "to_dict")
            else vars(features_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"features_edited_record": features_edited_record},
    }
    return res


async def get_messages(request: Request, db: Session):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_messages_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    session_id: Union[int, float] = raw_data.session_id
    role: str = raw_data.role
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "content": content,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def delete_features_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Features)
    query = query.filter(and_(models.Features.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        features_deleted = record_to_delete.to_dict()
    else:
        features_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"features_deleted": features_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcGFybWl0YXNyaXZhc3RhdjEyNEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIwMzVhNDZiMTRlZWU0Y2E3OWZkNWQ0MGE1NjhhMmI4OSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEyIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBcGFybWl0YVNyaXZhc3RhdiIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc3ODMxNjUwNSwgImV4cGlyeV90aW1lIjogMTc3ODMxNjUwNX3cdWBKveeFCaawq1J-LI45HtVp8jrgub-wca3prrEtoFlBl_8eMKdStyGRck-0x6R34dTnmA6Qm9_PSJN8JIUD",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_11ef18fd2f8c49d28d3970f5f1ec64a7",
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


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization").replace("Bearer ", "")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """nHhWJsnXF57cv2JfTUYGW-BI6A1ch3TT8kiY48O8bkg=""",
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


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: Union[int, float] = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    role: str = raw_data.role
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "content": content,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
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

    secret_key = """nHhWJsnXF57cv2JfTUYGW-BI6A1ch3TT8kiY48O8bkg="""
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


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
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

    secret_key = """nHhWJsnXF57cv2JfTUYGW-BI6A1ch3TT8kiY48O8bkg="""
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
