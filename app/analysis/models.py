from django.db import models
from django.contrib.auth.models import User

# Model to store uploaded files
class UploadedFile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='files/')
    uploaded_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s file uploaded on {self.uploaded_at}"


# Model to store analysis results
class AnalysisResults(models.Model):
    uploaded_file = models.ForeignKey(UploadedFile, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    result_summary = models.TextField()
    generated_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Analysis by {self.user.username} on {self.generated_at}"


# Custom user registration model (not used by Django auth, just for demo/extra data)
class Register_User(models.Model):
    full_name = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField()
    password = models.CharField(max_length=100, blank=True, null=True)
    password_confirm = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Registered user: {self.full_name}"
