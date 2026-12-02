from django.urls import path, reverse_lazy

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("test/<str:test_id>/",views.assessment,name="assessment",),
    path("assessment/<str:test_id>/answer/",views.submit_answer,name="submit_answer",),
    path("test/<str:test_id>/complete/",views.test_complete,name="test_complete",),
    
    path("test/<str:token>/start/",views.start_test,name="start_test"),
    path("practice/",views.practice_home,name="practice_home"),
    path("practice/start/",views.start_practice,name="start_practice"),
    path("practice/complete/",views.practice_complete,name="practice_complete"),
    path("real-test/",views.real_test_home,name="real_test_home"),
    path("real-test/start/",views.start_real_test,name="start_real_test"),

    path("provider/verify/", views.provider_resend_verification, name="provider_resend_verification"),
    path("provider/verify/<str:token>/", views.provider_verify_email, name="provider_verify_email"),
    path("provider/signup/", views.provider_signup, name="provider_signup"),
    path("provider/login/", views.provider_login, name="provider_login"),
    path("provider/logout/", views.provider_logout, name="provider_logout"),
    path("provider/", views.provider_dashboard, name="provider_dashboard"),
    path("provider/settings/", views.provider_settings, name="provider_settings"),
    path("provider/patients/new/", views.provider_create_patient, name="provider_create_patient"),
    path("provider/patients/<str:patient_id>/remove/", views.provider_remove_patient, name="provider_remove_patient",),
    path("provider/patients/<str:patient_id>/patient_profile/", views.patient_profile, name="patient_profile"),
    path("provider/patients/<str:patient_id>/send-test/", views.provider_send_test, name="provider_send_test"),
    path("provider/patients/<str:patient_id>/create-link/", views.create_test_link, name="create_test_link"),
    path("provider/tests/<str:test_id>/review/",views.provider_test_review,name="provider_test_review"),
    path("provider/tests/<str:test_id>/export/",views.provider_export_results,name="provider_export_results"),

    path("provider/password-reset/", views.PasswordResetView.as_view(template_name="core/password_reset_form.html", email_template_name="core/password_reset_email.txt",subject_template_name="core/password_reset_subject.txt",
        success_url=reverse_lazy("core:password_reset_done"),), name="password_reset",),
    path("provider/password-reset/done/", views.PasswordResetDoneView.as_view(template_name="core/password_reset_done.html",),
    name="password_reset_done",),
    path("provider/reset/<uidb64>/<token>/",
    views.PasswordResetConfirmView.as_view(template_name="core/password_reset_confirm.html", success_url=reverse_lazy("core:password_reset_complete"),), name="password_reset_confirm",),
    path("provider/reset/complete/", views.PasswordResetCompleteView.as_view(template_name="core/password_reset_complete.html",), name="password_reset_complete"),

    
    ]
