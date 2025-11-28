from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import (
    TaskAnalyzeRequestSerializer,
    TaskAnalyzeResponseSerializer,
    TaskSuggestionSerializer
)
from .scoring import analyze_tasks, get_top_suggestions


@api_view(['POST'])
def analyze_tasks_view(request):
    """
    POST /api/tasks/analyze/
    
    Accept a list of tasks and return them sorted by priority score.
    
    Request body:
    {
        "tasks": [
            {
                "title": "Fix login bug",
                "due_date": "2025-11-30",
                "estimated_hours": 3,
                "importance": 8,
                "dependencies": []
            }
        ],
        "strategy": "smart_balance",  // optional
        "weights": {  // optional
            "urgency": 0.4,
            "importance": 0.3,
            "effort": 0.2,
            "dependencies": 0.1
        }
    }
    """
    serializer = TaskAnalyzeRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid request data', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    validated_data = serializer.validated_data
    tasks = validated_data['tasks']
    strategy = validated_data.get('strategy', 'smart_balance')
    weights = validated_data.get('weights')
    
    try:
        # Analyze and sort tasks
        analyzed_tasks = analyze_tasks(tasks, strategy=strategy, weights=weights)
        
        response_data = {
            'tasks': analyzed_tasks,
            'strategy': strategy,
            'total_tasks': len(analyzed_tasks)
        }
        
        # Return data directly to preserve all fields from scoring algorithm
        return Response(response_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': 'Error analyzing tasks', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def suggest_tasks_view(request):
    """
    GET /api/tasks/suggest/
    
    Return the top 3 tasks the user should work on today.
    
    Query parameters:
    - tasks: JSON string of tasks array (required)
    - strategy: Sorting strategy (optional, default: smart_balance)
    - top_n: Number of suggestions (optional, default: 3)
    """
    tasks_json = request.query_params.get('tasks')
    strategy = request.query_params.get('strategy', 'smart_balance')
    top_n = int(request.query_params.get('top_n', 3))
    
    if not tasks_json:
        return Response(
            {'error': 'Missing required parameter: tasks'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        import json
        tasks = json.loads(tasks_json)
        
        if not isinstance(tasks, list) or len(tasks) == 0:
            return Response(
                {'error': 'Tasks must be a non-empty array'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Analyze tasks
        analyzed_tasks = analyze_tasks(tasks, strategy=strategy)
        
        # Get top suggestions
        suggestions = get_top_suggestions(analyzed_tasks, top_n=min(top_n, len(analyzed_tasks)))
        
        serializer = TaskSuggestionSerializer(suggestions, many=True)
        return Response({
            'suggestions': serializer.data,
            'strategy': strategy,
            'total_analyzed': len(analyzed_tasks)
        }, status=status.HTTP_200_OK)
    
    except json.JSONDecodeError:
        return Response(
            {'error': 'Invalid JSON format for tasks parameter'},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'error': 'Error generating suggestions', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

