from django.contrib.auth.models import User 
from django.shortcuts import render,redirect
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from mb_app.models import *

from django.shortcuts import render, redirect, get_object_or_404

from random import randrange
from django.views.decorators.http import require_POST
import razorpay

from django.db.models import Q

from django.contrib.auth.decorators import login_required

from mb_app.models import *

# def home(request):
#     context = {}
#     p = supplements.objects.all()
#     context['supplements'] = p
#     return render(request,'index.html',context)

def home(request):
    context = {}
    query = request.GET.get('q')

    if query:
        p = supplements.objects.filter(Q(name__icontains=query) | Q(description__icontains=query))
        context['search_query'] = query
    else:
        p = supplements.objects.all()

    context['supplements'] = p

    if request.user.is_authenticated:
        context['cart_count'] = cart.objects.filter(uid=request.user).count()
        context['saved_count'] = saved.objects.filter(uid=request.user).count()

    return render(request, 'index.html', context)



def user_login(request):
    if request.method == 'POST':
        uname =request.POST.get('uname')
        upsw = request.POST.get('upsw')
        context = {}
        if uname == "" or upsw == "":
            context["errormsg"] = 'Fields can not be empty'
            return render(request,'login.html',context)
        else:
            u = authenticate(username=uname, password=upsw)
            # print(u)
            if u is not None:
                login(request,u)
                return redirect("index")
            else:
                context["errormsg"] = "Invalid username and password"
                return render(request,'login.html',context)
    else:
        return render(request,"login.html")

def user_register(request):
    if request.method == 'POST':
        uname = request.POST.get('uname')
        uemail = request.POST.get('uemail')
        upsw = request.POST.get('upsw')
        ucpsw = request.POST.get('ucpsw')
        context = {}
        if uname == "" or uemail == "" or upsw == "" or ucpsw == "":
            context["errormsg"] = "Field can not be empty" 
            return render(request,'register.html',context)
        elif upsw != ucpsw:
            context["errormsg"] = "password and confirm password didn't match"
            return render(request,'register.html',context)
        else:
            try:
                u = User.objects.create(username=uname,password=upsw,email=uemail)
                u.set_password(upsw)
                u.save()
                context["success"] = "User created successfully"
                return render(request,'register.html',context)
            except Exception:
                context["errormsg"]="User with same Username already present"
                return render(request, "register.html",context)
    else:
        return render(request,"register.html") 
    

def user_logout(request):
    logout(request)
    return redirect('index')


def product_details(request,pid):
    context = {}
    p = supplements.objects.get(id = pid)
    context["supplements"] = p
    return render(request, "product_details.html",context)


# def addtocart(request, pid):
#     if not request.user.is_authenticated:
#         return redirect('login')

#     context = {}
#     user = request.user
#     product = supplements.objects.get(id=pid)
    
#     context['supplements'] = product

#     exists = cart.objects.filter(uid=user, pid=product).exists()

#     if exists:
#         context['errmsg'] = "This Product is already in your Cart !!"
#     else:
#         cart.objects.create(uid=user, pid=product)
#         context['success'] = "Product added to Your Cart Successfully!"

#     return render(request, "product_details.html", context )

from django.shortcuts import render, redirect
from .models import supplements, cart

def addtocart(request, pid):
    if not request.user.is_authenticated:
        return redirect('login')

    user = request.user
    context = {}

    try:
        product = supplements.objects.get(id=pid)
    except supplements.DoesNotExist:
        context['errmsg'] = "Product not found."
        return render(request, "product_details.html", context)

    context['supplements'] = product

    # Check if product already exists in the user's cart
    if cart.objects.filter(uid=user, pid=product).exists():
        context['errmsg'] = "⚠️ This product is already in your cart!"
    else:
        cart.objects.create(uid=user, pid=product)
        context['success'] = "✅ Product added to your cart successfully!"

    # Render the same page with messages
    return render(request, "product_details.html", context)


def cart_view(request):
    context = {}
    t = 0
    uid = request.user.id
    c = cart.objects.filter(uid = uid)
    np = len(c)
    for p in c:
        t = t+ p.pid.discount_price * p.qty
    context['supplements'] = c
    context['n'] = np
    context['total'] = t
    return render(request, 'cart.html',context)

def updateqty(request, qv,cid):
    cart_items = cart.objects.filter(id=cid)

    if not cart_items:
        return redirect('cart')
    
    cart_item = cart_items[0] # get the single cart object

    if qv == '1':
        #Increase qantity by 1
        cart_item.qty = cart_item.qty + 1
        cart_item.save()
    else:
        #Decrese qantity by 1 only if quantity is more than 1
        if cart_item.qty > 1:
            cart_item.qty = cart_item.qty - 1
            cart_item.save()
    return redirect('cart')

def removepc(request,cid):
    c = cart.objects.filter(id=cid)
    c.delete()
    return redirect('/cart')

def placeorder(request):
    context = {}
    userid = request.user.id
    c = cart.objects.filter(uid=userid)
    print(c)
    oid = randrange(1000, 99909)
    for x in c:
        o = Order.objects.create(order_id=oid, pid=x.pid, uid=x.uid, qty=x.qty)
        o.save()
        x.delete()

    orders = Order.objects.filter(uid=request.user.id, order_id=oid)
    context['product'] = orders
    np = len(orders)
    s = 0
    for p in orders:
        s = s + p.pid.discount_price * p.qty
    context['total'] = s
    context['n'] = np     

    return render(request, "place_order.html", context)

def pay(request):
    context = {}
    s = 0

    orders = Order.objects.filter(uid=request.user.id).order_by('-order_id')

    if orders:
        oid = orders[0].order_id  
        orders = Order.objects.filter(uid=request.user.id, order_id=oid)

        for p in orders:
            s = s + p.pid.discount_price * p.qty

        client = razorpay.Client(auth=("rzp_test_RTGbk96sQcEcoy", "YN3eqOZMp7bAAGzI7cVJnxvd"))
        data = { "amount": s * 100, "currency": "INR", "receipt": "order_rcptid_" + str(oid) }
        payment = client.order.create(data=data)
        print(payment)
        context['data'] = payment

    return render(request, 'pay.html', context)

# def add_to_saved(request, pid):
#     if not request.user.is_authenticated:
#         return redirect('login')

#     user = request.user
#     product = supplements.objects.get(id=pid)

#     exists = saved.objects.filter(uid=user, pid=product).exists()

#     context = {"supplements": product}
    
#     if exists:
#         context['errmsg'] = "This plant is already saved!"
#     else:
#         saved.objects.create(uid=user, pid=product)
#         context['success'] = "Plant saved successfully!"

#         print("Saved item created:", product.name)

#     return render(request, "product_details.html", context)


# def view_saved(request):
#     if not request.user.is_authenticated:
#         return redirect('login')

#     user = request.user
#     saved_items = saved.objects.filter(uid=user).select_related('pid')

#     print("Current user:", request.user)
#     print("Saved items found:", saved_items)

#     print("Saved items:", saved_items)

#     context = {
#         'saved_plants': saved_items
#     }
#     return render(request, "saved.html", context)

def add_to_saved(request, pid):
    if not request.user.is_authenticated:
        return redirect('login')

    user = request.user
    product = get_object_or_404(supplements, id=pid)

    # Check if already saved
    if saved.objects.filter(uid=user, pid=product).exists():
        # Optional: message can be shown via Django messages framework
        pass
    else:
        saved.objects.create(uid=user, pid=product)

    return redirect('product_details', pid=product.id)
    # return redirect('saved')  # redirect to the saved page

def view_saved(request):
    if not request.user.is_authenticated:
        return redirect('login')

    # Fetch all saved products for this user
    saved_items = saved.objects.filter(uid=request.user).select_related('pid')

    context = {
        'saved_supplements': saved_items
    }
    return render(request, "saved.html", context)

def remove_from_saved(request, pid):
    if not request.user.is_authenticated:
        return redirect('login')

    user = request.user
    product = get_object_or_404(supplements, id=pid)

    # Delete the saved item if it exists
    saved.objects.filter(uid=user, pid=product).delete()

    return redirect('saved')

    
def aboutus(request):
    return render(request, 'aboutus.html')




@login_required
def orders_view(request):
    """Show all past orders for the logged-in user."""
    orders = Order.objects.filter(uid=request.user).select_related('pid').order_by('-order_id')

    grouped_orders = {}  # To group items by order_id
    for order in orders:
        if order.order_id not in grouped_orders:
            grouped_orders[order.order_id] = []
        grouped_orders[order.order_id].append(order)

    context = {
        'grouped_orders': grouped_orders
    }
    return render(request, 'orders.html', context)
