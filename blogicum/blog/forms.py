from django.contrib.auth import get_user_model
from django.forms import ModelForm
from .models import Comment, Post


class UserForm(ModelForm):
    class Meta:
        model = get_user_model()
        fields = ("first_name", "last_name", "username", "email")


class PostForm(ModelForm):
    class Meta:
        model = Post
        fields = ("title", "text", 'image', "pub_date", "category", "location")


class CommentForm(ModelForm):
    class Meta:
        model = Comment
        # Пользователь вводит только текст комментария.
        fields = ('text',)
