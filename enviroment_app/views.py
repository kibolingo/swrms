from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import JsonResponse
from .models import CustomUser, WasteReport

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        email    = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        try:
            user_obj = CustomUser.objects.get(email__iexact=email)
            user = authenticate(request, username=user_obj.username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, 'Incorrect password. Please try again.')
        except CustomUser.DoesNotExist:
            messages.error(request, 'No account found with this email.')
    return render(request, 'login.html')

def register_view(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name  = request.POST.get('last_name', '').strip()
        email      = request.POST.get('email', '').strip().lower()
        phone      = request.POST.get('phone', '').strip()
        area       = request.POST.get('area', '').strip()
        password   = request.POST.get('password', '')
        role       = 'resident'

        if CustomUser.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email already registered. Please sign in.')
            return render(request, 'login.html')

        username = email.split('@')[0]
        base = username
        i = 1
        while CustomUser.objects.filter(username=username).exists():
            username = f"{base}{i}"
            i += 1

        user = CustomUser.objects.create_user(
            username=username, email=email, password=password,
            first_name=first_name, last_name=last_name,
            phone=phone, area=area, role=role,
        )
        login(request, user)
        return redirect('dashboard')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def dashboard_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    return render(request, 'index.html', {'user': request.user})

# ── Submit Report ──────────────────────────────────────────
def submit_report(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.method == 'POST':
        waste_type  = request.POST.get('waste_type', '')
        location    = request.POST.get('location', '').strip()
        description = request.POST.get('description', '').strip()
        latitude    = request.POST.get('latitude', None)
        longitude   = request.POST.get('longitude', None)
        photo       = request.FILES.get('photo', None)

        if not waste_type or not location:
            return JsonResponse({'success': False, 'error': 'Waste type and location are required.'})

        report = WasteReport.objects.create(
            reporter    = request.user,
            waste_type  = waste_type,
            location    = location,
            description = description,
            latitude    = latitude if latitude else None,
            longitude   = longitude if longitude else None,
            photo       = photo,
        )
        return JsonResponse({'success': True, 'report_id': report.id})

    return JsonResponse({'success': False, 'error': 'Invalid request.'})

# ── Admin Dashboard ────────────────────────────────────────
def admin_dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    # Futa ukaguzi wa role — mtu yeyote aliyeingia anaweza kuona
    reports  = WasteReport.objects.all()
    pending  = reports.filter(status='pending').count()
    resolved = reports.filter(status='resolved').count()
    dispatch = reports.filter(status='dispatched').count()

    return render(request, 'admin_dashboard.html', {
        'user':     request.user,
        'reports':  reports,
        'pending':  pending,
        'resolved': resolved,
        'dispatch': dispatch,
        'total':    reports.count(),
    })

# ── Update Report Status ───────────────────────────────────
def update_report(request, report_id):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False})
    if request.method == 'POST':
        report = get_object_or_404(WasteReport, id=report_id)
        status = request.POST.get('status', '')
        if status in ['pending', 'dispatched', 'resolved']:
            report.status = status
            report.save()
            return JsonResponse({'success': True})
    return JsonResponse({'success': False})

def create_temp_admin(request):
    if not CustomUser.objects.filter(email='admin@njiro.tz').exists():
        CustomUser.objects.create_superuser(
            username='admin', email='admin@njiro.tz', password='Admin12345',
            role='admin'
        )
        return JsonResponse({'success': True, 'message': 'Admin created!'})
    return JsonResponse({'success': False, 'message': 'Admin already exists.'})