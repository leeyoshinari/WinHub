#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Author: leeyoshinari

import time
from litestar import Request
from litestar.exceptions import HTTPException
from mycloud.models import SessionBase
from mycloud.database import Sessions
from settings import TOKEN_EXPIRE_TIME


# 校验用户是否登陆，返回用户名, 每次请求更新 session 过期时间
# 从 cookie 中校验
async def auth(request: Request) -> SessionBase:
    lang = request.headers.get('lang', 'en')
    ip = request.headers.get('x-real-ip', '')
    user_id = request.cookies.get("u", "")
    session_id = request.cookies.get("token", None)
    try:
        session: Sessions = await Sessions.get_one(user_id)
        current_time = int(time.time())
        if session.session_id == session_id and session.expires > current_time:
            await Sessions.update(session.user_id, expires=current_time + TOKEN_EXPIRE_TIME)
            return SessionBase(username=session.user_id, groupname=session.group_id, ip=ip, lang=lang, token=session.session_id)
        else:
            raise HTTPException(status_code=401)
    except:
        raise HTTPException(status_code=401)


# 从 url 中校验
async def auth_url(request: Request) -> SessionBase:
    lang = request.query_params.get('lang', 'en')
    ip = request.headers.get('x-real-ip', '')
    user_id = request.query_params.get('u', '')
    session_id = request.query_params.get("token", None)
    try:
        session: Sessions = await Sessions.get_one(user_id)
        current_time = int(time.time())
        if session.session_id == session_id and session.expires > current_time:
            await Sessions.update(session.user_id, expires=current_time + TOKEN_EXPIRE_TIME)
            return SessionBase(username=session.user_id, groupname=session.group_id, ip=ip, lang=lang, token=session.session_id)
        else:
            raise HTTPException(status_code=401)
    except:
        raise HTTPException(status_code=401)


# # 从 cookie 或 url 中校验，用于既有 cookie 又有 url 校验的场景
# def auth_uc(request: Request) -> SessionBase:
#     username = request.query_params.get('u', None)
#     lang = request.query_params.get('lang', None)
#     ip = request.headers.get('x-real-ip', '')
#     token = request.query_params.get("token", None)
#     if not username or not lang or not token:
#         username = request.cookies.get("u", 's')
#         lang = request.headers.get('lang', 'en')
#         token = request.cookies.get("token", None)
#     if not username or username not in TOKENs or token != TOKENs[username]:
#         raise HTTPException(status_code=401)
#     return SessionBase(username=username, ip=ip, lang=lang)


# 不校验，只获取信息
async def no_auth(request: Request) -> SessionBase:
    username = request.query_params.get('u', '')
    groupname = request.query_params.get('g', '')
    lang = request.query_params.get('lang', 'en')
    if not username or not lang:
        username = request.cookies.get("u", '')
        groupname = request.cookies.get("g", '')
        lang = request.headers.get('lang', 'en')
    ip = request.headers.get('x-real-ip', '')
    return SessionBase(username=username, groupname=groupname, ip=ip, lang=lang, token="")
