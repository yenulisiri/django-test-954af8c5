from django.urls import path
from . import views

urlpatterns = [
    path('calculate/', views.CalculatorAPIView.as_view(), name='calculator'),
    path('calculations/', views.CalculatorAPIView.as_view(), name='calculations'),
    path('calculations/<int:pk>/', views.get_calculation, name='calculation_detail'),
    path('calculations/update/<int:pk>/', views.update_calculation, name='calculation_update'),
    path('calculations/delete/<int:pk>/', views.delete_calculation, name='calculation_delete'),
]