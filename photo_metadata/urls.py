# from django.urls import path
# from . import views
#
# urlpatterns = [
#     path('', views.metadata_form, name='metadata_form'),
#     path('upload/', views.upload_file, name='upload_file'),
#     path('files/', views.file_list, name='file_list'),
# ]

from django.urls import path
from . import views

urlpatterns = [
    path('', views.metadata_form, name='metadata_form'),

    path('upload/', views.upload_file, name='upload_file'),

    path('list/', views.metadata_list, name='metadata_list'),

    path('ajax/search/', views.ajax_search, name='ajax_search'),

    path('edit/<int:pk>/', views.edit_metadata, name='edit_metadata'),
    path('delete/<int:pk>/', views.delete_metadata, name='delete_metadata'),
]