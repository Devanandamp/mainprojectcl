from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views import View
from shop.models import Category,Product
from shop.forms import SignupForm


class CategoryView(View):
    def get(self, request):
        C=Category.objects.all()
        context = {'cat':C}
        return render(request, 'categories.html', context)

class ProductView(View):
    def get(self, request,i):
        c=Category.objects.get(id=i)
        context = {'cat':c}
        return render(request, 'products.html', context)

class ProductDetailView(View):
    def get(self, request,i):
        p=Product.objects.get(id=i)
        context = {'product':p}
        return render(request, 'productdetail.html', context)


class Register(View):
    def post(self, request):
        form_instance =SignupForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:userlogin')
        context = {'form':form_instance}
        return render(request, 'register.html', context)

    def get(self, request):
        form_instance=SignupForm()
        context = {'form':form_instance}
        return render(request, 'register.html', context)

from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from shop.forms import CategoryForm,ProductForm

from django.http import HttpResponse
def admin_required(fun):
    def wrapper(request):
        if not request.user.is_superuser:
            return HttpResponse("not allowed")

        else:
            return fun(request)
    return wrapper


@method_decorator(admin_required, name='dispatch')
@method_decorator(login_required, name='dispatch')
class AddCategory(View):
    def post(self, request):
        form_instance = CategoryForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
        context = {'form': form_instance}
        return render(request, 'register.html', context)

    def get(self, request):
        form_instance = CategoryForm()
        context = {'form': form_instance}
        return render(request, 'addcategory.html', context)

@method_decorator(login_required, name='dispatch')
class AddProduct(View):
    def post(self, request):
        form_instance = ProductForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
        context = {'form': form_instance}
        return render(request, 'register.html', context)

    def get(self, request):
        form_instance = ProductForm()
        context = {'form': form_instance}
        return render(request, 'addproduct.html', context)

from shop.forms import  LoginForm
from django.contrib import  messages
from django.contrib.auth import authenticate, login, logout
class Userlogin(View):
    def post(self, request):
        form_instance =LoginForm(request.POST)
        if form_instance.is_valid():
            data=form_instance.cleaned_data #fetch the data after validation
            u=data['username']   #retrieve username from cleaned_data
            p=data['password']   #         password
            user=authenticate(username=u,password=p)  #calls authenticate() to verify if user exist
                                                      #if record exists then it returns user object as response
                                                      #else none
            if user: #if user exists
                login(request,user)  #adds the user into current session
                return redirect('shop:categories')
            else:  #if user does not exist
                messages.error(request, "invalid credentials")
                return redirect('shop:userlogin')

    def get(self, request):
        form_instance =LoginForm()
        context = {'form':form_instance}
        return render(request, 'login.html', context)

class Userlogout(View):
    def get(self, request):
        logout(request)  #removes the user from the current session
        return redirect ('shop:userlogin')

from shop.forms import Stockform
class Stockview(View):
    def post(self, request,i):
        b=Product.objects.get(id=i)
        form_instance = Stockform(request.POST,instance=b)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:productdetail',id=b.id)

    def get(self, request,i):
        b=Product.objects.get(id=i)
        form_instance = Stockform(instance=b)
        context = {'form': form_instance}
        return render(request, 'addstock.html', context)


