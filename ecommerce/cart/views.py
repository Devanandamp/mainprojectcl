from django.shortcuts import render, redirect
from django.views import View


from cart.models import Cart
from shop.models import Product
import razorpay

from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
@method_decorator(login_required, name='dispatch')
class Addtocart(View):
    def get(self, request,i):
        #product
        p=Product.objects.get(id=i) #checks the product is already added to cart table
        #user
        u=request.user
        try:
            c=Cart.objects.get(user=u,product=p) #if yes
            c.quantity+=1                        #increments quantity by one
            c.save()
        except:                                  #if product does not exist
            c=Cart.objects.create(user=u,product=p,quantity=1) #create a new rec with quantity=1
            c.save()

        return redirect('cart:cartview')

class CartView(View):
    def get(self, request):
        u=request.user
        c=Cart.objects.filter(user=u)
        total=0
        for i in c:
            total=total+i.subtotal()
        context={'cart':c,'total':total}
        return render(request, 'cart.html', context)

class Cartdecrement(View):
    def get(self, request,i):
        try:
            c=Cart.objects.get(id=i)
            if(c.quantity>1):
                c.quantity-=1
                c.save()
            else:
                c.delete()
        except:
            pass

        return redirect('cart:cartview')

class Cartremove(View):
    def get(self, request,i):
        try:
            c=Cart.objects.get(id=i)

            c.delete()
        except:
            pass

        return redirect('cart:cartview')
import uuid
from cart.forms import OrderForm
class Checkout(View):
    def post(self, request):
        form_instance = OrderForm(request.POST)
        if form_instance.is_valid():
            o=form_instance.save(commit=False)

            #adds current user
            u=request.user
            o.user=u

            #adds total amount
            c=Cart.objects.filter(user=u)
            total=0
            for i in c:
                total+=i.subtotal()
            print(total)
            o.amount=total
            o.save()
            if(o.payment_method == "ONLINE"):
                #create a razorpay connection using keys
                client = razorpay.Client(auth=('rzp_test_Rn84ojjYniteb6','3rhwT8UfbORpaizQukBLRG5h'))
                #2create a new order in rp
                response_payment=client.order.create({'amount':(o.amount)*100,'currency':'INR'})
                print(response_payment)
                #retreives the order id from the res_pay
                id=response_payment['id']
                #saves it on order table
                o.order_id=id
                o.save()
                context ={'payment':response_payment}
                return render(request, 'payment.html', context)
            else:#cod
                id='ord_cod'+uuid.uuid4().hex[:14]
                o.order_id=id
                o.is_ordered=True
                o.save()
                #add pro to orderitems
                for i in c:
                    item = Order_items.objects.create(order=o, product=i.product, quantity=i.quantity)
                    item.save()
                    item.product.stock -= i.quantity
                    item.product.save()

                    # delete cart table
                    c.delete()
            return render(request, 'payment.html')

    def get(self, request):
        form_instance = OrderForm()
        context = {'form': form_instance}
        return render(request, 'checkout.html', context)

# @csrf_exempt
# def f():
#     pass

#csrf_exempt  -to ignore csrf verification
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from cart.models import Order,Order_items
@method_decorator(csrf_exempt, name='dispatch')
class Payment_success(View):
    def post(self, request):
        print(request.user.username)
        response=request.POST
        # print(response)#4386 2894 0766 0153
        id=response['razorpay_order_id']
        o=Order.objects.get(order_id=id)
        o.is_ordered=True
        o.save()

        #add products in to order_items table
        u=request.user
        c=Cart.objects.filter(user=u)
        for i in c:
            item=Order_items.objects.create(order=o,product=i.product,quantity=i.quantity)
            item.save()
            item.product.stock-=i.quantity
            item.product.save()

            #delete cart table
            c.delete()
        return render(request, 'payment_success.html')

class Ordersummary(View):
    def get(self, request):
        u=request.user
        o=Order.objects.filter(user=u,is_ordered=True)
        context={'orders':o}
        return render(request, 'ordersummary.html', context)





