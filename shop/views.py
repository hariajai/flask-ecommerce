from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse
from .forms import CustomUserForm
from .models import *
from django.http import JsonResponse
import json

def home(request):
    products = Products.objects.filter(trending=1)
    return render(request, "shop/index.html", {"products": products})

def add_to_cart(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.user.is_authenticated:
            data = json.load(request)
            product_qty=data['product_qty']
            product_id=data['pid']
            #print(request.user.id)
            product_status=Products.objects.get(id=product_id)
            if product_status:
                if Cart.objects.filter(user=request.user.id,product_id=product_id):
                    return JsonResponse({'status': 'Product Already in Cart'}, status=200)
                else:
                    if product_status.quantity>=product_qty:
                        Cart.objects.create(user=request.user,product_id=product_id,product_qty=product_qty)
                        return JsonResponse({'status': 'Product Added to Cart'}, status=200)
                    else:
                        return JsonResponse({'status': 'Product Stock not Available'}, status=200)
        else:
            return JsonResponse({'status': 'Login to Add Cart'}, status=200)
    else:
        return JsonResponse({'status': 'Invalid Access'}, status=200)

def logout_page(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, "Logged out successfully")
    return redirect(reverse("home"))

def login_page(request):
    if request.user.is_authenticated:
        return redirect(reverse("home"))
    else:
        if request.method == 'POST':
            name = request.POST.get('username')
            pwd = request.POST.get('password')
            user = authenticate(request, username=name, password=pwd)
            if user is not None:
                login(request, user)
                messages.success(request, "Logged in successfully")
                return redirect(reverse("home"))
            else:
                messages.error(request, "Invalid username or password")
                return redirect(reverse("login"))
        return render(request, "shop/login.html")

def register(request):
    form = CustomUserForm()
    if request.method == 'POST':
        form = CustomUserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful. You can login now.")
            return redirect(reverse("login"))
    return render(request, "shop/register.html", {'form': form})

def collections(request):
    categories = Category.objects.filter(status=0)
    return render(request, "shop/collections.html", {"categories": categories})

def collectionsview(request, name):
    if Category.objects.filter(name=name, status=0):
        products = Products.objects.filter(category__name=name)
        return render(request, "shop/products/index.html", {"products": products, "category_name": name})
    else:
        messages.warning(request, f"No such category found: {name}")
        return redirect(reverse("collections"))

def product_details(request, cname, pname):
    try:
        category = Category.objects.get(name=cname, status=0)
        product = Products.objects.get(name=pname, category=category, status=0)
        return render(request, "shop/products/product_details.html", {"product": product})
    except Category.DoesNotExist:
        messages.error(request, f"No such category found: {cname}")
    except Products.DoesNotExist:
        messages.error(request, f"No such product found: {pname}")
    return redirect(reverse("collections"))
