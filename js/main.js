import { initTextAnalyzer } from './modules/textAnalyzer.js';
import { initImageAnalyzer } from './modules/imageAnalyzer.js';
import { initUrlAnalyzer } from './modules/urlAnalyzer.js';

// === Tab Switching Logic === //
const tabBtns = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        tabBtns.forEach(b => b.classList.remove('active'));
        tabContents.forEach(c => c.classList.remove('active'));
        
        btn.classList.add('active');
        const target = btn.getAttribute('data-target');
        document.getElementById(target).classList.add('active');
    });
});

// Initialize individual modules
initTextAnalyzer();
initImageAnalyzer();
initUrlAnalyzer();
