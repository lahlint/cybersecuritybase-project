from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.addView, name='add'),
    # VULNERABILITY 4: Identification and Authentication Failure
    # - todo_id is received as a URL path parameter
    path('done_toggle/<int:todo_id>', views.doneToggleView, name='done_toggle'),
    # FIX 4: no todo_id via url
    # path('done_toggle/', views.doneToggleView, name='done_toggle'),
    # VULNERABILITY 1: Broken Access Control
    # - todo_id is received as a URL path parameter
    path('delete/<int:todo_id>', views.deleteView, name='delete' ),
    # FIX 1: no todo_id via url
    # path('delete/', views.deleteView, name='delete' ),
]