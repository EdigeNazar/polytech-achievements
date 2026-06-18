from django import template
import hashlib
from pathlib import Path

register = template.Library()

@register.filter
def avatar_color(username):
    # Палитра красивых ярких цветов (Material Design)
    colors = [
        '#00897b', '#e53935', '#1e88e5', '#3949ab', '#43a047', 
        '#5e35b1', '#d81b60', '#f4511e', '#fb8c00', '#8e24aa'
    ]
    # Переводим логин в хэш, а затем в число
    # Тот самый алгоритм, который гарантирует, что цвет всегда одинаковый для одного имени
    hash_val = int(hashlib.md5(str(username).encode('utf-8')).hexdigest(), 16)
    
    # Берем остаток от деления на количество цветов
    return colors[hash_val % len(colors)]


@register.filter
def profile_avatar_color(user):
    profile = getattr(user, "profile", None)
    color = getattr(profile, "avatar_color", "")
    return color or avatar_color(getattr(user, "username", user))


@register.filter
def file_extension(file_field):
    if not file_field:
        return ""

    name = getattr(file_field, "name", str(file_field))
    return Path(name).suffix.lower()


@register.filter
def file_basename(file_field):
    if not file_field:
        return ""

    name = getattr(file_field, "name", str(file_field))
    return Path(name).name


@register.filter
def is_image_file(file_field):
    return file_extension(file_field) in {".jpg", ".jpeg", ".png", ".gif"}


@register.filter
def is_pdf_file(file_field):
    return file_extension(file_field) == ".pdf"
