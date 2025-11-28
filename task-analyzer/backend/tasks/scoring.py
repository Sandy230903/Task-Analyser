"""
Priority Scoring Algorithm for Task Analyzer

This module implements intelligent task prioritization by considering:
- Urgency: How soon is the task due?
- Importance: User-provided rating (1-10)
- Effort: Estimated hours (lower effort = quick wins)
- Dependencies: Tasks that block other tasks
"""

from datetime import date, timedelta
from typing import List, Dict, Any, Optional


def detect_circular_dependencies(tasks: List[Dict[str, Any]]) -> List[str]:
    """
    Detect circular dependencies in a list of tasks.
    Returns a list of task IDs involved in circular dependencies.
    
    Args:
        tasks: List of task dictionaries with 'id' and 'dependencies' fields
        
    Returns:
        List of task IDs that are part of circular dependencies
    """
    circular_tasks = []
    task_dict = {task['id']: task for task in tasks}
    
    def has_cycle(task_id: str, visited: set, rec_stack: set) -> bool:
        """DFS to detect cycles in dependency graph."""
        visited.add(task_id)
        rec_stack.add(task_id)
        
        task = task_dict.get(task_id)
        if not task:
            rec_stack.remove(task_id)
            return False
            
        for dep_id in task.get('dependencies', []):
            if dep_id not in visited:
                if has_cycle(dep_id, visited, rec_stack):
                    return True
            elif dep_id in rec_stack:
                return True
        
        rec_stack.remove(task_id)
        return False
    
    for task in tasks:
        visited = set()
        rec_stack = set()
        if has_cycle(task['id'], visited, rec_stack):
            circular_tasks.append(task['id'])
    
    return circular_tasks


def calculate_urgency_score(due_date: str, current_date: Optional[date] = None) -> float:
    """
    Calculate urgency score based on due date.
    Past-due tasks get high urgency, upcoming tasks get decreasing urgency.
    
    Args:
        due_date: Due date as string (YYYY-MM-DD)
        current_date: Current date (defaults to today)
        
    Returns:
        Urgency score (0-100, higher = more urgent)
    """
    if current_date is None:
        current_date = date.today()
    
    try:
        due = date.fromisoformat(due_date) if isinstance(due_date, str) else due_date
    except (ValueError, AttributeError):
        # Invalid date format, treat as low urgency
        return 10.0
    
    days_until_due = (due - current_date).days
    
    # Past due tasks: high urgency (80-100)
    if days_until_due < 0:
        # More overdue = higher urgency, capped at 100
        return min(100.0, 80.0 + abs(days_until_due) * 2)
    
    # Due today: very high urgency
    if days_until_due == 0:
        return 90.0
    
    # Due within 1-3 days: high urgency
    if days_until_due <= 3:
        return 85.0 - (days_until_due * 5)
    
    # Due within 4-7 days: medium-high urgency
    if days_until_due <= 7:
        return 70.0 - ((days_until_due - 3) * 5)
    
    # Due within 8-14 days: medium urgency
    if days_until_due <= 14:
        return 50.0 - ((days_until_due - 7) * 3)
    
    # Due within 15-30 days: low-medium urgency
    if days_until_due <= 30:
        return 30.0 - ((days_until_due - 14) * 1.5)
    
    # More than 30 days: low urgency
    return max(5.0, 15.0 - ((days_until_due - 30) * 0.2))


def calculate_effort_score(estimated_hours: float) -> float:
    """
    Calculate effort score. Lower effort tasks get higher scores (quick wins).
    
    Args:
        estimated_hours: Estimated hours to complete task
        
    Returns:
        Effort score (0-100, higher = less effort = better)
    """
    if estimated_hours <= 0:
        return 50.0  # Default for invalid values
    
    # Quick wins (< 2 hours) get high scores
    if estimated_hours <= 2:
        return 100.0 - (estimated_hours * 10)
    
    # Medium tasks (2-8 hours) get medium scores
    if estimated_hours <= 8:
        return 80.0 - ((estimated_hours - 2) * 5)
    
    # Large tasks (> 8 hours) get lower scores
    return max(20.0, 60.0 - ((estimated_hours - 8) * 3))


def calculate_dependency_score(task: Dict[str, Any], all_tasks: List[Dict[str, Any]]) -> float:
    """
    Calculate dependency score. Tasks that block other tasks get higher scores.
    
    Args:
        task: Current task dictionary
        all_tasks: List of all tasks
        
    Returns:
        Dependency score (0-100, higher = more blocking)
    """
    task_id = task.get('id')
    if not task_id:
        return 0.0
    
    # Count how many tasks depend on this task
    blocking_count = sum(
        1 for t in all_tasks
        if task_id in t.get('dependencies', [])
    )
    
    # More blocking tasks = higher score
    if blocking_count == 0:
        return 0.0
    elif blocking_count == 1:
        return 30.0
    elif blocking_count == 2:
        return 50.0
    elif blocking_count <= 4:
        return 70.0
    else:
        return 100.0


def calculate_priority_score(
    task: Dict[str, Any],
    all_tasks: List[Dict[str, Any]],
    strategy: str = "smart_balance",
    weights: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    """
    Calculate overall priority score for a task using the specified strategy.
    
    Args:
        task: Task dictionary with required fields
        all_tasks: List of all tasks (for dependency calculation)
        strategy: Sorting strategy ('fastest_wins', 'high_impact', 'deadline_driven', 'smart_balance')
        weights: Custom weights dict with keys: urgency, importance, effort, dependencies
        
    Returns:
        Dictionary with task data, score, and explanation
    """
    # Default weights for smart balance
    default_weights = {
        'urgency': 0.35,
        'importance': 0.30,
        'effort': 0.20,
        'dependencies': 0.15
    }
    
    # Strategy-specific weights
    strategy_weights = {
        'fastest_wins': {
            'urgency': 0.20,
            'importance': 0.20,
            'effort': 0.50,
            'dependencies': 0.10
        },
        'high_impact': {
            'urgency': 0.20,
            'importance': 0.60,
            'effort': 0.10,
            'dependencies': 0.10
        },
        'deadline_driven': {
            'urgency': 0.70,
            'importance': 0.15,
            'effort': 0.10,
            'dependencies': 0.05
        },
        'smart_balance': default_weights
    }
    
    # Use provided weights or strategy weights
    if weights:
        w = weights
    else:
        w = strategy_weights.get(strategy, default_weights)
    
    # Validate and extract task data with defaults
    due_date = task.get('due_date', '')
    importance = task.get('importance', 5)
    estimated_hours = task.get('estimated_hours', 1.0)
    
    # Normalize importance (1-10 scale to 0-100)
    importance_score = (importance / 10.0) * 100.0
    
    # Calculate component scores
    urgency_score = calculate_urgency_score(due_date)
    effort_score = calculate_effort_score(estimated_hours)
    dependency_score = calculate_dependency_score(task, all_tasks)
    
    # Calculate weighted priority score
    priority_score = (
        urgency_score * w['urgency'] +
        importance_score * w['importance'] +
        effort_score * w['effort'] +
        dependency_score * w['dependencies']
    )
    
    # Build explanation
    explanation_parts = []
    if urgency_score > 70:
        explanation_parts.append("highly urgent")
    elif urgency_score > 40:
        explanation_parts.append("moderately urgent")
    else:
        explanation_parts.append("low urgency")
    
    if importance >= 8:
        explanation_parts.append("very important")
    elif importance >= 5:
        explanation_parts.append("moderately important")
    else:
        explanation_parts.append("low importance")
    
    if estimated_hours <= 2:
        explanation_parts.append("quick win")
    elif estimated_hours <= 8:
        explanation_parts.append("medium effort")
    else:
        explanation_parts.append("high effort")
    
    blocking_count = sum(
        1 for t in all_tasks
        if task.get('id') in t.get('dependencies', [])
    )
    if blocking_count > 0:
        explanation_parts.append(f"blocks {blocking_count} other task(s)")
    
    explanation = f"This task is {', '.join(explanation_parts)}."
    
    return {
        **task,
        'priority_score': round(priority_score, 2),
        'urgency_score': round(urgency_score, 2),
        'importance_score': round(importance_score, 2),
        'effort_score': round(effort_score, 2),
        'dependency_score': round(dependency_score, 2),
        'explanation': explanation
    }


def analyze_tasks(
    tasks: List[Dict[str, Any]],
    strategy: str = "smart_balance",
    weights: Optional[Dict[str, float]] = None
) -> List[Dict[str, Any]]:
    """
    Analyze and sort tasks by priority score.
    
    Args:
        tasks: List of task dictionaries
        strategy: Sorting strategy
        weights: Optional custom weights
        
    Returns:
        List of tasks with scores, sorted by priority (highest first)
    """
    if not tasks:
        return []
    
    # Validate tasks and add IDs if missing
    validated_tasks = []
    for i, task in enumerate(tasks):
        if 'id' not in task:
            task['id'] = f"task_{i}"
        validated_tasks.append(task)
    
    # Detect circular dependencies
    circular_ids = detect_circular_dependencies(validated_tasks)
    
    # Calculate scores for all tasks
    scored_tasks = []
    for task in validated_tasks:
        # Penalize tasks with circular dependencies
        task_copy = task.copy()
        if task['id'] in circular_ids:
            task_copy['circular_dependency'] = True
            task_copy['explanation'] = "WARNING: This task is part of a circular dependency!"
        else:
            task_copy['circular_dependency'] = False
        
        scored_task = calculate_priority_score(task_copy, validated_tasks, strategy, weights)
        scored_tasks.append(scored_task)
    
    # Sort by priority score (descending)
    scored_tasks.sort(key=lambda x: x.get('priority_score', 0), reverse=True)
    
    return scored_tasks


def get_top_suggestions(tasks: List[Dict[str, Any]], top_n: int = 3) -> List[Dict[str, Any]]:
    """
    Get top N task suggestions with explanations.
    
    Args:
        tasks: List of analyzed tasks (already scored and sorted)
        top_n: Number of top tasks to return
        
    Returns:
        List of top N tasks with detailed explanations
    """
    if not tasks:
        return []
    
    top_tasks = tasks[:top_n]
    suggestions = []
    
    for i, task in enumerate(top_tasks, 1):
        suggestion = {
            **task,
            'rank': i,
            'reason': task.get('explanation', 'No explanation available')
        }
        suggestions.append(suggestion)
    
    return suggestions
