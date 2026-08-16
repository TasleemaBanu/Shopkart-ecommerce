from django.http import  HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from shop.form import CustomUserForm
from . models import *
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
import json
"""import stripe
from django.contrib.auth.decorators import login_required
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY"""

def home(request):
  products=Product.objects.filter(trending=1)
  return render(request,"shop/index.html",{"products":products})
 
def favviewpage(request):
  if request.user.is_authenticated:
    fav=Favourite.objects.filter(user=request.user)
    return render(request,"shop/fav.html",{"fav":fav})
  else:
    return redirect("/")
 
def remove_fav(request,fid):
  item=Favourite.objects.get(id=fid)
  item.delete()
  return redirect("/favviewpage")
 
 
def cart_page(request):
  if request.user.is_authenticated:
    cart=Cart.objects.filter(user=request.user)
    return render(request,"shop/cart.html",{"cart":cart})
  else:
    return redirect("/")
  
def myorders(request):
  if request.user.is_authenticated:
    list_orders=list()
    cart=Order.objects.filter(user=request.user).values()
    #print(cart)
    for o in cart:
      tot_price=o["total_amount"]
      dto=o["created_at"]
      orderitems=OrderItem.objects.filter(order=o["id"]).values()
      for itm in orderitems:
        products=Product.objects.filter(id=itm["product_id"])
        list_orders.append({"products":products,"qty":itm["quantity"], "price":tot_price,"dto":dto})
    #print(products)
    return render(request,"shop/order.html",{"lso":list_orders})
  else:
    return redirect("/")
  
def checkout_page(request):
  if request.user.is_authenticated:
    cart=Cart.objects.filter(user=request.user)
    return render(request,"shop/checkout.html",{"cart":cart})
  else:
    return redirect("/")
 
def remove_cart(request,cid):
  cartitem=Cart.objects.get(id=cid)
  cartitem.delete()
  return redirect("/cart")
 
 
 
def fav_page(request):
   if request.headers.get('x-requested-with')=='XMLHttpRequest':
    if request.user.is_authenticated:
      data=json.load(request)
      product_id=data['pid']
      product_status=Product.objects.get(id=product_id)
      if product_status:
         if Favourite.objects.filter(user=request.user.id,product_id=product_id):
          return JsonResponse({'status':'Product Already in Favourite'}, status=200)
         else:
          Favourite.objects.create(user=request.user,product_id=product_id)
          return JsonResponse({'status':'Product Added to Favourite'}, status=200)
    else:
      return JsonResponse({'status':'Login to Add Favourite'}, status=200)
   else:
    return JsonResponse({'status':'Invalid Access'}, status=200)
 
 
def add_to_cart(request):
   if request.headers.get('x-requested-with')=='XMLHttpRequest':
    if request.user.is_authenticated:
      data=json.load(request)
      product_qty=data['product_qty']
      product_id=data['pid']
      #print(request.user.id)
      product_status=Product.objects.get(id=product_id)
      if product_status:
        if Cart.objects.filter(user=request.user.id,product_id=product_id):
          return JsonResponse({'status':'Product Already in Cart'}, status=200)
        else:
          if product_status.quantity>=product_qty:
            Cart.objects.create(user=request.user,product_id=product_id,product_qty=product_qty)
            return JsonResponse({'status':'Product Added to Cart'}, status=200)
          else:
            return JsonResponse({'status':'Product Stock Not Available'}, status=200)
    else:
      return JsonResponse({'status':'Login to Add Cart'}, status=200)
   else:
    return JsonResponse({'status':'Invalid Access'}, status=200)
 
def logout_page(request):
  if request.user.is_authenticated:
    logout(request)
    messages.success(request,"Logged out Successfully")
  return redirect("/")
 
 
def login_page(request):
  if request.user.is_authenticated:
    return redirect("/")
  else:
    if request.method=='POST':
      name=request.POST.get('username')
      pwd=request.POST.get('password')
      user=authenticate(request,username=name,password=pwd)
      if user is not None:
        login(request,user)
        messages.success(request,"Logged in Successfully")
        return redirect("/")
      else:
        messages.error(request,"Invalid User Name or Password")
        return redirect("/login")
    return render(request,"shop/login.html")
 
def register(request):
  form=CustomUserForm()
  if request.method=='POST':
    form=CustomUserForm(request.POST)
    if form.is_valid():
      form.save()
      messages.success(request,"Registration Success You can Login Now..!")
      return redirect('/login')
  return render(request,"shop/register.html",{'form':form})
 
 
def collections(request):
  catagory=Catagory.objects.filter(status=0)
  return render(request,"shop/collections.html",{"catagory":catagory})
 
def collectionsview(request,name):
  if(Catagory.objects.filter(name=name,status=0)):
      products=Product.objects.filter(category__name=name)
      return render(request,"shop/products/index.html",{"products":products,"category_name":name})
  else:
    messages.warning(request,"No Such Catagory Found")
    return redirect('collections')
 
 
def product_details(request,cname,pname):
    if(Catagory.objects.filter(name=cname,status=0)):
      if(Product.objects.filter(name=pname,status=0)):
        products=Product.objects.filter(name=pname,status=0).first()
        return render(request,"shop/products/product_details.html",{"products":products})
      else:
        messages.error(request,"No Such Produtct Found")
        return redirect('collections')
    else:
      messages.error(request,"No Such Catagory Found")
      return redirect('collections')

def order(request):
        cart_items = Cart.objects.filter(user=request.user)
        total_amount = sum(item.total_cost for item in cart_items)

        # Create a new order
        order = Order.objects.create(user=request.user, total_amount=total_amount)

        # Create order items
        for cart_item in cart_items:
            OrderItem.objects.create(order=order, product=cart_item.product, quantity=cart_item.product_qty)
            remove_cart(request,cart_item.id)
        return redirect('myorders')


"""@login_required
def checkout_page(request):
    cart_items = Cart.objects.filter(user=request.user)
    total_amount = sum(item.total_cost for item in cart_items)
    stripe_public_key = settings.STRIPE_PUBLIC_KEY
    return render(request, "shop/checkout.html", {"cart_items": cart_items, "total_amount": total_amount, "stripe_public_key": stripe_public_key})

@login_required
def place_order(request):
    if request.method == "POST":
        cart_items = Cart.objects.filter(user=request.user)
        total_amount = sum(item.total_cost for item in cart_items)

        # Create a new order
        order = Order.objects.create(user=request.user, total_amount=total_amount)

        # Create order items
        for cart_item in cart_items:
            OrderItem.objects.create(order=order, product=cart_item.product, quantity=cart_item.product_qty)

        # Process payment using Stripe
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(total_amount * 100),  # amount in cents
                currency="usd",
                metadata={"integration_check": "accept_a_payment"},
            )
            order.stripe_payment_intent_id = intent.id
            order.save()
            return JsonResponse({"client_secret": intent.client_secret})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=403)
    return JsonResponse({"error": "Invalid request method"}, status=405)

@login_required
def payment_success(request):
    if request.method == "POST":
        data = json.loads(request.body)
        payment_intent_id = data.get("payment_intent_id")

        # Retrieve the order associated with the payment intent
        order = Order.objects.get(stripe_payment_intent_id=payment_intent_id)
        order.paid = True
        order.save()

        # Clear the cart after successful payment
        Cart.objects.filter(user=request.user).delete()

        return JsonResponse({"message": "Payment successful!"})
    return JsonResponse({"error": "Invalid request method"}, status=405)"""