from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Guide

def guide_list(request):
    category = request.GET.get('category')
    if category and category != "All":
        guides = Guide.objects.filter(category=category).order_by('-created_at')
    else:
        guides = Guide.objects.all().order_by('-created_at')
    categories = ["All"] + [c[0] for c in Guide.CATEGORY_CHOICES]
    return render(request, 'guide_list.html', {'guides': guides, 'categories': categories})

def guide_detail(request, pk):
    guide = Guide.objects.get(pk=pk)
    return render(request, 'guide_detail.html', {'guide': guide})

@login_required
def create_guide(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        category = request.POST.get('category')
        content = request.POST.get('content')
        image = request.FILES.get('image')

        if title and content:
            Guide.objects.create(
                author=request.user,
                title=title,
                category=category,
                content=content,
                image=image
            )
            messages.success(request, "Your guide has been posted successfully!")
            return redirect('guide_list')

    categories = [c[0] for c in Guide.CATEGORY_CHOICES]
    return render(request, 'create_guide.html', {'categories': categories})
