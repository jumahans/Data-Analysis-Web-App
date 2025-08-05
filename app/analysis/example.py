from django.shortcuts import render, redirect, get_object_or_404
from .models import Register_User
from django.contrib.auth import login, authenticate, logout
from .forms import RegisterUser, UploadedFile, AnalysisResults, UploadedFileForm
from django.contrib import messages
import re
from django.contrib.auth.models import User
import os
import uuid
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from django.http import FileResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
import base64
from django.views.decorators.csrf import csrf_protect, csrf_exempt




@login_required
def upload_file(request):
    if request.method == "POST":
        form = UploadedFileForm(request.POST, request.FILES)
        if form.is_valid():
            upload_file = form.save(commit=False)
            upload_file.user = request.user
            upload_file.save()

            file_path = UploadedFile.file.path()
            extension = os.path.splitext(file_path)[1]

            if extension == ".xlsx":
                df = pd.read_excel(upload_file)
                
            if extension == ".csv":
                df = pd.read_csv(upload_file)

            else:
                return render(request, 'home.html', {'error':"invalid form submission"})
            
            request.session['data'] = df.to_json()
            request.session['uploaded_fle_id'] = upload_file.id
            columns = df.columns.tolist()
            return render(request, 'home.html', {'columns': columns, "uploaded":True})
        else:
            return render(request, 'home.html', {'error':"invalid form submission"})
    return redirect('home')

                


