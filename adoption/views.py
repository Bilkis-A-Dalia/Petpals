from urllib import request
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from pets.models import Pet
from .models import AdoptionRequest
from chat.models import Message 

# Create an adoption request
@login_required
def adoption_request(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)

    # Prevent users from adopting their own pet
    if pet.posted_by == request.user:
        messages.warning(request, "You cannot adopt your own pet.")
        return redirect('pet_detail', pk=pet.id)

    # Prevent duplicate requests for same pet
    existing_request = AdoptionRequest.objects.filter(pet=pet, requester=request.user).first()
    if existing_request:
        messages.info(request, "You’ve already sent a request for this pet.")
        return redirect('adoption_list')

    if request.method == 'POST':
        message = request.POST.get('message', '')
        AdoptionRequest.objects.create(
            pet=pet,
            requester=request.user,
            message=message
        )
        messages.success(request, " Adoption request sent successfully!")
        return redirect('adoption_list')

    return render(request, 'adoption_request.html', {'pet': pet})




@login_required
def adoption_list(request):
    # Requests for your pets (you are the owner)
    my_pets = Pet.objects.filter(posted_by=request.user)
    incoming_requests = AdoptionRequest.objects.filter(pet__in=my_pets).order_by('-created_at')

    # Requests you have made for other pets
    my_requests = AdoptionRequest.objects.filter(requester=request.user).order_by('-created_at')

    if request.method == 'POST':
        req_id = request.POST.get('request_id')
        action = request.POST.get('action')
        adoption_req = get_object_or_404(AdoptionRequest, id=req_id, pet__posted_by=request.user)

        if action == 'approve':
            adoption_req.status = 'Approved'
            adoption_req.pet.available = False  # mark pet as adopted
            adoption_req.pet.save()

            # Auto-start chat between pet owner and requester
            Message.objects.create(
                sender=request.user,  # pet owner
                receiver=adoption_req.requester,  # requester
                content=f"Hi {adoption_req.requester.username}, your adoption request for {adoption_req.pet.name} has been approved! 🎉"
            )

            messages.success(request, f"You approved {adoption_req.requester.username}'s request for {adoption_req.pet.name}.")

        elif action == 'reject':
            adoption_req.status = 'Rejected'
            messages.info(request, f"You rejected {adoption_req.requester.username}'s request for {adoption_req.pet.name}.")

        adoption_req.save()
        return redirect('adoption_list')

    context = {
    'incoming_requests': incoming_requests,
    'my_requests': my_requests,
    }
    return render(request, 'adoption_list.html', context)


#  Detailed view of a single adoption request
@login_required
def adoption_detail(request, request_id):
    adoption_request = get_object_or_404(AdoptionRequest, id=request_id)

    # Allow only owner of pet or requester to view detail
    if adoption_request.pet.posted_by != request.user and adoption_request.requester != request.user:
        messages.error(request, "You don’t have permission to view this request.")
        return redirect('adoption_list')

    return render(request, 'adoption_detail.html', {'adoption_request': adoption_request})


