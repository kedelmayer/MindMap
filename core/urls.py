from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("start-demo/",views.start_demo,name="start_demo",),
    path("test/<str:test_id>/",views.assessment,name="assessment",),
    path("assessment/<str:test_id>/answer/",views.submit_answer,name="submit_answer",),
    path("test/<str:test_id>/complete/",views.test_complete,name="test_complete",),

]
