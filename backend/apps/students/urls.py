"""
URLs for students app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'students', views.StudentViewSet, basename='student')
router.register(r'documents', views.DocumentViewSet, basename='document')
router.register(r'attendance', views.AttendanceViewSet, basename='attendance')
router.register(r'leave-requests', views.LeaveRequestViewSet, basename='leave-request')
router.register(r'applications', views.StudentApplicationViewSet, basename='application')
router.register(r'transfers', views.TransferRequestViewSet, basename='transfer')
router.register(r'behavior-incidents', views.BehaviorIncidentViewSet, basename='behavior-incident')
router.register(r'hbl', views.HomeBasedLearningViewSet, basename='hbl')
router.register(r'ieps', views.IEPViewSet, basename='iep')
router.register(r'cases', views.StudentCaseViewSet, basename='case')
router.register(r'caseloads', views.CaseloadViewSet, basename='caseload')

app_name = 'students'

urlpatterns = [
    path('', include(router.urls)),
]

