from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from django.views.generic import TemplateView


class AboutView(TemplateView):
    # шаблон страницы «О проекте»
    template_name = 'pages/about.html'


class RulesView(TemplateView):
    # шаблон страницы «Правила»
    template_name = 'pages/rules.html'


def csrf(request, reason=""):
    return render(request, "pages/403csrf.html", status=403)


def page_404(request, exception):
    return render(request, "pages/404.html", status=404)


def server_error(request):
    return render(request, "pages/500.html", status=500)


# регистрация пользователей
def registration(request):
    form = UserCreationForm(request.POST or None)
    # проверяет данные
    if request.method == "POST" and form.is_valid():
        form.save()
        # после регистрации отправляет на страницу входа
        return redirect("login")

    return render(
        request,
        "registration/registration_form.html",
        {"form": form, })
