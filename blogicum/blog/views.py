from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render, redirect
from django.utils.timezone import now
from .models import Category, Comment, Post
from .forms import CommentForm, PostForm, UserForm


def filtered_select_posts(posts):
    return posts.select_related(
        'author', 'category', 'location'
    ).filter(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    )


def index(request):
    post_list = filtered_select_posts(Post.objects)
    paginator = Paginator(post_list, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'blog/index.html', {'page_obj': page_obj})


def post_detail(request, post_id):
    # автор может открыть любую свою публикацию
    post = None
    if request.user.is_authenticated:
        post = Post.objects.filter(
            author=request.user,
            pk=post_id
        ).first()

    # остальным доступны только опубликованные посты
    if post is None:
        post = get_object_or_404(
            filtered_select_posts(Post.objects),
            pk=post_id
        )

    # пустая форма нового комментария
    form = CommentForm()

    # комментарии выбранного поста
    comments = post.comments.select_related('author')

    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form,
        'comments': comments,
    })


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    post_list = filtered_select_posts(category.posts)
    paginator = Paginator(post_list, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'blog/category.html', {
        'page_obj': page_obj,
        'category': category,
    })


def profile(request, username):
    User = get_user_model()
    # ищет пользователя или возвращает 404
    profile = get_object_or_404(User, username=username)

    # владелец видит все публикации
    if request.user == profile:
        post_list = Post.objects.filter(author=profile)
    # остальные видят только опубликованные
    else:
        post_list = filtered_select_posts(
            Post.objects).filter(author=profile)

    # "Подключите к проекту пагинацию и настройте вывод не более 10 публикаций"
    paginator = Paginator(post_list, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        "blog/profile.html",
        {"profile": profile,
         "page_obj": page_obj,
         })


# допускает только вошедшего пользователя
@login_required
def edit_profile(request):
    form = UserForm(
        request.POST or None,
        # редактируем данные текущего пользователя
        instance=request.user
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        # после сохранения возвращает на профиль
        return redirect(
            "blog:profile",
            username=request.user.username
        )

    return render(request, "blog/user.html", {"form": form})


# только авторизованный пользователь может создавать посты
@login_required
def create_post(request):
    if request.method == "POST":
        # Получаем данные формы и прикреплённые файлы
        form = PostForm(
            request.POST,
            request.FILES
        )
        if form.is_valid():
            # создаём объект, пока без сохранения в БД
            post = form.save(commit=False)
            # назначаем автором текущего пользователя
            post.author = request.user
            post.save()
            return redirect(
                "blog:profile",
                username=request.user.username
            )
    else:
        # при открытии страницы показываем пустую форму
        form = PostForm()

    return render(request, "blog/create.html", {"form": form})


def edit_post(request, post_id):
    # ищем пост по его ID
    post = get_object_or_404(Post, pk=post_id)
    # если текущий пользователь не автор,
    # отправляем его на страницу публикации
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post.id)

    # при отправке формы сохраняем изменения
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect(
                'blog:post_detail',
                post_id=post.id
            )
    else:
        # показываем форму с данными существующего поста
        form = PostForm(instance=post)

    return render(request, 'blog/create.html', {'form': form})


def delete_post(request, post_id):
    # находим публикацию по ID
    post = get_object_or_404(Post, pk=post_id)

    # удалять публикацию может только автор
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post.id)

    # удаляем после подтверждения
    if request.method == "POST":
        post.delete()
        return redirect("blog:index")

    # передаём пост в форму для страницы подтверждения
    form = PostForm(instance=post)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def add_comment(request, post_id):
    # находим опубликованный пост
    post = get_object_or_404(
        filtered_select_posts(Post.objects),
        pk=post_id
    )

    if request.method == 'POST':
        # получаем данные формы
        form = CommentForm(request.POST)
        if form.is_valid():
            # создаём комментарий без сохранения
            comment = form.save(commit=False)
            # назначаем автора и публикацию
            comment.author = request.user
            comment.post = post
            # сохраняем комментарий
            comment.save()
            # возвращаем пользователя на страницу поста
            return redirect('blog:post_detail', post_id=post.id)

        # Если форма невалидна, показываем ошибки.
        return render(request, 'blog/detail.html', {
            'post': post,
            'form': form,
            'comments': post.comments.select_related('author'),
        })

    # при обычном открытии адреса возвращаем на пост
    return redirect('blog:post_detail', post_id=post.id)


def edit_comment(request, post_id, comment_id):
    # находим комментарий к указанному посту
    comment = get_object_or_404(
        Comment, pk=comment_id, post_id=post_id
    )

    # редактировать может только автор
    if request.user != comment.author:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        # instance указывает, какой комментарий изменяем
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', post_id=post_id)
    else:
        form = CommentForm(instance=comment)

    return render(request, 'blog/comment.html', {
        'form': form,
        'comment': comment,
    })


def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment, pk=comment_id, post_id=post_id
    )

    # проверяем авторство
    if request.user != comment.author:
        return redirect('blog:post_detail', post_id=post_id)

    # удаляем после подтверждения
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/comment.html', {
        'comment': comment,
    })
