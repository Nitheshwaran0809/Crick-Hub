from ast import arg
from django.urls import reverse
from django.utils.timezone import now
from decimal import Decimal

from django.shortcuts import render, redirect,get_object_or_404
from django.contrib import messages
from .models import  UserRegistration, admin_ground, admin_turf, GroundBooking, TurfBooking ,Sponsor,Event, Team, Player,CricketTrial,CoachingCenter,MembershipPlan, UserMembership,MembershipHistory,Product,Cart,Order,ProductImage,OrderItem,Review
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from .G_mail import send_email
import random
import folium
from django.contrib.auth.hashers import make_password
from datetime import datetime, date, time, timezone
from django.utils import timezone
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from datetime import datetime,timedelta
from .models import BusinessUser
from django.conf import settings
import logging
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json
from .models import Product
from django.contrib.auth.models import User
import uuid
from django.db.models.fields.related_descriptors import ForwardManyToOneDescriptor  # Example
from django.core.exceptions import ObjectDoesNotExist  # ✅ Correct
from django.db.models import Avg
from django.forms import modelformset_factory

from django.db.models import Q


from myproject.dialogflow_api import get_dialogflow_response

from django.views.decorators.csrf import csrf_exempt


from django.db.models import Sum ,Avg # Import Sum function

from django.contrib.admin.views.decorators import staff_member_required




@login_required
def update_profile(request):
    # Try to get the registration record by user
    user_registration = UserRegistration.objects.filter(user=request.user).first()
    
    if not user_registration:
        # If not found, try to see if a record with the same email exists
        user_registration = UserRegistration.objects.filter(email=request.user.email).first()
        if user_registration:
            # If found and it's not linked to a user, assign it now
            if user_registration.user is None:
                user_registration.user = request.user
                user_registration.save()
        else:
            # If still not found, create a new registration record using details from the User model
            user_registration = UserRegistration.objects.create(
                user=request.user,
                name=request.user.username,
                email=request.user.email,
            )

    if request.method == 'POST':
        # Update the profile with data from the POST request
        user_registration.name = request.POST.get('name', user_registration.name)
        user_registration.email = request.POST.get('email', user_registration.email)
        user_registration.mobile = request.POST.get('mobile', user_registration.mobile)
        user_registration.location = request.POST.get('location', user_registration.location)
        user_registration.save()
        return redirect('update_profile')  # Refresh the page to show updated details

    return render(request, 'profile.html', {'user_registration': user_registration})


def home(request):
    return render(request,"home.html")

def main(request):
    return render(request,"main.html")
def term(request):
    return render(request,"terms.html")
def privacy(request):
    return render(request,"privacy.html")

def reg(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        location = request.POST.get('location')
        gender = request.POST.get('gender')
        dob = request.POST.get('dob')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')

        # Password matching check
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "myapp/register.html")  # Added app folder prefix

        # Validation for required fields
        if not all([name, email, mobile, location, password, gender]):
            messages.error(request, "All fields are required.")
            return render(request, "myapp/register.html")  # Added app folder prefix

        try:
            # Create User first
            user = User.objects.create_user(
                username=name,
                email=email,
                password=password
            )
            
            # Then create UserRegistration with link to User
            UserRegistration.objects.create(
                user=user,  # Link to User model
                name=name,
                email=email,
                mobile=mobile,
                location=location,
                gender=gender,
                dob=dob
            )

            messages.success(request, "Registration successful!")
            return redirect('login')
        except Exception as e:
            # If there's an error, delete the user if it was created
            if 'user' in locals():
                user.delete()
            messages.error(request, f"Registration failed: {str(e)}")

    return render(request, "register.html")  # Added app folder prefix



def log(request):
    if request.method == 'POST':
        email = request.POST.get('email', '')  
        password = request.POST.get('password')

        if email and password:
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, "Login successful!")
                return redirect('home')
            else:
                messages.error(request, "Invalid email or password.")
        else:
            messages.error(request, "Email and password are required.")
    
    return render(request, "LOGIN.html")


def bookingOption(request):
      return render(request,"bookoption.html")


def forgot(request):
    if request.method == 'POST':
        forgot_email = request.POST.get('textbox')
        print(forgot_email)
        
        try:
            db = UserRegistration.objects.get(email=forgot_email)
            
            
            
        

           
            code = "".join([str(random.randint(0, 9)) for _ in range(4)])
            
           
            request.session['otp'] = code
            request.session['forgot_email'] = forgot_email

           
            sub = "Verification Code"
            send_email(sub, code, [forgot_email])  

            messages.success(request, "Verification code sent to your email."
            )
            return render(request, 'forgotpass.html', {'mail': forgot_email})

        except UserRegistration.DoesNotExist:
            messages.error(request, "Email not found.")
            return render(request, 'forgotpass.html')
    return render(request, 'forgotpass.html')

def verify_otp(request):
    if request.method == 'POST':
        data = request.POST.get('otp')
        otp = request.session.get('otp')  

        if data == otp:
            messages.success(request, "OTP verified successfully. Please reset your password.")
            return redirect('reset')  
        else:
            messages.error(request, "Invalid OTP.")
    return render(request, 'forgotpass.html')

def reset(request):
    if request.method == 'POST':
        pas1 = request.POST.get('password')
        pas2 = request.POST.get('confirm_password')

        if pas1 and pas2:
            if pas1 == pas2:
                forgot_email = request.session.get('forgot_email')
                
                if forgot_email:
                    user = UserRegistration.objects.get(email=forgot_email)
                    user.password = make_password(pas1)  
                    user.save()

                    user1 = User.objects.get(email=forgot_email)
                    user1.password = make_password(pas1)
                    user1.save()

                   
                    request.session.pop('otp', None)
                    request.session.pop('forgot_email', None)

                    messages.success(request, "Password reset successfully.")
                    return redirect('login')  
                else:
                    messages.error(request, "Session expired. Please try again.")
            else:
                messages.error(request, "Passwords do not match.")
    return render(request, 'resetpas.html')



def turf_view(request):
    if request.method == "POST":
        turf_name = request.POST.get('turf-name')
        turf_location = request.POST.get('turf-location')
        t_latitude = request.POST.get('t-latitude')
        t_longitude = request.POST.get('t-longitude')
        t_price = request.POST.get('t-price')
        t_size = request.POST.get('t-size')
        turf_image = request.FILES.get('t-image')

        if not turf_name or not turf_location or not t_latitude or not t_longitude or not t_price or not t_size or not turf_image:
            messages.error(request, "All fields are required for turf booking!")
        else:
            new_turf = admin_turf(
                user=request.user,
                ground_name=turf_name,
                location=turf_location,
                lati=t_latitude,
                long=t_longitude,
                price=t_price,
                size=t_size,
                image=turf_image
            )
            new_turf.save()
            messages.success(request, "Turf form submitted successfully!")

    return render(request, "turf_form.html")

 
def ground_view(request):
    if request.method == "POST":
        ground_name = request.POST.get('ground-name')
        ground_location = request.POST.get('ground-location')
        g_latitude = request.POST.get('g-latitude')
        g_longitude = request.POST.get('g-longitude')
        g_morning = request.POST.get('g-morning')
        g_afternoon = request.POST.get('g-afternoon')
        g_evening = request.POST.get('g-evening')
        g_price = request.POST.get('g-price')
        ground_image = request.FILES.get('g-image')

        if not ground_name or not ground_location or not g_latitude or not g_longitude or not g_price or not ground_image:
            messages.error(request, "All fields are required for ground booking!")
        else:
            new_ground = admin_ground(
                user=request.user,
                ground_name=ground_name,
                location=ground_location,
                lati=g_latitude,
                long=g_longitude,
                mrng=g_morning,
                after=g_afternoon,
                eve=g_evening,
                price=g_price,
                image=ground_image
            )
            new_ground.save()
            messages.success(request, "Ground booking form submitted successfully!")

    return render(request, "ground_form.html")


def booking_result(request, ground_id):
    ground = admin_ground.objects.get(id=ground_id)
    booking = GroundBooking.objects.filter(ground=ground).last()

    return render(request, 'booking_result.html', {'ground': ground, 'booking': booking})


@login_required
def ground_list(request):
    today = date.today() 
    selected_date = request.GET.get('booking_date',None) 
    
  
    selected_date = date.fromisoformat(selected_date) if isinstance(selected_date, str) else today
    
    grounds = admin_ground.objects.filter(verified=True)

    for ground in grounds:
         
        ground.mrng_available = not GroundBooking.objects.filter(
            ground=ground,
            section='mrng',
            booking_date=selected_date
        ).exists()

        ground.after_available = not GroundBooking.objects.filter(
            ground=ground,
            section='after',
            booking_date=selected_date
        ).exists()

        ground.eve_available = not GroundBooking.objects.filter(
            ground=ground,
            section='eve',
            booking_date=selected_date
        ).exists()

        folium_map = folium.Map(location=[ground.lati, ground.long], zoom_start=9, width='100%', height='350px')
        folium.Marker(
            [ground.lati, ground.long], 
            popup=f"{ground.ground_name} - {ground.location}"
        ).add_to(folium_map)

        ground.map_html = folium_map._repr_html_()

    return render(request, 'ground.html', {
        'grounds': grounds,
        'today': today,
        'selected_date': selected_date,     
    })


@login_required
def user_ground_bookings(request):
    # Fetch grounds owned by the logged-in user
    user_grounds = admin_ground.objects.filter(user=request.user)

   
    today = now().date()  
    bookings = GroundBooking.objects.filter(
        ground__in=user_grounds,
        booking_date__gte=today  
    ).order_by('booking_date')

    return render(request, 'user_ground_bookings.html', {
        'user_grounds': user_grounds,
        'bookings': bookings
    })

def book_ground(request, ground_id, section):
    try:
        ground = admin_ground.objects.get(id=ground_id)

        # Get booking date from POST data
        booking_date = request.POST.get('booking_dates',None)
        print('value',booking_date)

        if not booking_date:
            print("Booking date is required.")
            return redirect('ground_list')

        # Attempt to parse the date in the correct format
        try:
            booking_date_obj = datetime.strptime(booking_date, '%Y-%m-%d').date()
        except ValueError:
            # Handle fallback for other formats if necessary
            print(f"Invalid date format: {booking_date}. Please use YYYY-MM-DD.")
            return redirect('ground_list')

        # Check for existing booking
        existing_booking = GroundBooking.objects.filter(
            ground=ground,
            section=section,
            booking_date=booking_date
        )

        if existing_booking.exists():
            print(f"The {section} session for {ground.ground_name} is already booked on {booking_date_obj}.")
            return redirect('ground_list')

        # Create the booking
        booking = GroundBooking.objects.create(
            user=request.user,
            ground=ground,
            section=section,
            booking_date=booking_date
        )

        return render(request, 'booking_result.html', {
            'ground': ground,
            'user': request.user,
            'section': section,
            'booked_on': booking.booked_on
        })
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return redirect('ground_list')

@login_required
def turf_list(request):
    turfs = admin_turf.objects.filter(verified=True)
    user_has_turfs = admin_turf.objects.filter(user=request.user).exists()

    for turf in turfs:
        folium_map = folium.Map(
            location=[float(turf.lati), float(turf.long)], 
            zoom_start=9,  
            width='100%', 
            height='350px'
        )
        folium.Marker(
            [float(turf.lati), float(turf.long)], 
            popup=f"{turf.ground_name} - {turf.location}"
        ).add_to(folium_map)
        turf.map_html = folium_map._repr_html_()

    return render(request, 'turf_list.html', {'turfs': turfs, 'user_has_turfs': user_has_turfs})


@login_required
def user_turf_bookings(request):
    # Fetch turfs owned by the logged-in user
    user_turfs = admin_turf.objects.filter(user=request.user)

    # Fetch bookings for those turfs
    today = now().date()
    bookings = TurfBooking.objects.filter(
        turf__in=user_turfs, 
        from_time__date__gte=today
    ).order_by('from_time')

    return render(request, 'user_turf_bookings.html', {
        'user_turfs': user_turfs,
        'bookings': bookings
    })


@login_required
def book_turf(request, turf_id):
    turf = get_object_or_404(admin_turf, id=turf_id)
    current_datetime = datetime.now().strftime('%Y-%m-%dT%H:%M')

    if request.method == 'POST':
        from_time = request.POST.get('from_time')
        to_time = request.POST.get('to_time')

        print(f"Received from_time: {from_time}, to_time: {to_time}")  # Debugging line

        user = request.user

        try:
            from_time_obj = datetime.strptime(from_time, '%Y-%m-%dT%H:%M')
            to_time_obj = datetime.strptime(to_time, '%Y-%m-%dT%H:%M')
        except ValueError:
            messages.error(request, "Invalid date or time format.")
            return redirect('turf_list')

        # Check if there's an overlap in bookings
        existing_bookings = TurfBooking.objects.filter(
            turf=turf,  # Fixed this line: Use the whole turf object
            from_time__lt=to_time_obj,
            to_time__gt=from_time_obj
        )

        if existing_bookings.exists():
            messages.error(request, "The selected time slot is already booked.")
            return redirect('turf_list')

        # Create the booking
        booking = TurfBooking.objects.create(
            user=user,
            turf=turf,  # Fixed this line: Pass the entire turf object
            from_time=from_time_obj,
            to_time=to_time_obj,
        )

        return redirect('turf_booking_result', booking_id=booking.id)

    return render(request, 'book_turf.html', {'turf': turf, 'current_datetime': current_datetime})



@login_required
def turf_booking_result(request, booking_id):
    booking = get_object_or_404(TurfBooking, id=booking_id)
    a = booking.turf
    print(a)
    #name = admin_ground.objects.get(ground_name=a)
    return render(request, 'turf_booking_result.html', {'booking': booking})

def sponsor_list(request):
    sponsors = Sponsor.objects.prefetch_related('types').all()
    return render(request, 'sponsor.html', {'sponsors': sponsors})


@login_required
def event_list(request):
    # Get the status filter from URL parameters, default to 'ALL'
    status = request.GET.get('status', 'ALL')
    today = timezone.now().date()

    # Start with all events
    events = Event.objects.all()

    # Filter based on status
    if status == 'LIVE':
        events = events.filter(
            start_date__lte=today,
            end_date__gte=today
        )
    elif status == 'FINISHED':
        events = events.filter(
            end_date__lt=today
        )
    elif status == 'SCHEDULED':
        events = events.filter(
            start_date__gt=today
        )

    context = {
        'events': events,
        'today': today,
        'current_status': status  # Pass the current status to highlight active tab
    }
    
    return render(request, 'events.html', context)

def event_details(request):
    events = Event.objects.filter(created_by=request.user)  # Get all events created by the user
    
    # If no events exist for the user, display a message or redirect
    if not events:
        return render(request, 'event_not_found.html')  # This page shows when no events are found
    
    # If multiple events exist, you can choose to show them all or just the first one.
    event = events.first()  # You can also loop through 'events' if you want to show all

    teams = Team.objects.filter(event=event)  # Get teams related to the event
    players = Player.objects.filter(team__in=teams)  # Get players related to those teams
    
    return render(request, 'event_details.html', {'event': event, 'teams': teams, 'players': players})

@login_required
@transaction.atomic
def register_team(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Ensure registration is open
    if timezone.now().date() > event.registration_deadline:
        messages.error(request, 'Registration deadline has passed.')
        return redirect('event_list')

    # Check available slots
    if event.slots_available <= 0:
        messages.error(request, 'Event is full.')
        return redirect('event_list')

    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Create team
                team_name = request.POST.get('team_name')
                if not team_name:
                    messages.error(request, 'Team name is required.')
                    return redirect('register_team', event_id=event_id)

                team = Team.objects.create(
                    name=team_name,
                    event=event,
                    user=request.user
                )

                # Add players
                player_count = 1
                while f'player_name_{player_count}' in request.POST:
                    Player.objects.create(
                        team=team,
                        name=request.POST[f'player_name_{player_count}'],
                        role=request.POST[f'player_role_{player_count}'],
                        age=request.POST.get(f'player_age_{player_count}', 18),
                        jersey_number=request.POST[f'jersey_number_{player_count}'],
                        is_captain=request.POST[f'is_captain_{player_count}'] == 'True',
                        batting_style=request.POST.get(f'batting_style_{player_count}', ''),
                        bowling_style=request.POST.get(f'bowling_style_{player_count}', '')
                    )
                    player_count += 1

                messages.success(request, 'Team registered successfully!')

        except Exception as e:
            messages.error(request, f'An error occurred: {str(e)}')
            return redirect('register_team', event_id=event_id)

    return render(request, 'register_player.html', {'event': event})
    


def cricket_selection_updates(request):
    trials = CricketTrial.objects.all().order_by('date')
    return render(request, 'selectionupdate.html', {'trials': trials})


def center_list(request):
    centers = CoachingCenter.objects.all()
    return render(request, 'coaching.html', {'centers': centers, 'title': 'All Coaching Centers'})

def center_filter(request, center_type):
    centers = CoachingCenter.objects.filter(center_type=center_type)
    return render(request, 'coaching.html', {'centers': centers, 'title': center_type.replace('_', ' ').capitalize()})




@login_required
def create_event(request):
    if request.method == 'POST':
        try:
            # Get data from the form
            event_name = request.POST.get('event_name')
            venue = request.POST.get('venue')
            start_date = request.POST.get('start_date')
            end_date = request.POST.get('end_date')
            registration_deadline = request.POST.get('registration_deadline')
            max_teams = request.POST.get('max_teams')
            
            # Create new event
            new_event = Event.objects.create(
                name=event_name,
                venue=venue,
                start_date=start_date,
                end_date=end_date,
                registration_deadline=registration_deadline,
                max_teams=max_teams,
                created_by=request.user,
                status='SCHEDULED'  # Default status
            )
            
            messages.success(request, 'Event created successfully!')
            return redirect('list')  # Redirect to events list page
            
        except Exception as e:
            messages.error(request, f'Error creating event: {str(e)}')
            return redirect('create_event')
    
    return render(request, 'create_event.html')

@login_required
def list(request):
    # Get all events
    events = Event.objects.all().order_by('-start_date')
    return render(request, 'create_event.html', {'events': events})




@login_required
def membership_plans(request):
    try:
        user_registration = UserRegistration.objects.select_related('user').get(
            user=request.user
        )
        
        user_membership = UserMembership.objects.select_related(
            'membership_plan', 
            'user', 
            'user__user'
        ).filter(
            user=user_registration,
            status='active'
        ).first()

        available_plans = MembershipPlan.objects.all()
        membership_history = UserMembership.objects.filter(
            user=user_registration
        ).order_by('-start_date')

        days_until_expiry = None
        if user_membership and user_membership.end_date:
            today = datetime.now().date()
            days_until_expiry = (user_membership.end_date.date() - today).days

        # Check if the user is new (no active membership)
        is_new_user = user_membership is None

        context = {
            'user': request.user,
            'user_registration': user_registration,
            'user_membership': user_membership,
            'membership_history': membership_history,
            'available_plans': available_plans,
            'days_until_expiry': days_until_expiry,
            'is_new_user': is_new_user,  # Add this flag
        }
        
        return render(request, 'membership_plans.html', context)
        
    except UserRegistration.DoesNotExist:
        context = {
            'user': request.user,
            'error_message': "User  registration not found."
        }
        return render(request, 'membership_plans.html', context)
    except Exception as e:
        context = {
            'user': request.user,
            'error_message': "An error occurred while loading membership information."
        }
        return render(request, 'membership_plans.html', context)


@login_required
@require_http_methods(["POST"])

def toggle_auto_renew(request):
    try:
        data = json.loads(request.body)
        auto_renew = data.get('auto_renew', False)
        
        # Get user's membership through UserRegistration
        user_registration = request.user.userregistration
        user_membership = user_registration.membership
        
        if not user_membership:
            return JsonResponse({
                'success': False,
                'message': 'No active membership found'
            }, status=400)
            
        user_membership.auto_renew = auto_renew
        user_membership.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Auto-renewal {"enabled" if auto_renew else "disabled"} successfully',
            'auto_renew': auto_renew
        })
    except UserRegistration.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'User registration not found'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)

@login_required
def subscribe(request, plan_id):
    if request.method == 'POST':
        plan = MembershipPlan.objects.get(id=plan_id)
        now = timezone.now()
        
        # Get or create user membership
        user_membership, created = UserMembership.objects.get_or_create(
            user=request.user,
            defaults={
                'membership_plan': plan,
                'status': 'active',
                'start_date': now,
                'end_date': now + timedelta(days=30)
            }
        )

        if not created:
            # Create history record for the old plan
            MembershipHistory.objects.create(
                user=request.user,
                membership_plan=user_membership.membership_plan,
                start_date=user_membership.start_date,
                end_date=now,
                status='cancelled'
            )
            
            # Update existing membership
            user_membership.membership_plan = plan
            user_membership.start_date = now
            user_membership.end_date = now + timedelta(days=30)
            user_membership.status = 'active'
            user_membership.save()

        messages.success(request, f'Successfully subscribed to {plan.get_name_display()} plan!')
        return redirect('membership_dashboard')
    
    return redirect('membership_dashboard')
@login_required
@require_http_methods(["POST"])
def deactivate_plan(request):
    try:
        # First get the UserRegistration instance
        user_registration = UserRegistration.objects.get(user=request.user)
        
        # Then get the associated UserMembership
        user_membership = UserMembership.objects.filter(user=user_registration).first()
        
        if not user_membership:
            return JsonResponse({
                'success': False,
                'message': 'No active membership found.'
            }, status=400)

        # Update membership status
        user_membership.status = 'cancelled'
        user_membership.auto_renew = False
        user_membership.save()

        return JsonResponse({
            'success': True,
            'message': 'Plan successfully deactivated'
        })

    except UserRegistration.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'User registration not found.'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)

@login_required
def select_plan(request, plan_id):
    plan = get_object_or_404(MembershipPlan, id=plan_id)
    return render(request, 'payment.html', {'plan': plan})
@login_required
def payment(request, plan_id):
    plan = get_object_or_404(MembershipPlan, id=plan_id)
    
    # Ensure `plan.features` is split into a list before passing it to the template
    features_list = plan.features.split(",") if plan.features else []
    
    return render(request, 'payment.html', {'plan': plan, 'features_list': features_list})


logger = logging.getLogger(__name__)  # Logging for debugging

@login_required
def process_payment(request, plan_id):
    """Handles membership payment and activation."""
    if request.method == 'POST':
        plan = get_object_or_404(MembershipPlan, id=plan_id)
        now = timezone.now()

        # ✅ Ensure we fetch the correct UserRegistration instance
        user_registration = UserRegistration.objects.filter(email=request.user.email).first()

        if not user_registration:
            messages.error(request, "User registration record not found.")
            return redirect('payment', plan_id=plan_id)

        # ✅ Get the corresponding Django User instance
        user = User.objects.filter(email=user_registration.email).first()

        if not user:
            messages.error(request, "User record not found.")
            return redirect('payment', plan_id=plan_id)

        # ✅ Debugging: Check for duplicate users
        duplicate_users = User.objects.filter(email=user.email).count()
        if duplicate_users > 1:
            logger.warning(f"Multiple user records found for email {user.email}. Please clean up duplicate data.")

        # ✅ Fetch or create UserMembership using the correct user instance
        user_membership, created = UserMembership.objects.get_or_create(
            user=user_registration,  # Keeping consistency with UserRegistration
            defaults={
                'membership_plan': plan,
                'status': 'active',
                'start_date': now,
                'end_date': now + timedelta(days=30)
            }
        )

        if not created:
            # ✅ Save old membership details in history
            MembershipHistory.objects.create(
                user=user,  # FIXED: Using Django's User model instance
                membership_plan=user_membership.membership_plan,
                start_date=user_membership.start_date,
                end_date=now,
                status='cancelled'
            )

            # ✅ Update the existing membership
            user_membership.membership_plan = plan
            user_membership.start_date = now
            user_membership.end_date = now + timedelta(days=30)
            user_membership.status = 'active'
            user_membership.save()

        messages.success(request, f'Successfully subscribed to the {plan.name} plan!')
        return redirect('payment_card', plan_id=plan.id)

    return redirect('payment', plan_id=plan_id)

def payment_card(request, plan_id):
    print(f"Received request for plan {plan_id}, method: {request.method}")  # Debugging

    plan = get_object_or_404(MembershipPlan, id=plan_id)

    if request.method == 'POST':
        try:
            print(f"Processing payment for {request.user} on plan {plan.name}")
            messages.success(request, f'Successfully subscribed to {plan.name}!')
            return render(request, 'confirmationplan.html', {'plan': plan, 'payment_successful': True})
        except Exception as e:
            print(f"Error: {e}")
            messages.error(request, 'Payment failed. Please try again.')
            return render(request, 'confirmationplan.html', {'plan': plan, 'payment_successful': False})

    print(f"Rendering confirmation page for {request.user}")
    return render(request, 'confirmationplan.html', {'plan': plan, 'payment_successful': False})



def logout_view(request):
    logout(request)
    messages.success(request, 'Successfully logged out!')
    return redirect('login')










# buiss related view
def b_home(request):
    us = request.user
    user_has_grounds = admin_ground.objects.filter(user=us).exists()
    user_has_turfs = admin_turf.objects.filter(user = us).exists()
    events = Event.objects.filter(created_by = us).exists()
    return render(request,"bhome.html", {'user': us, 'user_has_grounds':user_has_grounds, 'user_has_turfs':user_has_turfs, 'user_events':events})

def business_register_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        full_name = request.POST.get('full_name')
        phone_number = request.POST.get('phone_number')
        address = request.POST.get('address')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')

        if password != password_confirm:
            error_message = "Passwords do not match."
            return render(request, 'bregister.html', {'error_message': error_message})

        if BusinessUser.objects.filter(email=email).exists():
            error_message = "A user with this email already exists."
            return render(request, 'bregister.html', {'error_message': error_message})

        user = BusinessUser.objects.create_user(
            email=email,
            full_name=full_name,
            phone_number=phone_number,
            address=address,
            password=password
        )

        user = User.objects.create_user(username=full_name, email=email, password=password)
        user.save()

        return redirect('blogin')  
    return render(request, 'bregister.html')


def business_login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)  
        if user is None:  
            user = User.objects.filter(email=email).first()
            if user and user.check_password(password):
                login(request, user)
                return redirect('bhome')

        if user is not None:
            login(request, user)
            return redirect('blogin')
        else:
            messages.error(request, 'Invalid email or password')

    return render(request, 'blogin.html')



def owner_ground(request):
    return render(request,"ownerground.html")

def owner_options(request):
    return render(request,"ownergroundoption.html")





# products



@login_required
def product_list(request):
    query = request.GET.get('q', '')
    seller = BusinessUser.objects.get(email=request.user.email)

    # Fetch products without ratings
    products = Product.objects.filter(seller=seller, verified=True)

    if query:
        products = products.filter(name__icontains=query)

    # Correct the seller_orders query to use OrderItem
    seller_orders = Order.objects.filter(
        items__product__seller=seller  
    ).order_by('-order_date')

    return render(request, 'product_list.html', {
        'products': products,
        'seller_orders': seller_orders,
        'query': query
    })

@login_required
def add_product(request):
    if request.method == "POST":
        try:
            seller = BusinessUser.objects.get(email=request.user.email)  # Correct way to get BusinessUser
        except BusinessUser.DoesNotExist:
            messages.error(request, "You are not authorized to add products.")
            return redirect("home")

        name = request.POST.get("name")
        description = request.POST.get("description")
        price = request.POST.get("price")
        stock = request.POST.get("stock")
        condition = request.POST.get("condition")
        brand = request.POST.get("brand")

        # Get images separately
        image1 = request.FILES.get("image1")
        image2 = request.FILES.get("image2")
        image3 = request.FILES.get("image3")
        image4 = request.FILES.get("image4")

        # Ensure all images are uploaded
        if not all([image1, image2, image3, image4]):
            messages.error(request, "You must upload exactly four images.")
            return redirect("add_product")

        # Create the product
        product = Product.objects.create(
            seller=seller, name=name, description=description,
            price=price, stock=stock, condition=condition, brand=brand
        )

        # Save images
        ProductImage.objects.create(product=product, image=image1)
        ProductImage.objects.create(product=product, image=image2)
        ProductImage.objects.create(product=product, image=image3)
        ProductImage.objects.create(product=product, image=image4)

        messages.success(request, "Product added successfully!")
        return redirect("product_list")  # Redirect to product list

    return render(request, "addproduct.html")
@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, seller__email=request.user.email)
    
    if request.method == 'POST':
        try:
            product.name = request.POST.get('name')
            product.description = request.POST.get('description')
            product.price = request.POST.get('price')
            product.stock = request.POST.get('stock')
            product.condition = request.POST.get('condition')
            product.brand = request.POST.get('brand')
            
            if 'image' in request.FILES:
                product.image = request.FILES['image']
                
            product.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('product_list')
        except Exception as e:
            messages.error(request, f'Error updating product: {str(e)}')
    
    return render(request, 'editproduct.html', {'product': product})

@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, seller__email=request.user.email)
    
    if request.method == 'POST':
        try:
            product.delete()
            messages.success(request, 'Product deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting product: {str(e)}')
        return redirect('product_list')
    
    return render(request, 'deleteproduct.html', {'product': product})

@login_required
def user_product_list(request):
    products = Product.objects.all()
    # Count total items in cart
    cart_items = Cart.objects.filter(user=request.user)
    cart_count = sum(item.quantity for item in cart_items)
    context = {
        'products': products,
        'cart_count': cart_count,
    }
    return render(request, 'user_product_list.html', context)

@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)

    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, f"{product.name} added to cart.")
    return redirect('user_product_list')

@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in cart_items)
    # Count total items in cart
    cart_count = sum(item.quantity for item in cart_items)
    return render(request, 'cart.html', {
        'cart_items': cart_items, 
        'total': total, 
        'cart_count': cart_count
    })
@login_required
def remove_from_cart(request, pk):
    cart_item = get_object_or_404(Cart, pk=pk, user=request.user)
    cart_item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect('cart')





@login_required
def product_payment(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    user_registration, created = UserRegistration.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        shipping_address = request.POST.get('shipping_address')
        phone = request.POST.get('phone')
        quantity = int(request.POST.get('quantity', 1))

        if quantity <= 0:
            messages.error(request, 'Invalid quantity selected.')
            return redirect('product_payment', product_id=product_id)

        if quantity > product.stock:
            messages.error(request, 'Selected quantity is not available in stock.')
            return redirect('product_payment', product_id=product_id)

        # Convert price and shipping charge to Decimal for safe calculations
        product_total = product.price * quantity
        shipping_charge = product_total * Decimal('0.10')  # 10% shipping charge
        total_amount = product_total + shipping_charge

        # Create the Order
        order = Order.objects.create(
            user=user_registration,
            total_amount=total_amount,
            shipping_address=f"{shipping_address}\nPhone: {phone}",
            payment_method=payment_method,
            transaction_id=str(uuid.uuid4())[:10],
            payment_status='PENDING'  # Default payment status
        )

        # Create OrderItem
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=product.price
        )

        # Handle payment methods safely
        if payment_method == 'card':
            card_number = request.POST.get('card_number')
            card_expiry = request.POST.get('card_expiry')
            card_cvv = request.POST.get('card_cvv')
            if card_number and card_expiry and card_cvv:  # Dummy check
                order.payment_status = 'COMPLETED'

        elif payment_method == 'upi':
            upi_id = request.POST.get('upi_id')
            if upi_id:  # Dummy check
                order.payment_status = 'COMPLETED'

        # Reduce stock after order placement
        product.stock -= quantity
        product.save()
        order.save()

        return redirect(reverse('payment_success', kwargs={'order_id': order.id}))

    context = {
        'product': product,
        'user': user_registration,
    }
    return render(request, 'product_payment.html', context)
def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order_items = OrderItem.objects.filter(order=order)  # Get order items

    return render(request, 'payment_success.html', {
        'order': order,
        'order_items': order_items
    })
@login_required
def purchase_history(request):
    try:
        # Try to get the user's registration record
        user_registration = UserRegistration.objects.get(user=request.user)
        
        # Get all orders for the user, ordered by most recent first
        orders = Order.objects.filter(user=user_registration).prefetch_related('items__product')

    except ObjectDoesNotExist:
        # If UserRegistration does not exist, return an empty order list
        orders = []

    context = {
        'orders': orders
    }
    return render(request, 'purchase_history.html', context)



@login_required
def submit_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        rating = int(request.POST.get('rating'))
        comment = request.POST.get('review')

        if rating < 1 or rating > 5:
            messages.error(request, "Invalid rating.")
            return redirect('purchase_history')

        Review.objects.create(user=request.user, product=product, rating=rating, comment=comment)
        messages.success(request, "Review submitted successfully!")
        return redirect('purchase_history')

    return redirect('purchase_history')










def search_products(request):
    query = request.GET.get('q', '')
    
    try:
        if query:
            products = Product.objects.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query)
            ).distinct()
        else:
            products = Product.objects.all()
            
        context = {
            'products': products,
            'query': query,
        }
        
        return render(request, 'user_product_list.html', context)  # Using your existing HTML file name
    except Exception as e:
        return render(request, 'user_product_list.html', {'error': str(e)})
    
def filter_products(request):
    rating = request.GET.get("rating")
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    brands = request.GET.get("brands")

    products = Product.objects.filter(verified=True)

    if rating:
        products = products.filter(reviews__rating__gte=int(rating))
    
    if min_price:
        products = products.filter(price__gte=float(min_price))
    
    if max_price:
        products = products.filter(price__lte=float(max_price))
    
    if brands:
        brand_list = brands.split(",")
        products = products.filter(brand__in=brand_list)

    product_list = [
        {
            "id": product.id,
            "name": product.name,
            "price": product.price,
            "image": product.image.url if product.image else "/static/images/default-product.png",
            "rating": product.average_rating(),
            "reviews_count": product.reviews.count()
        }
        for product in products
    ]

    return JsonResponse({"products": product_list})



@csrf_exempt  # Disable CSRF protection for now (ensure security in production)
def chatbot_response(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user_message = data.get("message", "")

            # Call Dialogflow or any chatbot logic
            bot_response = get_dialogflow_response(user_message)

            return JsonResponse({"response": bot_response})

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request"}, status=400)



def fixture_view(request):
    return render(request,"fixtures.html")

@login_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = product.reviews.all()
    images = product.images.all()

    return render(request, 'product_detail.html', {
        'product': product,
        'reviews': reviews,
        'images': images,
    })
def b_forgot(request):
    if request.method == 'POST':
        forgot_email = request.POST.get('textbox')
        
        try:
            user = BusinessUser.objects.get(email=forgot_email)
           
            # Generate 4-digit OTP
            code = "".join([str(random.randint(0, 9)) for _ in range(4)])
            
            request.session['otp'] = code
            request.session['forgot_email'] = forgot_email

            subject = "Verification Code"
            send_email(subject, code, [forgot_email])  # Send OTP

            messages.success(request, "Verification code sent to your email.")
            return render(request, 'forgotpass.html', {'mail': forgot_email})

        except BusinessUser.DoesNotExist:
            messages.error(request, "Email not found.")
            return render(request, 'forgotpass.html')

    return render(request, 'b_forgotpass.html')


def b_verify_otp(request):
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        stored_otp = request.session.get('otp')

        if stored_otp and entered_otp == stored_otp:
            messages.success(request, "OTP verified successfully. Please reset your password.")
            return redirect('reset')  
        else:
            messages.error(request, "Invalid OTP or OTP expired.")
    
    return render(request, 'b_forgotpass.html')


def b_reset(request):
    if request.method == 'POST':
        new_password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if new_password and confirm_password:
            if new_password == confirm_password:
                forgot_email = request.session.get('forgot_email')

                if forgot_email:
                    user = BusinessUser.objects.get(email=forgot_email)
                    user.password = make_password(new_password)
                    user.save()

                    request.session.pop('otp', None)
                    request.session.pop('forgot_email', None)

                    messages.success(request, "Password reset successfully.")
                    return redirect('login')  
                else:
                    messages.error(request, "Session expired. Please try again.")
            else:
                messages.error(request, "Passwords do not match.")
    
    return render(request, 'b_resetpass.html')




import matplotlib.pyplot as plt

from django.db.models import Sum, Avg

import matplotlib.pyplot as plt
import io
import urllib, base64



def admin_dashboard(request):
    total_products = Product.objects.count()
    verified_products = Product.objects.filter(verified=True).count()
    unverified_products = Product.objects.filter(verified=False).count()
    
    total_orders = Order.objects.count()
    completed_orders = Order.objects.filter(payment_status='COMPLETED').count()
    pending_orders = Order.objects.filter(payment_status='PENDING').count()
    other_orders = total_orders - completed_orders - pending_orders  # Pre-calculate this value
    
    total_revenue = Order.objects.filter(payment_status='COMPLETED').aggregate(total=Sum('total_amount'))['total'] or 0
    total_revenue = int(total_revenue)
    
    total_grounds = admin_ground.objects.count()
    total_turfs = admin_turf.objects.count()
    total_ground_bookings = GroundBooking.objects.count()
    total_turf_bookings = TurfBooking.objects.count()
    
    total_venues = total_grounds + total_turfs
    total_venue_bookings = total_ground_bookings + total_turf_bookings
    ground_bookings_percent = total_ground_bookings * 100 / total_venue_bookings if total_venue_bookings > 0 else 0
    turf_bookings_percent = total_turf_bookings * 100 / total_venue_bookings if total_venue_bookings > 0 else 0
    
    total_memberships = UserMembership.objects.count()
    active_memberships = UserMembership.objects.filter(status='active').count()
    expired_memberships = UserMembership.objects.filter(status='expired').count()
    pending_memberships = UserMembership.objects.filter(status='pending').count()
    cancelled_memberships = UserMembership.objects.filter(status='cancelled').count()
    
    membership_revenue = UserMembership.objects.filter(status='active').aggregate(total=Sum('membership_plan__price'))['total'] or 0
    membership_revenue = int(membership_revenue)
    
    # For monthly revenue trend - create some dummy data based on real totals
    monthly_product_revenue = [
        int(total_revenue * 0.15),
        int(total_revenue * 0.20),
        int(total_revenue * 0.18),
        int(total_revenue * 0.22),
        int(total_revenue * 0.17),
        int(total_revenue * 0.08)
    ]
    
    monthly_membership_revenue = [
        int(membership_revenue * 0.12),
        int(membership_revenue * 0.18),
        int(membership_revenue * 0.15),
        int(membership_revenue * 0.25),
        int(membership_revenue * 0.20),
        int(membership_revenue * 0.10)
    ]
    
    top_selling_products = (
        OrderItem.objects
        .values('product__name')
        .annotate(total_sold=Sum('quantity'))
        .order_by('-total_sold')[:5]
    )
    
    context = {
        'total_products': total_products,
        'verified_products': verified_products,
        'unverified_products': unverified_products,
        'total_orders': total_orders,
        'completed_orders': completed_orders,
        'pending_orders': pending_orders,
        'other_orders': other_orders,  # Add this pre-calculated value
        'total_revenue': total_revenue,
        'top_selling_products': top_selling_products,
        'total_grounds': total_grounds,
        'total_turfs': total_turfs,
        'total_ground_bookings': total_ground_bookings,
        'total_turf_bookings': total_turf_bookings,
        'total_venues': total_venues,
        'total_venue_bookings': total_venue_bookings,
        'ground_bookings_percent': ground_bookings_percent,
        'turf_bookings_percent': turf_bookings_percent,
        'total_memberships': total_memberships,
        'active_memberships': active_memberships,
        'expired_memberships': expired_memberships,
        'pending_memberships': pending_memberships,
        'cancelled_memberships': cancelled_memberships,
        'membership_revenue': membership_revenue,
        'monthly_product_revenue': monthly_product_revenue,
        'monthly_membership_revenue': monthly_membership_revenue,
        'current_date': datetime.now().strftime("%B %d, %Y")
    }
    
    return render(request, 'admin_dashboard.html', context)