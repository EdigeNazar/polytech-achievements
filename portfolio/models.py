from django.conf import settings
from django.db import models
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from .validators import validate_certificate_file


AVATAR_COLOR_CHOICES = [
    ('#0f766e', 'Бирюзовый'),
    ('#2563eb', 'Синий'),
    ('#7c3aed', 'Фиолетовый'),
    ('#db2777', 'Розовый'),
    ('#dc2626', 'Красный'),
    ('#ea580c', 'Оранжевый'),
    ('#b45309', 'Янтарный'),
    ('#16a34a', 'Зелёный'),
    ('#475569', 'Графитовый'),
]


class Achievement(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название")
    issuer = models.CharField(max_length=100, verbose_name="Организация")
    date_received = models.DateField(verbose_name="Дата получения")
    description = models.TextField(verbose_name="Описание")
    certificate_file = models.FileField(
        upload_to='certificates/',
        validators=[validate_certificate_file],
        verbose_name="Файл сертификата",
    )
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Владелец")

    class Meta:
        ordering = ['-date_received', '-id']
        indexes = [
            models.Index(fields=['-date_received', '-id']),
            models.Index(fields=['owner', '-date_received']),
            models.Index(fields=['issuer']),
        ]

    def __str__(self):
        return self.title

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    job_title = models.CharField(max_length=100, blank=True, verbose_name="Должность")
    avatar = models.ImageField(upload_to='profile_pics/', blank=True, verbose_name="Аватар")
    avatar_color = models.CharField(
        max_length=7,
        choices=AVATAR_COLOR_CHOICES,
        default='#0f766e',
        verbose_name="Цвет аватарки",
    )
    bio = models.TextField(max_length=500, blank=True, verbose_name="О себе")

    def __str__(self):
        return f'{self.user.username} Profile'


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_user_profile(sender, instance, **kwargs):
    Profile.objects.get_or_create(user=instance)


@receiver(pre_save, sender=Achievement)
def delete_replaced_certificate_file(sender, instance, **kwargs):
    if not instance.pk:
        return

    try:
        old_file = Achievement.objects.get(pk=instance.pk).certificate_file
    except Achievement.DoesNotExist:
        return

    new_file = instance.certificate_file
    if old_file and old_file.name and old_file != new_file:
        old_file.delete(save=False)


@receiver(post_delete, sender=Achievement)
def delete_certificate_file(sender, instance, **kwargs):
    if instance.certificate_file and instance.certificate_file.name:
        instance.certificate_file.delete(save=False)


@receiver(pre_save, sender=Profile)
def delete_replaced_avatar_file(sender, instance, **kwargs):
    if not instance.pk:
        return

    try:
        old_file = Profile.objects.get(pk=instance.pk).avatar
    except Profile.DoesNotExist:
        return

    new_file = instance.avatar
    if old_file and old_file.name and old_file != new_file:
        old_file.delete(save=False)


@receiver(post_delete, sender=Profile)
def delete_avatar_file(sender, instance, **kwargs):
    if instance.avatar and instance.avatar.name:
        instance.avatar.delete(save=False)
