from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet, QuizViewSet, QuestionViewSet,
    QuizSubmissionViewSet, ActiveQuizViewSet
)


router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'quizzes', QuizViewSet)
router.register(r'questions', QuestionViewSet)
router.register(r'submissions', QuizSubmissionViewSet)
router.register(r'active-quizzes', ActiveQuizViewSet, basename='active-quizzes')

urlpatterns = [
    path('', include(router.urls)),
]