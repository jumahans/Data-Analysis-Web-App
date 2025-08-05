from django.contrib import admin
from .models import (
    UploadedFile, Register_User, AnalysisResults
)
# Register your models here.
@admin.register(UploadedFile)
class UploadedFileAdmin(admin.ModelAdmin):
    list_display = ['user', 'file', "uploaded_at"]
    list_filter = ['user']
    

@admin.register(AnalysisResults)
class AnalysisResultsAdmin(admin.ModelAdmin):
    list_display = ['user', 'uploaded_file', "result_summary", "generated_at"]
    list_filter = ['user']