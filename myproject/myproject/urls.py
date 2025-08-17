"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from myapp import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.admin.views.decorators import staff_member_required




urlpatterns = [
    
    path('',views.main,name="main"),
    path('term/',views.term,name ='term'), 
    path('privacy/',views.privacy,name ='privacy'), 
    path('reg/',views.reg,name="reg"),
    path('update_profile/',views.update_profile, name='update_profile'),
    path('ground_view/',views.ground_view, name='ground_view'),
    path('turf_view/',views.turf_view, name='turf_view'),
    path('home/', views.home, name='home'), 
    path('profile/', views.update_profile, name='profile'),  # Assuming you want to use the same view for displaying the profile

    path('booking_option/',views.bookingOption, name="booking_option"),
    path('log/',views.log,name ='login'), 
    path('forgot/',views.forgot,name="forgot"),
    path('verify_otp/',views.verify_otp,name="verify_otp"),
    path('reset/',views.reset,name="reset"),
    path('grounds/', views.ground_list, name='ground_list'),
    path('user_ground_bookings/', views.user_ground_bookings, name='user_ground_bookings'),
    path('book/<int:ground_id>/<str:section>/', views.book_ground, name='book_ground'),
    path('booking_result/<int:ground_id>/', views.booking_result, name='booking_result'),
    path('turf_list/', views.turf_list, name='turf_list'),
    path('user_turf_bookings/', views.user_turf_bookings, name='user_turf_bookings'),
    path('book-turf/<int:turf_id>/', views.book_turf, name='book_turf'),
    path('turf_booking_result/<int:booking_id>/', views.turf_booking_result, name='turf_booking_result'),
    path('sponsor_list/',views.sponsor_list,name="sponsor_list"),
    path('event_list/', views.event_list, name='event_list'),
    path('event_details/', views.event_details, name='event_details'),
    path('register-team/<int:event_id>/', views.register_team, name='register_team'),
    path('cricket_selection_update/',views.cricket_selection_updates,name="cricket_selection_updates"),
    path('center_list/', views.center_list, name='center_list'),
    path('filter/<str:center_type>/', views.center_filter, name='center_filter'),
    path('list/', views.list, name='list'),  # Main page showing all events
    path('create_event/', views.create_event, name='create_event'),
    path('plans/', views.membership_plans, name='membership_plans'),
    path('membership/deactivate/', views.deactivate_plan, name='deactivate_plan'),

    path('subscribe/<int:plan_id>/', views.subscribe, name='subscribe'),
    path('select-plan/<int:plan_id>/', views.select_plan, name='select_plan'),
    path('membership/toggle-auto-renew/', views.toggle_auto_renew, name='toggle_auto_renew'),

    path('payment/<int:plan_id>/', views.payment, name='payment'),
    path('process_payment/<int:plan_id>/', views.process_payment, name='process_payment'),
    path('payment_card/<int:plan_id>/', views.payment_card, name='payment_card'),
    path('logout/', views.logout_view, name='logout'),
    
    
    
    path('b_forgot/', views.b_forgot, name='b_forgot'),
    path('b_verify_otp/', views.b_verify_otp, name='b_verify_otp'),
    path('b_reset/', views.b_reset, name='b_reset'),




    
    
    # buissness related views
    path('bhome/', views.b_home, name='bhome'),
    path('bregister/', views.business_register_view, name='bregister'),
    path('blogin/', views.business_login_view, name='blogin'),
    path('owner_options/', views.owner_options, name='owner_options'),
    path('owner_ground/', views.owner_ground, name='owner_ground'),





# products


    path('products/', views.product_list, name='product_list'),
    path('add_product/', views.add_product, name='add_product'),
    path('edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', views.delete_product, name='delete_product'),


# user products
    path('shop/',views.user_product_list, name='user_product_list'),
    path('add-to-cart/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='cart'),
    path('remove-from-cart/<int:pk>/',views.remove_from_cart, name='remove_from_cart'),

    # path('initiate-purchase/<int:product_pk>/', views.initiate_purchase, name='initiate_purchase'),
    path('product-payment/<int:product_id>/', views.product_payment, name='product_payment'),
    path('payment-success/<int:order_id>/', views.payment_success, name='payment_success'),
    path('purchase-history/', views.purchase_history, name='purchase_history'),


    path('search/', views.search_products, name='search_products'),  # This is the search endpoint
    path('submit-review/<int:product_id>/', views.submit_review, name='submit_review'),

    path("filter-products/", views.filter_products, name="filter_products"),

   
    path("chatbot/",views. chatbot_response, name="chatbot_response"),
    path("fixture/",views. fixture_view, name="fixture_view"),   

    path('product/<int:product_id>/', views.product_detail, name='product_detail'),



    











    path('admin/', admin.site.urls),  # Default Django Admin Panel
    path('admin-dashboard/', staff_member_required(views.admin_dashboard), name='admin_dashboard'),  # Custom Admin Dashboard
]




if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)

