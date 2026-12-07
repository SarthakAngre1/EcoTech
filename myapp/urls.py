from django.urls import path
from . import views

urlpatterns = [
    # ------------------ Main Pages ------------------
    path('', views.home_view, name='home'),
    path('aboutus/', views.aboutus, name='about'),
    path('contact/', views.contact, name='contact'),

    path('privacy/', views.privacy_view, name='privacy'),
    path('careers/', views.careers_view, name='careers'),
    path('partner/', views.partner_view, name='partner'),
    path('franchise/', views.franchise_view, name='franchise'),

    # ------------------ Products ------------------
    path('product/', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('debug/', views.debug_view, name='debug_view'),
    path('products/category/<slug:category_slug>/', views.product_list, name='category_products'),
    path('add/', views.product_add, name='product_add'),
    path('<int:product_id>/edit/', views.edit_product, name='edit_product'),
    path('<int:product_id>/delete/', views.delete_product, name='delete_product'),
    
    # ------------------ Cart ------------------
    path('cart/', views.view_cart, name='view_cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('increase-quantity/<int:item_id>/', views.increase_quantity, name='increase_quantity'),
    path('decrease-quantity/<int:item_id>/', views.decrease_quantity, name='decrease_quantity'),
    
    path('wishlist/add-to-cart/<int:product_id>/', 
         views.add_to_cart_from_wishlist, 
         name='add_to_cart_from_wishlist'),
    
    # ------------------ Payments ------------------
    path('checkout/', views.checkout_view, name='checkout'),
    path('razorpay-checkout/<int:order_id>/', views.razorpay_checkout_view, name='razorpay_checkout'),
    path('payment-success/', views.payment_success_view, name='payment_success'),
    path('orders/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('orders/', views.order_history, name='order_history'),
    path('cancel-payment/', views.cancel_payment, name='cancel_payment'),

    # ------------------ Impact Projects ------------------
    path('solar-panels/', views.solar_panels, name='solar_panels'),
    path('tree-plantation/', views.tree_plantation, name='tree_plantation'),
    path('plastic-recycling/', views.plastic_recycling, name='plastic_recycling'),

    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),

    path("apply/", views.apply_job, name="apply_job"),
    
   path('admin-portal/', views.admin_portal, name='admin_portal'),  # ADD THIS LINE
    path('user-orders/<int:user_id>/', views.user_orders, name='user_orders'),  # ADD THIS LINE
    path('get-user-details/<int:user_id>/', views.get_user_details, name='get_user_details'),
path('toggle-user-status/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
]