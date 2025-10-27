from django.urls import path , include
from mb_app import views as v 
urlpatterns = [
    path("", v.home,name='index'),
    path('login',v.user_login, name="login"),
    path('register',v.user_register, name='register'),
    path('logout',v.user_logout, name='logout'),
    path('product_details/<pid>', v.product_details, name="product_details"),
    path('addtocart/<int:pid>', v.addtocart, name="addtocart"),
    path('cart' , v.cart_view , name='cart'),
    path('updateqty/<qv>/<cid>',v.updateqty , name ='updateqty'),
    path('removepc/<cid>',v.removepc ,name = 'removepc'),
    path('pay',v.pay,name="pay"),
    path('placeorder',v.placeorder,name="place_order"),
    path('saved/', v.view_saved, name='saved'),
    path('add_to_saved/<int:pid>/', v.add_to_saved, name='add_to_saved'),
    path('saved/remove/<int:pid>/', v.remove_from_saved, name='remove_from_saved'),
    path('orders/', v.orders_view, name='orders'),


    path('aboutus/', v.aboutus, name='aboutus'),
]