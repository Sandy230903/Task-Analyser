from django.test import TestCase
from datetime import date, timedelta
from .scoring import (
    calculate_urgency_score,
    calculate_effort_score,
    calculate_dependency_score,
    calculate_priority_score,
    analyze_tasks,
    detect_circular_dependencies
)


class ScoringAlgorithmTests(TestCase):
    """Test suite for the priority scoring algorithm."""
    
    def test_urgency_score_past_due(self):
        """Test that past-due tasks get high urgency scores."""
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        last_week = (date.today() - timedelta(days=7)).isoformat()
        
        score_yesterday = calculate_urgency_score(yesterday)
        score_last_week = calculate_urgency_score(last_week)
        
        # Past-due tasks should have high urgency (80-100)
        self.assertGreaterEqual(score_yesterday, 80.0)
        self.assertGreaterEqual(score_last_week, 80.0)
        # More overdue should have higher score
        self.assertGreater(score_last_week, score_yesterday)
    
    def test_urgency_score_future_dates(self):
        """Test urgency scores for future due dates."""
        today = date.today().isoformat()
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        next_week = (date.today() + timedelta(days=7)).isoformat()
        next_month = (date.today() + timedelta(days=30)).isoformat()
        
        score_today = calculate_urgency_score(today)
        score_tomorrow = calculate_urgency_score(tomorrow)
        score_next_week = calculate_urgency_score(next_week)
        score_next_month = calculate_urgency_score(next_month)
        
        # Urgency should decrease as due date gets further away
        self.assertGreater(score_today, score_tomorrow)
        self.assertGreater(score_tomorrow, score_next_week)
        self.assertGreater(score_next_week, score_next_month)
        # All should be positive
        self.assertGreater(score_next_month, 0)
    
    def test_effort_score_quick_wins(self):
        """Test that low-effort tasks get higher effort scores."""
        score_1hr = calculate_effort_score(1.0)
        score_2hr = calculate_effort_score(2.0)
        score_5hr = calculate_effort_score(5.0)
        score_10hr = calculate_effort_score(10.0)
        
        # Lower effort should yield higher scores (quick wins)
        self.assertGreater(score_1hr, score_2hr)
        self.assertGreater(score_2hr, score_5hr)
        self.assertGreater(score_5hr, score_10hr)
        # Quick wins (< 2 hours) should have high scores
        self.assertGreaterEqual(score_1hr, 90.0)
        self.assertGreaterEqual(score_2hr, 80.0)
    
    def test_dependency_score_blocking_tasks(self):
        """Test that tasks blocking other tasks get higher dependency scores."""
        task1 = {'id': 'task1', 'dependencies': []}
        task2 = {'id': 'task2', 'dependencies': ['task1']}
        task3 = {'id': 'task3', 'dependencies': ['task1']}
        task4 = {'id': 'task4', 'dependencies': ['task1', 'task2']}
        
        all_tasks = [task1, task2, task3, task4]
        
        score_task1 = calculate_dependency_score(task1, all_tasks)
        score_task2 = calculate_dependency_score(task2, all_tasks)
        score_task4 = calculate_dependency_score(task4, all_tasks)
        
        # task1 blocks 3 tasks, should have highest score
        self.assertGreater(score_task1, score_task2)
        # task2 blocks 1 task, should have some score
        self.assertGreater(score_task2, 0)
        # task4 blocks nothing, should have 0 score
        self.assertEqual(score_task4, 0.0)
    
    def test_circular_dependency_detection(self):
        """Test detection of circular dependencies."""
        # Simple circular dependency: task1 -> task2 -> task1
        tasks = [
            {'id': 'task1', 'dependencies': ['task2']},
            {'id': 'task2', 'dependencies': ['task1']}
        ]
        
        circular = detect_circular_dependencies(tasks)
        self.assertIn('task1', circular)
        self.assertIn('task2', circular)
        
        # No circular dependency
        tasks_no_circle = [
            {'id': 'task1', 'dependencies': []},
            {'id': 'task2', 'dependencies': ['task1']},
            {'id': 'task3', 'dependencies': ['task2']}
        ]
        
        circular = detect_circular_dependencies(tasks_no_circle)
        self.assertEqual(len(circular), 0)
    
    def test_priority_score_smart_balance(self):
        """Test priority score calculation with smart balance strategy."""
        task = {
            'id': 'test_task',
            'title': 'Test Task',
            'due_date': (date.today() + timedelta(days=1)).isoformat(),  # Tomorrow
            'estimated_hours': 2.0,
            'importance': 8,
            'dependencies': []
        }
        
        all_tasks = [task]
        
        result = calculate_priority_score(task, all_tasks, strategy='smart_balance')
        
        # Should have all component scores
        self.assertIn('priority_score', result)
        self.assertIn('urgency_score', result)
        self.assertIn('importance_score', result)
        self.assertIn('effort_score', result)
        self.assertIn('dependency_score', result)
        self.assertIn('explanation', result)
        
        # Priority score should be a weighted combination
        self.assertGreater(result['priority_score'], 0)
        self.assertLessEqual(result['priority_score'], 100)
    
    def test_analyze_tasks_sorting(self):
        """Test that analyze_tasks returns tasks sorted by priority."""
        tasks = [
            {
                'id': 'low_priority',
                'title': 'Low Priority Task',
                'due_date': (date.today() + timedelta(days=30)).isoformat(),
                'estimated_hours': 10.0,
                'importance': 2,
                'dependencies': []
            },
            {
                'id': 'high_priority',
                'title': 'High Priority Task',
                'due_date': date.today().isoformat(),  # Due today
                'estimated_hours': 1.0,
                'importance': 9,
                'dependencies': []
            }
        ]
        
        analyzed = analyze_tasks(tasks, strategy='smart_balance')
        
        # Should be sorted by priority (highest first)
        self.assertEqual(len(analyzed), 2)
        self.assertEqual(analyzed[0]['id'], 'high_priority')
        self.assertEqual(analyzed[1]['id'], 'low_priority')
        self.assertGreater(
            analyzed[0]['priority_score'],
            analyzed[1]['priority_score']
        )
    
    def test_different_strategies(self):
        """Test that different strategies produce different rankings."""
        tasks = [
            {
                'id': 'urgent_low_importance',
                'title': 'Urgent but not important',
                'due_date': date.today().isoformat(),
                'estimated_hours': 5.0,
                'importance': 3,
                'dependencies': []
            },
            {
                'id': 'not_urgent_high_importance',
                'title': 'Not urgent but very important',
                'due_date': (date.today() + timedelta(days=30)).isoformat(),
                'estimated_hours': 5.0,
                'importance': 9,
                'dependencies': []
            }
        ]
        
        deadline_driven = analyze_tasks(tasks, strategy='deadline_driven')
        high_impact = analyze_tasks(tasks, strategy='high_impact')
        
        # Deadline driven should prioritize urgent task
        self.assertEqual(deadline_driven[0]['id'], 'urgent_low_importance')
        # High impact should prioritize important task
        self.assertEqual(high_impact[0]['id'], 'not_urgent_high_importance')
    
    def test_edge_cases(self):
        """Test edge cases: missing data, invalid dates, empty lists."""
        # Empty task list
        result = analyze_tasks([])
        self.assertEqual(result, [])
        
        # Task with missing optional fields
        task_missing = {
            'title': 'Task',
            'due_date': date.today().isoformat(),
            'estimated_hours': 1.0,
            'importance': 5
        }
        result = analyze_tasks([task_missing])
        self.assertEqual(len(result), 1)
        self.assertIn('id', result[0])  # Should auto-generate ID
        
        # Invalid date format
        task_invalid_date = {
            'id': 'test',
            'title': 'Task',
            'due_date': 'invalid-date',
            'estimated_hours': 1.0,
            'importance': 5,
            'dependencies': []
        }
        result = analyze_tasks([task_invalid_date])
        # Should handle gracefully (low urgency for invalid dates)
        self.assertEqual(len(result), 1)
        self.assertIn('priority_score', result[0])

