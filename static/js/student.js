function showTab(tabId, button) {

// 1. Deactivate all tab buttons
document.querySelectorAll('.tab-button').forEach(btn => {
    btn.classList.remove('active');
});

// 2. Hide all tab content
document.querySelectorAll('.tab-content').forEach(tab => {
    tab.classList.remove('active');
    tab.classList.add('hidden');
});

// 3. Activate the clicked button
button.classList.add('active');

// 4. Show the corresponding tab content
const selectedTab = document.getElementById(tabId);
if (selectedTab) {
    selectedTab.classList.add('active');
    selectedTab.classList.remove('hidden');
}
}
document.addEventListener('DOMContentLoaded', () => {
    const firstContent = document.getElementById('your-courses');
    const firstButton = document.querySelector('.tab-button');
    if (firstContent && firstButton) {
        firstContent.classList.add('active');
        firstButton.classList.add('active');
        firstContent.classList.remove('hidden');
    }
});