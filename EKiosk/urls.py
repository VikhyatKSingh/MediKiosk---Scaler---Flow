from django.urls import include, path
from . import views
from django.conf import settings


urlpatterns = [
    path('', views.index, name='index'),
    path('kiosk/', views.kiosk, name='kiosk'),
    path('voice/', views.voice_triage_page, name='voice_triage_page'),
    path('api/voice-triage/', views.voice_triage_api, name='voice_triage_api'),
    path('api/stt/', views.speech_to_text, name='speech_to_text'),
    path('api/tts/', views.text_to_speech, name='text_to_speech'),
]