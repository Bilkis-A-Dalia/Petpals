from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from .models import Message

@login_required
def chat_home(request):
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat_home.html', {'users': users})

@login_required
def chat_room(request, username):
    receiver = get_object_or_404(User, username=username)

    # Fetch messages (both directions)
    messages = Message.objects.filter(
        sender__in=[request.user, receiver],
        receiver__in=[request.user, receiver]
    ).order_by('timestamp')

    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat_home.html', {
        'receiver': receiver,
        'users': users,
        'messages': messages
    })

@login_required
def send_message(request):
    if request.method == "POST":
        receiver_id = request.POST.get("receiver_id")
        content = request.POST.get("content", "").strip()

        if not receiver_id or not content:
            return JsonResponse({"status": "error", "message": "Missing data"}, status=400)

        receiver = get_object_or_404(User, id=receiver_id)
        Message.objects.create(sender=request.user, receiver=receiver, content=content)
        return JsonResponse({"status": "ok"})

    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)
