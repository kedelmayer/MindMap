from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Patient)
admin.site.register(Test)
admin.site.register(Route)
admin.site.register(Turn)
admin.site.register(PatientResponse)