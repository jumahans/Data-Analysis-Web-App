from django.urls import path
from . import views
urlpatterns = [
    path("", views.index_view, name='index'),
    path("login/", views.login_view, name='login'),
    path("register/", views.register_user, name='register'),
    path("home/", views.home_view, name='home'),
    path("logout/", views.logout_view, name='logout'),
    path("upload/", views.upload_file, name='upload_file'),
    path("plot/", views.plot_selected_columns, name='plot_selected_columns'),
    path("my-files/", views.my_files, name='my_files'),
    path("download/<int:file_id>/", views.download_file, name='download_file'),
    path("download-pdf/<int:file_id>/", views.download_pdf, name='download_pdf'),
    path("handle-missing-values/", views.handle_missing_values, name='handle_missing_values'),
    path("eda-results/", views.eda_results, name='eda_results'),
    path("analyze/<int:file_id>/", views.analyze_file, name='analyze_file'),
    path("plot-columns/", views.plot_columns, name='plot_columns'),
]