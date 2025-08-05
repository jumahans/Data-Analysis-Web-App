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
from io import BytesIO, StringIO
import base64
from django.views.decorators.csrf import csrf_protect, csrf_exempt
# Create your views here.


def index_view(request):
    return render(request, 'index.html')

def login_view(request):
    return render(request, 'login.html')

def home_view(request):
    return render(request, 'home.html')


@csrf_exempt
def register_user(request):
    form = RegisterUser
    if request.method == 'POST':
        form = RegisterUser(request.POST)
        if form.is_valid():
            full_name = form.cleaned_data.get("fullname")
            email = form.cleaned_data.get("email")
            password = form.cleaned_data.get("password")
            password_confirm = form.cleaned_data.get("passwordconfirm")


            if password != password_confirm:
                messages.error(request, "Passwords do not martch" )
                return render(request, 'register.html', {'form':form})
            email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
            if re.match(email_pattern, email):
                messages.error(request, "invalid email" )
                return render(request, 'register.html', {'form':form})  

            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already in use with anaother user.")
                return render(request, 'register.html', {'form':form})             
            elif User.objects.filter(email=email).exists():
                messages.error(request, "user already exists.")
                return render(request, 'register.html', {'form':form})     
            else:
                user = User.objects.create_user(
                    username=full_name,
                    password=password,
                    email=email
                )        
                user.is_active = True
                user.save()

                messages.success(request, "User Successfully created")
                return redirect('login')
        messages.error(request, "Form submission failed. Please check the errors below.")
    return render(request, "register.html", {"form": form})

@csrf_exempt
def login_view(request):
    error_message = ""
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)

        if user is not None:
            login(request, user)
            next_url = request.GET.get('next') or 'home'
            return redirect(next_url)
        error_message="invalid credentials"

    return render(request, 'login.html', {"error_message": error_message})

def logout_view(request):
    if request.method == "POST":
        logout(request)
        redirect('index')
    return redirect('home')



@login_required
def upload_file(request):
    if request.method == 'POST':
        form = UploadedFileForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.save(commit=False)
            uploaded_file.user = request.user
            uploaded_file.save()

            # Load file using pandas
            file_path = uploaded_file.file.path
            ext = os.path.splitext(file_path)[1]
            # Limit to first 10,000 rows for speed (adjust as needed)
            if ext == '.xlsx':
                df = pd.read_excel(file_path, nrows=10000)
            elif ext == '.csv':
                df = pd.read_csv(file_path, nrows=10000)
            else:
                return render(request, 'home.html', {'error': 'Unsupported file type'})

            # Store DataFrame in session (or cache or DB)
            request.session['data'] = df.to_json()  # Store it temporarily
            request.session['uploaded_file_id'] = uploaded_file.id

            # Prepare dataset preview stats
            info_buf = StringIO()
            df.info(buf=info_buf)
            info_str = info_buf.getvalue()
            describe_html = df.describe(include='all').to_html(classes='table-auto')
            missing_stats = df.isnull().sum().to_dict()
            head_html = df.head().to_html(classes='table-auto')
            tail_html = df.tail().to_html(classes='table-auto')
            columns = df.columns.tolist()

            # Prepare missing value handling options
            missing_columns = [col for col, val in missing_stats.items() if val > 0]
            context = {
                'info': info_str,
                'describe': describe_html,
                'missing_stats': missing_stats,
                'head': head_html,
                'tail': tail_html,
                'columns': columns,
                'missing_columns': missing_columns,
                'uploaded': True,
                'file_id': uploaded_file.id,
            }
            return render(request, 'missing_value_options.html', context)
        else:
            return render(request, 'home.html', {'error': 'Invalid form submission'})
    return redirect('index')

@login_required
def plot_selected_columns(request):
    import json

    if request.method == 'POST':
        columns = request.POST.getlist('columns')
        df = pd.read_json(request.session.get('data'))

        plots = []
        for col in columns:
            if df[col].dtype in ['int64', 'float64']:
                fig, ax = plt.subplots()
                df[col].value_counts().plot(kind='bar', ax=ax)
                ax.set_title(f'Value Count: {col}')
                buffer = BytesIO()
                plt.savefig(buffer, format='png')
                buffer.seek(0)
                image_png = buffer.getvalue()
                buffer.close()
                graphic = base64.b64encode(image_png).decode('utf-8')
                plots.append(graphic)
                plt.close()

        return render(request, 'home.html', {'columns': df.columns.tolist(), 'plots': plots, 'uploaded': True})

    return redirect('index')

@login_required
def my_files(request):
    from .models import UploadedFile
    files = UploadedFile.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'my_files.html', {'files': files})

@login_required
def download_file(request, file_id):
    from .models import UploadedFile
    file_obj = get_object_or_404(UploadedFile, id=file_id, user=request.user)
    response = FileResponse(file_obj.file.open('rb'), as_attachment=True, filename=os.path.basename(file_obj.file.name))
    return response

@login_required
def download_pdf(request, file_id):
    from .models import UploadedFile
    import os
    import pandas as pd
    import matplotlib.pyplot as plt
    from io import BytesIO
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.utils import ImageReader
    import uuid
    file_obj = get_object_or_404(UploadedFile, id=file_id, user=request.user)
    file_path = file_obj.file.path
    ext = os.path.splitext(file_path)[1]
    # Limit to first 10,000 rows for speed (adjust as needed)
    if ext == '.xlsx':
        df = pd.read_excel(file_path, nrows=10000)
    elif ext == '.csv':
        df = pd.read_csv(file_path, nrows=10000)
    else:
        return render(request, 'home.html', {'error': 'Unsupported file type'})
    # Create a summary of the data
    summary = {
        "shape": str(df.shape),
        "columns": ', '.join(df.columns),
        "missing": df.isnull().sum().to_dict(),
        "dtypes": df.dtypes.astype(str).to_dict()
    }
    # Get EDA summary from session
    eda_results_list = request.session.get('eda_results_list', [])
    # Get plot selections from session
    plot_columns = request.session.get('plot_columns', [])
    plot_type = request.session.get('plot_type', 'bar')
    plot_images = []
    if plot_columns:
        for col in plot_columns:
            fig, ax = plt.subplots()
            if plot_type == 'bar':
                df[col].value_counts().plot(kind='bar', ax=ax)
            elif plot_type == 'hist':
                df[col].plot(kind='hist', ax=ax)
            elif plot_type == 'pie':
                df[col].value_counts().plot(kind='pie', ax=ax, autopct='%1.1%%')
            elif plot_type == 'line':
                df[col].plot(kind='line', ax=ax)
            ax.set_title(f'{plot_type.title()} Plot: {col}')
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='PNG')
            plt.close()
            img_buffer.seek(0)
            plot_images.append(img_buffer)
    # Begin creating PDF in memory
    pdf_buffer = BytesIO()
    c = canvas.Canvas(pdf_buffer, pagesize=letter)
    width, height = letter
    y = height - 50
    # Add title
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "📊 Data Analysis Report")
    y -= 30
    # Summary section
    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Shape: {summary['shape']}")
    y -= 15
    c.drawString(50, y, f"Columns: {summary['columns']}")
    y -= 25
    # Missing values
    c.drawString(50, y, "Missing Values:")
    y -= 15
    for k, v in summary["missing"].items():
        c.drawString(70, y, f"{k}: {v}")
        y -= 15
    # Data types
    y -= 10
    c.drawString(50, y, "Data Types:")
    y -= 15
    for k, v in summary["dtypes"].items():
        c.drawString(70, y, f"{k}: {v}")
        y -= 15
    # EDA summary table
    if eda_results_list:
        y -= 20
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "EDA Summary (Mean, Median, Mode):")
        y -= 20
        c.setFont("Helvetica", 10)
        c.drawString(60, y, "Column      Mean      Median      Mode")
        y -= 15
        for result in eda_results_list:
            mode_str = ', '.join(str(m) for m in result.get('mode', [])) if isinstance(result.get('mode'), list) else str(result.get('mode', ''))
            c.drawString(60, y, f"{result.get('col','')[:12]:12}  {str(result.get('mean',''))[:8]:8}  {str(result.get('median',''))[:8]:8}  {mode_str[:20]}")
            y -= 15
    # Insert plots if generated
    if plot_images:
        for img_buffer in plot_images:
            y = max(y - 220, 100)
            c.drawImage(ImageReader(img_buffer), 50, y, width=500, height=200)
            y -= 220
    else:
        y -= 20
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "No plots were selected or generated.")
        y -= 20
    # Finish PDF
    c.showPage()
    c.save()
    pdf_buffer.seek(0)
    filename = f"analysis_report_{uuid.uuid4().hex[:6]}.pdf"
    return FileResponse(pdf_buffer, as_attachment=True, filename=filename)

def handle_missing_values(request):
    import json
    if request.method == 'POST':
        # Load DataFrame from session
        df = pd.read_json(request.session.get('data'))
        missing_columns = [col for col in df.columns if df[col].isnull().sum() > 0]
        # Apply user-selected actions
        for col in missing_columns:
            action = request.POST.get(f'action_{col}', 'none')
            if action == 'fill_mean':
                df[col] = df[col].fillna(df[col].mean())
            elif action == 'fill_median':
                df[col] = df[col].fillna(df[col].median())
            elif action == 'fill_mode':
                df[col] = df[col].fillna(df[col].mode().iloc[0] if not df[col].mode().empty else df[col])
            elif action == 'drop_rows':
                df = df.dropna(subset=[col])
            elif action == 'drop_column':
                df = df.drop(columns=[col])
            # else: do nothing
        # Save cleaned DataFrame back to session
        request.session['data'] = df.to_json()
        # Prepare preview for cleaned data
        info_buf = StringIO()
        df.info(buf=info_buf)
        info_str = info_buf.getvalue()
        describe_html = df.describe(include='all').to_html(classes='table-auto')
        missing_stats = df.isnull().sum().to_dict()
        head_html = df.head().to_html(classes='table-auto')
        tail_html = df.tail().to_html(classes='table-auto')
        columns = df.columns.tolist()
        context = {
            'info': info_str,
            'describe': describe_html,
            'missing_stats': missing_stats,
            'head': head_html,
            'tail': tail_html,
            'columns': columns,
            'uploaded': True,
            'cleaned': True,
        }
        # Render next step: EDA/statistics selection (to be implemented next)
        return render(request, 'eda_options.html', context)
    return redirect('index')

def eda_results(request):
    import json
    if request.method == 'POST':
        df = pd.read_json(request.session.get('data'))
        selected_columns = request.POST.getlist('eda_columns')
        eda_type = request.POST.get('eda_type', 'basic')
        results = {}
        eda_results_list = []
        if eda_type == 'basic':
            for col in selected_columns:
                if col in df.columns:
                    mean = df[col].mean() if pd.api.types.is_numeric_dtype(df[col]) else 'N/A'
                    median = df[col].median() if pd.api.types.is_numeric_dtype(df[col]) else 'N/A'
                    mode = df[col].mode().tolist() if not df[col].mode().empty else 'N/A'
                    results[col] = {'mean': mean, 'median': median, 'mode': mode}
                    eda_results_list.append({'col': col, 'mean': mean, 'median': median, 'mode': mode})
        elif eda_type == 'rfm':
            # Simple RFM analysis for sales data (requires columns: InvoiceDate, CustomerID, Amount)
            if all(x in df.columns for x in ['InvoiceDate', 'CustomerID', 'Amount']):
                import datetime
                df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
                snapshot_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)
                rfm = df.groupby('CustomerID').agg({
                    'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
                    'CustomerID': 'count',
                    'Amount': 'sum',
                })
                rfm.rename(columns={
                    'InvoiceDate': 'Recency',
                    'CustomerID': 'Frequency',
                    'Amount': 'Monetary'
                }, inplace=True)
                results['rfm'] = rfm.reset_index().to_dict(orient='records')
            else:
                results['rfm'] = 'RFM requires InvoiceDate, CustomerID, Amount columns.'
        context = {
            'eda_type': eda_type,
            'results': results,
            'eda_results_list': eda_results_list,
            'selected_columns': selected_columns,
        }
        request.session['eda_results_list'] = eda_results_list
        return render(request, 'eda_results.html', context)
    return redirect('index')

def analyze_file(request, file_id):
    from .models import UploadedFile
    import os
    import pandas as pd
    from io import BytesIO
    file_obj = get_object_or_404(UploadedFile, id=file_id, user=request.user)
    file_path = file_obj.file.path
    ext = os.path.splitext(file_path)[1]
    # Limit to first 10,000 rows for speed (adjust as needed)
    if ext == '.xlsx':
        df = pd.read_excel(file_path, nrows=10000)
    elif ext == '.csv':
        df = pd.read_csv(file_path, nrows=10000)
    else:
        return render(request, 'home.html', {'error': 'Unsupported file type'})
    request.session['data'] = df.to_json()
    request.session['uploaded_file_id'] = file_obj.id
    # Prepare dataset preview stats
    info_buf = StringIO()
    df.info(buf=info_buf)
    info_str = info_buf.getvalue()
    describe_html = df.describe(include='all').to_html(classes='table-auto')
    missing_stats = df.isnull().sum().to_dict()
    head_html = df.head().to_html(classes='table-auto')
    tail_html = df.tail().to_html(classes='table-auto')
    columns = df.columns.tolist()
    missing_columns = [col for col, val in missing_stats.items() if val > 0]
    context = {
        'info': info_str,
        'describe': describe_html,
        'missing_stats': missing_stats,
        'head': head_html,
        'tail': tail_html,
        'columns': columns,
        'missing_columns': missing_columns,
        'uploaded': True,
        'file_id': file_obj.id,
    }
    return render(request, 'missing_value_options.html', context)

def plot_columns(request):
    import pandas as pd
    import matplotlib.pyplot as plt
    import base64
    from io import BytesIO
    file_id = request.session.get('uploaded_file_id')
    eda_results_list = request.session.get('eda_results_list', [])
    if request.method == 'POST':
        df = pd.read_json(request.session.get('data'))
        columns = request.POST.getlist('plot_columns')
        plot_type = request.POST.get('plot_type', 'bar')
        # Store plot selections in session for PDF
        request.session['plot_columns'] = columns
        request.session['plot_type'] = plot_type
        plots = []
        for col in columns:
            fig, ax = plt.subplots()
            if plot_type == 'bar':
                df[col].value_counts().plot(kind='bar', ax=ax)
            elif plot_type == 'hist':
                df[col].plot(kind='hist', ax=ax)
            elif plot_type == 'pie':
                df[col].value_counts().plot(kind='pie', ax=ax, autopct='%1.1f%%')
            elif plot_type == 'line':
                df[col].plot(kind='line', ax=ax)
            ax.set_title(f'{plot_type.title()} Plot: {col}')
            buffer = BytesIO()
            plt.savefig(buffer, format='png')
            buffer.seek(0)
            image_png = buffer.getvalue()
            buffer.close()
            graphic = base64.b64encode(image_png).decode('utf-8')
            plots.append({'col': col, 'img': graphic})
            plt.close()
        context = {
            'plots': plots,
            'columns': df.columns.tolist(),
            'selected_columns': columns,
            'plot_type': plot_type,
            'file_id': file_id,
            'eda_results_list': eda_results_list,
        }
        return render(request, 'plot_columns.html', context)
    else:
        # GET: show form to select columns and plot type
        df = pd.read_json(request.session.get('data'))
        context = {
            'columns': df.columns.tolist(),
            'file_id': file_id,
            'eda_results_list': eda_results_list,
        }
        return render(request, 'plot_columns.html', context)
