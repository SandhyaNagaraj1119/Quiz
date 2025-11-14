from django.shortcuts import render
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Category, Quiz, Question, QuizSubmission
from .serializers import (
    CategorySerializer, QuizSerializer, QuestionSerializer,
    QuizSubmissionSerializer, QuizSubmissionDetailSerializer, AnswerDetailSerializer
)
from .permissions import IsAdminUser, IsOwnerOrAdmin, IsSubmissionOwnerOrAdmin

# Category Views
class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for category management (Admin only)
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
    
    def perform_create(self, serializer):
        """Set the current user as creator"""
        serializer.save(created_by=self.request.user)

# Quiz Views
class QuizViewSet(viewsets.ModelViewSet):
    """
    ViewSet for quiz management
    """
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer
    
    def get_permissions(self):
        """
        Dynamically set permissions based on action
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, IsAdminUser]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter quizzes based on user role
        """
        user = self.request.user
        if user.is_admin():
            return Quiz.objects.all()
        return Quiz.objects.filter(is_active=True)
    
    def perform_create(self, serializer):
        """Set the current user as creator"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def toggle_active(self, request, pk=None):
        """Toggle quiz active status"""
        quiz = self.get_object()
        quiz.is_active = not quiz.is_active
        quiz.save()
        return Response({
            'message': f'Quiz {"activated" if quiz.is_active else "deactivated"} successfully',
            'is_active': quiz.is_active
        })

# Question Views
class QuestionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for question management (Admin only)
    """
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
    
    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """Toggle question active status"""
        question = self.get_object()
        question.is_active = not question.is_active
        question.save()
        return Response({
            'message': f'Question {"activated" if question.is_active else "deactivated"} successfully',
            'is_active': question.is_active
        })

# Quiz Submission Views
class QuizSubmissionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for quiz submissions
    """
    queryset = QuizSubmission.objects.all()
    
    def get_serializer_class(self):
        """
        Use different serializers for different actions
        """
        if self.action == 'create':
            return QuizSubmissionSerializer
        return QuizSubmissionDetailSerializer
    
    def get_permissions(self):
        """
        Dynamically set permissions based on action
        """
        if self.action == 'list':
            # Users can only see their own submissions unless admin
            if self.request.query_params.get('user') == 'me':
                permission_classes = [permissions.IsAuthenticated]
            else:
                permission_classes = [permissions.IsAuthenticated, IsAdminUser]
        elif self.action == 'create':
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [permissions.IsAuthenticated, IsSubmissionOwnerOrAdmin]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter submissions based on user role
        """
        user = self.request.user
        if user.is_admin():
            return QuizSubmission.objects.all()
        return QuizSubmission.objects.filter(user=user)
    
    def perform_create(self, serializer):
        """Set the current user as submitter"""
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['get'])
    def answers(self, request, pk=None):
        """Get detailed answers for a submission"""
        submission = self.get_object()
        answers = submission.answers.all()
        serializer = AnswerDetailSerializer(answers, many=True)
        return Response(serializer.data)

class ActiveQuizViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for active quizzes (Read-only for all authenticated users)
    """
    serializer_class = QuizSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Quiz.objects.filter(is_active=True)
