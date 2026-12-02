from django.urls import path
from . import views

urlpatterns = [
    path('info/', views.StudioInfoView.as_view()),
    path('tests/', views.StudioTestsView.as_view()),
    path('groups/', views.GroupsView.as_view()),
    path('groups/<int:pk>/', views.GroupView.as_view()),
    path('entry/', views.EntryView.as_view()),
    path('entry/new-code/', views.NewCodeView.as_view()),
    path('parse/', views.ParseView.as_view()),
    path('upload/', views.UploadView.as_view()),
    path('upload/start/', views.UploadStartView.as_view()),
    path('import/listening/', views.ImportListeningView.as_view()),
    path('upload/<uuid:pk>/chunk/', views.UploadChunkView.as_view()),
    path('upload/<uuid:pk>/finish/', views.UploadFinishView.as_view()),
    path('media/<uuid:pk>/<str:name>', views.MediaView.as_view()),
    path('media/<uuid:pk>/', views.MediaView.as_view()),
    path('listening/', views.ListeningStudioView.as_view()),
    path('listening/<int:pk>/', views.ListeningStudioView.as_view()),
    path('reading/', views.ReadingStudioView.as_view()),
    path('reading/<int:pk>/', views.ReadingStudioView.as_view()),
    path('writing/', views.WritingStudioView.as_view()),
    path('writing/<int:pk>/', views.WritingStudioView.as_view()),
]
