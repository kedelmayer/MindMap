from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("start-demo/",views.start_demo,name="start_demo",),
    path("test/<str:test_id>/",views.assessment,name="assessment",),
    path("assessment/<str:test_id>/answer/",views.submit_answer,name="submit_answer",),
    path("test/<str:test_id>/complete/",views.test_complete,name="test_complete",),
    
    path("test/<str:token>/start/",views.start_test,name="start_test"),
    path("practice/",views.practice_home,name="practice_home"),
    path("practice/start/",views.start_practice,name="start_practice"),
    path("practice/complete/",views.practice_complete,name="practice_complete"),
    path("real-test/",views.real_test_home,name="real_test_home"),
    path("real-test/start/",views.start_real_test,name="start_real_test"),
    
    path("provider/patients/<str:patient_id>/send-test/", views.create_test_link, name="create_test_link",
),
]
