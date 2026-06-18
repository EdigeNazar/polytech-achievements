from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError


ALLOWED_CERTIFICATE_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".gif"}
MAX_CERTIFICATE_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_AVATAR_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
MAX_AVATAR_FILE_SIZE = 3 * 1024 * 1024


def validate_certificate_file(uploaded_file):
    extension = Path(uploaded_file.name).suffix.lower()
    if extension not in ALLOWED_CERTIFICATE_EXTENSIONS:
        allowed = ", ".join(sorted(ext.lstrip(".") for ext in ALLOWED_CERTIFICATE_EXTENSIONS))
        raise ValidationError(
            f"Разрешены только файлы форматов: {allowed}."
        )

    if uploaded_file.size > MAX_CERTIFICATE_FILE_SIZE:
        raise ValidationError("Файл слишком большой. Максимальный размер: 5 МБ.")

    position = uploaded_file.tell()
    try:
        if extension == ".pdf":
            if uploaded_file.read(5) != b"%PDF-":
                raise ValidationError("Файл не является корректным PDF-документом.")
        else:
            try:
                Image.open(uploaded_file).verify()
            except UnidentifiedImageError as exc:
                raise ValidationError("Файл не является корректным изображением.") from exc
    finally:
        uploaded_file.seek(position)


def validate_avatar_file(uploaded_file):
    extension = Path(uploaded_file.name).suffix.lower()
    if extension not in ALLOWED_AVATAR_EXTENSIONS:
        allowed = ", ".join(sorted(ext.lstrip(".") for ext in ALLOWED_AVATAR_EXTENSIONS))
        raise ValidationError(
            f"Для аватара разрешены только файлы форматов: {allowed}."
        )

    if uploaded_file.size > MAX_AVATAR_FILE_SIZE:
        raise ValidationError("Аватар слишком большой. Максимальный размер: 3 МБ.")

    position = uploaded_file.tell()
    try:
        try:
            Image.open(uploaded_file).verify()
        except UnidentifiedImageError as exc:
            raise ValidationError("Файл не является корректным изображением.") from exc
    finally:
        uploaded_file.seek(position)
