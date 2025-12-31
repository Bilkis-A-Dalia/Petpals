from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm, PasswordResetForm
from django.contrib.auth.models import User
from .forms import UserRegisterForm, ProfileUpdateForm
from django.contrib.auth.tokens import default_token_generator
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.core.mail import EmailMultiAlternatives
from .forms import UserRegisterForm
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm

# --- Auth ---
def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # Deactivate account until email confirmation
            user.save()

            # Create email confirmation link
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            confirm_link = f'http://127.0.0.1:8000/users/activate/{uid}/{token}/'

            # Prepare email
            email_subject = 'Confirm Your PetPals Account'
            email_body = render_to_string('confirm_email.html', {
                'confirm_link': confirm_link,
                'user': user,
            })

            try:
                email = EmailMultiAlternatives(email_subject, '', to=[user.email])
                email.attach_alternative(email_body, "text/html")
                email.send()
                messages.success(request, 'Account created! Please check your email to verify your account.')
                return redirect('login')
            except Exception as e:
                messages.error(request, f'Error sending verification email: {e}')

    else:
        form = UserRegisterForm()

    return render(request, 'register.html', {'form': form})

def activate(request, uid64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uid64))
        user = User._default_manager.get(pk=uid)
    except (User.DoesNotExist, ValueError, TypeError):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, 'Account successfully activated. You can now log in.')
        return redirect('login')
    else:
        messages.error(request, 'Invalid activation link. Please try again or contact support.')
        return redirect('register')
    
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('profile')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def profile(request):
    profile = request.user.profile
    return render(request, 'profile.html', {'profile': profile})


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user.profile)
    return render(request, 'edit_profile.html', {'form': form})


@login_required
def password_change(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password updated successfully!')
            return redirect('profile')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'pass_change.html', {'form': form})

from django.urls import reverse

# ==============================
#  Reset password - send email link
# ==============================
def reset_password(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            users = User.objects.filter(email=email)

            if users.exists():
                user = users.first()

                # Generate token and uid
                token = default_token_generator.make_token(user)
                uid = urlsafe_base64_encode(force_bytes(user.pk))

                # Build reset link dynamically
                reset_link = request.build_absolute_uri(
                    reverse('password_change_confirm', kwargs={'uidb64': uid, 'token': token})
                )

                # Prepare email
                email_subject = "PetPals Password Reset Request"
                email_body = render_to_string('password_reset_email.html', {
                    'reset_link': reset_link,
                    'user': user,
                })

                try:
                    email_message = EmailMultiAlternatives(email_subject, '', to=[user.email])
                    email_message.attach_alternative(email_body, 'text/html')
                    email_message.send()
                    messages.success(request, 'Password reset link has been sent to your email.')
                    return redirect('login')
                except Exception as e:
                    messages.error(request, f"Error sending email: {e}")
            else:
                messages.error(request, 'No account found with that email address.')
    else:
        form = PasswordResetForm()

    return render(request, 'reset_password.html', {'form': form})

# ==============================
#  Confirm reset - set new password
# ==============================
def password_change_confirm(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User._default_manager.get(pk=uid)
    except (User.DoesNotExist, ValueError, TypeError):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Your password has been reset successfully! You can now log in.')
                return redirect('login')
        else:
            form = SetPasswordForm(user)
        return render(request, 'pass_change.html', {'form': form})
    else:
        messages.error(request, 'Invalid or expired reset link.')
        return redirect('reset_password')


# --- Static pages ---
def about(request):
    return render(request, 'about.html')

def services(request):
    return render(request, 'services.html')

def confirm_email(request):
    return render(request, 'confirm_email.html')
