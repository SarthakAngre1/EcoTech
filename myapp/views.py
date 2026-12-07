from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Product, CartItem, Cart
from django.core.mail import send_mail
import random

def get_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def home_view(request):
    return render(request, 'myapp/home.html')


from django.conf import settings




# myapp/# myapp/views.py
from django.shortcuts import render, get_object_or_404
from .models import Product, Category

# REPLACE both product_list functions with this single version:
def product_list(request, category_slug=None):
    # Get all categories
    categories = Category.objects.all()
    
    # DEBUG: Print to console to verify
    print(f"🚀 PRODUCT_LIST VIEW CALLED")
    print(f"📊 Categories in database: {categories.count()}")
    
    # Handle category filtering
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=selected_category)
        print(f"🔍 Filtering by category: {selected_category.name}")
    else:
        selected_category = None
        products = Product.objects.all()
        print("🌐 Showing all products")
    
    # Handle search functionality
    query = request.GET.get('q')
    if query:
        products = products.filter(name__icontains=query)
        print(f"🔍 Filtering by search query: {query}")
    
    context = {
        'categories': categories,
        'products': products,
        'selected_category': selected_category,
    }
    
    # Double-check what we're passing
    print(f"📦 Context keys: {list(context.keys())}")
    print(f"📦 Categories in context: {len(context['categories'])}")
    
    return render(request, "myapp/product_list.html", context)

    
from django.http import HttpResponse
from .models import Category, Product

def debug_view(request):
    categories = Category.objects.all()
    products = Product.objects.all()
    
    output = f"<h2>Debug Information</h2>"
    output += f"<p>Categories in database: {categories.count()}</p>"
    output += f"<p>Products in database: {products.count()}</p>"
    
    output += "<h3>Categories:</h3>"
    for cat in categories:
        output += f"<p>{cat.name} (slug: {cat.slug})</p>"
    
    output += "<h3>Products and their categories:</h3>"
    for product in products:
        output += f"<p>{product.name} - Category: {product.category.name if product.category else 'None'}</p>"
    
    return HttpResponse(output)
def aboutus(request):
    return render(request, 'myapp/about.html')

def solar_panels(request):
    return render(request, 'myapp/solar_panels.html')

def tree_plantation(request):
    return render(request, 'myapp/tree_plantation.html')

def plastic_recycling(request):
    return render(request, 'myapp/plastic_recycling.html')


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'myapp/product_detail.html', {'product': product})


def get_or_create_cart(request):
    session_key = get_session_key(request)

    if request.user.is_authenticated:
        # Try to get user's cart
        cart, created = Cart.objects.get_or_create(user=request.user, defaults={"session_key": session_key})

        # Merge session cart into user cart if exists
        try:
            session_cart = Cart.objects.get(session_key=session_key, user=None)
            if session_cart != cart:
                for item in session_cart.items.all():
                    user_item, created = CartItem.objects.get_or_create(cart=cart, product=item.product)
                    if not created:
                        user_item.quantity += item.quantity
                        user_item.save()
                session_cart.delete()
        except Cart.DoesNotExist:
            pass

        cart.session_key = session_key
        cart.save()
        return cart

    else:
        # Guest user → use session cart
        cart, created = Cart.objects.get_or_create(session_key=session_key, user=None)
        return cart


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = get_or_create_cart(request)

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
    cart_item.save()

    messages.success(request, f"{product.name} added to cart.")
    return redirect('view_cart')


def view_cart(request):
    cart = get_or_create_cart(request)
    cart_items = cart.items.all()
    total_price = cart.total_amount()

    return render(request, 'myapp/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render
from django.db.models import Count, Sum
from accounts.models import CustomUser
from .models import Order, Product

# Helper function to check if user is admin
def is_admin(user):
    return user.is_authenticated and user.is_staff
@user_passes_test(is_admin, login_url='home')
def admin_portal(request):
    """
    Admin portal view - only accessible to staff/superusers
    Displays all registered users and their statistics
    """
    from django.db.models import Sum
    
    # Get all custom users with their order counts and total spent
    users = CustomUser.objects.annotate(
        order_count=Count('order', distinct=True),
        total_spent=Sum('order__total_amount')
    ).order_by('-date_joined')
    
    # Additional statistics for admin dashboard
    total_users = users.count()
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    
    # Calculate total revenue from ALL orders (not just recent ones)
    total_revenue = Order.objects.filter(status='paid').aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Calculate monthly revenue (last 30 days)
    from django.utils import timezone
    from datetime import timedelta
    
    thirty_days_ago = timezone.now() - timedelta(days=30)
    monthly_revenue = Order.objects.filter(
        status='paid', 
        created_at__gte=thirty_days_ago
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    # Get user roles/types
    admin_count = CustomUser.objects.filter(is_staff=True).count()
    active_users = CustomUser.objects.filter(is_active=True).count()
    
    # Calculate average order value
    avg_order_value = Order.objects.filter(status='paid').aggregate(avg=Sum('total_amount')/Count('id'))['avg'] or 0
    
    context = {
        'users': users,
        'total_users': total_users,
        'total_orders': total_orders,
        'total_products': total_products,
        'recent_orders': recent_orders,
        'admin_count': admin_count,
        'active_users': active_users,
        'total_revenue': total_revenue,  # ADD THIS
        'monthly_revenue': monthly_revenue,  # ADD THIS
        'avg_order_value': avg_order_value,  # ADD THIS
    }
    
    return render(request, 'myapp/admin_portal.html', context)

@user_passes_test(is_admin, login_url='home')
def user_orders(request, user_id):
    """
    View to show orders for a specific user - Only accessible by admin
    """
    # Get the specific user
    user = get_object_or_404(CustomUser, id=user_id)
    
    # Get all orders for this user
    orders = Order.objects.filter(user=user).order_by('-created_at')
    
    # Calculate total spent by this user
    total_spent = orders.aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'target_user': user,
        'orders': orders,
        'total_spent': total_spent,
        'order_count': orders.count(),
    }
    
    return render(request, 'myapp/user_orders.html', context)

@user_passes_test(is_admin, login_url='home')
def get_user_details(request, user_id):
    """
    Get user details via AJAX for the modal popup
    """
    from django.http import JsonResponse
    from django.utils import timezone
    import json
    
    try:
        user = get_object_or_404(CustomUser, id=user_id)
        
        data = {
            'username': user.username,
            'full_name': user.get_full_name(),
            'email': user.email,
            'phone': getattr(user, 'phone', 'Not provided'),
            'date_joined': user.date_joined.strftime('%d %b %Y'),
            'last_login': user.last_login.strftime('%d %b %Y %H:%M') if user.last_login else 'Never',
            'is_active': user.is_active,
            'is_staff': user.is_staff,
            'is_superuser': user.is_superuser,
        }
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@user_passes_test(is_admin, login_url='home')
def toggle_user_status(request, user_id):
    """
    Toggle user active status via AJAX
    """
    from django.http import JsonResponse
    
    if request.method == 'POST':
        try:
            user = get_object_or_404(CustomUser, id=user_id)
            # Don't allow toggling admin users
            if user.is_staff:
                return JsonResponse({'error': 'Cannot toggle admin users'}, status=400)
            
            user.is_active = not user.is_active
            user.save()
            
            return JsonResponse({
                'success': True,
                'new_status': user.is_active,
                'message': f'User {user.username} is now {"active" if user.is_active else "inactive"}'
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Invalid request method'}, status=400)

@user_passes_test(is_admin, login_url='home')
def delete_user(request, user_id):
    """
    Delete a user from the system via AJAX
    """
    from django.http import JsonResponse
    
    if request.method == 'POST':
        try:
            user = get_object_or_404(CustomUser, id=user_id)
            # Don't allow deleting admin users
            if user.is_staff:
                return JsonResponse({'error': 'Cannot delete admin users'}, status=400)
            
            username = user.username
            user.delete()
            
            return JsonResponse({
                'success': True,
                'message': f'User {username} has been deleted successfully'
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Invalid request method'}, status=400)

def increase_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.quantity += 1
    item.save()
    return redirect('view_cart')


def decrease_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()
    return redirect('view_cart')


def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.delete()
    return redirect('view_cart')



from django.shortcuts import render, redirect
from django.contrib import messages



# views.pyimport razorpay
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Order
import razorpay
import json
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import Order, OrderItem, Cart, Payment, UserProfile
from .forms import CheckoutForm
# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Cart, Order, OrderItem, Payment, UserProfile
from .forms import CheckoutForm
import razorpay
from razorpay.errors import SignatureVerificationError

@login_required
def checkout_view(request):
    cart = Cart.objects.filter(user=request.user).first()
    if not cart or not cart.items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("cart")

    # Pre-fill form with saved data if available
    initial_data = {}
    try:
        profile = request.user.userprofile
        initial_data = {
            "full_name": getattr(profile, "full_name", request.user.get_full_name() or ""),
            "email": getattr(profile, "email", request.user.email),
            "address": getattr(profile, "address", ""),
            "city": getattr(profile, "city", ""),
            "state": getattr(profile, "state", ""),
            "postal_code": getattr(profile, "postal_code", ""),
            "country": getattr(profile, "country", "India"),
            "phone": getattr(profile, "phone", ""),
        }
    except UserProfile.DoesNotExist:
        initial_data = {
            "full_name": request.user.get_full_name() or "",
            "email": request.user.email,
        }

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            full_name = form.cleaned_data["full_name"]
            email = form.cleaned_data["email"]
            address = form.cleaned_data["address"]
            city = form.cleaned_data["city"]
            state = form.cleaned_data["state"]
            postal_code = form.cleaned_data["postal_code"]
            country = form.cleaned_data["country"]
            phone = form.cleaned_data["phone"]
            save_info = form.cleaned_data["save_info"]

            # Save info if requested
            if save_info:
                profile, created = UserProfile.objects.get_or_create(user=request.user)
                profile.full_name = full_name
                profile.email = email
                profile.address = address
                profile.city = city
                profile.state = state
                profile.postal_code = postal_code
                profile.country = country
                profile.phone = phone
                profile.save()

            # Create order with all fields
            order = Order.objects.create(
                user=request.user,
                total_amount=cart.total_amount(),
                full_name=full_name,
                email=email,
                address=address,
                city=city,
                state=state,
                postal_code=postal_code,
                country=country,
                phone=phone,
                status="pending",
            )

            # Add cart items to order
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )

            # Redirect to Razorpay page
            return redirect("razorpay_checkout", order_id=order.id)
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        form = CheckoutForm(initial=initial_data)

    return render(request, "myapp/checkout.html", {"form": form, "cart": cart})

@login_required
def razorpay_checkout_view(request, order_id):
    # Get the order that was created in checkout_view
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Check if order is already paid
    if order.status == 'paid':
        messages.info(request, "This order has already been paid.")
        return redirect('order_detail', order_id=order.id)
    
    amount_in_paise = int(order.total_amount * 100)
    
    # Initialize Razorpay client
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    
    try:
        # Create Razorpay order
        razorpay_order = client.order.create({
            "amount": amount_in_paise,
            "currency": "INR",
            "payment_capture": "1"
        })
        
        # Create a payment record with Razorpay order ID
        payment = Payment.objects.create(
            order=order,
            user=request.user,
            payment_method='razorpay',
            razorpay_order_id=razorpay_order["id"],
            amount=order.total_amount,
            amount_paid=0.00,
            status="pending"
        )

        return render(request, "myapp/razorpay_checkout.html", {
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "razorpay_amount": amount_in_paise,
            "razorpay_order_id": razorpay_order["id"],
            "order": order,
            "payment": payment
        })
        
    except Exception as e:
        messages.error(request, f"Error creating payment: {str(e)}")
        return redirect('checkout')
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.conf import settings
from django.contrib.auth.decorators import login_required
import razorpay
from razorpay.errors import SignatureVerificationError

from .models import Order, Payment, Cart


@login_required
def payment_success_view(request):
    # Handle both GET and POST requests
    if request.method == 'POST':
        razorpay_payment_id = request.POST.get('razorpay_payment_id')
        order_id = request.POST.get('order_id')
        razorpay_order_id = request.POST.get('razorpay_order_id')
        razorpay_signature = request.POST.get('razorpay_signature')
    else:
        razorpay_payment_id = request.GET.get('razorpay_payment_id')
        order_id = request.GET.get('order_id')
        razorpay_order_id = request.GET.get('razorpay_order_id')
        razorpay_signature = request.GET.get('razorpay_signature')

    # Debug logs
    print(f"DEBUG: Received params - payment_id: {razorpay_payment_id}, order_id: {order_id}, "
          f"razorpay_order_id: {razorpay_order_id}, signature: {razorpay_signature}")

    # Validate required parameters
    if not all([razorpay_payment_id, order_id, razorpay_order_id, razorpay_signature]):
        messages.error(request, "Invalid payment response. Missing parameters.")
        return redirect("view_cart")

    # Get the order
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # If already paid, just show success page
    if order.status == 'paid':
        messages.info(request, "This order has already been paid.")
        return render(request, "myapp/payment_success.html", {"order": order})

    # Razorpay client
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    params_dict = {
        'razorpay_order_id': razorpay_order_id,
        'razorpay_payment_id': razorpay_payment_id,
        'razorpay_signature': razorpay_signature
    }

    try:
        # Verify payment signature
        client.utility.verify_payment_signature(params_dict)

        # Mark order as paid
        order.status = 'paid'
        order.save()

        # Update or create payment record
        payment, created = Payment.objects.get_or_create(
            razorpay_order_id=razorpay_order_id,
            order=order,
            defaults={
                "payment_method": "razorpay",
                "amount_paid": order.total_amount,
                "status": "completed",
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_signature": razorpay_signature,
            }
        )
        if not created:
            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.status = "completed"
            payment.amount_paid = order.total_amount
            payment.save()

        # Clear cart (both DB + session)
        Cart.objects.filter(user=request.user).delete()
        if 'cart' in request.session:
            del request.session['cart']
            request.session.modified = True

        messages.success(request, "Payment successful! Your order has been placed.")
        return render(request, "myapp/payment_success.html", {"order": order})

    except SignatureVerificationError:
        messages.error(request, "Payment verification failed. Please contact support.")
        return redirect("order_detail", order_id=order.id)

    except Exception as e:
        messages.error(request, f"Error processing payment: {str(e)}")
        return redirect("view_cart")

# views.py
@login_required
def order_detail_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "myapp/order_detail.html", {"order": order})

# views.py
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # Send email to admin
        email_subject = f"Contact Form: {subject}"
        email_message = f"""
        Name: {name}
        Email: {email}
        Subject: {subject}
        
        Message:
        {message}
        """
        
        try:
            send_mail(
                email_subject,
                email_message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.CONTACT_EMAIL],  # Your email here
                fail_silently=False,
            )
            messages.success(request, 'Your message has been sent successfully!')
        except Exception as e:
            messages.error(request, f'There was an error sending your message: {str(e)}')
        
        return redirect('contact')
    
    return render(request, 'myapp/contact.html')
def privacy_view(request):
    return render(request, "myapp/privacy.html")

def careers_view(request):
    return render(request, "myapp/careers.html")

def partner_view(request):
    return render(request, "myapp/partner.html")

def franchise_view(request):
    return render(request, "myapp/franchise.html")


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import CheckoutForm
from .models import Cart, Order, UserProfile
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import CheckoutForm
from .models import Cart, Order, UserProfile, OrderItem

# for staff only edit delete view 
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from .models import Product
from .forms import ProductForm

@staff_member_required
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Get existing images for this product
    existing_images = product.images.all()
    
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            
            # Handle image uploads and deletions
            for i in range(1, 5):
                image_field = f'image{i}'
                clear_field = f'clear_image{i}'
                
                # Check if we should clear this image
                if form.cleaned_data.get(clear_field):
                    # Delete the image if it exists
                    if i <= len(existing_images):
                        existing_images[i-1].delete()
                
                # Check if a new image was uploaded
                elif image_field in request.FILES:
                    new_image = request.FILES[image_field]
                    # If replacing an existing image
                    if i <= len(existing_images):
                        existing_image = existing_images[i-1]
                        existing_image.image = new_image
                        existing_image.save()
                    else:
                        # Create a new image
                        ProductImage.objects.create(product=product, image=new_image)
            
            return redirect("product_list")
    else:
        form = ProductForm(instance=product)
    
    return render(request, "myapp/edit_product.html", {
        "form": form, 
        "product": product,
        "existing_images": existing_images
    })

# Delete Product
@staff_member_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == "POST":
        product.delete()
        return redirect("product_list")
    return render(request, "myapp/delete_product.html", {"product": product})


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Product
from .forms import ProductForm

# Helper to check if user is staff
def staff_required(user):
    return user.is_staff
# myapp/views.py
from django.shortcuts import render, redirect
# views.py
from django.shortcuts import render, redirect
from .models import Product, Category,ProductImage
from .forms import ProductForm

def product_add(request):
    categories = Category.objects.all()  # Get all categories
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            # Handle image uploads
            for image in request.FILES.getlist('images'):
                ProductImage.objects.create(product=product, image=image)
            return redirect('product_list')
    else:
        form = ProductForm()
    
    context = {
        'form': form,
        'categories': categories,  # Pass categories to template
    }
    return render(request, 'myapp/product_add.html', context)



from .models import Product, Wishlist, Order
import random
import string

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Wishlist, Product
@login_required
def wishlist_view(request):
    # Get the user's wishlist items with related product data
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    
    # Prefetch product images to avoid N+1 query problem
    from django.db.models import Prefetch
    wishlist_items = wishlist_items.prefetch_related(
        Prefetch('product__images', queryset=ProductImage.objects.all())
    )
    
    context = {
        'wishlist_items': wishlist_items
    }
    return render(request, 'myapp/wishlist.html', context)
@login_required
def add_to_wishlist(request, product_id):
    print(f"DEBUG: Add to wishlist called for product {product_id} by user {request.user}")
    
    product = get_object_or_404(Product, id=product_id)
    print(f"DEBUG: Product found: {product.name}")
    
    # Check if product is already in wishlist
    exists = Wishlist.objects.filter(user=request.user, product=product).exists()
    print(f"DEBUG: Already in wishlist: {exists}")
    
    if exists:
        print("DEBUG: Product already in wishlist, returning info message")
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Product already in wishlist'})
        messages.info(request, 'This product is already in your wishlist.')
        # FIX: Change product_id to pk
        return redirect('product_detail', pk=product_id)
    
    # Add to wishlist
    try:
        wishlist_item = Wishlist.objects.create(user=request.user, product=product)
        print(f"DEBUG: Wishlist item created: {wishlist_item}")
        
        # Verify it was saved
        count_after = Wishlist.objects.filter(user=request.user).count()
        print(f"DEBUG: Wishlist items count after add: {count_after}")
        
    except Exception as e:
        print(f"DEBUG: Error creating wishlist item: {e}")
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': f'Error: {e}'})
        messages.error(request, f'Error adding to wishlist: {e}')
        # FIX: Change product_id to pk
        return redirect('product_detail', pk=product_id)
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'message': 'Product added to wishlist'})
    
    messages.success(request, 'Product added to your wishlist!')
    # FIX: Change product_id to pk
    return redirect('product_detail', pk=product_id)
@login_required
def remove_from_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product).first()
    
    if wishlist_item:
        wishlist_item.delete()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'Product removed from wishlist'})
        messages.success(request, 'Product removed from your wishlist.')
    else:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Product not found in wishlist'})
        messages.error(request, 'Product not found in your wishlist.')
    
    return redirect('wishlist')
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.core.paginator import Paginator
from .models import Order
import random
import string
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
import json
from .models import Order

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items').order_by('-created_at')

    # Convert created_at to IST (Asia/Kolkata)
    for order in orders:
        order.created_at_ist = timezone.localtime(order.created_at, timezone.get_fixed_timezone(330))  
        # 330 = +05:30 offset for IST

    # pagination (if you are using it)
    paginator = Paginator(orders, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "myapp/order_history.html", {
        "orders": page_obj.object_list,
        "page_obj": page_obj
    })


from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
# In your views.py
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Product, Cart, CartItem, Wishlist

@login_required
@require_POST
def add_to_cart_from_wishlist(request, product_id):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            product = Product.objects.get(id=product_id)
            user = request.user
            
            # Get or create cart for user
            cart, created = Cart.objects.get_or_create(user=user)
            
            # Add product to cart
            cart_item, item_created = CartItem.objects.get_or_create(
                cart=cart, 
                product=product
            )
            
            if not item_created:
                cart_item.quantity += 1
                cart_item.save()
            
            # Remove from wishlist
            Wishlist.objects.filter(user=user, product=product).delete()
            
            return JsonResponse({
                'success': True, 
                'message': f'"{product.name}" added to cart successfully!'
            })
            
        except Product.DoesNotExist:
            return JsonResponse({
                'success': False, 
                'message': 'Product not found'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False, 
                'message': f'Error: {str(e)}'
            }, status=500)
    
    return JsonResponse({
        'success': False, 
        'message': 'Invalid request'
    }, status=400)
# careers/views.py
from django.shortcuts import render
from django.core.mail import send_mail
from django.conf import settings
from .forms import JobApplicationForm

def apply_job(request):
    if request.method == "POST":
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            job_role = form.cleaned_data['job_role']

            # Email subject
            subject = f"🌿 EcoTech Careers: Your Application for {job_role}"

            # HTML message for stylish EcoTech email
            html_message = f"""
            <!DOCTYPE html>
            <html lang="en">
            <head>
              <meta charset="UTF-8">
              <title>EcoTech Careers</title>
            </head>
            <body style="margin:0; padding:0; font-family: Arial, sans-serif; background-color:#f4f4f4;">
              <table align="center" width="600" cellpadding="0" cellspacing="0" style="background-color:#ffffff; margin-top:30px; border-radius:10px; overflow:hidden; box-shadow:0 4px 8px rgba(0,0,0,0.1);">
                <tr>
                  <td style="background-color:#2E8B57; color:#ffffff; text-align:center; padding:30px;">
                    <h1 style="margin:0; font-size:28px;">🌿 EcoTech Careers</h1>
                  </td>
                </tr>
                <tr>
                  <td style="padding:30px; color:#333333; line-height:1.6;">
                    <p style="font-size:16px;">Hi <strong>{name}</strong>,</p>
                    <p style="font-size:16px;">Thank you for applying to <strong>EcoTech</strong> for the position of <strong>{job_role}</strong>! 🎉</p>
                    <p style="font-size:16px;">We’re excited to review your application and our team will reach out soon with the next steps.</p>
                    <p style="font-size:16px;">In the meantime, stay inspired and keep innovating! 💡</p>
                    <p style="font-size:16px;">Cheers,<br>
                    <strong>The EcoTech HR Team</strong></p>
                  </td>
                </tr>
                <tr>
                  <td style="background-color:#f4f4f4; text-align:center; padding:20px; font-size:12px; color:#777;">
                    <p>© 2025 EcoTech. All rights reserved.</p>
                  </td>
                </tr>
              </table>
            </body>
            </html>
            """

            # Send email
            send_mail(
                subject=subject,
                message="",  # plain text fallback (optional)
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                html_message=html_message
            )

            # Render a stylish success page
            return render(request, "myapp/apply_success.html", {
                "name": name,
                "job_role": job_role
            })

    else:
        form = JobApplicationForm()

    return render(request, "myapp/apply_form.html", {"form": form})

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json
from .models import Order

@require_POST
@csrf_exempt
@login_required
def cancel_payment(request):
    """
    Handle payment cancellation and update order status
    """
    try:
        data = json.loads(request.body)
        order_id = data.get('order_id')
        order_number = data.get('order_number')
        razorpay_order_id = data.get('razorpay_order_id')
        
        print(f"Cancelling payment for order: {order_id}, {order_number}")  # Debug log
        
        # Get the order using either ID or order number
        if order_id:
            order = get_object_or_404(Order, id=order_id, user=request.user)
        elif order_number:
            order = get_object_or_404(Order, order_number=order_number, user=request.user)
        else:
            return JsonResponse({'success': False, 'error': 'Order identifier not provided'})
        
        # Update order status to cancelled
        order.status = 'cancelled'
        order.payment_method = 'Razorpay (Cancelled)'
        order.save()
        
        print(f"Order {order.order_number} status updated to: {order.status}")  # Debug log
        
        return JsonResponse({
            'success': True, 
            'message': 'Payment cancelled successfully',
            'order_number': order.order_number,
            'new_status': order.status
        })
        
    except Order.DoesNotExist:
        print("Order not found during cancellation")  # Debug log
        return JsonResponse({'success': False, 'error': 'Order not found'})
    except Exception as e:
        print(f"Error during cancellation: {str(e)}")  # Debug log
        return JsonResponse({'success': False, 'error': str(e)})

