from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Pet
from .forms import PetForm

def pet_list(request):
    pets = Pet.objects.all()
    return render(request, 'pet_list.html', {'pets': pets})

def pet_detail(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    return render(request, 'pet_detail.html', {'pet': pet})

@login_required
def pet_create(request):
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            pet.posted_by = request.user
            pet.save()
            messages.success(request, 'Pet added successfully!')
            return redirect('pet_list')
    else:
        form = PetForm()
    return render(request, 'pet_create.html', {'form': form})

@login_required
def pet_update(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    if pet.posted_by != request.user:
        messages.error(request, "You can only edit your own pet listings.")
        return redirect('pet_list')
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES, instance=pet)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pet details updated successfully!')
            return redirect('pet_detail', pk=pet.pk)
    else:
        form = PetForm(instance=pet)
    return render(request, 'pet_update.html', {'form': form, 'pet': pet})

@login_required
def pet_delete(request, pk):
    pet = get_object_or_404(Pet, pk=pk)
    if pet.posted_by != request.user:
        messages.error(request, "You can only delete your own pet listings.")
        return redirect('pet_list')
    if request.method == 'POST':
        pet.delete()
        messages.success(request, 'Pet removed successfully.')
        return redirect('pet_list')
    return render(request, 'pet_delete.html', {'pet': pet})

def pet_list(request):
    category = request.GET.get('category')
    pets = Pet.objects.all()
    if category:
        pets = pets.filter(pet_type=category)
    return render(request, 'pet_list.html', {'pets': pets})
