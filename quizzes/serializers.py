from rest_framework import serializers
from .models import Category, Quiz, Question, QuizSubmission, AnswerSubmission

class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for categories
    """
    class Meta:
        model = Category
        fields = '__all__'
        read_only_fields = ('created_by',)

class QuizSerializer(serializers.ModelSerializer):
    """
    Serializer for quizzes with additional computed fields
    """
    category_name = serializers.CharField(source='category.name', read_only=True)
    question_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Quiz
        fields = '__all__'
        read_only_fields = ('created_by',)
    
    def get_question_count(self, obj):
        """Get count of active questions"""
        return obj.questions.filter(is_active=True).count()

class QuestionSerializer(serializers.ModelSerializer):
    """
    Serializer for questions
    """
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    
    class Meta:
        model = Question
        fields = '__all__'

class AnswerSubmissionSerializer(serializers.ModelSerializer):
    """
    Serializer for submitting answers
    """
    class Meta:
        model = AnswerSubmission
        fields = ('question', 'selected_option')

class QuizSubmissionSerializer(serializers.ModelSerializer):
    """
    Serializer for quiz submissions
    """
    answers = AnswerSubmissionSerializer(many=True, write_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    
    class Meta:
        model = QuizSubmission
        fields = '__all__'
        read_only_fields = ('user', 'score', 'total_questions')
    
    def create(self, validated_data):
        """
        Create quiz submission with automatic scoring
        """
        answers_data = validated_data.pop('answers')
        submission = QuizSubmission.objects.create(**validated_data)
        
        total_questions = 0
        correct_answers = 0
        
        for answer_data in answers_data:
            question = answer_data['question']
            selected_option = answer_data['selected_option']
            
            # Check if the question belongs to the quiz
            if question.quiz != submission.quiz:
                continue
            
            is_correct = (selected_option == question.correct_option)
            if is_correct:
                correct_answers += 1
            
            AnswerSubmission.objects.create(
                submission=submission,
                question=question,
                selected_option=selected_option,
                is_correct=is_correct
            )
            total_questions += 1
        
        # Calculate and save score
        submission.score = correct_answers
        submission.total_questions = total_questions
        submission.save()
        
        return submission

class QuizSubmissionDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for detailed quiz submission view
    """
    user_name = serializers.CharField(source='user.username', read_only=True)
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    
    class Meta:
        model = QuizSubmission
        fields = '__all__'

class AnswerDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for detailed answer view
    """
    question_text = serializers.CharField(source='question.text', read_only=True)
    correct_option = serializers.IntegerField(source='question.correct_option', read_only=True)
    
    class Meta:
        model = AnswerSubmission
        fields = ('id', 'question', 'question_text', 'selected_option', 'correct_option', 'is_correct')