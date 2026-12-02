from django.urls import path
from .views import RegisterView, LoginView, MeView, ReportViolationView
from .entry import EntryInfoView, StudentEntryView

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('entry/', EntryInfoView.as_view()),
    path('student-login/', StudentEntryView.as_view()),
    path('me/', MeView.as_view()),
    path('report-violation/', ReportViolationView.as_view()),
]
