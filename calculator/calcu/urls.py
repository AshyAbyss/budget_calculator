from django.urls import path
from .views import income_list, expenses_list, home, login_view, logout_view, register, budgets

urlpatterns = [
	path('income/', income_list, name='income_list'),
	path('expenses/', expenses_list, name='expenses_list'),
	path('budgets/', budgets, name='budgets'),
	path('login/', login_view, name='login'),
	path('logout/', logout_view, name='logout'),
	path('register/', register, name='register'),
	path('', home, name='home'),
]