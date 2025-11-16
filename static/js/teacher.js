// Teacher Dashboard JavaScript
// Handles inline grade editing with AJAX

document.addEventListener('DOMContentLoaded', function() {
    const gradeCells = document.querySelectorAll('.editable-grade');
    
    gradeCells.forEach(cell => {
        cell.addEventListener('click', function() {
            // Don't edit if already editing
            if (this.querySelector('input')) {
                return;
            }
            
            // Get current grade
            const currentGrade = this.textContent.trim();
            const enrollmentId = this.dataset.enrollmentId;
            
            // Create input field
            const input = document.createElement('input');
            input.type = 'number';
            input.value = currentGrade;
            input.min = '0';
            input.max = '100';
            input.classList.add('grade-input');
            
            // Replace cell content with input
            this.textContent = '';
            this.appendChild(input);
            input.focus();
            input.select();
            
            // Handle when user finishes editing
            const saveGrade = () => {
                const newGrade = input.value;
                
                // Validate grade
                if (newGrade === '' || isNaN(newGrade) || newGrade < 0 || newGrade > 100) {
                    alert('Grade must be between 0 and 100');
                    cell.textContent = currentGrade;
                    return;
                }
                
                // Send AJAX request to update grade
                fetch(`/teacher/api/grades/${enrollmentId}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ grade: newGrade })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // Update cell with new grade
                        cell.textContent = data.grade;
                        // Optional: Show success feedback
                        cell.style.backgroundColor = '#d4edda';
                        setTimeout(() => {
                            cell.style.backgroundColor = '';
                        }, 1000);
                    } else {
                        // Show error and revert
                        alert(data.error || 'Failed to update grade');
                        cell.textContent = currentGrade;
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('Failed to update grade. Please try again.');
                    cell.textContent = currentGrade;
                });
            };
            
            // Save on blur (click away)
            input.addEventListener('blur', saveGrade);
            
            // Save on Enter key
            input.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    input.blur();
                }
            });
            
            // Cancel on Escape key
            input.addEventListener('keydown', function(e) {
                if (e.key === 'Escape') {
                    cell.textContent = currentGrade;
                }
            });
        });
    });
});
