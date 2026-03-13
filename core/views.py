from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import HttpResponseRedirect, redirect, render
from django.urls import reverse

from .forms import BloodRequestForm, DonationRequestForm, DonorSignUpForm, PatientSignUpForm
from .models import BloodGroup, BloodRequest, DonationRequest, Donor, User


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/home.html')


def donor_signup(request):
    if request.method == 'POST':
        form = DonorSignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Donor account created. Please login.')
            return redirect('login')
    else:
        form = DonorSignUpForm()
    return render(request, 'core/signup.html', {'form': form, 'user_type': 'Donor'})


def patient_signup(request):
    if request.method == 'POST':
        form = PatientSignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient account created. Please login.')
            return redirect('login')
    else:
        form = PatientSignUpForm()
    return render(request, 'core/signup.html', {'form': form, 'user_type': 'Patient'})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'core/login.html')


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    stock = BloodGroup.objects.all().order_by('name')
    total_donation_requests = DonationRequest.objects.count()
    approved_donations = DonationRequest.objects.filter(status='approved').count()
    total_requests = BloodRequest.objects.count()
    approved_blood_requests = BloodRequest.objects.filter(status='approved').count()
    context = {
        'stock': stock,
        'total_donation_requests': total_donation_requests,
        'approved_donations': approved_donations,
        'total_requests': total_requests,
        'approved_blood_requests': approved_blood_requests,
    }
    if request.user.is_donor():
        donor = Donor.objects.filter(user=request.user).first()
        donation_history = DonationRequest.objects.filter(donor=request.user)
        blood_history = BloodRequest.objects.filter(requester=request.user)
        request_counts = {
            'made': blood_history.count(),
            'approved': blood_history.filter(status='approved').count(),
            'pending': blood_history.filter(status='pending').count(),
            'rejected': blood_history.filter(status='rejected').count(),
        }
        context.update({'donor': donor, 'donation_history': donation_history, 'blood_history': blood_history, 'request_counts': request_counts})
    elif request.user.is_patient():
        blood_history = BloodRequest.objects.filter(requester=request.user)
        request_counts = {
            'made': blood_history.count(),
            'approved': blood_history.filter(status='approved').count(),
            'pending': blood_history.filter(status='pending').count(),
            'rejected': blood_history.filter(status='rejected').count(),
        }
        context.update({'blood_history': blood_history, 'request_counts': request_counts})
    return render(request, 'core/dashboard.html', context)


@login_required
def donate_blood(request):
    if not request.user.is_donor():
        return redirect('dashboard')
    if request.method == 'POST':
        form = DonationRequestForm(request.POST)
        if form.is_valid():
            dr = form.save(commit=False)
            dr.donor = request.user
            dr.save()
            messages.success(request, 'Donation request sent and pending admin approval.')
            return redirect('dashboard')
    else:
        form = DonationRequestForm()
    return render(request, 'core/donate.html', {'form': form})


@login_required
def request_blood(request):
    if not (request.user.is_donor() or request.user.is_patient()):
        return redirect('dashboard')
    if request.method == 'POST':
        form = BloodRequestForm(request.POST)
        if form.is_valid():
            br = form.save(commit=False)
            br.requester = request.user
            br.save()
            messages.success(request, 'Blood request made and pending admin approval.')
            return redirect('dashboard')
    else:
        form = BloodRequestForm()
    return render(request, 'core/request_blood.html', {'form': form})

