from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST


def login_view(request):
    # A signed-in member has no reason to see the login form again
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)

    if request.method == 'POST':
        uname = request.POST.get('username', '').strip()
        pwd = request.POST.get('password', '')

        # authenticate() only CHECKS the credentials; it returns a User or None
        user = authenticate(request, username=uname, password=pwd)

        if user is not None:
            # login() is what actually starts the session and sets the cookie
            login(request, user)

            # If @login_required sent them here, return them where they were headed
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}
            ):
                return redirect(next_url)
            return redirect(settings.LOGIN_REDIRECT_URL)

        # Same message whether the username or the password was wrong,
        # so the form does not reveal which usernames exist
        messages.error(request, 'Invalid username or password. Please try again.')

    return render(request, 'lounge/login.html', {'next': request.GET.get('next', '')})


@login_required
def dashboard(request):
    # Never runs for a signed-out visitor: Django redirects to LOGIN_URL first
    return render(request, 'lounge/dashboard.html')


@require_POST
def logout_view(request):
    # logout() ends the session; POST-only so another site cannot sign users out via a link
    logout(request)
    messages.success(request, 'You have been signed out.')
    return redirect(settings.LOGOUT_REDIRECT_URL)
