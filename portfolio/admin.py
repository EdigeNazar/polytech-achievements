from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html

from .models import Achievement, Profile
from .validators import validate_avatar_file


admin.site.site_header = 'POLYTECH achievements'
admin.site.site_title = 'Панель управления проектом'
admin.site.index_title = 'Администрирование преподавателей и достижений'


class ProfileAdminForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = '__all__'

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar in (None, False):
            return avatar
        validate_avatar_file(avatar)
        return avatar


class ProfileInline(admin.StackedInline):
    model = Profile
    form = ProfileAdminForm
    can_delete = False
    extra = 0
    fields = ('job_title', 'bio', 'avatar', 'avatar_preview')
    readonly_fields = ('avatar_preview',)

    def avatar_preview(self, obj):
        if obj.avatar and obj.avatar.name:
            return format_html(
                '<img src="{}" alt="Аватар" style="width:64px;height:64px;border-radius:50%;object-fit:cover;border:2px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.12);">',
                obj.avatar.url,
            )
        return 'Аватар не загружен'

    avatar_preview.short_description = 'Превью'


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'date_received', 'file_kind')
    list_filter = ('date_received',)
    search_fields = ('title', 'issuer', 'description', 'owner__username')
    autocomplete_fields = ('owner',)
    list_select_related = ('owner',)
    date_hierarchy = 'date_received'
    ordering = ('-date_received', '-id')

    def file_kind(self, obj):
        filename = obj.certificate_file.name.lower()
        if filename.endswith('.pdf'):
            return 'PDF'
        return 'Изображение'

    file_kind.short_description = 'Тип файла'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    form = ProfileAdminForm
    list_display = ('user', 'job_title', 'achievement_total', 'avatar_preview')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'job_title')
    list_select_related = ('user',)
    readonly_fields = ('avatar_preview',)

    def achievement_total(self, obj):
        return obj.user.achievement_set.count()

    achievement_total.short_description = 'Достижений'

    def avatar_preview(self, obj):
        if obj.avatar and obj.avatar.name:
            return format_html(
                '<img src="{}" alt="Аватар" style="width:54px;height:54px;border-radius:50%;object-fit:cover;">',
                obj.avatar.url,
            )
        return 'Нет фото'

    avatar_preview.short_description = 'Аватар'


admin.site.unregister(User)


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    inlines = (ProfileInline,)
    list_display = DjangoUserAdmin.list_display + ('is_active', 'profile_job_title')
    list_select_related = ('profile',)
    search_fields = DjangoUserAdmin.search_fields + ('profile__job_title',)

    def profile_job_title(self, obj):
        return getattr(obj.profile, 'job_title', '')

    profile_job_title.short_description = 'Должность'
