#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================================= 
# 合规声明 / COMPLIANCE NOTICE
# 1. 本脚本仅用于分析、审计用户拥有或已获得明确授权的网站。
# 2. 严禁用于未授权扫描、攻击、渗透、压测或任何违法用途。
# 3. 本脚本仅解析调用方传入的 HTML/URL 文本，内置插件不主动发起网络请求。
# 4. 使用者应自行确保遵守目标网站 robots.txt、服务条款及当地法律法规。
# ============================================================================= 

"""
插件工具函数
提供通用的参数处理功能
"""

import ipaddress
from urllib.parse import urlparse


def parse_bool(value, default=True):
    """
    智能解析布尔值，支持多种格式
    
    Args:
        value: 要解析的值
        default: 默认值（当无法解析时使用）
    
    Returns:
        bool: 解析后的布尔值
    """
    if isinstance(value, bool):
        return value
    
    if isinstance(value, str):
        value_lower = value.lower().strip()
        if value_lower in ['true', '1', 'yes', 'on', 'enabled', '启用', '是']:
            return True
        elif value_lower in ['false', '0', 'no', 'off', 'disabled', '禁用', '否']:
            return False
    
    return default

def parse_int(value, default=0):
    """
    解析整数参数
    
    Args:
        value: 要解析的值
        default: 默认值
    
    Returns:
        int: 解析后的整数值
    """
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

def parse_float(value, default=0.0):
    """
    解析浮点数参数
    
    Args:
        value: 要解析的值
        default: 默认值
    
    Returns:
        float: 解析后的浮点数值
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def parse_string(value, default=""):
    """
    解析字符串参数
    
    Args:
        value: 要解析的值
        default: 默认值
    
    Returns:
        str: 解析后的字符串值
    """
    if value is None:
        return default
    return str(value).strip() or default


# =============================================================================
# 网络安全校验（供需要主动请求的插件复用，避免被当作扫描/攻击源）
# =============================================================================

def is_http_url(value):
    """仅允许 http/https 绝对地址。"""
    try:
        parsed = urlparse(str(value or "").strip())
    except Exception:
        return False
    return parsed.scheme.lower() in ("http", "https") and bool(parsed.hostname)


def is_public_host(host):
    """拒绝 localhost、回环、私网、链路本地及云元数据等非公网主机。"""
    if not host:
        return False
    host = str(host).strip().strip("[]").lower()
    if host == "localhost" or host.endswith(".localhost"):
        return False
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        # 域名：无法离线判断解析结果，交由调用方白名单收紧
        return True
    return not (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    )


def assert_authorized_url(url, allowed_hosts=None):
    """
    校验待访问 URL：协议、主机公网性、可选白名单。
    不通过时抛出 ValueError，通过时返回解析后的 URL 字符串。
    """
    if not is_http_url(url):
        raise ValueError("仅允许 http/https 绝对地址")

    parsed = urlparse(str(url).strip())
    host = (parsed.hostname or "").lower()
    if not is_public_host(host):
        raise ValueError("禁止访问本地、私网或云元数据地址")

    if allowed_hosts:
        normalized = {str(h).strip().lower() for h in allowed_hosts if str(h).strip()}
        if normalized and host not in normalized:
            raise ValueError("目标主机不在授权白名单内")

    return parsed.geturl()

