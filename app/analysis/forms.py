from django import forms 
from .models import Register_User, UploadedFile, AnalysisResults



class RegisterUser(forms.ModelForm):
    class Meta:
        model = Register_User
        fields = ['full_name', "email", 'password', 'password_confirm']
        widgets  = {
            "full_name" : forms.TextInput(attrs={'placeholder' : 'john doe'}),
            "email" : forms.EmailInput(attrs={'email' : 'johndoe@gmail.com'}),
            "password" : forms.TextInput(),
            "full_name" : forms.TextInput()
        }


    def clean(self):
        cleaned_data = super().clean()

        fullname = cleaned_data.get("full_name")
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')
        passwordconfirm = cleaned_data.get('password_confirm')

class UploadedFileForm(forms.ModelForm):
    class Meta:
        model = UploadedFile
        fields = ['file']


class AnalysisResultsForm(forms.ModelForm):
    class Meta:
        model = AnalysisResults
        fields = ['uploaded_file', 'result_summary']
