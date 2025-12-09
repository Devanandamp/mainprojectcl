from django.shortcuts import render
from django.views import View
from shop.models import  Product
from django.db.models import Q

class SearchView(View):
    def get(self, request):
        query = request.GET['q']
        print(query)

        # ORM query to filter from table(2,more rec)
        # b=Book.objects.filter(title=query)
        # print(b)

        # django model lookups
        # q object
        p = Product.objects.filter(Q(name__icontains=query) |
                                Q(description__icontains=query) |
                                Q(price__icontains=query)
                                )  # case insensitive
        context = {'products': p, 'query': query}
        return render(request, 'search.html', context)
