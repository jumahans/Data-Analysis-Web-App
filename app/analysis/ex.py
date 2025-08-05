# Required imports
import os  # For handling file extensions
import uuid  # To generate unique filenames
import pandas as pd  # For Excel file reading and analysis
import matplotlib.pyplot as plt  # For plotting
from io import BytesIO  # For in-memory file operations
from django.http import FileResponse, HttpResponseBadRequest  # For returning files or errors
from django.contrib.auth.decorators import login_required  # To protect the view for logged-in users
from reportlab.pdfgen import canvas  # For creating PDF
from reportlab.lib.pagesizes import letter  # Standard letter page size
from reportlab.lib.utils import ImageReader  # For embedding images in PDF
from .models import UploadedFile, AnalysisResults  # Importing your models

@login_required
def upload_analyze_download_pdf(request):
    if request.method == 'POST':
        # Retrieve the uploaded file from the request
        uploaded_file = request.FILES.get('file')
        if not uploaded_file:
            return HttpResponseBadRequest("No file uploaded.")

        # Only allow .xlsx Excel files
        ext = os.path.splitext(uploaded_file.name)[1].lower()
        if ext != '.xlsx':
            return HttpResponseBadRequest("Only .xlsx files are supported.")

        # Save uploaded file to the database
        file_instance = UploadedFile.objects.create(
            user=request.user,
            file=uploaded_file
        )

        try:
            # Read the uploaded Excel file into a DataFrame
            df = pd.read_excel(file_instance.file.path)

            # Create a summary of the data
            summary = {
                "shape": str(df.shape),  # (rows, columns)
                "columns": ', '.join(df.columns),  # All column names
                "missing": df.isnull().sum().to_dict(),  # Missing values per column
                "dtypes": df.dtypes.astype(str).to_dict()  # Data types of columns
            }

            # Select first numeric column for visualization
            numeric_cols = df.select_dtypes(include='number').columns.tolist()
            chart_img = None
            if numeric_cols:
                col = numeric_cols[0]
                fig, ax = plt.subplots()
                df[col].value_counts().plot(kind='bar', ax=ax)
                ax.set_title(f"Value Count: {col}")

                # Save chart to memory
                chart_img = BytesIO()
                plt.savefig(chart_img, format='PNG')
                plt.close()
                chart_img.seek(0)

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

            # Insert chart if generated
            if chart_img:
                y = max(y - 220, 100)  # Ensure there's enough space
                c.drawImage(ImageReader(chart_img), 50, y, width=500, height=200)

            # Finish PDF
            c.showPage()
            c.save()
            pdf_buffer.seek(0)

            # Save analysis result to database
            AnalysisResults.objects.create(
                uploaded_file=file_instance,
                user=request.user,
                result_summary=str(summary)
            )

            # Return the PDF file for download
            filename = f"analysis_report_{uuid.uuid4().hex[:6]}.pdf"
            return FileResponse(pdf_buffer, as_attachment=True, filename=filename)

        except Exception as e:
            # On error, delete file and return error message
            file_instance.delete()
            return HttpResponseBadRequest(f"Error: {str(e)}")

    # Only POST method is allowed
    return HttpResponseBadRequest("Only POST method allowed.")
