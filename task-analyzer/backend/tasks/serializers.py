from rest_framework import serializers
from .scoring import analyze_tasks, get_top_suggestions


class TaskSerializer(serializers.Serializer):
    """Serializer for task input/output."""
    id = serializers.CharField(required=False, allow_blank=True)
    title = serializers.CharField(max_length=200)
    due_date = serializers.CharField()
    estimated_hours = serializers.FloatField(min_value=0.1)
    importance = serializers.IntegerField(min_value=1, max_value=10)
    dependencies = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_empty=True,
        default=list
    )
    # Add these fields for the response
    priority_score = serializers.FloatField(required=False, allow_null=True)
    urgency_score = serializers.FloatField(required=False, allow_null=True)
    importance_score = serializers.FloatField(required=False, allow_null=True)
    effort_score = serializers.FloatField(required=False, allow_null=True)
    dependency_score = serializers.FloatField(required=False, allow_null=True)
    explanation = serializers.CharField(required=False, allow_blank=True)
    circular_dependency = serializers.BooleanField(required=False, default=False)
    
    def validate_due_date(self, value):
        """Validate date format."""
        try:
            from datetime import datetime
            datetime.strptime(value, '%Y-%m-%d')
        except ValueError:
            raise serializers.ValidationError("Date must be in YYYY-MM-DD format")
        return value


class TaskAnalyzeRequestSerializer(serializers.Serializer):
    """Serializer for task analysis request."""
    tasks = serializers.ListField(
        child=TaskSerializer(),
        min_length=1
    )
    strategy = serializers.ChoiceField(
        choices=['fastest_wins', 'high_impact', 'deadline_driven', 'smart_balance'],
        default='smart_balance',
        required=False
    )
    weights = serializers.DictField(
        child=serializers.FloatField(),
        required=False,
        allow_null=True
    )


class TaskAnalyzeResponseSerializer(serializers.Serializer):
    """Serializer for task analysis response."""
    tasks = serializers.ListField(child=TaskSerializer())
    strategy = serializers.CharField()
    total_tasks = serializers.IntegerField()


class TaskSuggestionSerializer(serializers.Serializer):
    """Serializer for task suggestions."""
    rank = serializers.IntegerField()
    id = serializers.CharField()
    title = serializers.CharField()
    due_date = serializers.CharField()
    estimated_hours = serializers.FloatField()
    importance = serializers.IntegerField()
    priority_score = serializers.FloatField()
    reason = serializers.CharField()

