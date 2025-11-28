// Smart Task Analyzer - Frontend JavaScript

const API_BASE_URL = 'http://localhost:8000/api';

// State management
let tasks = [];
let currentStrategy = 'smart_balance';

// Strategy descriptions
const strategyDescriptions = {
    'smart_balance': 'Balances urgency, importance, effort, and dependencies',
    'fastest_wins': 'Prioritizes low-effort tasks for quick wins',
    'high_impact': 'Focuses on importance over other factors',
    'deadline_driven': 'Prioritizes tasks based on due dates'
};

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    setTodayAsDefaultDate();
});

function initializeEventListeners() {
    // Tab switching
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', (e) => {
            switchTab(e.target.dataset.tab);
        });
    });

    // Strategy selection
    const strategySelect = document.getElementById('strategy-select');
    strategySelect.addEventListener('change', (e) => {
        currentStrategy = e.target.value;
        updateStrategyDescription();
    });

    // Single task form
    document.getElementById('task-form').addEventListener('submit', handleAddTask);

    // Bulk import
    document.getElementById('import-json-btn').addEventListener('click', handleBulkImport);

    // Analyze button
    document.getElementById('analyze-btn').addEventListener('click', handleAnalyze);

    // Clear button
    document.getElementById('clear-btn').addEventListener('click', handleClear);
}

function setTodayAsDefaultDate() {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('due-date').value = today;
}

function switchTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(`${tabName}-tab`).classList.add('active');
}

function updateStrategyDescription() {
    const description = document.getElementById('strategy-description');
    description.textContent = strategyDescriptions[currentStrategy] || '';
}

function handleAddTask(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const dependencies = formData.get('dependencies')
        .split(',')
        .map(id => id.trim())
        .filter(id => id.length > 0);

    const task = {
        title: formData.get('title'),
        due_date: formData.get('due_date'),
        estimated_hours: parseFloat(formData.get('estimated_hours')),
        importance: parseInt(formData.get('importance')),
        dependencies: dependencies
    };

    // Validate
    if (!validateTask(task)) {
        return;
    }

    // Add task
    tasks.push(task);
    updateTaskList();
    e.target.reset();
    setTodayAsDefaultDate();
}

function handleBulkImport() {
    const jsonInput = document.getElementById('json-input').value.trim();
    
    if (!jsonInput) {
        showError('Please paste JSON data');
        return;
    }

    try {
        const importedTasks = JSON.parse(jsonInput);
        
        if (!Array.isArray(importedTasks)) {
            showError('JSON must be an array of tasks');
            return;
        }

        // Validate all tasks
        for (const task of importedTasks) {
            if (!validateTask(task)) {
                return;
            }
        }

        tasks = [...tasks, ...importedTasks];
        updateTaskList();
        document.getElementById('json-input').value = '';
        showSuccess(`Imported ${importedTasks.length} task(s)`);
    } catch (error) {
        showError(`Invalid JSON: ${error.message}`);
    }
}

function validateTask(task) {
    if (!task.title || task.title.trim().length === 0) {
        showError('Task title is required');
        return false;
    }

    if (!task.due_date) {
        showError('Due date is required');
        return false;
    }

    if (!task.estimated_hours || task.estimated_hours <= 0) {
        showError('Estimated hours must be greater than 0');
        return false;
    }

    if (!task.importance || task.importance < 1 || task.importance > 10) {
        showError('Importance must be between 1 and 10');
        return false;
    }

    return true;
}

function updateTaskList() {
    const taskListSection = document.getElementById('task-list-section');
    const taskList = document.getElementById('task-list');
    const taskCount = document.getElementById('task-count');

    if (tasks.length === 0) {
        taskListSection.style.display = 'none';
        return;
    }

    taskListSection.style.display = 'block';
    taskCount.textContent = tasks.length;

    taskList.innerHTML = tasks.map((task, index) => {
        const dependenciesText = task.dependencies && task.dependencies.length > 0
            ? `Dependencies: ${task.dependencies.join(', ')}`
            : 'No dependencies';

        return `
            <div class="task-item">
                <div class="task-item-info">
                    <div class="task-item-title">${escapeHtml(task.title)}</div>
                    <div class="task-item-details">
                        Due: ${task.due_date} | 
                        Hours: ${task.estimated_hours}h | 
                        Importance: ${task.importance}/10 | 
                        ${dependenciesText}
                    </div>
                </div>
                <button class="task-item-remove" onclick="removeTask(${index})">Remove</button>
            </div>
        `;
    }).join('');
}

function removeTask(index) {
    tasks.splice(index, 1);
    updateTaskList();
}

function handleClear() {
    if (confirm('Are you sure you want to clear all tasks?')) {
        tasks = [];
        updateTaskList();
        hideOutput();
    }
}

async function handleAnalyze() {
    if (tasks.length === 0) {
        showError('Please add at least one task before analyzing');
        return;
    }

    showLoading();
    hideError();
    hideOutput();

    try {
        const response = await fetch(`${API_BASE_URL}/tasks/analyze/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                tasks: tasks,
                strategy: currentStrategy
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Failed to analyze tasks');
        }

        const data = await response.json();
        displayResults(data.tasks);
    } catch (error) {
        showError(`Error: ${error.message}. Make sure the Django server is running on http://localhost:8000`);
    } finally {
        hideLoading();
    }
}

// Helper function to safely format numbers
function safeToFixed(value, decimals) {
    if (value === null || value === undefined || isNaN(value)) {
        return '0.0';
    }
    return Number(value).toFixed(decimals);
}

function displayResults(analyzedTasks) {
    const outputSection = document.getElementById('output-section');
    const resultsContainer = document.getElementById('results-container');

    outputSection.style.display = 'block';

    resultsContainer.innerHTML = analyzedTasks.map((task, index) => {
        const priorityClass = getPriorityClass(task.priority_score || 0);
        const priorityLabel = getPriorityLabel(task.priority_score || 0);

        return `
            <div class="result-item ${priorityClass}">
                <div class="result-header">
                    <div class="result-title">#${index + 1}: ${escapeHtml(task.title)}</div>
                    <div class="result-score">Score: ${safeToFixed(task.priority_score, 2)}</div>
                </div>
                <div class="result-details">
                    <div class="detail-item">
                        <div class="detail-label">Priority</div>
                        <div class="detail-value">${priorityLabel}</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Due Date</div>
                        <div class="detail-value">${task.due_date || 'N/A'}</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Estimated Hours</div>
                        <div class="detail-value">${task.estimated_hours || 0}h</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Importance</div>
                        <div class="detail-value">${task.importance || 0}/10</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Urgency Score</div>
                        <div class="detail-value">${safeToFixed(task.urgency_score, 1)}</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Effort Score</div>
                        <div class="detail-value">${safeToFixed(task.effort_score, 1)}</div>
                    </div>
                </div>
                ${task.dependencies && task.dependencies.length > 0 ? `
                    <div class="detail-item" style="margin-top: 10px;">
                        <div class="detail-label">Dependencies</div>
                        <div class="detail-value">${task.dependencies.join(', ')}</div>
                    </div>
                ` : ''}
                ${task.circular_dependency ? `
                    <div style="background: #fff3cd; color: #856404; padding: 10px; border-radius: 4px; margin-top: 10px; border-left: 3px solid #ffc107;">
                        ⚠️ Warning: Circular dependency detected!
                    </div>
                ` : ''}
                <div class="result-explanation">
                    ${escapeHtml(task.explanation || 'No explanation available')}
                </div>
            </div>
        `;
    }).join('');

    // Scroll to results
    outputSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function getPriorityClass(score) {
    if (score >= 65) return 'high-priority';
    if (score >= 45) return 'medium-priority';
    return 'low-priority';
}

function getPriorityLabel(score) {
    if (score >= 65) return 'High';
    if (score >= 45) return 'Medium';
    return 'Low';
}

function showLoading() {
    document.getElementById('loading').style.display = 'block';
}

function hideLoading() {
    document.getElementById('loading').style.display = 'none';
}

function showError(message) {
    const errorDiv = document.getElementById('error-message');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    errorDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function hideError() {
    document.getElementById('error-message').style.display = 'none';
}

function showSuccess(message) {
    // Simple success notification (could be enhanced with a toast library)
    const errorDiv = document.getElementById('error-message');
    errorDiv.style.background = '#d4edda';
    errorDiv.style.color = '#155724';
    errorDiv.style.borderLeftColor = '#28a745';
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    setTimeout(() => {
        errorDiv.style.display = 'none';
        errorDiv.style.background = '#f8d7da';
        errorDiv.style.color = '#721c24';
        errorDiv.style.borderLeftColor = '#dc3545';
    }, 3000);
}

function hideOutput() {
    document.getElementById('output-section').style.display = 'none';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Make removeTask available globally for onclick handlers
window.removeTask = removeTask;
