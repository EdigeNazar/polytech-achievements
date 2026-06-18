from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.urls import reverse
from .models import Achievement
from .forms import AchievementForm, ProfileEditForm, AchievementEditForm
from django.db.models import Q
from django.contrib.auth.models import User


IMAGE_FILE_QUERY = (
    Q(certificate_file__iendswith='.jpg') |
    Q(certificate_file__iendswith='.jpeg') |
    Q(certificate_file__iendswith='.png') |
    Q(certificate_file__iendswith='.gif')
)


def csrf_failure(request, reason=''):
    messages.warning(
        request,
        'Сессия формы устарела. Обновите страницу и повторите действие.',
    )
    if request.path.startswith(reverse('login')):
        return redirect('login')
    if request.path.startswith('/accounts/logout/'):
        return redirect('home')
    return redirect(request.META.get('HTTP_REFERER') or 'home')


def filter_achievements(queryset, query='', file_type=''):
    if query:
        queryset = queryset.filter(
            Q(title__icontains=query) |
            Q(issuer__icontains=query) |
            Q(description__icontains=query)
        )

    if file_type == 'pdf':
        queryset = queryset.filter(certificate_file__iendswith='.pdf')
    elif file_type == 'image':
        queryset = queryset.filter(IMAGE_FILE_QUERY)

    return queryset


def achievement_stats(queryset):
    return {
        'total': queryset.count(),
        'pdf_count': queryset.filter(certificate_file__iendswith='.pdf').count(),
        'image_count': queryset.filter(IMAGE_FILE_QUERY).count(),
    }


def home(request):
    query = request.GET.get('search', '').strip()
    file_type = request.GET.get('file_type', '').strip()

    achievements = filter_achievements(
        Achievement.objects.select_related('owner', 'owner__profile'),
        query=query,
        file_type=file_type,
    )

    page_obj = Paginator(achievements, 9).get_page(request.GET.get('page'))
    all_achievements = Achievement.objects.all()
    stats = achievement_stats(all_achievements)
    stats['teachers'] = User.objects.exclude(is_superuser=True).count()

    return render(request, 'portfolio/home.html', {
        'achievements': page_obj.object_list,
        'page_obj': page_obj,
        'query': query,
        'selected_file_type': file_type,
        'stats': stats,
    })


def signup(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        messages.info(
            request,
            'Для доступа войдите доменной учётной записью. Новый профиль будет отправлен на подтверждение администратору.',
        )
        return redirect('login')

    return render(request, 'registration/signup.html')


@login_required
def profile(request):
    user_achievements = Achievement.objects.select_related('owner', 'owner__profile').filter(owner=request.user)
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлён.')
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user.profile)
    stats = achievement_stats(user_achievements)
    return render(request, 'portfolio/profile.html', {'achievements': user_achievements, 'form': form, 'stats': stats})


@login_required
def add_achievement(request):
    if request.method == 'POST':
        form = AchievementForm(request.POST, request.FILES)
        if form.is_valid():
            achievement = form.save(commit=False)
            achievement.owner = request.user
            achievement.save()
            messages.success(request, 'Достижение добавлено.')
            return redirect('home')
    else:
        form = AchievementForm()
    return render(request, 'portfolio/add_achievement.html', {'form': form})


@login_required
def edit_achievement(request, pk):
    achievement = get_object_or_404(
        Achievement.objects.select_related('owner'),
        pk=pk,
        owner=request.user,
    )

    if request.method == 'POST':
        form = AchievementEditForm(request.POST, instance=achievement)
        if form.is_valid():
            form.save()
            messages.success(request, 'Описание достижения обновлено.')
            return redirect('profile')
    else:
        form = AchievementEditForm(instance=achievement)
    return render(request, 'portfolio/edit_achievement.html', {'form': form, 'achievement': achievement})


@login_required
def delete_achievement(request, pk):
    achievement = get_object_or_404(
        Achievement.objects.select_related('owner'),
        pk=pk,
        owner=request.user,
    )

    if request.method == 'POST':
        achievement.delete()
        messages.success(request, 'Достижение удалено.')
        return redirect('profile')
    return render(request, 'portfolio/delete_achievement.html', {'achievement': achievement})


def teachers_list(request):
    query = request.GET.get('search', '').strip()
    teachers = User.objects.exclude(is_superuser=True).select_related('profile').annotate(
        achievement_total=Count('achievement')
    ).order_by('first_name', 'last_name', 'username')
    if query:
        teachers = teachers.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(profile__job_title__icontains=query)
        )
    return render(request, 'portfolio/teachers.html', {'teachers': teachers, 'query': query})


def teacher_detail(request, pk):
    teacher = get_object_or_404(User.objects.select_related('profile'), pk=pk)
    achievements = Achievement.objects.select_related('owner', 'owner__profile').filter(owner=teacher)
    stats = achievement_stats(achievements)

    return render(request, 'portfolio/teacher_detail.html', {
        'teacher_profile_user': teacher,
        'achievements': achievements,
        'stats': stats,
    })


def achievement_detail(request, pk):
    achievement = get_object_or_404(
        Achievement.objects.select_related('owner', 'owner__profile'),
        pk=pk,
    )
    related_achievements = Achievement.objects.select_related('owner').filter(
        owner=achievement.owner
    ).exclude(pk=achievement.pk)[:3]
    return render(request, 'portfolio/achievement_detail.html', {
        'achievement': achievement,
        'related_achievements': related_achievements,
    })


def about(request):
    stats = {
        'teachers': User.objects.exclude(is_superuser=True).count(),
        'achievements': Achievement.objects.count(),
    }
    recent_achievements = Achievement.objects.select_related('owner', 'owner__profile')[:3]
    return render(request, 'portfolio/about.html', {
        'stats': stats,
        'recent_achievements': recent_achievements,
    })
