from sre_constants import CATEGORY
from django.db import models
from django.contrib.auth.models import User, AbstractBaseUser, BaseUserManager
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User

from django.utils import timezone

from django.core.validators import MinValueValidator, MaxValueValidator

from datetime import datetime
from django.utils import timezone
from datetime import timedelta
from django.utils.timezone import make_aware
from datetime import datetime
from django.utils.translation import gettext_lazy as _

def get_default_deadline():
    return timezone.now().date() + timedelta(days=30)
def get_default_start_date():
    return timezone.now().date() + timedelta(days=45) 

def get_default_end_date():
    return timezone.now().date() + timedelta(days=60) 

class UserRegistration(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True,unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    mobile = models.CharField(max_length=10)
    location = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=[('male', 'Male'), ('female', 'Female')], default='male')
    dob = models.DateField(blank=True, null=True)

    def __str__(self):
        return self.name

class admin_ground(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=1)
    ground_name = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=255, blank=True)
    lati = models.FloatField()
    long = models.FloatField()
    mrng = models.CharField(max_length=20, default='Available')
    after = models.CharField(max_length=20, default='Available')
    eve = models.CharField(max_length=20, default='Available')
    price = models.IntegerField()
    image = models.ImageField(upload_to='images/grounds/', blank=True, null=True)  
    verified = models.BooleanField(default=False)
    def __str__(self):
        return self.ground_name



class GroundBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE) 
    ground = models.ForeignKey(admin_ground, on_delete=models.CASCADE)  
    section = models.CharField(max_length=20) 
    booking_date = models.DateField() 
    booked_on = models.DateTimeField(auto_now_add=True) 
    def __str__(self):
        return f"{self.user.username} - {self.ground.ground_name} ({self.section})"


class admin_turf(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,  null=True)
    ground_name = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=100, blank=True)
    lati = models.CharField(max_length=10, blank=True)
    long = models.CharField(max_length=100, blank=True)
    price = models.IntegerField()
    size = models.CharField(max_length=50, blank=True) 
    image = models.ImageField(upload_to='images/turfs/', blank=True, null=True)
    verified = models.BooleanField(default=False)

    def __str__(self):
        return self.ground_name 
    

class TurfBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,default=1)
    turf = models.ForeignKey(admin_turf, on_delete=models.CASCADE)
    from_time = models.DateTimeField()
    to_time = models.DateTimeField()
    booked_on = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Ensure that from_time and to_time are timezone-aware
        if self.from_time and self.to_time:
            self.from_time = make_aware(self.from_time)  # Convert from_time to aware datetime
            self.to_time = make_aware(self.to_time)      # Convert to_time to aware datetime
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.turf.ground_name} ({self.from_time} to {self.to_time})"


class SponsorType(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Sponsor(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    phone = models.CharField(max_length=15, blank=True, null=True)
    types = models.ManyToManyField(SponsorType)

    def __str__(self):
        return self.name
    

class Event(models.Model):
    STATUS_CHOICES = [
        ('ALL', 'All'),
        ('LIVE', 'Live'),
        ('ODDS', 'Odds'),
        ('FINISHED', 'Finished'),
        ('SCHEDULED', 'Scheduled')
    ]
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, default=1)
    name = models.CharField(max_length=200)  # e.g., "IPL 2025", "World Cup 2025"
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='SCHEDULED')
    start_date = models.DateField(default=get_default_start_date)
    end_date = models.DateField(default=get_default_end_date)
    registration_deadline = models.DateField(default=get_default_deadline)
    max_teams = models.IntegerField(default=10)  # Maximum number of teams that can participate
    description = models.TextField(blank=True)
    venue = models.CharField(max_length=200, default="Main Stadium")
    created_at = models.DateTimeField(default=timezone.now)
   
    def __str__(self):
        return self.name

    @property
    def registered_teams_count(self):
        return self.participating_teams.count()

    @property
    def slots_available(self):
        return self.max_teams - self.registered_teams_count
    
    
class Team(models.Model):
    name = models.CharField(max_length=100)
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='participating_teams')
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # Team manager/owner
    registration_date = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {self.event.name}"

class Player(models.Model):
    PLAYER_ROLES = [
        ('CAPTAIN', 'Captain'),
        ('BATSMAN', 'Batsman'),
        ('BOWLER', 'Bowler'),
        ('ALL_ROUNDER', 'All Rounder'),
    ]

    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='players')
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=15, choices=PLAYER_ROLES)
    is_captain = models.BooleanField(default=False)
    jersey_number = models.IntegerField()
    age = models.IntegerField( blank=True,default=18)
    batting_style = models.CharField(max_length=50, blank=True)
    bowling_style = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"{self.name} ({self.get_role_display()}) - {self.team.name}"
    

class CricketTrial(models.Model):
    TRIAL_TYPES = [
        ('open', 'Open Trial'),
        ('closed', 'Closed Trial'),
    ]

    title = models.CharField(max_length=200)
    trial_type = models.CharField(max_length=50, choices=TRIAL_TYPES, default='open')
    date = models.DateField()
    stadium = models.CharField(max_length=200)
    place = models.CharField(max_length=200)
    time = models.TimeField()

    def __str__(self):
        return self.title
    


class CoachingCenter(models.Model):
    CENTER_TYPES = [
        ('coaching_center', 'Coaching Center'),
        ('practice_nets', 'Practice Nets'),
    ]

    name = models.CharField(max_length=200)
    center_type = models.CharField(max_length=50, choices=CENTER_TYPES, default='coaching_center')
    address = models.TextField()
    pincode = models.CharField(max_length=6)
    image = models.ImageField(upload_to='center_images/', blank=True, null=True)
    phone_number = models.CharField(max_length=15, default="9999999999")
    opening_time = models.TimeField(default="18:00:00")
    closing_time = models.TimeField(default="18:00:00")
    website = models.URLField(max_length=200, blank=True, null=True, help_text="Enter the website URL (optional)")

    def __str__(self):
        return self.name

    



class MembershipPlan(models.Model):
    PLAN_CHOICES = [
        ('basic', 'Basic'),
        ('premium', 'Premium'),
        ('pro', 'Pro'),
    ]

    name = models.CharField(max_length=20, choices=PLAN_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    features = models.TextField(help_text="Enter features separated by commas")

    def get_features_list(self):
        return [feature.strip() for feature in self.features.split(',')]

    def __str__(self):
        return self.get_name_display()


class UserMembership(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
        ('pending', 'Pending'),
    ]

    user = models.OneToOneField(UserRegistration, on_delete=models.CASCADE, related_name='membership')
    membership_plan = models.ForeignKey(MembershipPlan, on_delete=models.SET_NULL, null=True)
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    auto_renew = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.name} - {self.membership_plan.name if self.membership_plan else 'No Membership Plan'}"
    
    @property
    def username(self):
        return self.user.user.username if self.user and self.user.user else self.user.name



class MembershipHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    membership_plan = models.ForeignKey(MembershipPlan, on_delete=models.SET_NULL, null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.user.username} - {self.membership_plan.name if self.membership_plan else 'No Plan'}"

    













# buissness related code

class BusinessUserManager(BaseUserManager):
    def create_user(self, email, full_name, phone_number, address, password=None):
        if not email:
            raise ValueError('The Email field must be set')
        user = self.model(email=email, full_name=full_name, phone_number=phone_number, address=address)
        if password:
            user.set_password(password)  # This works now
        user.save()
        return user

    def create_superuser(self, email, full_name, phone_number, address, password=None):
        user = self.create_user(email, full_name, phone_number, address, password)
        user.is_active = True
        user.save()
        return user


class BusinessUser(AbstractBaseUser):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=15)
    address = models.TextField()
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)  # If you want staff/admin users

    # Reference the custom manager
    objects = BusinessUserManager()

    USERNAME_FIELD = 'email'  # You are using email as the username field
    REQUIRED_FIELDS = ['full_name', 'phone_number', 'address']  # Fields required when creating a superuser
    password = models.CharField(max_length=255, null=True, blank=True)
    def __str__(self):
        return self.email

# products


 

class Product(models.Model):
    CONDITION_CHOICES = [
        ('new', 'New'),
        ('used', 'Used'),
        ('refurbished', 'Refurbished')
    ]
    
    seller = models.ForeignKey('BusinessUser', on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    stock = models.PositiveIntegerField(default=0)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='new')
    brand = models.CharField(max_length=100)
    image = models.ImageField(upload_to='products/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    verified = models.BooleanField(default=False)  # Add this field

    def __str__(self):
        return self.name
    
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews:
            return round(sum(review.rating for review in reviews) / len(reviews), 2)
        return 0

    def __str__(self):
        return self.name
    

    
class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")

    def __str__(self):
        return f"Image for {self.product.name}"


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name} ({self.user.username})"

class Order(models.Model):
    user = models.ForeignKey(UserRegistration, on_delete=models.CASCADE)  
    order_date = models.DateTimeField(default=timezone.now)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    shipping_address = models.TextField(blank=True, null=True, default="")  

    PAYMENT_METHODS = [
        ('card', 'Credit/Debit Card'),
        ('upi', 'UPI'),
        ('cod', 'Cash on Delivery')
    ]
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHODS, default='cod')

    PAYMENT_STATUS = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed')
    ]
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS, default='PENDING')
    transaction_id = models.CharField(max_length=100, blank=True, null=True, default="")

    def __str__(self):
        return f"Order {self.id} by {self.user.user.username}"

    class Meta:
        ordering = ['-order_date']

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")  
    product = models.ForeignKey(Product, on_delete=models.CASCADE)  
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in Order {self.order.id}"



class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product.name} ({self.rating}/5)"