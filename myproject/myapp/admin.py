from django.contrib import admin
from .models import UserRegistration, admin_ground, admin_turf, GroundBooking, TurfBooking,Sponsor,SponsorType,Event, Team, Player,CricketTrial,CoachingCenter,MembershipPlan, UserMembership,MembershipHistory,BusinessUser,Product,Cart,Order,OrderItem,Review
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
@admin.register(UserRegistration)
class UserRegistrationAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'mobile', 'location', 'gender', 'dob', 'password')
    search_fields = ('name', 'email', 'mobile', 'location', 'gender', 'dob')

@admin.register(admin_ground)
class AdminGroundAdmin(admin.ModelAdmin):
    list_display = ('user','ground_name', 'location', 'price', 'mrng', 'eve', 'after','verified')
    search_fields = ('ground_name', 'location')
    list_filter = ('location',)
   
   
@admin.register(admin_turf)
class AdminTurfAdmin(admin.ModelAdmin):
    list_display = ('user', 'ground_name', 'location', 'price', 'lati', 'long', 'image','verified')
    search_fields = ('ground_name', 'location')
    list_filter = ('location',)
    

@admin.register(GroundBooking)
class GroundBookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'ground', 'section', 'booked_on', 'booking_date')  
    list_filter = ('section', 'booked_on','booking_date')  
    search_fields = ('user__username', 'ground__ground_name', 'section')
    ordering = ('-booked_on',)  


@admin.register(TurfBooking)
class TurfBookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'turf', 'from_time', 'to_time', 'booked_on')
    list_filter = ('turf', 'from_time', 'to_time')
    search_fields = ('user__username', 'turf__name')
    ordering = ('-booked_on',)

@admin.register(SponsorType)
class SponsorTypeAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(Sponsor)
class SponsorAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone']
    list_filter = ['types']
    search_fields = ['name', 'address']


@admin.register(CricketTrial)
class CricketTrialAdmin(admin.ModelAdmin):
    list_display = ('title', 'trial_type', 'date', 'place', 'stadium', 'time')
    list_filter = ('trial_type', 'date')
    search_fields = ('title', 'place', 'stadium')
    
    # This ensures all fields are displayed in the admin form
    fieldsets = (
        (None, {
            'fields': ('title', 'trial_type', 'date', 'time', 'place', 'stadium')
        }),
    )
    
 
@admin.register(CoachingCenter)
class CoachingCenterAdmin(admin.ModelAdmin):
    list_display = ('name', 'center_type', 'address', 'pincode', 'phone_number', 'opening_time', 'closing_time', 'website')
    list_filter = ('center_type',)
    search_fields = ('name', 'address', 'phone_number', 'website')


class PlayerInline(admin.TabularInline):
    model = Player
    extra = 1
    max_num = 15
    fields = ('name', 'role', 'is_captain', 'jersey_number', 'age', 'batting_style', 'bowling_style')

class TeamInline(admin.TabularInline):
    model = Team
    extra = 1
    fields = ('name', 'user', 'is_approved', 'registration_date')
    readonly_fields = ('registration_date',)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('created_by', 'name', 'status', 'venue', 'registered_teams_count', 'slots_available')
    list_filter = ('status', 'start_date', 'venue')
    search_fields = ('name', 'description', 'venue')
    inlines = [TeamInline]
    fieldsets = (
        (None, {
            'fields': ('name', 'status', 'description')
        }),
        ('Event Details', {
            'fields': ('start_date', 'end_date', 'registration_deadline', 'venue', 'max_teams')
        }),
    )

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'event', 'user', 'registration_date', 'is_approved')
    list_filter = ('event', 'is_approved', 'registration_date')
    search_fields = ('name', 'user__username')
    inlines = [PlayerInline]
    readonly_fields = ('registration_date',)

@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('name', 'team', 'role', 'is_captain', 'jersey_number')
    list_filter = ('role', 'is_captain', 'team__event')
    search_fields = ('name', 'team__name')


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'description')
    search_fields = ('name',)
    list_filter = ('name',)

@admin.register(UserMembership)
class UserMembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'membership_plan', 'start_date', 'end_date', 'status', 'auto_renew')
    search_fields = ('user__username', 'membership_plan__name')
    list_filter = ('status', 'auto_renew', 'membership_plan')
    date_hierarchy = 'start_date'

@admin.register(MembershipHistory)
class MembershipHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'membership_plan', 'start_date', 'end_date', 'status')
    search_fields = ('user__username', 'membership_plan__name')
    list_filter = ('status', 'membership_plan')
    date_hierarchy = 'start_date'



@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'seller', 'price', 'stock', 'condition', 'brand', 'is_active', 'created_at','verified')
    list_filter = ('condition', 'is_active', 'brand')
    search_fields = ('name', 'brand', 'seller__username')
    ordering = ('-created_at',)

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity', 'total_price')
    search_fields = ('user__username', 'product__name')

class OrderItemInline(admin.TabularInline):  
    model = OrderItem  
    extra = 1  # Allows adding extra items directly in Order admin  

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_amount', 'order_date', 'payment_method', 'payment_status')  # ❌ Removed 'product' & 'quantity'
    list_filter = ('payment_status', 'payment_method', 'order_date')
    search_fields = ('user__user__username', 'transaction_id')  # ❌ Removed 'product__name'
    ordering = ('-order_date',)
    inlines = [OrderItemInline]  # ✅ Added OrderItemInline to show products in the order

admin.site.register(OrderItem)  # Ensure OrderItem is also registered



class ReviewInline(admin.TabularInline):
    model = Review
    extra = 1
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')








# buissness related admin.py

class BusinessUserAdmin(BaseUserAdmin):
    # The forms to add and change user instances are already handled by Django

    # Fields to be displayed in the admin interface
    list_display = ('email', 'full_name', 'phone_number', 'address', 'is_active', 'is_staff')
    list_filter = ('is_staff', 'is_active')

    # Fields shown when editing a user
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'phone_number', 'address')}),
        ('Permissions', {'fields': ('is_active', 'is_staff')}),
    )

    # Fields shown when creating a user
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'phone_number', 'address', 'password1', 'password2', 'is_staff', 'is_active'),
        }),
    )

    search_fields = ('email', 'full_name', 'phone_number')
    ordering = ('email',)
    filter_horizontal = ()

# Register the custom user model with the admin site
admin.site.register(BusinessUser, BusinessUserAdmin)


from django.contrib import admin
from .models import Product, Order, OrderItem, Review

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'seller', 'price', 'stock', 'condition', 'brand', 'is_active', 'verified')
    list_filter = ('verified', 'is_active', 'condition')
    search_fields = ('name', 'brand')

class OrderAdmin(admin.ModelAdmin):
    list_display = ('user', 'order_date', 'total_amount', 'payment_status')
    list_filter = ('payment_status',)
    search_fields = ('user__username', 'transaction_id')

